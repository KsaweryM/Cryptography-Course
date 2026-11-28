# Task 2: which certificate does Alice accept?

## The situation

Alice types `bob.example` and wants Bob's public key. Trusty CA, a certificate authority, has checked that the key `2fa8b9a6...` is really Bob's and signed a certificate for it. Here a certificate is kept as simple as possible: only the bytes `name=bob.example;key=2fa8b9a6...` and the CA's signature (a real X.509 certificate has more fields: Task 4). Alice got the public key of Trusty CA with her browser, not from the network. But the certificate comes over the network, and the attacker sits there. Four certificates arrive: one is Bob's, three come from the attacker. Which ones does Alice accept?

![Alice with the public key of Trusty CA and the address she typed, bob.example. Four certificates arrive over the network. Certificate 1: name bob.example, key 2fa8b9a6..., signed by Trusty CA. Certificate 2: name bob.example, the attacker's key 456918eb..., the signature of certificate 1. Certificate 3: name bob.example, the attacker's key, signed by the attacker. Certificate 4: name attacker.example, the attacker's key, signed by Trusty CA. Under every certificate: signature fits? name fits? accepted?](figure.svg)

## Goal

Play Alice: check every certificate in two ways, by the signature of Trusty CA and by the name, and see which one passes.

Predict first: which of the four certificates pass the signature check? Which ones does Alice accept?

## Ready for you

- `signing.py`: `verify(public_key, data, signature)` returns `True` or `False` (a digital signature as a black box, as in Lecture 8).
- `simple_certs.py`: `load_certs(path)` reads the certificates and their signatures, `cert_name(cert)` gives the name in a certificate (for example `"bob.example"`), `cert_key(cert)` gives its key as hex text.
- In `alice_checks.py`: `ca_public` (the public key of Trusty CA), `typed` (`"bob.example"`), the lists `certs` and `signatures`, and a loop that prints the name and the start of the key of every certificate.

## Steps

Write your code in place of the `TODO` comments in `alice_checks.py`, inside the loop:

1. The signature check: `sig_ok = verify(ca_public, certs[k], signatures[k])`. Print it.
2. The name check: is `cert_name(certs[k])` equal to `typed`? Print it.
3. Alice accepts the certificate only if both checks pass: `accepts = sig_ok and name_ok` (`and` is `&&` in C). Print it.

## Expected output

For each certificate: its name and the start of its key, then three lines `True` or `False`.

<details>
<summary>Check your answer</summary>

```
certificate 1  name: bob.example  key: 2fa8b9a6...
   signature of Trusty CA fits: True
   name is the one she typed:   True
   Alice accepts:               True
certificate 2  name: bob.example  key: 456918eb...
   signature of Trusty CA fits: False
   name is the one she typed:   True
   Alice accepts:               False
certificate 3  name: bob.example  key: 456918eb...
   signature of Trusty CA fits: False
   name is the one she typed:   True
   Alice accepts:               False
certificate 4  name: attacker.example  key: 456918eb...
   signature of Trusty CA fits: True
   name is the one she typed:   False
   Alice accepts:               False
```

- Certificate 2: the attacker put their key into Bob's certificate and kept the signature. The signed bytes changed, so the signature no longer fits.
- Certificate 3: the attacker signed the certificate themselves. Alice checks with the key of Trusty CA, never with a key from the certificate, so it fails.
- Certificate 4 is the trap: a real certificate from Trusty CA, so the signature fits. But it is the certificate of `attacker.example`, not of `bob.example`. Only the name check stops it.

Alice needs **both** checks: the signature says "Trusty CA wrote this certificate", the name says "this certificate is about the site I wanted".

</details>

## Run

```
pip install cryptography
python3 alice_checks.py
```

About 8 minutes. Python 3 and the library `cryptography` (version 41 or newer). No internet needed after the install.
