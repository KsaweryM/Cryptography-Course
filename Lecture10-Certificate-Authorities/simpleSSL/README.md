# simpleSSL: a small openssl for this course

`simpleSSL.py` is a simplified copy of the program `openssl`, made for teaching. It knows only four commands
of openssl and needs fewer options; what it prints looks like what openssl prints (a few lines that do not
matter for certificates are left out). Once you know
`simpleSSL.py`, you can read and use `openssl` too.

It is not a tool for real work: for that, use `openssl`.

It needs Python 3.10 or newer and the library `cryptography` (see the main README). It runs the same way on
Windows, macOS and Linux.

The tasks run it from their own folder, one level below:

```
python3 ../simpleSSL/simpleSSL.py s_client -connect www.nhs.uk:443
```

## The commands

### `s_client`: download the certificates of a website

```
python3 simpleSSL.py s_client -connect www.nhs.uk:443
```

The same as `openssl s_client -connect www.nhs.uk:443 -showcerts`: connects to the website (`:443`, the port of
HTTPS, may be left out), checks the chain with the roots of this computer and prints the certificates the
server sent. It also saves them, in the order the server sent them, as `0.pem`, `1.pem`, ... in the current
folder (it overwrites the files of an earlier run and removes the extra ones, such as `2.pem` from a server
that sent three, and says at the end which ones it removed), and it quits by itself. The PEM blocks are shortened here:

```
CONNECTED(00000003)
depth=2 C = US, O = DigiCert Inc, OU = www.digicert.com, CN = DigiCert Global Root G2
verify return:1
depth=1 C = US, O = DigiCert Inc, CN = DigiCert Global G2 TLS RSA SHA256 2020 CA1
verify return:1
depth=0 C = GB, L = London, O = NHS England, CN = www.nhs.uk
verify return:1
---
Certificate chain
 0 s:C = GB, L = London, O = NHS England, CN = www.nhs.uk
   i:C = US, O = DigiCert Inc, CN = DigiCert Global G2 TLS RSA SHA256 2020 CA1
   a:PKEY: id-ecPublicKey, 256 (bit); sigalg: RSA-SHA256
   v:NotBefore: Jul 13 00:00:00 2026 GMT; NotAfter: Jan 27 23:59:59 2027 GMT
-----BEGIN CERTIFICATE-----
...
-----END CERTIFICATE-----
 1 s:C = US, O = DigiCert Inc, CN = DigiCert Global G2 TLS RSA SHA256 2020 CA1
   i:C = US, O = DigiCert Inc, OU = www.digicert.com, CN = DigiCert Global Root G2
   a:PKEY: rsaEncryption, 2048 (bit); sigalg: RSA-SHA256
   v:NotBefore: Mar 30 00:00:00 2021 GMT; NotAfter: Mar 29 23:59:59 2031 GMT
-----BEGIN CERTIFICATE-----
...
-----END CERTIFICATE-----
---
Server certificate
subject=C = GB, L = London, O = NHS England, CN = www.nhs.uk
issuer=C = US, O = DigiCert Inc, CN = DigiCert Global G2 TLS RSA SHA256 2020 CA1
---
Verification: OK
---
New, TLSv1.3, Cipher is TLS_AES_256_GCM_SHA384
Verify return code: 0 (ok)
---
DONE
```

- `depth=...`: the check of the chain, from the root (the highest depth) down to the website (`depth=0`).
  When a check fails, a line `verify error:num=20:unable to get local issuer certificate` follows.
- `s:` the subject (who the certificate is for), `i:` the issuer (who signed it), `a:` its key and signature
  algorithm, `v:` its dates.

### `x509`: read a certificate

```
python3 simpleSSL.py x509 -in 0.pem
```

The same as `openssl x509 -in 0.pem -noout -text`: the whole certificate in words, about 100 lines (version,
serial number, issuer, validity, subject, public key, extensions, signature).

With options, only the fields you name, in the order you name them, as `openssl x509 -noout` with the same
options:

```
python3 simpleSSL.py x509 -in 0.pem -subject -issuer -enddate -ext basicConstraints
```

```
subject=C = GB, L = London, O = NHS England, CN = www.nhs.uk
issuer=C = US, O = DigiCert Inc, CN = DigiCert Global G2 TLS RSA SHA256 2020 CA1
notAfter=Jan 27 23:59:59 2027 GMT
X509v3 Basic Constraints: critical
    CA:FALSE
```

| option | meaning |
|---|---|
| `-in file` | the certificate to read: PEM, or DER (for example a `.cer` file from Windows). If the file holds several certificates, only the first one is read, as in openssl. |
| `-text` | the whole certificate (the default) |
| `-subject`, `-issuer` | who the certificate is for, who signed it |
| `-startdate`, `-enddate`, `-dates` | `notBefore`, `notAfter`, both |
| `-serial`, `-fingerprint` | the serial number, the SHA-1 fingerprint |
| `-ext name,name` | these extensions, e.g. `basicConstraints`, `keyUsage`, `extendedKeyUsage`, `subjectAltName`, `authorityInfoAccess`, `crlDistributionPoints`, `certificatePolicies`, `subjectKeyIdentifier`, `authorityKeyIdentifier`, `ct_precert_scts` |
| `-pem` | also print the PEM block (openssl does it unless `-noout`) |

`CA:TRUE` means that the certificate may sign other certificates; `pathlen:0` means that only end certificates
may stand below it, no other CA (Lecture 9).

### `verify`: check a chain

```
python3 simpleSSL.py verify -untrusted 1.pem 0.pem
```

Starts at the certificate given last (here `0.pem`) and goes up, issuer by issuer, until it reaches a root
that it trusts. On the way it checks every signature, that every issuer is a CA, and the dates.

| option | meaning |
|---|---|
| `-untrusted file` | certificates that help to build the chain, but are not trusted on their own (the intermediate CAs). May be given more than once. |
| `-CAfile file` | trust only the certificates in this file, as roots. Without `-CAfile`: the roots of this computer. |

When the chain holds, the line of openssl:

```
0.pem: OK
```

When it does not, the three lines of openssl: the certificate where the chain broke, the error, the file:

```
C = GB, L = London, O = NHS England, CN = www.nhs.uk
error 20 at 0 depth lookup: unable to get local issuer certificate
error 0.pem: verification failed
```

`depth` counts the steps up from the certificate you check: 0 is the certificate itself, 1 its issuer, 2 the
issuer of the issuer.

Below these lines simpleSSL adds what openssl does not print: the error in plain words and the chain it built,
link by link, with the place each certificate came from (the file you checked, a file given with `-untrusted`
or `-CAfile`, or the roots of this computer):

```
simpleSSL explains:
  error 20 = the certificate that signed this one was not found
  at 0 depth = at depth 0: www.nhs.uk (0.pem)

  The chain, from the certificate you check upwards (depth 0, 1, 2, ...):
  depth 0  www.nhs.uk  (0.pem)
           signed by: DigiCert Global G2 TLS RSA SHA256 2020 CA1
           -> not found: not given with -untrusted, not among the roots of this computer

  The chain stops at depth 0. The certificate that signed it is missing:
  DigiCert Global G2 TLS RSA SHA256 2020 CA1
```

After `OK` it shows the whole chain, up to the root.

| error (openssl) | in plain words (simpleSSL explains) |
|---|---|
| `2 ... unable to get issuer certificate` | the chain ends at a trusted certificate that is not a root (it did not sign itself) |
| `7 ... certificate signature failure` | the issuer has the right name, but its key did not make this signature |
| `9 ... certificate is not yet valid` | not valid yet: its start date (notBefore) is in the future |
| `10 ... certificate has expired` | expired: its end date (notAfter) is in the past |
| `18 ... self-signed certificate` | the certificate signed itself, and it is not a trusted root |
| `19 ... self-signed certificate in certificate chain` | the chain ends at a root that is not trusted |
| `25 ... path length constraint exceeded` | too many CAs below this CA: its pathlen allows fewer |
| `20 ... unable to get local issuer certificate` | the certificate that signed this one was not found |
| `79 ... invalid CA certificate` | this certificate signed another one, but it is not a CA (`CA:FALSE`) |

The exit code is 0 for OK and 2 for an error, as in openssl.

### `crl`: read a Certificate Revocation List

```
python3 simpleSSL.py crl -in crl.pem
```

The same as `openssl crl -in crl.pem -noout -text`: who signed the list (`Issuer`), when it was made (`Last
Update`), until when it may be used (`Next Update`), then every revoked serial number with its date and reason,
and the signature. A PEM or a DER file (as downloaded from the address in a certificate's CRL Distribution
Points). It only prints the list: it does not check its signature.

## How simpleSSL differs from openssl

| | openssl | simpleSSL |
|---|---|---|
| `s_client` | needs `-showcerts` to print every certificate | always prints every certificate |
| `s_client` | prints the PEM blocks; to save them, you copy them into files yourself | also saves `0.pem`, `1.pem`, ... |
| `s_client` | waits for your input after connecting; quit with `Q` and Enter | quits by itself |
| `s_client` | prints more about the TLS connection (the key exchange, the signature of the server, the session) | leaves that out: it is not about certificates (Lecture 11) |
| `s_client` | the lines `depth=...` go to the error output and may come before `CONNECTED` | all on the normal output, after `CONNECTED` |
| `crl` | without options prints only the PEM block; `-noout -text` prints the list | prints the list (`-noout -text`) |
| `x509` | without options prints only the PEM block; `-noout` leaves it out | without options prints the whole certificate (`-noout -text`); `-pem` adds the PEM block |
| `x509 -ext` | prints `No extensions in certificate` when the certificate has none of them | adds a line that says so in plain words |
| `verify` | prints only its own lines | adds `simpleSSL explains:`: the error in plain words and the chain it built |
| `verify -CAfile` | adds the file to the roots of the computer | trusts only the file |
| `verify` | `-no-CAfile -no-CApath -no-CAstore`: forget the roots of the computer | the same; with `-CAfile` not needed |

`-showcerts` and `-servername` (`s_client`) and `-noout` (`x509`) are accepted and change nothing, so a
command copied from openssl works.

The same commands in openssl:

```
openssl s_client -connect www.nhs.uk:443 -showcerts
openssl x509 -in 0.pem -noout -text
openssl x509 -in 0.pem -noout -subject -issuer -enddate -ext basicConstraints
openssl verify -untrusted 1.pem 0.pem
openssl verify -no-CAfile -no-CApath -no-CAstore -CAfile root.pem -untrusted 1.pem 0.pem
```

Compared with OpenSSL 3.0.13 on 30 November 2026:

- `x509 -in FILE`: the same lines as `openssl x509 -in FILE -noout -text` for 222 certificates (the roots of
  Ubuntu 24.04 and the chains of 39 websites); the field options on a sample of them.
- `verify`: the same openssl lines (above `simpleSSL explains:`) on 8 websites, 6 checks each (chains of 2,
  3 and 4 certificates), and on an expired and a self-signed certificate.
- `crl -in FILE`: the same lines as `openssl crl -in FILE -noout -text` for the three lists of Task 6 and three
  real lists of Google (WE1) and DigiCert (one with 274 148 revoked certificates).
- `s_client`: every line it prints is also in the output of `openssl s_client -showcerts` for 16 websites,
  among them an expired, a self-signed and an incomplete chain, and the lines `depth=...` come in the same
  order. Only for servers with TLS 1.2 openssl indents `Verify return code` (inside a block about the session
  that simpleSSL leaves out).

## The roots of this computer

Without `-CAfile`, `verify` (and `s_client`) use the roots that Python finds on this computer: on Windows the list of the system,
on Linux the file of the system (on Ubuntu `/etc/ssl/certs/ca-certificates.crt`), on macOS the file of your
Python or, if it has none, the keychain of the system. Only certificates that signed themselves count as roots.

Windows downloads some roots from Microsoft only when a program needs them for the first time. If `verify`
(or `s_client`) says `error 20` at the last depth on Windows, although the website opens in your browser, that root is not
on your computer yet: give it with `-CAfile` instead.
