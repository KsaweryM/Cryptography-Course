# Task 5: find the SCTs

![Three certificates, coventry.pem (90 days), python-org.pem (397 days) and my-shop.pem (our own, never logged, 90 days), each with SCTs: ?. Above them three CT logs. Steps: 2 how many SCTs, 3 which logs signed them, 4 how many for 90 and for 397 days.](figure.svg)

Read the Signed Certificate Timestamps (SCTs: a CT log's signed promise to publish the certificate) inside three certificates: `coventry.pem` and `python-org.pem`, real ones saved on 15 November 2026, and `my-shop.pem`, made by us and never logged.

## Steps

Open `find_scts.py` next to this README. You fill in the `None`s; everything else is ready. Run the file after every step.

**Step 1. Read what is ready.** The starter loads each certificate and prints its names and how many days it is valid:

```python
cert = x509.load_pem_x509_certificate(f.read())     # the bytes of a PEM file -> a certificate object
```

Run the file: `coventry.pem` is valid for 90 days, `python-org.pem` for 397 days, `my-shop.pem` for 90 days.

**Step 2. The SCTs: `scts`.** The SCTs sit in an extension of the certificate. You get them like any extension (Lecture 9), by its type:

```python
scts = cert.extensions.get_extension_for_class(x509.PrecertificateSignedCertificateTimestamps).value
```

`scts` is then used like a list: `len(scts)` is the number of SCTs. A certificate that was never logged has no such extension, and the call raises the error `x509.ExtensionNotFound`. Catch it and use an empty list:

```python
try:
    scts = cert.extensions.get_extension_for_class(x509.PrecertificateSignedCertificateTimestamps).value
except x509.ExtensionNotFound:      # no SCT extension in this certificate
    scts = []
```

Run the file: `SCTs: 2`, `SCTs: 3` and `SCTs: 0`.

![The certificate coventry.pem with its extensions: Key Usage, Extended Key Usage, Basic Constraints, Subject Alternative Name, Certificate Policies and the SCTs, which hold two SCTs: DigiCert Sphinx2027h1 and Let's Encrypt Willow2027h1.](scts.svg)

**Step 3. Which log signed it: `log_name`.** An SCT carries the ID of the log that signed it, `scts[k].log_id`. The ready dictionary `LOGS` (in `ct_logs.py`, copied from Google's list of logs) turns the ID, written in hex, into the log's name:

```python
log_name = LOGS[scts[k].log_id.hex().upper()]       # e.g. "DigiCert Sphinx2027h1"
```

Run the file: every SCT is printed with its log and the time the log signed it.

**Step 4. Think.** How many SCTs does a certificate valid for 90 days have, and one valid for 397 days? Compare with the rule on the slide "Browsers require SCTs". Would a browser accept `my-shop.pem` as a public certificate?

<details>
<summary>Check your answer</summary>

```
coventry.pem : CN=www.coventry.ac.uk issued by CN=WE1,O=Google Trust Services,C=US
  valid for 90 days
  SCTs: 2
    DigiCert Sphinx2027h1 at 2026-10-13 03:29:17.226000 UTC
    Let's Encrypt Willow2027h1 at 2026-10-13 03:29:17.654000 UTC

python-org.pem : CN=www.python.org issued by CN=GlobalSign Atlas R3 DV TLS CA 2025 Q4,O=GlobalSign nv-sa,C=BE
  valid for 397 days
  SCTs: 3
    Sectigo Elephant2027h1 at 2026-01-13 13:03:48.338000 UTC
    Cloudflare Nimbus2027 at 2026-01-13 13:03:48.312000 UTC
    Let's Encrypt Sycamore2027h1 at 2026-01-13 13:03:49.186000 UTC

my-shop.pem : CN=my-shop.example issued by CN=my-shop.example
  valid for 90 days
  SCTs: 0
```

- 90 days: 2 SCTs; 397 days: 3 SCTs. Browsers ask for 2 SCTs when a certificate lives up to 180 days and 3 when it lives longer.
- The SCTs come from logs of different companies (DigiCert, Let's Encrypt, Sectigo, Cloudflare): one log alone is not enough.
- Our own certificate has no SCT: no browser would accept it as a public certificate.

</details>

## Run

With cryptography 41 or newer, in a terminal opened in this folder:

```
pip install cryptography
python3 find_scts.py
```
