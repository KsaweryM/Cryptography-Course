# Task 6: which certificate fits?

![Four certificate cards: cert_A.pem (www.alice-shop.example), cert_B.pem (Trusty CA Issuing 1), cert_C.pem (Carol Software Ltd) and cert_D.pem (*.dave.example), each with the questions SAN? CA? EKU? critical? Below: which one is a CA, which one may sign programs, and which one fits www.alice-shop.example, shop.dave.example and dave.example?](figure.svg)

Print the extensions of the four certificates `cert_A.pem` to `cert_D.pem`, then answer: which one is a CA? Which one may sign programs? Which one fits `www.alice-shop.example`, `shop.dave.example` and `dave.example`?

## Steps

Open `which_cert.py` next to this README. The loop over the four files and the printing are ready; you fill in the `None`s inside the loop. The examples below are for `cert_A.pem`.

**Step 1. Read what is ready.** The starter reads one certificate from its PEM file:

```python
with open(files[i], "rb") as f:                        # "rb": read the file as bytes
    cert = x509.load_pem_x509_certificate(f.read())     # PEM text -> a certificate object
cert.subject.rfc4514_string()                          # "CN=www.alice-shop.example,O=Alice Shop Ltd,C=GB"
```

**Step 2. The names: `san_names`.** `cert.extensions.get_extension_for_class(...)` finds one extension of the certificate by its type; `.value` is its content. For the SAN, `get_values_for_type(x509.DNSName)` gives the DNS names as a list:

```python
san = cert.extensions.get_extension_for_class(x509.SubjectAlternativeName).value
san.get_values_for_type(x509.DNSName)       # ['alice-shop.example', 'www.alice-shop.example']
```

`cert_B.pem` and `cert_C.pem` have no SAN: then `get_extension_for_class` raises the error `x509.ExtensionNotFound`. Catch it and use an empty list:

```python
try:
    san = cert.extensions.get_extension_for_class(x509.SubjectAlternativeName).value
    san_names = san.get_values_for_type(x509.DNSName)
except x509.ExtensionNotFound:
    san_names = []
```

**Step 3. A CA? `is_ca`.** The same call with `x509.BasicConstraints`; its field `.ca` is `True` or `False`. All four certificates have Basic Constraints, so no `try` is needed:

```python
bc = cert.extensions.get_extension_for_class(x509.BasicConstraints).value
bc.ca                                       # False for cert_A.pem
```

**Step 4. What may the key do? `digital_signature`, `key_cert_sign`.** The same with `x509.KeyUsage`, which every certificate here has. It holds one flag per use:

```python
ku = cert.extensions.get_extension_for_class(x509.KeyUsage).value
ku.digital_signature                        # True: the key may sign (for example in TLS)
ku.key_cert_sign                            # False: the key may not sign certificates
```

**Step 5. For which purpose? `purposes`.** `x509.ExtendedKeyUsage` is a list of purposes, each an OID. `PURPOSE_NAMES` (ready in the starter) turns one into a short name. Start with an empty list and add every purpose in a loop; if the certificate has no Extended Key Usage (`cert_B.pem`), leave the list empty:

```python
eku = cert.extensions.get_extension_for_class(x509.ExtendedKeyUsage).value
len(eku)                                    # 1: the number of purposes
PURPOSE_NAMES[eku[0]]                       # "serverAuth"
purposes = []
purposes.append(PURPOSE_NAMES[eku[0]])      # add one name at the end of the list
```

**Step 6. Which extensions are critical? `critical`.** `cert.extensions` is also a list of all extensions. Each one has `.oid` (which extension) and `.critical` (`True` or `False`); `EXT_NAMES` (ready) gives its short name:

```python
len(cert.extensions)                        # 6
ext = cert.extensions[2]
EXT_NAMES[ext.oid]                          # "keyUsage"
ext.critical                                # True
```

Go over all extensions with `for k in range(len(cert.extensions))` and add the name of every critical one to the list.

**Step 7. Answer the questions** at the top. A `*` matches exactly one label (the part between two dots), the left-most one.

![The wildcard *.dave.example: shop.dave.example fits (one label in place of *), dave.example does not (nothing in place of *), a.b.dave.example does not (two labels).](wildcard.svg)

<details>
<summary>Check your answer</summary>

```
== cert_A.pem  subject: CN=www.alice-shop.example,O=Alice Shop Ltd,C=GB
   SAN:          ['alice-shop.example', 'www.alice-shop.example']
   CA:           False
   key usage:    digital_signature True  key_cert_sign False
   ext. usage:   ['serverAuth']
   critical:     ['keyUsage']
== cert_B.pem  subject: CN=Trusty CA Issuing 1,O=Trusty CA Ltd,C=GB
   SAN:          none
   CA:           True
   key usage:    digital_signature True  key_cert_sign True
   ext. usage:   none
   critical:     ['basicConstraints', 'keyUsage']
== cert_C.pem  subject: CN=Carol Software Ltd,O=Carol Software Ltd,C=GB
   SAN:          none
   CA:           False
   key usage:    digital_signature True  key_cert_sign False
   ext. usage:   ['codeSigning']
   critical:     ['basicConstraints', 'keyUsage', 'extendedKeyUsage']
== cert_D.pem  subject: CN=*.dave.example,O=Dave Games Ltd,C=GB
   SAN:          ['*.dave.example']
   CA:           False
   key usage:    digital_signature True  key_cert_sign False
   ext. usage:   ['serverAuth', 'clientAuth']
   critical:     ['basicConstraints', 'keyUsage']
```

- A CA: **B** (`CA: True` and `key_cert_sign`).
- May sign programs: **C** (`codeSigning`).
- `www.alice-shop.example`: **A**. `shop.dave.example`: **D** (`*` = `shop`).
- `dave.example`: **none of them**. `*.dave.example` needs one label in place of `*`.

</details>

## Run

```
pip install cryptography
python3 which_cert.py
```

Python 3 and the library `cryptography` (version 41 or newer).
