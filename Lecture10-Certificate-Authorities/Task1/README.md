# Task 1: from a website to a root on your computer

![On the left, the chain of a website in the browser: a root certificate at the top, an intermediate CA below it, the website's certificate at the bottom. On the right, two lists of root certificates: the list of your system and the list of your browser. An arrow from the root of the chain to each list with the question: is it here?](figure.svg)

Follow the chain of a website up to its root, then find that root in the lists of root certificates on your own computer: the list of the system and the list of the browser. No code; you need the internet.

## Steps

### 1. The chain of a website

Open `https://www.coventry.ac.uk` and its certificate:

- **Chrome** (and **Edge**):
  1. Click the icon left of the address (the tooltip says "View site information").
  2. Click **Connection is secure**, then **Certificate is valid**. A window "Certificate Viewer" opens.
  3. Open the **Details** tab. At the top, under **Certificate Hierarchy**, is the chain: the root at the top, the website at the bottom.
  4. Click a certificate in the hierarchy; its fields appear below, under **Certificate Fields** (Issuer, Validity, Subject, ...).
- **Firefox**:
  1. Click the padlock left of the address, then **Connection secure**, then **More information**.
  2. Click **View Certificate**. A page opens with one tab per certificate: the website first, then the CAs above it.
- **Safari**: click the padlock, then **Show Certificate**. The chain is at the top, the root first; click a certificate to see its details.

For every certificate of the chain write down three things:

| | name (CN of the Subject) | issuer (CN of the Issuer) | last day it is valid (Not After) |
|---|---|---|---|
| the root (top) | | | |
| the intermediate | | | |
| the website (bottom) | | | |

Which one is issued by itself (the same name in both columns)?

Now open a website you use every day (a bank, a shop, a news site) and fill in the same table. How many certificates are in its chain, and what is its root called?

### 2. The roots of your system

Find the list of root certificates of your operating system. How many roots are there? Is **GTS Root R4** there? And the root of your website from step 1?

- **Windows**:
  1. Press Win+R, type `certmgr.msc`, press Enter.
  2. On the left open **Trusted Root Certification Authorities**, then click **Certificates**.
  3. The list is sorted by name: scroll to G for GTS Root R4.
- **macOS**:
  1. Open **Keychain Access**: press Cmd+Space, type "Keychain Access", press Enter.
  2. On the left choose **System Roots**; at the top choose **Certificates**.
  3. Type "GTS" in the search field (top right).

  To count the roots in the terminal:

  ```
  security find-certificate -a -p /System/Library/Keychains/SystemRootCertificates.keychain | grep -c "BEGIN CERTIFICATE"
  ```

- **Linux** (Ubuntu, Debian): one file holds all the roots, and every root also has its own file in `/etc/ssl/certs`:

  ```
  grep -c "BEGIN CERTIFICATE" /etc/ssl/certs/ca-certificates.crt
  ls /etc/ssl/certs | grep -i gts
  ```

  On Fedora: `trust list --filter=ca-anchors | grep -c "label:"`.

### 3. The roots of your browser

Some browsers keep their own list. Find it and compare it with the list of step 2.

- **Chrome** (on Windows, macOS and Linux):
  1. Type `chrome://certificate-manager` in the address bar and press Enter (or: Settings, Privacy and security, Security, Manage certificates).
  2. Open **Chrome Root Store**. How many certificates? Is GTS Root R4 there?
- **Firefox**:
  1. Open Settings, then **Privacy & Security**; scroll down to **Certificates** and click **View Certificates...**.
  2. Open the **Authorities** tab. The roots that come with Firefox have the security device "Builtin Object Token".
- **Safari** uses the list of macOS (step 3). **Edge** ships its own list from Microsoft; if you use Edge, look at Chrome or Firefox here.

Is the number the same as in step 2?

### 4. Optional: get a chain yourself

Task 2 has ready chains in files. To see what a server sends, in a terminal on Linux or macOS (on Windows: in Git Bash, if `openssl` is installed):

```
openssl s_client -connect www.python.org:443 -servername www.python.org -showcerts </dev/null
```

Look for the lines `0 s:` and `1 s:` (s: the subject, i: the issuer) and the PEM blocks below them. How many certificates does the server send? Which one is missing, and where does it come from?

<details>
<summary>Check your answer</summary>

Step 1, `www.coventry.ac.uk` on 15 November 2026 (you may see newer dates):

| | name | issuer | valid until |
|---|---|---|---|
| the root | GTS Root R4 | GTS Root R4 (itself) | 22 June 2036 |
| the intermediate | WE1 | GTS Root R4 | 20 February 2029 |
| the website | www.coventry.ac.uk | WE1 | 11 January 2027 |

- Only the root is issued by itself. It lives 20 years, the intermediate 5, the website's certificate 90 days.
- In WE1's Basic Constraints you see `CA:TRUE` and a path length of 0 (Chrome: "Maximum number of intermediate CAs: 0"). Only websites may stand below WE1, no other CA.
- Most websites have a chain of three. Common roots: ISRG Root X1 (Let's Encrypt), GTS Root R1 or R4 (Google), DigiCert Global Root G2, USERTrust RSA (Sectigo), GlobalSign Root CA - R3.

Step 2, on the laptop of the lecture (Ubuntu 24.04, 29 November 2026):

```
$ grep -c "BEGIN CERTIFICATE" /etc/ssl/certs/ca-certificates.crt
120
$ ls /etc/ssl/certs | grep -i gts
GTS_Root_R1.pem
GTS_Root_R3.pem
GTS_Root_R4.pem
```

- Your number may differ: a list changes with every update.
- **Windows** may show only a few dozen roots. Windows downloads a root from Microsoft the first time a website needs it. Open `https://www.coventry.ac.uk`, press F5 in `certmgr.msc`, and GTS Root R4 may appear.

Step 3:

- Chrome and Firefox bring their own lists, so the numbers differ from step 3. Each list is decided by someone else: by Google, Mozilla, Microsoft or Apple (the slide "Who puts a root on the list?").
- GTS Root R4 is on all of them; that is why `www.coventry.ac.uk` works everywhere.
- A program trusts a root because it is on its list, not because of its signature: a root signs itself.

Step 4, on 29 November 2026:

```
 0 s:CN = www.python.org
   i:C = BE, O = GlobalSign nv-sa, CN = GlobalSign Atlas R3 DV TLS CA 2025 Q4
-----BEGIN CERTIFICATE-----
...
 1 s:C = BE, O = GlobalSign nv-sa, CN = GlobalSign Atlas R3 DV TLS CA 2025 Q4
   i:OU = GlobalSign Root CA - R3, O = GlobalSign, CN = GlobalSign
-----BEGIN CERTIFICATE-----
...
Verify return code: 0 (ok)
```

- The server sends two certificates: its own and the intermediate. The root is not sent: the client already has it in its trust store (steps 2 and 3).

</details>
