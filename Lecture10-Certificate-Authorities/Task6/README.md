# Task 6: find the SCTs

![Three certificates, coventry.pem (90 days), python-org.pem (397 days) and my-shop.pem (our own, never logged, 90 days), each with SCTs: ?. Above them three CT logs. Steps: 1 how many SCTs, 2 which log and when, 3 minutes after notBefore, 4 days valid.](figure.svg)

Read the Signed Certificate Timestamps (SCTs: a CT log's signed promise to publish the certificate) inside three certificates: `coventry.pem` and `python-org.pem`, real ones saved on 15 November 2026, and `my-shop.pem`, made with `x509.CertificateBuilder` and never logged.

## The library calls you need, and `ct_logs.py`

For `coventry.pem`, for example:

```python
from cryptography import x509
from ct_logs import LOGS, sct_time

ext = cert.extensions.get_extension_for_class(x509.PrecertificateSignedCertificateTimestamps)
                                         # the SCT extension; raises x509.ExtensionNotFound if there is none
scts = ext.value                         # the SCTs in it, used like a list
len(scts)                                # 2
scts[0].log_id.hex().upper()             # "46A23967...": the ID of the log that signed SCT 0
LOGS[scts[0].log_id.hex().upper()]       # "DigiCert Sphinx2027h1": its name, from ct_logs.py
sct_time(scts[0])                        # 2026-10-13 03:29:17.226000 (UTC): when the log signed it (ct_logs.py)
cert.not_valid_before                    # 2026-10-13 02:29:16 (UTC): notBefore
cert.not_valid_after                     # notAfter
(sct_time(scts[0]) - cert.not_valid_before).total_seconds()
                                         # 3601.226: the seconds between two dates
```

A certificate without SCTs has no such extension, so `get_extension_for_class` raises an exception. To get an empty list instead:

```python
try:
    scts = cert.extensions.get_extension_for_class(x509.PrecertificateSignedCertificateTimestamps).value
except x509.ExtensionNotFound:           # the certificate has no SCT extension
    scts = []
```

## Steps

In `find_scts.py`, replace the `None`s. Loading the three files, the loops over the SCTs and the printing (with rounding) are ready.

1. `scts`: the SCTs of `cert`, or `[]` if it has none.
2. `log_name`, `time`: the name of the log of `scts[k]` and its time.
3. `minutes`: the minutes from `cert.not_valid_before` to the time of `scts[k]`.
4. `days`: the days from `cert.not_valid_before` to `cert.not_valid_after`.

<details>
<summary>Check your answer</summary>

```
coventry.pem : CN=www.coventry.ac.uk issued by CN=WE1,O=Google Trust Services,C=US
  valid from: 2026-10-13 02:29:16 UTC
  SCTs: 2
    DigiCert Sphinx2027h1 at 2026-10-13 03:29:17.226000 UTC
    Let's Encrypt Willow2027h1 at 2026-10-13 03:29:17.654000 UTC
    SCT 1 came 60.0 minutes after notBefore
    SCT 2 came 60.0 minutes after notBefore
  valid for 90 days

python-org.pem : CN=www.python.org issued by CN=GlobalSign Atlas R3 DV TLS CA 2025 Q4,O=GlobalSign nv-sa,C=BE
  valid from: 2026-01-13 13:03:46 UTC
  SCTs: 3
    Sectigo Elephant2027h1 at 2026-01-13 13:03:48.338000 UTC
    Cloudflare Nimbus2027 at 2026-01-13 13:03:48.312000 UTC
    Let's Encrypt Sycamore2027h1 at 2026-01-13 13:03:49.186000 UTC
    SCT 1 came 0.0 minutes after notBefore
    SCT 2 came 0.0 minutes after notBefore
    SCT 3 came 0.1 minutes after notBefore
  valid for 397 days

my-shop.pem : CN=my-shop.example issued by CN=my-shop.example
  valid from: 2026-11-15 16:13:15 UTC
  SCTs: 0
  valid for 90 days
```

- 90 days: 2 SCTs; 397 days: 3 SCTs. Browsers ask for 2 SCTs when a certificate lives up to 180 days and 3 when it lives longer.
- The SCTs come seconds after issuance. Coventry's `notBefore` is one hour earlier because its CA dates certificates back a little, for clients with a slow clock.
- Our own certificate has no SCT: no browser would accept it as a public certificate.

</details>

## Run

With cryptography 41 or newer:

```
pip install cryptography
python3 find_scts.py
```
