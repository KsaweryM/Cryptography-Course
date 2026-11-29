# Task 4: Bob's certificate

![The certificate of bob.example as a card. The issuer C=GB, O=Trusty CA Ltd, CN=Trusty CA is ready. Step 1: the subject C=GB, O=Bob Ltd, CN=bob.example. Step 2: serial number 0x4F3A9C2E71D05B88, notBefore 2026-11-01 00:00:00 UTC, notAfter 2027-01-30 00:00:00 UTC and Bob's Ed25519 key. Step 3: the signature, builder.sign(ca_private, None), made with the private key of Trusty CA. Step 4: save to bob.pem and check the fingerprint E8:C5:56:C2:... Step 5: Alice checks the signature with the public key of Trusty CA and with the attacker's public key: key.verify(signature, tbs_certificate_bytes)?](figure.svg)

As Trusty CA, build and sign the X.509 certificate of `bob.example` and save it to `bob.pem`. Then, as Alice, check the CA's signature on it.

## Steps

Open `make_cert.py` next to this README. The four keys (`ca_private`, `ca_public`, `bob_public`, `attacker_public`) are ready: the starter reads them from PEM files with `serialization.load_pem_private_key` and `serialization.load_pem_public_key`. The steps have the numbers of the figure.

**Step 1. The subject: `subject`.** In the library a name is an `x509.Name`: a list of attributes, each a type and a value. The issuer is ready in the starter:

```python
issuer = x509.Name([
    x509.NameAttribute(NameOID.COUNTRY_NAME, "GB"),                  # C
    x509.NameAttribute(NameOID.ORGANIZATION_NAME, "Trusty CA Ltd"),  # O
    x509.NameAttribute(NameOID.COMMON_NAME, "Trusty CA"),            # CN
])
```

Write `subject` the same way: `C = GB`, `O = Bob Ltd`, `CN = bob.example`, in this order.

![The certificate card of bob.example after step 1: the issuer (ready) and the subject C=GB, O=Bob Ltd, CN=bob.example; the other rows are still faded.](step1.svg)

**Step 2. The other fields.** An `x509.CertificateBuilder` is an empty certificate. You set one field per call, and every call returns a new builder, so you always write `builder = builder....`. The issuer is already set. Add these five lines under TODO step 2, one for each field of the lecture:

```python
builder = builder.subject_name(subject)                                         # subject
builder = builder.serial_number(0x4F3A9C2E71D05B88)                             # serialNumber
builder = builder.not_valid_before(datetime.datetime(2026, 11, 1, tzinfo=UTC))  # validity: notBefore
builder = builder.not_valid_after(datetime.datetime(2027, 1, 30, tzinfo=UTC))   # validity: notAfter
builder = builder.public_key(bob_public)                                        # subjectPublicKeyInfo
```

`datetime.datetime(2026, 11, 1, tzinfo=UTC)` is 1 November 2026, 00:00, in UTC. The version (v3) and the signature algorithm are filled in by the library.

![After step 2: also the serial number, notBefore, notAfter and Bob's public key; the signature is still faded.](step2.svg)

**Step 3. The signature: `cert`.** `sign` takes the private key of the one who signs, here Trusty CA, and returns the finished certificate:

```python
cert = builder.sign(ca_private, None)    # None: an Ed25519 key has its own hash, no hash to choose
```

Run the program: it saves `bob.pem` and prints the fields and the fingerprint (step 4 is ready). Compare the fingerprint with "Check your answer".

![After step 3: the signature builder.sign(ca_private, None), and the ready step 4: bob.pem and its fingerprint.](step3.svg)

**Step 5. Alice checks the signature: `ok_ca`, `ok_attacker`.** A certificate holds the signed bytes `cert.tbs_certificate_bytes` (the tbsCertificate) and the signature `cert.signature`. A public key checks a signature as in Task 2: the signature first, then the signed bytes; nothing happens when it fits, `InvalidSignature` when it does not:

```python
try:
    ca_public.verify(cert.signature, cert.tbs_certificate_bytes)
    ok_ca = True
except InvalidSignature:
    ok_ca = False
```

Write `ok_attacker` the same way with `attacker_public`.

![Step 5: Alice checks the signature with Trusty CA's public key and with the attacker's public key.](step5.svg)

<details>
<summary>Check your answer</summary>

Everybody gets the same fingerprint (the keys are fixed and Ed25519 adds no randomness):

```
version       v3
serial        0x4f3a9c2e71d05b88
issuer        CN=Trusty CA,O=Trusty CA Ltd,C=GB
subject       CN=bob.example,O=Bob Ltd,C=GB
not before    2026-11-01 00:00:00 UTC
not after     2027-01-30 00:00:00 UTC
public key    Ed25519
extensions    0
SHA-256 fingerprint
    E8:C5:56:C2:D8:3E:72:C3:FB:F0:53:83:64:04:97:A0:A6:72:48:1B:86:79:A6:F4:CB:82:B0:8E:11:71:F8:1C
signature checked with Trusty CA's key:    True
signature checked with the attacker's key: False
```

- A different fingerprint means one byte differs: usually a typo in a name or the attributes in another order.
- The names are printed CN first, as RFC 4514 writes a DN.
- The check is the same as in Task 2, only the signed bytes are now the tbsCertificate. It passes only with the key of Trusty CA: that is what "issued by Trusty CA" means.

</details>

## Run

```
pip install cryptography
python3 make_cert.py
```

Python 3 and the library `cryptography` (version 41 or newer).

If you have time left, open `bob.pem` in a text editor: the next section, Encoding, explains what you see.
