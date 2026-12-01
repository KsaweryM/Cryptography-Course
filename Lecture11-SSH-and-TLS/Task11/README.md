# Task 11: check CertificateVerify and Finished

![The TLS 1.3 handshake of RFC 8448 as a column of messages: ClientHello, ServerHello, EncryptedExtensions, Certificate (CN=rsa, an RSA public key), CertificateVerify (a signature), Finished (a MAC). A brace over the first four messages: the transcript, hashed and signed in CertificateVerify. A brace over the first five: the transcript of Finished. Do the signature and the MAC fit?](figure.svg)

A certificate is public: anybody can download the shop's certificate and send it on. What the attacker
cannot do is **sign** with the private key of the certificate. In TLS 1.3 the server signs the hash of the
whole conversation so far, the **transcript**, in the message CertificateVerify; then it sends Finished,
a MAC over the conversation. You are the client of RFC 8448 and check both. Then the attacker changes one
byte of the ServerHello.

## Goal

Check the server's signature over the transcript (CertificateVerify) and its Finished, with the real
bytes of RFC 8448; see both fail when one byte of the conversation changes.

## Ready for you

- `rfc8448.json`: the messages of RFC 8448, section 3, and `server_finished_key`, the key for the
  server's Finished (in the RFC it comes from the handshake secret; Task 10 is not needed).
- `tls_ready.py`, you do not need to read it: `certificate_from_message(msg)` reads the certificate from
  the Certificate message; `signature_from_message(msg)` gives the signature scheme and the signature
  bytes from CertificateVerify; `show(name, value)` prints bytes in hex.
- `check_cv.py`: the starter file. The messages are ready in variables; with `--change-hello` the
  attacker changes one byte of the ServerHello (the server's random number).

## Steps

Run `python3 check_cv.py` after every TODO (on Windows `python` instead of `python3`).

1. **TODO 1: the transcript hash.** SHA-256 of all handshake messages before CertificateVerify, one after
   another, in the order they were sent: ClientHello, ServerHello, EncryptedExtensions, Certificate.

2. **TODO 2: what exactly the server signed** (RFC 8446, section 4.4.3). Not only the hash: in front of
   it 64 spaces (bytes `0x20`), the text `TLS 1.3, server CertificateVerify` and one zero byte.
   The text makes a signature from here useless anywhere else (for example as a client's signature,
   which has the text `client`, or in another protocol that uses the same key). The 64 spaces cover the
   place where TLS 1.2 signed two random numbers of 32 bytes; the attacker could choose the first one.

3. **TODO 3: check the signature** with the public key from the certificate. The scheme `0x0804` is
   `rsa_pss_rsae_sha256`: RSA-PSS with SHA-256 and a salt of 32 bytes. A signature that does not fit
   raises `InvalidSignature`: print one of the two lines given in the file.

4. **TODO 4: Finished.** A MAC (HMAC-SHA256) with `finished_key` over the hash of the conversation so far,
   now also with CertificateVerify. The server's value is `finished[4:]` (after 1 byte of type and
   3 bytes of length). Compare the two.

<details><summary>Hint</summary>

```python
transcript = hashlib.sha256(client_hello + server_hello + encrypted_extensions + certificate).digest()
signed = b"\x20" * 64 + b"TLS 1.3, server CertificateVerify" + b"\x00" + transcript
scheme, signature = signature_from_message(certificate_verify)
cert.public_key().verify(signature, signed,
                         padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=32), hashes.SHA256())
transcript2 = hashlib.sha256(client_hello + server_hello + encrypted_extensions + certificate
                             + certificate_verify).digest()
mine = hmac.new(finished_key, transcript2, hashlib.sha256).digest()
```

</details>

5. **The attacker.** `python3 check_cv.py --change-hello`. Guess first: which check fails?

## Expected output

<details>
<summary>Check your answer</summary>

```
certificate for: CN=rsa  key: RSA 1024 bits
transcript hash       76 4d 66 32 b3 c3 5c 3f 32 05 e3 49 9a c3 ed ba ...
CertificateVerify: OK, the server has the private key of the certificate
Finished: OK, nothing in the conversation was changed
```

With `--change-hello`:

```
(the attacker changed one byte of the ServerHello)
certificate for: CN=rsa  key: RSA 1024 bits
transcript hash       d1 08 df 00 43 e4 d0 a1 c3 dc fe 8e 80 3b c5 6b ...
CertificateVerify: BAD SIGNATURE
Finished: DIFFERENT, the conversation was changed
```

- The real signature of RFC 8448 fits: the server had the private key of its certificate at the time of
  this handshake.
- One changed bit of the ServerHello changes the transcript hash, so neither the signature nor the MAC
  fits. The attacker cannot make a new signature without the server's private key.
- In a real attack the keys would change too (they also depend on the transcript); here
  `finished_key` stays the same so that this task does not need Task 10.
- The RSA key of RFC 8448 has only 1024 bits and its certificate expired in July 2026: it is a test
  example from 2016, good for checking code, not for real use.

</details>

## Run

```
python3 check_cv.py
python3 check_cv.py --change-hello
```

About 8 minutes. Python 3.8 or newer with `cryptography` 41 or newer (`pip install cryptography`).
Works offline. Data: RFC 8448, section 3.
