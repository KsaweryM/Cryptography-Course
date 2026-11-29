# Task 2: look into a trust store

![A box trust_store.pem full of violet root certificates, and the brown certificate we1.pem (subject WE1, issuer GTS Root R4) pointing at one of them: who issued me?](figure.svg)

`trust_store.pem` is the trust store of Ubuntu 24.04 (the Mozilla root list), copied on 15 November 2026; `we1.pem` is the intermediate WE1 that www.coventry.ac.uk sends. Count what is in the store and find the root that issued WE1.

## The library calls you need

For WE1, for example:

```python
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric import ec, rsa

we1.subject == we1.issuer          # False: the names differ, WE1 is not self-signed
key = we1.public_key()             # the public key inside the certificate
isinstance(key, rsa.RSAPublicKey)  # False: not an RSA key
isinstance(key, ec.EllipticCurvePublicKey)
                                   # True: an elliptic curve key
we1.not_valid_before               # 2023-12-13 ... (UTC): notBefore
we1.not_valid_after                # 2029-02-20 ... (UTC): notAfter
we1.not_valid_before < we1.not_valid_after
                                   # True: dates compare with < and > like numbers
we1.verify_directly_issued_by(store[0])
                                   # nothing if the key of store[0] signed we1 (and the names fit),
                                   # an exception if not
```

To turn the exception into `True` or `False`:

```python
try:
    we1.verify_directly_issued_by(store[0])
    ok = True
except (ValueError, InvalidSignature):   # ValueError: the names differ; InvalidSignature: the signature is wrong
    ok = False
```

## Steps

In `look_into_store.py`, replace the `None`s. The list `store`, the certificate `we1` and the printing are ready.

1. `count`: how many roots are in the store.
2. `self_signed`: how many roots have `store[i].subject == store[i].issuer`.
3. `rsa_count`, `ec_count`: how many roots have an RSA public key, and how many an EC public key.
4. `oldest`, `last`: in one loop, the root with the smallest `not_valid_before` and the root with the largest `not_valid_after`.
5. `we1_root`: the root whose subject equals `we1.issuer`. `signed_we1`: did it sign WE1?

<details>
<summary>Check your answer</summary>

```
roots in the store: 120
self-signed: 120
RSA keys: 80  EC keys: 40
oldest: CN=Izenpe.com,O=IZENPE S.A.,C=ES from 2007-12-13
expires last: CN=SECOM TLS ECC Root CA 2024,O=SECOM Trust Systems Co.\, Ltd.,C=JP on 2049-01-14
WE1 was issued by: CN=GTS Root R4,O=Google Trust Services LLC,C=US EC secp384r1
signed WE1: True
```

- All 120 roots are self-signed.
- Two thirds use RSA, but the newer roots use elliptic curves.
- WE1 was issued by GTS Root R4 (an EC key on the curve secp384r1, also called P-384), which is in the store: that is where the chain of Task 1 ends.

</details>

## Run

With cryptography 41 or newer:

```
pip install cryptography
python3 look_into_store.py
```
