# Task 2: build your own PKI

![Three certificates to make: 1 Trusty Root CA (self-signed, CA:TRUE, 20 years), 2 Trusty Issuing CA 1 (signed by the root, CA:TRUE, 5 years), 3 bob.example (signed by Trusty Issuing CA 1, CA:FALSE, 90 days). Alice's browser, which trusts only Trusty Root CA, receives the leaf and the intermediate: OK, or why not?](figure.svg)

Make a root CA, an intermediate CA and a leaf certificate for `bob.example`, then let a browser that trusts only your root check them.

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

**Step 5. Let the browser check: `answer_both` and `answer_leaf`.** `browser_check` (in `cert_ready.py`) plays a client that trusts only `root`. A server sends its chain, the leaf first:

```python
answer_both = browser_check(leaf_key, [leaf, inter], root, "bob.example")   # the leaf and the intermediate
answer_leaf = browser_check(leaf_key, [leaf], root, "bob.example")          # the leaf alone
```

It returns `"OK"` or why not. Does the client accept the leaf alone?

**Step 6. Finished early? The leaf signs a certificate: `fake`.** Bob's leaf has a private key, so it can sign anything, also a certificate for `bank.example`. Make it with `make_certificate`: the name `"bank.example"`, the issuer `leaf`, the public key `fake_key.public_key()` (`fake_key` is ready), signed with `leaf_key`, 90 days, not a CA. The file then lets the browser check it.

**Step 7. Think.**
- Why does a certificate carry the signature of its issuer's key, not of its own key?
- Why must a server send the intermediate too?
- In step 6 the signature is correct. Which field of which certificate stops the client?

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
leaf signed bank.example: True
browser, bank.example signed by the leaf: invalid CA certificate
```

- Step 3: the root signs the intermediate, `signing_key=root_key`. With `inter_key` the intermediate would sign itself: `root signed inter: False`, and the browser would reject the chain.
- Step 5: with the intermediate the client accepts the chain. Without it the client cannot find its way to the root: a server must always send its intermediate certificates.
- Step 6: the signature is correct, but the leaf has `CA:FALSE` (Lecture 9): its key must not sign certificates, so the client rejects the chain. The leaf cannot change `CA:FALSE` to `CA:TRUE`: that would break the signature of Trusty Issuing CA 1 on it.

</details>

## Run

With cryptography 41 or newer, in a terminal opened in this folder:

```
pip install cryptography
python3 build_pki.py
```
