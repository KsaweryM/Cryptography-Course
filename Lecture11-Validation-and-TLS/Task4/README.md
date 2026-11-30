# Task 4: CertificateVerify by hand

![The 130 bytes that a TLS 1.3 server signs: 64 spaces (0x20), the 33 bytes "TLS 1.3, server CertificateVerify", one zero byte, and the 32-byte transcript hash 9483...556a. TODO 1: build these 130 bytes. Bob's certificate bob.pem gives the public key. Three signatures: Bob, today; the attacker, with a copy of Bob's certificate; the attacker, replaying Bob's signature from yesterday. TODO 2: verify each one.](figure.svg)

Alice is in the middle of a TLS 1.3 handshake with a server that says it is `bob.example`. Build the exact bytes that a server signs in CertificateVerify, then check three recorded signatures with the public key from Bob's certificate: one from Bob's server, one from the attacker with a copy of Bob's certificate, and one that the attacker recorded from Bob's server yesterday.

## The bytes to build

RFC 9846, section 4.5.2 (in the older RFC 8446: 4.4.3):

| part | bytes | in Python |
|---|---|---|
| 64 spaces | 64 | `b" " * 64` |
| the text `TLS 1.3, server CertificateVerify` | 33 | `b"TLS 1.3, server CertificateVerify"` |
| one zero byte | 1 | `b"\x00"` |
| the transcript hash: SHA-256 of all handshake messages so far | 32 | `transcript_hash` (ready in the file) |

`+` joins byte strings: `b"ab" + b"\x00"` is `b"ab\x00"`.

## The library call you need

`verify`, as in Lecture 8: it returns nothing if the signature is right and raises `InvalidSignature` if not.

```python
try:
    bob_cert.public_key().verify(signature, content, ec.ECDSA(hashes.SHA256()))
    ok = True
except InvalidSignature:
    ok = False
```

## Steps

In `certificate_verify.py`, replace the `None`s. Bob's certificate `bob_cert`, `transcript_hash`, the three `messages` and the printing are ready.

1. `content`: the 130 bytes from the table, in this order.
2. `ok`: is `signature` a valid signature over `content`, made with the private key of `bob_cert`?

<details>
<summary>Check your answer</summary>

```
signed content: 130 bytes
bytes 64 to 97: b'TLS 1.3, server CertificateVerify\x00'
Bob, today                            signature OK
attacker with Bob's certificate       signature BAD
attacker replays Bob's old signature  signature BAD
```

- A certificate is public, so the attacker can copy it, but cannot sign without Bob's private key.
- A recorded signature does not help either: it was made over another transcript, and the transcript of every handshake contains fresh random bytes from both hellos.
- The 64 spaces and the text with the word `server` stop a signature from being used in another protocol or by the other side: a client signs `TLS 1.3, client CertificateVerify`.

</details>

## Run

With cryptography 41 or newer; works offline:

```
pip install cryptography
python3 certificate_verify.py
```
