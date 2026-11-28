# Task 7: a self-signed certificate

## The situation

Bob runs a test server, `test.bob.example`, and has no CA. He makes a self-signed certificate: the issuer and the subject are the same name, and he signs it with his own private key. Its signature can be checked with the public key inside the same certificate. The attacker makes their own self-signed certificate with Bob's name. Alice wants to connect to Bob's test server: which certificate is Bob's? Bob has read out to Alice on the phone the SHA-256 fingerprint of his certificate (idea 1 on the slide "Idea 1: Alice phones Bob").

![Two certificate cards, both with issuer = subject = CN=test.bob.example. Bob's certificate: Bob's key, signed with Bob's private key, verify? (steps 1 to 3). The attacker's own: the attacker's key, signed with the attacker's private key, verify? (step 4). Under each: fingerprint = BOB_FP? Below: Bob phones Alice and reads out BOB_FP = 2C:C2:1F:E2:52:34:76:65:... (step 5).](figure.svg)

## Goal

Make Bob's self-signed certificate and check its signature with its own key. Do the same for the attacker's certificate. What does a good signature on a self-signed certificate prove, and what does the fingerprint add?

## Ready for you

- `cert_tools.py`: `load_private_key(path)`, `make_cert(subject, issuer, public_key, signing_key)`, which builds and signs a certificate as in Task 4 (serial number and dates are fixed), and `colon_hex(data)`, which prints bytes as hex with `:` between them.
- `signing.py`: `verify(public_key, data, signature)` returns `True` or `False`.
- In `self_signed.py`: `bob_private` and `attacker_private` (from `bob_private.pem` and `attacker_private.pem`), the name `name` (`CN=test.bob.example`), the fingerprint `BOB_FP` that Alice got on the phone, and the printing of the results.

## Steps

Write your code in place of the `TODO` comments in `self_signed.py`:

1. Make Bob's certificate: the subject and the issuer are both `name`, the public key is `bob_private.public_key()`, and `bob_private` signs it.
2. Print the subject and the issuer (`.rfc4514_string()`) and whether they are equal (`==`).
3. Write `check(cert)`: verify the signature of `cert` with the public key inside the same `cert`. The signed bytes are `cert.tbs_certificate_bytes`, the signature is `cert.signature`, the key is `cert.public_key()`.
4. The attacker makes their own self-signed certificate: the same `name`, their public key, signed with their private key.
5. Alice compares fingerprints: for each of the two certificates compute `colon_hex(cert.fingerprint(hashes.SHA256()))` and compare it with `BOB_FP` (`==`).

Predict first: will the attacker's certificate pass `check()`?

## Expected output

The subject and issuer (equal), then `check()` of both certificates, then the two fingerprint comparisons.

<details>
<summary>Check your answer</summary>

```
subject: CN=test.bob.example
issuer:  CN=test.bob.example
issuer == subject: True
Bob's certificate, signature OK:      True
Attacker's certificate, signature OK: True
Bob's certificate, fingerprint = BOB_FP:      True
Attacker's certificate, fingerprint = BOB_FP: False
```

The attacker's certificate passes the signature check: it has the same name, and its signature is correct for the key inside it. A good signature on a self-signed certificate only proves that whoever made it has the matching private key. It says nothing about who owns the name. Trust must come from outside: here the fingerprint that Alice got on the phone, which the attacker does not control, tells the two certificates apart. A CA (Lecture 10) does the same for millions of certificates.

</details>

## Run

```
python3 self_signed.py
```

About 10 minutes. Python 3 and the library `cryptography` (version 41 or newer).
