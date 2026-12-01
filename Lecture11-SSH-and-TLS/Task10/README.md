# Task 10: compute the keys of a real handshake

![The start of a TLS 1.3 handshake from RFC 8448. The client sends ClientHello with its X25519 half 99 38 1d e5...; the server answers with ServerHello and its half c9 82 88 76.... The client has its private half 49 af 42 ba.... From the shared secret, two steps of HKDF lead to the server's handshake key and IV: key = ?, iv = ?](figure.svg)

RFC 8448 is an official document with every byte of real TLS 1.3 handshakes, **together with the private
keys and all the secrets**, so that anybody who writes TLS code can check it. Its first example: X25519,
the cipher suite `TLS_AES_128_GCM_SHA256`, and a server with an RSA certificate for the name `rsa`.
You are the client of that handshake. You have your own private X25519 half and you got the server's
public half in its ServerHello. Compute the keys that protect what the server sends next.

## Goal

Compute the shared secret of a real TLS 1.3 handshake, then the server's handshake key and IV, and check
every step against RFC 8448.

## Ready for you

- `rfc8448.json`: the values of RFC 8448, section 3: `client_private`, `server_public`, the messages
  `ClientHello` and `ServerHello`, and the values the RFC gives for each step (`rfc_...`), to compare.
- `tls_ready.py`, you do not need to read it:
  - `hkdf_extract(salt, ikm)`: mixes a secret (`ikm`) into one strong 32-byte secret, with a `salt`.
  - `hkdf_expand_label(secret, label, context, length)`: from one secret, a new key of `length` bytes for
    the purpose named by `label` (for example `"key"` or `"iv"`).
  - `derive_secret(secret, label, messages)`: `hkdf_expand_label` with the hash of the messages so far.
  - `compare(name, mine, rfc)`: prints your value and whether RFC 8448 has the same.
- `keys.py`: the starter file. The first secret of TLS 1.3 (`early_secret`, all zeros here, because
  there is no pre-shared key) and the `salt` for the next step are ready.

The tree of TLS 1.3 secrets (RFC 8446, section 7.1), only the part you need:

```
shared secret (X25519) --+
                         |   hkdf_extract(salt, shared)
                         v
                 handshake secret
                         |   derive_secret(..., "s hs traffic", ClientHello + ServerHello)
                         v
           server handshake traffic secret
              |                         |
   hkdf_expand_label(.., "key", b"", 16)   hkdf_expand_label(.., "iv", b"", 12)
              v                         v
        server key (16 bytes)      server IV (12 bytes)
```

## Steps

Run `python3 keys.py` after every TODO (on Windows `python` instead of `python3`).

1. **TODO 1: the shared secret.** Your private half with the server's public half, by X25519, as in SSH.
   Then `compare("shared secret", shared, rfc["rfc_shared_secret"])`.

2. **TODO 2: the handshake secret.** `hkdf_extract` mixes the shared secret in, with the ready `salt`.
   Compare with `rfc["rfc_handshake_secret"]`.

3. **TODO 3: the server's handshake traffic secret.** `derive_secret` with the label `"s hs traffic"`
   (s: server, hs: handshake) and the two messages so far, ClientHello followed by ServerHello. The hash
   of the messages ties the keys to this very conversation.

4. **TODO 4: the key and the IV.** `hkdf_expand_label` with the label `"key"` (16 bytes for AES-128) and
   with `"iv"` (12 bytes), each with an empty context. Compare both.

<details><summary>Hint</summary>

```python
shared = X25519PrivateKey.from_private_bytes(rfc["client_private"]).exchange(
    X25519PublicKey.from_public_bytes(rfc["server_public"]))
handshake_secret = hkdf_extract(salt, shared)
server_secret = derive_secret(handshake_secret, "s hs traffic", rfc["ClientHello"] + rfc["ServerHello"])
key = hkdf_expand_label(server_secret, "key", b"", 16)
iv = hkdf_expand_label(server_secret, "iv", b"", 12)
```

</details>

Every line should say `same as in RFC 8448`. The client's own keys come the same way, with the label
`"c hs traffic"`: try it if you have time.

## Expected output

<details>
<summary>Check your answer</summary>

```
shared secret         8b d4 05 4f b5 5b 9d 63 fd fb ac f9 f0 4b 9f 0d ...
                      same as in RFC 8448
handshake secret      1d c8 26 e9 36 06 aa 6f dc 0a ad c1 2f 74 1b 01 ...
                      same as in RFC 8448
server secret         b6 7b 7d 69 0c c1 6c 4e 75 e5 42 13 cb 2d 37 b4 ...
                      same as in RFC 8448
server key            3f ce 51 60 09 c2 17 27 d0 f2 e4 e8 6e e4 03 bc
                      same as in RFC 8448
server iv             5d 31 3e b2 67 12 76 ee 13 00 0b 30
                      same as in RFC 8448
```

- From 32 bytes of X25519, two steps of HKDF give the 16-byte AES key and the 12-byte IV that the real
  server of RFC 8448 used to encrypt its certificate.
- Every key in TLS 1.3 comes from this one shared secret, each with its own label.
- If TODO 3 is different: the messages must be `ClientHello + ServerHello`, in this order, without the
  record headers.

</details>

## Run

```
python3 keys.py
```

About 10 minutes. Python 3.8 or newer with `cryptography` 41 or newer (`pip install cryptography`).
Works offline. Data: RFC 8448, section 3 ("Simple 1-RTT Handshake").
