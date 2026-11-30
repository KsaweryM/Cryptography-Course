# Task 1: the chain of a website

![On the left, what the server of a website sends: 0.pem, the website www.nhs.uk, and above it 1.pem, the intermediate CA DigiCert Global G2 TLS RSA SHA256 2020 CA1, which signed it. Above 1.pem an empty, dashed place with a question mark: who signed 1.pem? It was not sent. On the right, your computer: the Chrome Root Store, a list of roots, among them DigiCert Global Root G2, signed by itself. An arrow from the list to the empty place: find it. At the bottom: 1 download, 2 read, 3 find the root, 4 verify: OK or error?](figure.svg)

Who signed the certificate of a website you use every day, and who signed that one? Download the chain of a
website, find the certificate that is missing in it, and check the chain with and without its links.

## Steps

### 1. Download the chain

You use `simpleSSL.py`, a small tool for certificates made for this course (folder `simpleSSL` of this
lecture; its README describes every command). You need the internet, Python 3
and the library `cryptography`. Run the commands in this folder: in a terminal on Linux and macOS, in cmd or
PowerShell on Windows.

Choose a website. These were checked on 30 November 2026; their servers send two certificates:

`www.nhs.uk`, `www.python.org`, `www.apple.com`, `www.paypal.com`, `www.netflix.com`, `www.reddit.com`,
`www.nytimes.com`, `www.adobe.com`, `www.barclays.co.uk`

The examples below use `www.nhs.uk`; write your website instead. You may also take a website of your own
choice: its server may send three or four certificates; the end of "Check your answer" explains why.

```
python3 ../simpleSSL/simpleSSL.py s_client -connect www.nhs.uk:443
```

`s_client` connects to the website as a browser does, on port 443 (HTTPS), and prints (the PEM blocks are
shortened here):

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
MIIGJzCCBQ+gAwIBAgIQCTHd/koqN3+EYHDKxIrqIDANBgkqhkiG9w0BAQsFADBZ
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

- The lines `depth=...` show how your computer checked the chain. `depth` counts the steps up from the
  website: `depth=0` is the website itself, `depth=1` the CA that signed it, `depth=2` the CA that signed that
  one. `verify return:1` means that this certificate passed.
- `Certificate chain` shows what the **server sent**: for each certificate `s:` the subject (who it is for),
  `i:` the issuer (who signed it), `a:` its key and signature algorithm, `v:` its dates, then the certificate
  itself in PEM form (Lecture 9).
- `simpleSSL.py` also saves each of these certificates in this folder: `0.pem`, `1.pem`, ...
- `Verification: OK`: the whole chain holds.

**Answer:** How many names are in the lines `depth=...`, and how many certificates did the server send?

### 2. Read the certificates

```
python3 ../simpleSSL/simpleSSL.py x509 -in 0.pem
python3 ../simpleSSL/simpleSSL.py x509 -in 1.pem
```

`x509` prints the whole certificate: about 100 lines. You need only four
fields; they are marked here, the rest is shortened:

```
Certificate:
    Data:
        Version: 3 (0x2)
        ...
        Issuer: C = US, O = DigiCert Inc, CN = DigiCert Global G2 TLS RSA SHA256 2020 CA1      <- who signed it
        Validity
            Not Before: Jul 13 00:00:00 2026 GMT
            Not After : Jan 27 23:59:59 2027 GMT                                               <- valid until
        Subject: C = GB, L = London, O = NHS England, CN = www.nhs.uk                          <- who it is for
        Subject Public Key Info:
        ...
        X509v3 extensions:
            ...
            X509v3 Basic Constraints: critical
                CA:FALSE                                                                       <- may it sign certificates?
            ...
```

`CA:TRUE` means that the certificate may sign other certificates; `CA:FALSE` that it may not (Lecture 9).

To print only these four fields:
`python3 ../simpleSSL/simpleSSL.py x509 -in 0.pem -subject -issuer -enddate -ext basicConstraints`.

Fill in the first two rows of the table. A name has several parts; write only its `CN`.

| file | subject (CN) | issuer (CN) | CA? | valid until |
|---|---|---|---|---|
| `0.pem` | | | | |
| `1.pem` | | | | |
| the root | | | | |

**Answer:** A root signed itself: its subject and its issuer are the same. Is one of your files a root? Who
signed `1.pem`: is that certificate among your files?

### 3. Find the root on your computer

The server did not send the root: in step 1 it is only a name in the line `depth=2`. It does not need to send
it, because your computer already has it: the system and every browser come with a list of trusted roots. Find the issuer of `1.pem` on the list of Chrome; it is the same on
Windows, macOS and Linux:

1. Type `chrome://certificate-manager` in the address bar and press Enter.
2. On the left, click **Chrome Root Store**. You see the list of trusted roots.
3. Press Ctrl+F (on a Mac: Cmd+F) and type the CN of the issuer of `1.pem`, for example `DigiCert Global Root G2`.
4. Click the eye icon on the right of its line.

![The page Certificate Manager of Chrome at chrome://certificate-manager: on the left Local certificates, Your certificates and Chrome Root Store (marked); on the right the list Trusted Certificates. The search of the page (Ctrl+F) holds "DigiCert Global Root G2"; its line is found, and the eye icon on the right of it is marked.](chrome1.svg)

A window opens on the tab **General**:

![The tab General of the certificate DigiCert Global Root G2: Issued To and Issued By (both marked) show the same Common Name, Organization and Organizational Unit: DigiCert Global Root G2, DigiCert Inc, www.digicert.com. Below: Validity Period, Expires On Friday, January 15, 2038.](chrome2.svg)

Fill in the third row of the table from this window: **Issued To** is the subject, **Issued By** the issuer.
**Expires On** gives the last day.

Several roots may have the same CN (there are four called `GlobalSign`). Choose the one whose Organization (O)
and Organizational Unit (OU) are the same as in the issuer of `1.pem`.

**Optional: the list of your system.** The system keeps its own list:

- **Windows**: press Win+R, type `certmgr.msc`, press Enter; open **Trusted Root Certification Authorities**,
  then **Certificates**. Windows downloads some roots only when a program
  needs them for the first time, so this list may be short and your root may be missing: that is normal.
- **macOS**: open **Keychain Access** (Cmd+Space, type "Keychain Access"); on the left choose **System Roots**,
  type the name in the search field.
- **Linux** (Ubuntu, Debian): every root is a file in `/etc/ssl/certs`:

  ```
  ls /etc/ssl/certs | grep -i digicert
  ```

Draw the chain: three boxes one above the other, the root at the top, `1.pem` in the middle, `0.pem` at the
bottom, and an arrow "signs" from each signer to the certificate it signed. Mark the leaf (the website's
certificate), the intermediate CA and the root.

**Answer:** Who signed the website? Who signed the intermediate CA? Who signed the root?

### 4. Check the chain, then break it

`verify` checks a chain the way a browser does. It starts at the certificate given last and goes up, issuer by
issuer, checking each signature, until it reaches a root it trusts:

- `-untrusted 1.pem`: use this certificate to build the chain, but do not trust it on its own;
- `-CAfile 1.pem`: trust only this certificate, as a root;
- without `-CAfile`, `verify` trusts the roots of your computer.

**Before you run each command, write down your guess: OK, or an error?**

| | command (after `python3 ../simpleSSL/simpleSSL.py`) | what is tested | your guess | result |
|---|---|---|---|---|
| a | `verify -untrusted 1.pem 0.pem` | the whole chain, with the roots of your computer | | |
| b | `verify 0.pem` | the website without the intermediate CA | | |
| c | `verify 1.pem` | the intermediate CA alone | | |
| d | `verify -CAfile 1.pem 0.pem` | trust only the intermediate CA | | |

`verify` prints two parts. The first is short: `0.pem: OK`, or three lines about the error, in the words of
the program `openssl`, which administrators use for the same checks. The second, `simpleSSL explains:`, says
the same in plain words and shows the chain it built, link by link. For (b) on `www.nhs.uk`:

```
C = GB, L = London, O = NHS England, CN = www.nhs.uk
error 20 at 0 depth lookup: unable to get local issuer certificate
error 0.pem: verification failed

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

How to read the three short lines:

- the first line: the certificate where the chain broke;
- `error 20`: the number of the error, then its short name (`unable to get local issuer certificate`);
- `at 0 depth`: where it broke, counted up from the certificate you check: 0 is that certificate itself, 1 its
  issuer, 2 the issuer of the issuer (as `depth` in step 1).

**Answer:**
- In (a) you did not give the root. Where did `verify` find it?
- Why does (b) fail, although the root is on your computer?
- Why does (c) pass on its own?
- In (d) the intermediate CA is trusted. Why is that not enough?

<details>
<summary>Check your answer</summary>

For `www.nhs.uk` on 30 November 2026. Other websites give other names; the pattern is the same.

**Step 1.** Three names in the lines `depth=...`, but only two certificates from the server: the root
DigiCert Global Root G2 (`depth=2`) was not sent. Your computer took it from its own list to check the chain.

**Step 2 and 3.**

| file | subject (CN) | issuer (CN) | CA? | valid until |
|---|---|---|---|---|
| `0.pem` | www.nhs.uk | DigiCert Global G2 TLS RSA SHA256 2020 CA1 | no | 27 January 2027 |
| `1.pem` | DigiCert Global G2 TLS RSA SHA256 2020 CA1 | DigiCert Global Root G2 | yes (pathlen:0) | 29 March 2031 |
| the root | DigiCert Global Root G2 | DigiCert Global Root G2 | yes | 15 January 2038 |

- No file is a root: in both, the subject differs from the issuer. `1.pem` was signed by DigiCert Global
  Root G2, and the server did not send it.
- The server does not send the root because the client must already have it: a root that came over the network
  would prove nothing, since anybody can make a certificate that signs itself.
- The root signed the intermediate CA, the intermediate CA signed the website. **The root did not sign the
  website.** The root signed itself; it is trusted because it is on the list, not because of its signature.
- `pathlen:0` in `1.pem`: only websites may stand below this CA, no other CA (Lecture 9).
- On Linux, `ls /etc/ssl/certs | grep -i digicert` shows `DigiCert_Global_Root_G2.pem` among others.

**Step 4.**

| | result | why |
|---|---|---|
| a | `0.pem: OK` | website ← intermediate CA ← DigiCert Global Root G2 from the list of your computer |
| b | `error 20 at 0 depth lookup: unable to get local issuer certificate` | the website was signed by the intermediate CA, not by the root; without `1.pem` there is no link from the website to the root |
| c | `1.pem: OK` | the root signed the intermediate CA directly |
| d | `error 2 at 1 depth lookup: unable to get issuer certificate` | the chain reaches the trusted intermediate CA (depth 1), but it is not a root: a chain must end at a root that signed itself |

That is why a server sends the intermediate CA (b) but not the root (a): the client has the root, and only the
root.

**What you may see on another website.**

- *The server sent 3 or 4 certificates, and no file is a root.* There are two intermediate CAs, or the last
  file is a newer root signed by an older root, for old devices (a cross-signed root). Give all of them:
  `verify -untrusted 1.pem -untrusted 2.pem 0.pem`. In Chrome, look for the issuer of `1.pem`; if it is not
  there, for the issuer of `2.pem`, and so on.
- *One of the files is a root (subject = issuer).* The server sent the root too. That is harmless: your
  computer uses its own copy.

</details>
