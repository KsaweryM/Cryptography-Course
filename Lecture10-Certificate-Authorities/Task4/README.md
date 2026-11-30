# Task 4: find the SCTs

![Three certificates, coventry.pem (90 days), python-org.pem (397 days) and my-shop.pem (our own, never logged, 90 days), each with SCTs: ?. Above them three CT logs. Steps: 3 how many SCTs, 4 which logs signed them, 5 how many for 90 and for 397 days, and is the SCT time before or after notBefore.](figure.svg)

Read the Signed Certificate Timestamps inside three certificates. An SCT (Signed Certificate Timestamp) is a few bytes that the log signs and sends back at once: which log, when it got the certificate, and the log's signature. It is the log's promise to add the certificate to its public list within hours. The three certificates are `coventry.pem` and `python-org.pem`, real ones saved on 15 November 2026, and `my-shop.pem`, made by us and never logged.

## Steps

**Step 1. See the SCTs with simpleSSL.** Before any code, look at the SCT extension of `coventry.pem` with the
tool of Task 1:

```
python3 ../simpleSSL/simpleSSL.py x509 -in coventry.pem -ext ct_precert_scts
```

```
CT Precertificate SCTs: 
    Signed Certificate Timestamp:
        Version   : v1 (0x0)
        Log ID    : 46:A2:39:67:C6:0D:B6:46:87:C6:6F:3D:F9:99:94:76:
                    93:A6:A6:11:20:84:57:D5:55:E7:E3:D0:A1:D9:B6:46
        Timestamp : Oct 13 03:29:17.226 2026 GMT
        Extensions: none
        Signature : ecdsa-with-SHA256
                    30:45:02:20:5F:43:06:3C:A2:D7:9A:35:27:8C:AE:26:
                    ...
    Signed Certificate Timestamp:
        ...
```

Each SCT has the ID of the log that signed it, the time and the log's signature. Run the same for
`my-shop.pem`: what does it print? The IDs are hard to read for a person; in the next steps a program counts
the SCTs and turns each ID into the name of the log.

**Step 2. Read what is ready.** Open `find_scts.py` next to this README. You fill in the `None`s; everything
else is ready. Run the file after every step. The starter loads each certificate and prints its names, how many days it is valid and its notBefore (the first moment of validity, Lecture 9):

```python
f = open(files[i], "rb")
cert = x509.load_pem_x509_certificate(f.read())     # the bytes of a PEM file -> a certificate object
f.close()
```

Run the file: `coventry.pem` is valid for 90 days, `python-org.pem` for 397 days, `my-shop.pem` for 90 days.
Each certificate also prints its notBefore, e.g. `notBefore 2026-01-13 13:03:46 UTC` for `python-org.pem`.

**Step 3. The SCTs: `scts`.** The SCTs sit in an extension of the certificate. You get them like any extension (Lecture 9), by its type:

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

**Step 4. Which log signed it: `log_name`.** An SCT carries the ID of the log that signed it, `scts[k].log_id`. The ready dictionary `LOGS` (in `ct_logs.py`, copied from Google's list of logs) turns the ID, written in hex, into the log's name:

```python
log_name = LOGS[scts[k].log_id.hex().upper()]       # e.g. "DigiCert Sphinx2027h1"
```

Run the file: every SCT is printed with its log and the time the log signed it.

**Step 5. Think.**

- How many SCTs does a certificate valid for 90 days have, and one valid for 397 days? Compare with the rule on the slide "Browsers require SCTs".
- `my-shop.pem` has no SCTs. Even if a public CA had signed it, would a browser accept a certificate without SCTs?
- Compare the time of each SCT with the notBefore of the same certificate. Which comes first? What does it tell you about the precertificate that the logs signed?

<details>
<summary>Check your answer</summary>

Step 1: `coventry.pem` holds two SCTs; for `my-shop.pem` simpleSSL prints `No extensions in certificate`: it
has no SCT extension at all.

```
coventry.pem : CN=www.coventry.ac.uk issued by CN=WE1,O=Google Trust Services,C=US
  valid for 90 days
  notBefore 2026-10-13 02:29:16 UTC
  SCTs: 2
    DigiCert Sphinx2027h1 at 2026-10-13 03:29:17.226000 UTC
    Let's Encrypt Willow2027h1 at 2026-10-13 03:29:17.654000 UTC

python-org.pem : CN=www.python.org issued by CN=GlobalSign Atlas R3 DV TLS CA 2025 Q4,O=GlobalSign nv-sa,C=BE
  valid for 397 days
  notBefore 2026-01-13 13:03:46 UTC
  SCTs: 3
    Sectigo Elephant2027h1 at 2026-01-13 13:03:48.338000 UTC
    Cloudflare Nimbus2027 at 2026-01-13 13:03:48.312000 UTC
    Let's Encrypt Sycamore2027h1 at 2026-01-13 13:03:49.186000 UTC

my-shop.pem : CN=my-shop.example issued by CN=my-shop.example
  valid for 90 days
  notBefore 2026-11-15 16:13:15 UTC
  SCTs: 0
```

- 90 days: 2 SCTs; 397 days: 3 SCTs. Browsers ask for 2 SCTs when a certificate lives up to 180 days and 3 when it lives longer.
- The SCTs come from logs of different companies (DigiCert, Let's Encrypt, Sectigo, Cloudflare): one log alone is not enough.
- No. Without SCTs a browser rejects a public certificate even when a public CA signed it and the chain is correct: the rule asks for 2 or 3 SCTs. (`my-shop.pem` is also self-signed, so a browser would reject its chain anyway; the SCTs are a second, separate reason.)
- notBefore comes first, every SCT later: `python-org.pem` 13:03:46, its SCTs 13:03:48 and 13:03:49, two or three seconds later. The dates were already in the precertificate when the logs signed it; the log signs the whole draft, dates included, and the final certificate keeps the same fields, with the SCTs added. In `coventry.pem` the SCTs are one hour and one second after notBefore: this CA writes notBefore about an hour back (its notAfter, 11 January 2027 03:29:14, is almost exactly 90 days after the SCTs), probably as a margin for clients whose clock is late.

</details>

## Run

With cryptography 41 or newer, in a terminal opened in this folder:

```
pip install cryptography
python3 find_scts.py
```
