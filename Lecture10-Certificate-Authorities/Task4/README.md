# Task 4: who may sign?

![Top: Trusty Issuing CA 1 (CA:TRUE) signs attacker.example (CA:FALSE, the attacker's key), which signs a dashed pink certificate bank.example: accepted? Bottom: Acme Corp CA (permitted: acme.example) issues www.acme.example and bank.example: accepted? Below Acme Corp CA (path_len 0) one more CA, Acme Sub CA, issues www.acme.example: accepted?](figure.svg)

Three cases where every signature is correct: the attacker signs `bank.example` with the key of their honest leaf `attacker.example`; "Acme Corp CA", allowed only names under `acme.example`, issues `bank.example`; and a CA appears below Acme Corp CA, which has `path_length=0`. See what Alice's browser says.

## Steps

`who_may_sign.py` has worked examples, with a comment on every line: the root, the CA "Trusty Issuing CA 1" (a full `CertificateBuilder`), the function `make_leaf`, which builds a website certificate, and the attacker's honest certificate `attacker.example` (`attacker`, `attacker_key`). Read them first. The printing is ready: run the file after each step.

### 1. The attacker's fake certificate

The attacker has the private key of their leaf, so they can sign anything with it, also a certificate for `bank.example`. Make a new key `fake_key` and the fake `fake`; the issuer is the attacker's certificate.

```python
fake_key = ec.generate_private_key(ec.SECP256R1())   # a new private key (elliptic curve P-256)
fake = make_leaf("bank.example", fake_key.public_key(), attacker, attacker_key)
                                                     # a leaf for bank.example, signed by attacker with attacker_key
```

### 2. Is the signature correct?

Set `fake_signed`: did `attacker` sign `fake`? The mathematics alone says nothing about who may sign.

```python
try:
    fake.verify_directly_issued_by(attacker)         # nothing if attacker signed fake, an exception if not
    fake_signed = True
except (ValueError, InvalidSignature):               # ValueError: the names differ; InvalidSignature: a wrong signature
    fake_signed = False
```

### 3. What does Alice's browser say?

Set `fake_answer`. `browser_check` from `cert_ready.py` plays a client that trusts only `root`; the server sends the chain, the leaf first. It returns `"OK"` or why not.

```python
fake_answer = browser_check(fake_key, [fake, attacker, inter], root, "bank.example")
```

### 4. Acme Corp CA

Make `acme_key` and `acme`: a CA signed by the root, 5 years, which may issue only names under `acme.example`. Copy the builder of Trusty Issuing CA 1 and change what differs: the name `"Acme Corp CA"`, the key `acme_key` in the public key and the SKI. Keep `path_length=0`: no CA below it, only leaves. Then add Name Constraints, the only names it may issue for:

```python
builder = builder.add_extension(x509.NameConstraints(permitted_subtrees=[x509.DNSName("acme.example")],
                                                     excluded_subtrees=None), critical=True)
acme = builder.sign(root_key, hashes.SHA256())       # the root's PRIVATE key signs
```

### 5. Two leaves from Acme

Make one key `leaf_key` and with it two leaves signed by the Acme CA: `www_leaf` for `www.acme.example`, inside its names, and `bank_leaf` for `bank.example`, outside them.

```python
leaf_key = ec.generate_private_key(ec.SECP256R1())
www_leaf = make_leaf("www.acme.example", leaf_key.public_key(), acme, acme_key)
bank_leaf = make_leaf("bank.example", leaf_key.public_key(), acme, acme_key)
```

### 6. The browser on both

Set `www_answer` and `bank_answer`, each with the chain `[leaf, acme]` and the name in the leaf. The client compares the name in the leaf with the Name Constraints of every CA above it.

```python
www_answer = browser_check(leaf_key, [www_leaf, acme], root, "www.acme.example")
bank_answer = browser_check(leaf_key, [bank_leaf, acme], root, "bank.example")
```

### 7. A CA below Acme Corp CA

Make `sub_key` and `sub`, "Acme Sub CA": a CA signed by the Acme CA, 5 years, with no limit of its own (`path_length=None`). Acme Corp CA has `path_length=0`: will the client notice a CA below it? Copy the builder of step 4 without the Name Constraints and change what differs:

| | Acme Corp CA | Acme Sub CA |
|---|---|---|
| name | `Acme Corp CA` | `Acme Sub CA` |
| issuer | `root.subject` | `acme.subject` |
| key | `acme_key` | `sub_key` |
| Basic Constraints | `path_length=0` | `path_length=None` |
| AKI | from `root_key.public_key()` | from `acme_key.public_key()` |
| Name Constraints | `acme.example` | none |
| signed with | `root_key` | `acme_key` |

Then `sub_leaf`: it issues `www.acme.example` (with `leaf_key` again).

```python
sub_leaf = make_leaf("www.acme.example", leaf_key.public_key(), sub, sub_key)
```

### 8. The browser on the longer chain

Set `sub_answer`, with the chain `[sub_leaf, sub, acme]`:

```python
sub_answer = browser_check(leaf_key, [sub_leaf, sub, acme], root, "www.acme.example")
```

Every signature in this chain is correct. Which field of which certificate stops the client?

<details>
<summary>Check your answer</summary>

```
1. attacker.example:          OK
2. the leaf signed the fake:  True
   bank.example via attacker: invalid CA certificate
3. www.acme.example via Acme: OK
4. bank.example via Acme:     permitted subtree violation
5. a CA below Acme Corp CA:   path length constraint exceeded
```

- The attacker's signature is correct, but their certificate says `CA:FALSE`: `invalid CA certificate`.
- The Acme CA may issue only names under `acme.example`: `permitted subtree violation`.
- `path_length=0` allows only leaves below Acme Corp CA: `path length constraint exceeded` (with `path_length=1` the chain is accepted). A client trusts the rules in the chain, not only the signatures.

</details>

## Run

With cryptography 41 or newer:

```
pip install cryptography
python3 who_may_sign.py
```
