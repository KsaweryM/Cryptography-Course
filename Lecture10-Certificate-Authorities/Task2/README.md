# Task 2: build your own PKI

![Three certificates to make: 1 Trusty Root CA (self-signed, CA:TRUE, 20 years), 2 Trusty Issuing CA 1 (signed by the root, CA:TRUE, 5 years), 3 bob.example (signed by Trusty Issuing CA 1, CA:FALSE, 90 days). Alice's browser, which trusts only Trusty Root CA, receives the leaf and the intermediate: OK, or why not?](figure.svg)

Make a root CA, an intermediate CA and a leaf certificate for `bob.example`, then check them as a browser that trusts only your root would.

## Steps

Open `build_pki.py` next to this README. You fill in the `None`s; everything else is ready. Run the file after every step: it saves the certificates it has and prints `not done yet` for the rest.

**Step 1. Read what is ready.** The root `Trusty Root CA` is a worked example at the top of the file: every line has a comment. A certificate is built field by field and then signed:

```python
builder = builder.subject_name(root_name)              # who the certificate is for
builder = builder.issuer_name(root_name)               # who signs it: self-signed, so the root itself
builder = builder.public_key(root_key.public_key())    # the public key it certifies
...
root = builder.sign(root_key, hashes.SHA256())         # the root's own PRIVATE key signs
```

Below it, the function `make_certificate` does the same steps for any other certificate. You only tell it what matters:

```python
make_certificate(name, issuer, public_key, signing_key, days, ca)
```

- `name`: who the certificate is for, e.g. `"Trusty Issuing CA 1"`;
- `issuer`: the certificate of the one who signs, e.g. `root`;
- `public_key`: the public key that goes into the certificate;
- `signing_key`: the **private** key that signs it;
- `days`: how long it is valid; `ca`: `True` for a CA, `False` for a website.

Run the file: `root.pem` is printed with `CA: True`.

**Step 2. A key for the intermediate: `inter_key`.** Every CA needs its own key pair, made the same way as the root's:

```python
inter_key = ec.generate_private_key(ec.SECP256R1())
```

**Step 3. The intermediate's certificate: `inter`.** The intermediate is `Trusty Issuing CA 1`, a CA, valid 5 years, and its issuer is the root:

```python
inter = make_certificate("Trusty Issuing CA 1", issuer=root, public_key=inter_key.public_key(),
                         signing_key=..., days=5 * 365, ca=True)
```

Which private key signs it, `inter_key` or `root_key`? Put it in place of `...`. Run the file: `intermediate.pem` is printed with `CA: True`, and `root signed inter: True`.

**Step 4. The leaf: `leaf_key` and `leaf`.** Do steps 2 and 3 again for Bob's website. What is different from the intermediate:

| | intermediate | leaf |
|---|---|---|
| `name` | `"Trusty Issuing CA 1"` | `"bob.example"` |
| `issuer` | `root` | `inter` |
| `public_key` | `inter_key.public_key()` | `leaf_key.public_key()` |
| `signing_key` | the root's | the intermediate's |
| `days` | `5 * 365` | `90` |
| `ca` | `True` | `False` |

Run the file: `leaf.pem` with `CA: False`, and `inter signed leaf: True`.

**Step 5. Check the chain with simpleSSL.** Run the file: it saves `root.pem`, `intermediate.pem` and
`leaf.pem` in this folder. Now play Alice's browser, which trusts only your root (`-CAfile root.pem`), with the
tool `simpleSSL.py` of Task 1. First look at what you made:

```
python3 ../simpleSSL/simpleSSL.py x509 -in intermediate.pem -subject -issuer -ext basicConstraints
```

Then check the chain twice: with the intermediate, as a server should send it, and without it. Before each
command, guess: OK or an error?

```
python3 ../simpleSSL/simpleSSL.py verify -CAfile root.pem -untrusted intermediate.pem leaf.pem
python3 ../simpleSSL/simpleSSL.py verify -CAfile root.pem leaf.pem
```

Read the part `simpleSSL explains:` under each result.

**Step 6. Finished early? The leaf signs a certificate: `fake`.** Bob's leaf has a private key, so it can sign
anything, also a certificate for `bank.example`. Make it with `make_certificate`: the name `"bank.example"`, the
issuer `leaf`, the public key `fake_key.public_key()` (`fake_key` is ready), signed with `leaf_key`, 90 days,
not a CA. Run the file: it saves `bank.pem`. Then check the chain bank.example, leaf, intermediate, root:

```
python3 ../simpleSSL/simpleSSL.py verify -CAfile root.pem -untrusted intermediate.pem -untrusted leaf.pem bank.pem
```

**Step 7. Think.**
- Why does a certificate carry the signature of its issuer's key, not of its own key?
- Why must a server send the intermediate too?
- In step 6 the signature is correct. Which field of which certificate stops the check?

<details>
<summary>Check your answer</summary>

`python3 build_pki.py`:

```
root.pem : CN=Trusty Root CA <- CN=Trusty Root CA | CA: True
intermediate.pem : CN=Trusty Issuing CA 1 <- CN=Trusty Root CA | CA: True
leaf.pem : CN=bob.example <- CN=Trusty Issuing CA 1 | CA: False
inter signed leaf: True
root signed inter: True
root signed root:  True
bank.pem : leaf signed bank.example: True
```

The checks of steps 5 and 6 (only the first lines; `simpleSSL explains:` follows each of them):

```
$ ... x509 -in intermediate.pem -subject -issuer -ext basicConstraints
subject=CN = Trusty Issuing CA 1
issuer=CN = Trusty Root CA
X509v3 Basic Constraints: critical
    CA:TRUE
$ ... verify -CAfile root.pem -untrusted intermediate.pem leaf.pem
leaf.pem: OK
$ ... verify -CAfile root.pem leaf.pem
CN = bob.example
error 20 at 0 depth lookup: unable to get local issuer certificate
error leaf.pem: verification failed
$ ... verify -CAfile root.pem -untrusted intermediate.pem -untrusted leaf.pem bank.pem
CN = bob.example
error 79 at 1 depth lookup: invalid CA certificate
error bank.pem: verification failed
```

- Step 3: the root signs the intermediate, `signing_key=root_key`. With `inter_key` the intermediate would sign
  itself: `root signed inter: False`, and `verify` would reject the chain.
- Step 5: with the intermediate the chain reaches the root. Without it there is no link from bob.example to the
  root (error 20 at depth 0): a server must always send its intermediate certificates.
- Step 6: the signature is correct, but the leaf (depth 1) has `CA:FALSE` (Lecture 9): its key must not sign
  certificates, so the chain is rejected (error 79). The leaf cannot change `CA:FALSE` to `CA:TRUE`: that would
  break the signature of Trusty Issuing CA 1 on it.

</details>

## Run

With cryptography 41 or newer, in a terminal opened in this folder:

```
pip install cryptography
python3 build_pki.py
```
