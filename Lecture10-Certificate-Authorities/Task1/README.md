# Task 1: from a website to a root on your computer

![On the left, the chain of a website in the browser: a root certificate at the top, an intermediate CA below it, the website's certificate at the bottom. On the right, two lists of root certificates: the list of your system and the list of your browser. An arrow from the root of the chain to each list with the question: is it here?](figure.svg)

Follow the chain of a website up to its root, then find that root in the lists of root certificates on your own computer: the list of the system and the list of the browser. No code; you need the internet.

## Steps

### 1. The chain of a website

Open `https://www.coventry.ac.uk` and its certificate, as in Lecture 9:

- **Chrome, Edge**: the icon left of the address, "Connection is secure", "Certificate is valid", then the **Details** tab. The chain is under **Certificate Hierarchy**, the root at the top.
- **Firefox**: the padlock, "Connection secure", "More information", "View Certificate". Every certificate of the chain has its own tab, the website first.
- **Safari**: the padlock, "Show Certificate". The chain is at the top, the root first.

For every certificate of the chain write down: the name (CN), the issuer and the last day it is valid. Which one is issued by itself?

Do the same for a website you use every day. How many certificates are in its chain, and what is its root called?

### 2. Save the chain (for Task 2)

Save every certificate of the chain of your website as a PEM file. Name them `my-leaf.pem`, `my-intermediate.pem` and `my-root.pem` (in a chain of four: `my-intermediate-2.pem` for the second CA).

- **Chrome, Edge**: in Certificate Hierarchy click a certificate, then **Export...**, format "Base64-encoded ASCII, single certificate".
- **Firefox**: on the tab of the certificate, under "Miscellaneous", **PEM (cert)**.
- **Safari**: drag the large certificate icon to the desktop. You get a binary `.cer` file; turn it into PEM in the terminal:

  ```
  openssl x509 -inform DER -in name.cer -out my-leaf.pem
  ```

### 3. The roots of your system

Find the list of root certificates of your operating system. How many roots are there? Is **GTS Root R4** there? And the root of your website from step 1?

- **Windows**: press Win+R, type `certmgr.msc`, Enter. Open **Trusted Root Certification Authorities**, then **Certificates**.
- **macOS**: open **Keychain Access** (Spotlight: Cmd+Space, type "Keychain Access"). On the left choose **System Roots**, at the top **Certificates**. To count them in the terminal:

  ```
  security find-certificate -a -p /System/Library/Keychains/SystemRootCertificates.keychain | grep -c "BEGIN CERTIFICATE"
  ```

- **Linux** (Ubuntu, Debian): one file holds all the roots, and every root also has its own file in `/etc/ssl/certs`:

  ```
  grep -c "BEGIN CERTIFICATE" /etc/ssl/certs/ca-certificates.crt
  ls /etc/ssl/certs | grep -i gts
  ```

  On Fedora: `trust list --filter=ca-anchors | grep -c "label:"`.

### 4. The roots of your browser

Some browsers keep their own list. Find it and compare it with the list of step 3.

- **Chrome** (on Windows, macOS and Linux): type `chrome://certificate-manager` in the address bar (or Settings, Privacy and security, Security, Manage certificates). Open **Chrome Root Store**: how many certificates? Is GTS Root R4 there?
- **Firefox**: Settings, Privacy & Security, scroll down to Certificates, **View Certificates...**, the **Authorities** tab. The roots that come with Firefox have the security device "Builtin Object Token".
- **Safari** uses the list of macOS (step 3). **Edge** ships its own list from Microsoft; if you use Edge, look at Chrome or Firefox here.

Is the number the same as in step 3?

<details>
<summary>Check your answer</summary>

Step 1, `www.coventry.ac.uk` on 15 November 2026 (you may see newer dates):

```
GTS Root R4          issued by GTS Root R4 (itself)   valid until 22 June 2036
WE1                  issued by GTS Root R4            valid until 20 February 2029
www.coventry.ac.uk   issued by WE1                    valid until 11 January 2027
```

- Only the root is issued by itself. It lives 20 years, the intermediate 5, the website's certificate 90 days.
- In WE1's Basic Constraints you see `CA:TRUE` and a path length of 0 (Chrome: "Maximum number of intermediate CAs: 0"). Only websites may stand below WE1, no other CA.
- Most websites have a chain of three. Common roots: ISRG Root X1 (Let's Encrypt), GTS Root R1 or R4 (Google), DigiCert Global Root G2, USERTrust RSA (Sectigo).

Step 3, on the laptop of the lecture (Ubuntu 24.04, 29 November 2026):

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

Step 4:

- Chrome and Firefox bring their own lists, so the numbers differ from step 3. Each list is decided by someone else: by Google, Mozilla, Microsoft or Apple (the slide "Root programs").
- GTS Root R4 is on all of them; that is why `www.coventry.ac.uk` works everywhere.
- A program trusts a root because it is on its list, not because of its signature: a root signs itself.

</details>
