# Task 12 (optional): decrypt a real record

![Eve recorded two records that the server of RFC 8448 sent. Record 1: header 17 03 03 02 a2, then 674 bytes of noise; record number 0, the server's handshake key and IV. Record 2: header 17 03 03 00 43, 67 bytes of noise; record number 1, the server's application key and IV. With the key and the nonce = IV XOR the record number, what is inside?](figure.svg)

After ServerHello, everything in TLS 1.3 travels in encrypted **records**: a 5-byte header in clear
text, then the data encrypted with an AEAD cipher (here AES-128-GCM), with a 16-byte tag at the end. Eve
sees only noise. You have the keys, because RFC 8448 publishes them. Open the server's first encrypted
record, find the certificate inside, and then a record of data.

## Goal

Decrypt two real TLS 1.3 records of RFC 8448 with AES-GCM, making the nonce from the IV and the record
number; see that a wrong record number breaks the tag.

## Ready for you

- `rfc8448.json`: the two records the server sent (`server_handshake_record`, `server_app_record_1`) and
  their keys and IVs (`server_hs_key`, `server_hs_iv`, `server_app_key`, `server_app_iv`), as RFC 8448
  gives them. Task 10 is not needed.
- `tls_ready.py`, you do not need to read it: `split_messages(data)` splits handshake messages,
  `certificate_from_message(msg)` reads a certificate, `show(name, value)` prints bytes in hex.
- `decrypt.py`: the starter file. The two records, the third run with a wrong number and the printing are
  ready; you fill in `make_nonce` and `open_record`.

A record (RFC 8446, section 5.2):

```
17 03 03 02 a2 | 658 bytes: the encrypted content and 1 byte of its real type | 16 bytes: the tag
header: type 23 (application data), version 03 03, length 0x02a2 = 674 = 658 + 16
```

## Steps

Run `python3 decrypt.py` after every TODO (on Windows `python` instead of `python3`).

1. **TODO 1: split the record.** The first 5 bytes are the header; the rest is the ciphertext with the
   tag at its end.

2. **TODO 2: the nonce** (in the function `make_nonce`, RFC 8446, section 5.3). Write the record number
   as 12 bytes, big-endian, and XOR it with the IV, byte by byte, in a loop. Both sides count the
   records, so the nonce is never sent and never repeats with the same key.

3. **TODO 3: decrypt and check the tag** with AES-GCM. The header is the *associated data*: it is not
   encrypted, but the tag protects it too. Anything that does not fit (the key, the nonce, the header or
   any byte) raises `InvalidTag`.

4. **TODO 4: the real type.** The header always says 23 (application data), so that Eve does not learn
   what is inside. The real type is the last byte of the plaintext (22 = handshake, 23 = application
   data): print it and return the plaintext without it.

<details><summary>Hint</summary>

```python
header = record[:5]
ciphertext = record[5:]

seq_bytes = seq.to_bytes(12, "big")
nonce = bytearray(12)
for i in range(12):
    nonce[i] = iv[i] ^ seq_bytes[i]

plaintext = AESGCM(key).decrypt(nonce, ciphertext, header)
```

</details>

The program then lists the handshake messages inside record 1, opens record 2 (record number 1 with the
application keys: record 0 with these keys was a session ticket) and, at the end, tries record 2 with
the wrong number 0.

## Expected output

<details>
<summary>Check your answer</summary>

```
== record 1 ==
header                17 03 03 02 a2
record type 23 (23 = application data), length 674
nonce                 5d 31 3e b2 67 12 76 ee 13 00 0b 30
real content type: 22
   EncryptedExtensions 40 bytes
   Certificate 445 bytes
     certificate for: CN=rsa
   CertificateVerify 136 bytes
   Finished 36 bytes
== record 2 ==
header                17 03 03 00 43
record type 23 (23 = application data), length 67
nonce                 cf 78 2b 88 dd 83 54 9a ad f1 e9 85
real content type: 23
the data              00 01 02 03 04 05 06 07 08 09 0a 0b 0c 0d 0e 0f ...
    50 bytes
== record 2 with sequence number 0 ==
header                17 03 03 00 43
record type 23 (23 = application data), length 67
nonce                 cf 78 2b 88 dd 83 54 9a ad f1 e9 84
InvalidTag: wrong nonce, the record is rejected
```

- One record carried the rest of the server's handshake: EncryptedExtensions, the certificate (for the
  name `rsa`), CertificateVerify and Finished. Eve could not even see that it was a certificate.
- For record 0 the nonce is the IV itself; for record 1 the last byte changes (`84` becomes `85`).
- The data of RFC 8448 is just the bytes `00 01 02 ... 31`, 50 bytes.
- With a wrong record number the nonce differs in one bit and the tag does not fit: a lost, repeated or
  reordered record is noticed.

</details>

## Run

```
python3 decrypt.py
```

About 8 minutes. Python 3.8 or newer with `cryptography` 41 or newer (`pip install cryptography`).
Works offline. Data: RFC 8448, section 3.
