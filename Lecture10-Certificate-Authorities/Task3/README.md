# Task 3: build your own PKI

![Three certificates to make: 1 Trusty Root CA (self-signed, CA:TRUE, 20 years), 2 Trusty Issuing CA 1 (signed by the root, CA:TRUE, 5 years), 3 bob.example (signed by Trusty Issuing CA 1, CA:FALSE, 90 days). Alice's browser, which trusts only Trusty Root CA, receives the leaf and the intermediate: OK, or why not?](figure.svg)

Make a root CA, an intermediate CA and a leaf certificate for `bob.example`, then let a browser that trusts only your root check them.

## Steps

The root in `build_pki.py` is a worked example: every line has a comment on what the call does. Read it first; you build the intermediate the same way, one step at a time. `now`, the current time in UTC, and `ca_key_usage` are ready there. Saving and printing the certificates is ready too: run the file after each step.

### 1. A key for the intermediate CA

Every CA needs its own key pair: the private key signs, the public key goes into the certificate.

```python
inter_key = ec.generate_private_key(ec.SECP256R1())   # a new private key (elliptic curve P-256)
inter_key.public_key()                                # its public half
```

### 2. Its name

A name is a list of attributes (Lecture 9); here only the Common Name.

```python
inter_name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "Trusty Issuing CA 1")])
```

### 3. The fields

Start with an empty builder and set one field per call. Each call returns a new builder, so always write `builder = builder....`. Compare with the root in the file: only the name, the issuer, the key and the dates differ.

```python
builder = x509.CertificateBuilder()                            # ready in the file
builder = builder.subject_name(inter_name)                     # who the certificate is for
builder = builder.issuer_name(root.subject)                    # who signs it: the root
builder = builder.public_key(inter_key.public_key())           # the public key it certifies
builder = builder.serial_number(x509.random_serial_number())   # a random serial number
builder = builder.not_valid_before(now)                        # notBefore
builder = builder.not_valid_after(now + datetime.timedelta(days=5 * 365))   # notAfter: 5 years
```

### 4. The extensions

Each one is added with `builder = builder.add_extension(..., critical=...)`:

- Basic Constraints, critical: this certificate is a CA, so it may sign certificates.
- Key Usage (`ca_key_usage`, ready in the file), critical: its key may sign certificates and revocation lists.
- Subject Key Identifier (SKI), not critical: the ID of its own key.
- Authority Key Identifier (AKI), not critical: the ID of the key that signs it, the root's.

The client links the chain by these two IDs: the AKI of a child equals the SKI of its parent (slide "Key identifiers: SKI and AKI").

```python
builder = builder.add_extension(x509.BasicConstraints(ca=True, path_length=None), critical=True)
builder = builder.add_extension(ca_key_usage, critical=True)
builder = builder.add_extension(x509.SubjectKeyIdentifier.from_public_key(inter_key.public_key()), critical=False)
builder = builder.add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(root_key.public_key()), critical=False)
```

### 5. Sign

```python
inter = builder.sign(root_key, hashes.SHA256())
```

The ROOT's PRIVATE key signs, not `inter_key`: a certificate is signed by its issuer. Run the file: `intermediate.pem` is printed with `CA: True`.

### 6. The leaf

Do steps 1 to 5 again for `leaf_key` and `leaf`, starting with a new `builder = x509.CertificateBuilder()`. What differs from the intermediate:

| | intermediate | leaf |
|---|---|---|
| name | `Trusty Issuing CA 1` | `bob.example` |
| issuer | `root.subject` | `inter.subject` |
| validity | 5 years | `datetime.timedelta(days=90)` |
| Basic Constraints | `ca=True` | `ca=False` (still `critical=True`) |
| Key Usage | `ca_key_usage` | none: a website is not a CA |
| SKI | yes | not needed |
| AKI | from `root_key.public_key()` | from `inter_key.public_key()` |
| Subject Alternative Name | none | `x509.SubjectAlternativeName([x509.DNSName("bob.example")])`, `critical=False` |
| signed with | `root_key` | `inter_key` |

The Subject Alternative Name holds the names of a website; the client compares it with the name it connects to.

### 7. Check the links

In the ready loop, set `signed`: did `parents[k]` sign `children[k]`? `verify_directly_issued_by` returns nothing if yes and raises an exception if not: `ValueError` when the child's issuer is not the parent's subject (the names differ), `InvalidSignature` when the signature is wrong. Both are imported at the top of the file (`InvalidSignature` from `cryptography.exceptions`).

```python
try:
    children[k].verify_directly_issued_by(parents[k])
    signed = True
except (ValueError, InvalidSignature):
    signed = False
```

### 8. Let the browser check

`browser_check` from `cert_ready.py` plays a client that trusts only `root`; the server sends the chain, the leaf first. It returns `"OK"` or why not.

```python
answer_both = browser_check(leaf_key, [leaf, inter], root, "bob.example")
answer_leaf = browser_check(leaf_key, [leaf], root, "bob.example")
```

Does the client accept the leaf alone? Why?

If the client says `Missing Authority Key Identifier` or `Missing Subject Key Identifier`, an extension is missing in one of your certificates.

### 9. Finished early? The leaf signs a certificate

Bob's leaf has a private key, so it can sign anything, also a certificate for `bank.example`. Will the client accept it?

1. `fake_key`: a new key, as in step 1.
2. `fake`: a certificate like the leaf of step 6, with these values:

   | | |
   |---|---|
   | name | `bank.example` (also in the Subject Alternative Name) |
   | issuer | `leaf.subject` |
   | Basic Constraints | `ca=False` |
   | AKI | from `leaf_key.public_key()` |
   | signed with | `leaf_key` |

3. `answer_fake`: the server sends the fake, the leaf and the intermediate, the leaf first:

   ```python
   answer_fake = browser_check(fake_key, [fake, leaf, inter], root, "bank.example")
   ```

The signature on `fake` is correct. Which field of which certificate stops the client?

<details>
<summary>Check your answer</summary>

```
root.pem : CN=Trusty Root CA <- CN=Trusty Root CA | CA: True
intermediate.pem : CN=Trusty Issuing CA 1 <- CN=Trusty Root CA | CA: True
leaf.pem : CN=bob.example <- CN=Trusty Issuing CA 1 | CA: False
inter signed leaf: True
root signed inter: True
root signed root:  True
browser, leaf + intermediate: OK
browser, leaf only:           unable to get local issuer certificate
```

- With the intermediate the client accepts the chain.
- Without it the client cannot find its way to the root: a server must always send its intermediate certificates.

Step 9:

```
leaf signed bank.example: True
browser, bank.example signed by the leaf: invalid CA certificate
```

- The signature is correct, but the leaf has `CA:FALSE` (Lecture 9): its key must not sign certificates, so the client rejects the chain.
- The leaf cannot change `CA:FALSE` to `CA:TRUE`: that would break the signature of Trusty Issuing CA 1 on it.

</details>

## Run

With cryptography 41 or newer:

```
pip install cryptography
python3 build_pki.py
```
