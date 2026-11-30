# simpleSSL: a small openssl for this course

`simpleSSL.py` is a simplified copy of the program `openssl`, made for teaching. It knows only three commands
of openssl, each with a few options, and prints its results in the same form as openssl. Once you know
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

Connects to the website (`:443`, the port of HTTPS, may be left out) and saves every certificate the server
sends, in the order the server sent them, as `0.pem`, `1.pem`, ... in the current folder. It overwrites the
files of an earlier run.

```
CONNECTED to www.nhs.uk:443
---
Certificate chain
 0 s:C = GB, L = London, O = NHS England, CN = www.nhs.uk
   i:C = US, O = DigiCert Inc, CN = DigiCert Global G2 TLS RSA SHA256 2020 CA1
   saved as 0.pem
 1 s:C = US, O = DigiCert Inc, CN = DigiCert Global G2 TLS RSA SHA256 2020 CA1
   i:C = US, O = DigiCert Inc, OU = www.digicert.com, CN = DigiCert Global Root G2
   saved as 1.pem
---
The server sent 2 certificates.
```

`s:` is the subject (who the certificate is for), `i:` the issuer (who signed it).

It checks nothing: to check the chain, use `verify`.

### `x509`: read a certificate

```
python3 simpleSSL.py x509 -in 0.pem
```

```
subject=C = GB, L = London, O = NHS England, CN = www.nhs.uk
issuer=C = US, O = DigiCert Inc, CN = DigiCert Global G2 TLS RSA SHA256 2020 CA1
notAfter=Jan 27 23:59:59 2027 GMT
CA:FALSE
```

| option | meaning |
|---|---|
| `-in file` | the certificate to read: PEM, or DER (for example a `.cer` file from Windows). If the file holds several certificates, only the first one is read, as in openssl. |
| `-text` | print more: serial number, both dates, the public key, the extensions |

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

When the chain holds:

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

| error | meaning |
|---|---|
| `2 ... unable to get issuer certificate` | the chain ends at a trusted certificate that is not a root (it did not sign itself) |
| `7 ... certificate signature failure` | a certificate has the right issuer name, but the issuer's key did not sign it |
| `9 ... certificate is not yet valid` | its `notBefore` is in the future |
| `10 ... certificate has expired` | its `notAfter` is in the past |
| `18 ... self-signed certificate` | the certificate signed itself and is not trusted |
| `19 ... self-signed certificate in certificate chain` | the chain ends at a root that is not trusted |
| `20 ... unable to get local issuer certificate` | the issuer of this certificate is not among the `-untrusted` files nor among the trusted roots |
| `24 ... invalid CA certificate` | an issuer in the chain is not a CA (`CA:FALSE`) |

The exit code is 0 for OK and 2 for an error, as in openssl.

## How simpleSSL differs from openssl

| | openssl | simpleSSL |
|---|---|---|
| `s_client` | prints the certificates (with `-showcerts`); to save them, you cut the PEM blocks out yourself | saves `0.pem`, `1.pem`, ... by itself |
| `s_client` | checks the chain at once (lines `depth=...`, `Verification: OK`) | checks nothing; that is the job of `verify` |
| `s_client` | waits for your input after connecting; quit with `Q` and Enter | quits by itself |
| `s_client` | needs the port: `-connect host:443` | the port 443 may be left out |
| `x509` | prints the PEM block too, unless `-noout`; the fields with `-subject -issuer -enddate -ext basicConstraints` | prints those four fields by default; `-noout` is accepted and changes nothing |
| `verify -CAfile` | adds the file to the roots of the computer | trusts only the file |
| `verify` | `-no-CAfile -no-CApath -no-CAstore`: forget the roots of the computer | not needed: give `-CAfile` instead |

`-showcerts` and `-servername` of openssl are accepted by `s_client` and change nothing, so a command copied
from openssl works.

The same commands in openssl:

```
openssl s_client -connect www.nhs.uk:443 -showcerts
openssl x509 -in 0.pem -noout -subject -issuer -enddate -ext basicConstraints
openssl verify -untrusted 1.pem 0.pem
openssl verify -no-CAfile -no-CApath -no-CAstore -CAfile root.pem -untrusted 1.pem 0.pem
```

The output of `simpleSSL.py verify` was compared with `openssl verify` (OpenSSL 3.0.13) on 30 November 2026
on 8 websites, 6 checks each (chains of 2, 3 and 4 certificates), and on an expired and a self-signed
certificate: the same lines every time.

## The roots of this computer

Without `-CAfile`, `verify` uses the roots that Python finds on this computer: on Windows the list of the system,
on Linux the file of the system (on Ubuntu `/etc/ssl/certs/ca-certificates.crt`), on macOS the file of your
Python or, if it has none, the keychain of the system. Only certificates that signed themselves count as roots.

Windows downloads some roots from Microsoft only when a program needs them for the first time. If `verify`
says `error 20` at the last depth on Windows, although the website opens in your browser, that root is not
on your computer yet: give it with `-CAfile` instead.
