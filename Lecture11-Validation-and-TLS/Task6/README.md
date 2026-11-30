# Task 6: pins and renewals

![Bob's app from 2026 has pinned: a certificate pin, cert_pin(api_2026.pem), and two key pins, spki_pin(api_2026.pem) and 80E24poONJAEyvB/...u+I4=, a backup key kept in Bob's safe. Four certificates: api_2026.pem (January 2026, key 1), api_2027_same_key.pem (December 2026, key 1 again), api_2027_new_key.pem (December 2026, key 2), api_2027_backup_key.pem (December 2026, the backup key). For each: does the certificate pin match? Does a key pin match?](figure.svg)

Bob's phone app talks only to `api.bob.example`. In 2026 he shipped it with a pin of the whole 2026 certificate and two key pins: the key of that certificate and a backup key that he keeps offline. In December 2026 the certificate is renewed: with the same key, with a brand new key, or with the backup key. Compute both kinds of pins and find out which renewals the app still accepts.

## The library calls you need

```python
import base64, hashlib
from cryptography.hazmat.primitives import serialization

cert.public_bytes(serialization.Encoding.DER)         # the whole certificate as DER bytes
cert.public_key().public_bytes(serialization.Encoding.DER,
                               serialization.PublicFormat.SubjectPublicKeyInfo)
                                                       # only the public key, as DER bytes (the SPKI)
hashlib.sha256(der).digest()                           # the 32 bytes of SHA-256
base64.b64encode(digest).decode()                      # those bytes in base64, as text (44 characters)
```

`x in some_list` is `True` if `x` is one of the items of the list.

## Steps

In `pins.py`, replace the `None`s. Loading the certificates (`load`), the pins of the app and the printing are ready.

1. `cert_pin(cert)`: return the base64 of the SHA-256 of the whole certificate (its DER bytes), as text.
2. `spki_pin(cert)`: the same, but for the public key only (SubjectPublicKeyInfo).
3. `cert_match`: is `cert_pin(cert)` equal to `app_cert_pin`?
4. `key_match`: is `spki_pin(cert)` one of `app_key_pins`?

<details>
<summary>Check your answer</summary>

```
app cert pin: YG8DPNekiK+QyyAVTSAYvpVlTXSPIcO51TvSbnO5GVE=
app key pins: ['/Bbx1A2gOvArfgXexc8HhPf+aZ1GbF9+OPlh0/gtaFQ=', '80E24poONJAEyvB/qmN1uvdylRrWLUT6ExA0k7hu+I4=']
api_2026.pem               cert pin: match  key pin: match
api_2027_same_key.pem      cert pin: NO     key pin: match
api_2027_new_key.pem       cert pin: NO     key pin: NO
api_2027_backup_key.pem    cert pin: NO     key pin: match
```

- Every renewal breaks the certificate pin: the dates, the serial number and the signature change.
- A key pin survives a renewal with the same key, and the backup pin saves Bob when he must change the key, for example after a leak.
- With a new key that was never pinned, the app stops working until every user installs an update.
- The same key pin with `openssl`:

  ```
  openssl x509 -in certs/api_2026.pem -pubkey -noout | openssl pkey -pubin -outform der | openssl dgst -sha256 -binary | base64
  ```

  prints `/Bbx1A2gOvArfgXexc8HhPf+aZ1GbF9+OPlh0/gtaFQ=`.

</details>

## Run

With cryptography 41 or newer; works offline:

```
pip install cryptography
python3 pins.py
```
