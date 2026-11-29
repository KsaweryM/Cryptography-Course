# Task 7: a self-signed certificate for Bob's test server

![Bob's key pair goes into the builder: subject = issuer = name, signed with bob_private (steps 1 and 2). Out comes a certificate card: issuer = subject = CN=test.bob.example, Bob's public key, signed with Bob's private key. The public key inside checks the signature (step 3). The certificate is saved as test_server.crt, a PEM file (step 4), and its fingerprint is printed (step 5).](figure.svg)

Bob's test server `test.bob.example` runs inside the office and needs HTTPS, but Bob does not want a certificate from a CA. Make him a self-signed certificate (issuer = subject, signed with the server's own key), check it, and save it as a PEM file that the staff's laptops will install.

## Steps

Open `self_signed.py` next to this README. Ready there: `bob_private` (the private key of the test server, read from `bob_private.pem`), `name` (`CN=test.bob.example`), and a `builder` with the serial number and the dates, as in Task 4. Saving to `test_server.crt` and the printing are ready too.

**Step 1. Subject, issuer, public key.** A self-signed certificate has the same name as subject and as issuer, and the server's own public key. Add three lines to the builder (every call returns a new builder):

```python
builder = builder.subject_name(name)                    # who the certificate is for
builder = builder.issuer_name(name)                     # who signs it: the same name
builder = builder.public_key(bob_private.public_key())  # the public half of Bob's key
```

![Step 1: Bob's key pair goes into the builder: subject = issuer = the name.](step1.svg)

**Step 2. Sign it: `cert`.** In Task 4 the CA signed with its private key. Here the server signs with its own:

```python
cert = builder.sign(bob_private, None)    # None: an Ed25519 key has its own hash
```

Run the program: it prints the subject, the issuer and `issuer == subject: True`.

![Step 2: builder.sign(bob_private) gives the certificate: issuer = subject = CN=test.bob.example, Bob's public key, signed with Bob's private key.](step2.svg)

**Step 3. Check it: `check(cert)`.** The public key inside a certificate is `cert.public_key()`. Check the signature with it as in Tasks 2 and 4 (the signature first, then the signed bytes) and return `True` or `False`:

```python
try:
    cert.public_key().verify(cert.signature, cert.tbs_certificate_bytes)
    return True
except InvalidSignature:
    return False
```

![Step 3: the public key inside the certificate checks its signature.](step3.svg)

**Step 4. As a file: `pem`.** `public_bytes` writes the certificate in a file format. `serialization.Encoding.PEM` is the text with `-----BEGIN CERTIFICATE-----` (the section Encoding):

```python
pem = cert.public_bytes(serialization.Encoding.PEM)    # bytes: b"-----BEGIN CERTIFICATE-----\n..."
```

The starter writes `pem` to `test_server.crt`: the file the staff's laptops will install.

![Step 4: the certificate as the PEM file test_server.crt.](step4.svg)

**Step 5. Its fingerprint: `fingerprint`.** `fingerprint` hashes the certificate's bytes with the hash you give it; the starter prints the 32 bytes with `:` between them:

```python
fingerprint = cert.fingerprint(hashes.SHA256())
```

![Step 5: the fingerprint of the certificate, 2C:C2:1F:E2:...](step5.svg)

**Step 6. Think.** Could the attacker make a certificate with the same name that also passes your `check`? Write down why.

<details>
<summary>Check your answer</summary>

```
subject: CN=test.bob.example
issuer:  CN=test.bob.example
issuer == subject: True
signature checked with its own key: True
test_server.crt starts with: -----BEGIN CERTIFICATE-----
fingerprint: 2C:C2:1F:E2:52:34:76:65:A2:26:72:6C:A6:1C:94:63:EA:3F:A5:7C:70:64:61:3C:D8:FF:08:43:39:38:81:FE
```

- Step 6: yes. The attacker can do the same in a second, with the same name and their own key, and it passes the same check.
- A good signature on a self-signed certificate only proves that its maker has the matching private key, not who owns the name. So the browser cannot trust it on its own.
- The trust comes from outside: the company installs this certificate on the staff's laptops (after checking it is Bob's, e.g. by this fingerprint).

</details>

## Run

```
pip install cryptography
python3 self_signed.py
```

Python 3 and the library `cryptography` (version 41 or newer).
