# Task 1: from a website to a root on your computer

![On the left, the chain of a website: a root certificate at the top, an intermediate CA below it, the website's certificate at the bottom. On the right, two lists of root certificates: the list of your system and the list of your browser. An arrow from the root of the chain to each list with the question: is it here?](figure.svg)

Follow the chain of a website up to its root, then find that root in the lists of root certificates on your own computer: the list of the system and the list of the browser. No code; you need the internet.

## Steps

### 1. Who signed the website, and who signed that CA

Open `https://www.coventry.ac.uk` in Chrome and its certificate:

**a.** Click the icon left of the address.

![The address bar of Chrome with coventry.ac.uk; the icon left of the address is marked.](chrome1.svg)

**b.** Click **Connection is secure**.

![The menu of the site: coventry.ac.uk, then "Connection is secure" (marked), "Cookies and site data", "Site settings".](chrome2.svg)

**c.** Click **Certificate details**. A window "Certificate Viewer" opens.

![The panel "Security" of coventry.ac.uk: "Connection is secure", then "Certificate details" (marked).](chrome3.svg)

**d.** Open the tab **Details**. Under **Certificate Hierarchy** you see two lines: **WE1** at the top (the CA) and `www.coventry.ac.uk` below it (the website, selected).

![The window "Certificate Viewer: www.coventry.ac.uk" on the tab "Details" (marked). Certificate Hierarchy: WE1 (the CA) at the top, www.coventry.ac.uk (the website) below it, selected. Below: Certificate Fields with Certificate and Extensions, and Field Value.](chrome4.svg)

**e.** With `www.coventry.ac.uk` selected, click **Issuer** in Certificate Fields: its value appears at the bottom, in Field Value. Then click **WE1** in the hierarchy and click its **Issuer** too.

Fill in the table:

| | name | who signed it (Issuer) |
|---|---|---|
| the website | `www.coventry.ac.uk` | |
| its CA | | |

The last answer is the **root**. Chrome does not show the root as a line of the hierarchy, because the server does not send it; you find its name only in the Issuer field of the CA. (The whole chain, the root included, is ready in the file `coventry-chain.pem` of Task 2.)

Now open a website you use every day (a bank, a shop, a news site) and fill in the same table. What is its root called?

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

Chrome keeps its own list of roots, the Chrome Root Store. Find it and compare it with the list of step 2.

1. Type `chrome://certificate-manager` in the address bar and press Enter (or: Settings, Privacy and security, Security, Manage certificates).
2. Open **Chrome Root Store**. How many certificates? Is GTS Root R4 there?

Is the number the same as in step 2?

### 4. Optional: get a chain yourself

Task 2 has ready chains in files. To see what a server sends, in a terminal on Linux or macOS (on Windows: in Git Bash, if `openssl` is installed):

```
openssl s_client -connect www.python.org:443 -servername www.python.org -showcerts </dev/null
```

Look for the lines `0 s:` and `1 s:` (s: the subject, i: the issuer) and the PEM blocks below them. How many certificates does the server send? Which one is missing, and where does it come from?

<details>
<summary>Check your answer</summary>

Step 1, `www.coventry.ac.uk` on 15 November 2026 (you may see newer certificates):

| | name | who signed it (Issuer) |
|---|---|---|
| the website | `www.coventry.ac.uk` | WE1 (Google Trust Services) |
| its CA | WE1 | **GTS Root R4** |

- The root GTS Root R4 is not sent by the server: the browser already has it on its list. Steps 2 and 3 show those lists.
- In WE1's Basic Constraints (Certificate Fields, Extensions) you see that it is a CA with "Maximum number of intermediate CAs: 0": only websites may stand below WE1, no other CA.
- Common roots of other websites: ISRG Root X1 (Let's Encrypt), GTS Root R1 or R4 (Google), DigiCert Global Root G2, USERTrust RSA (Sectigo), GlobalSign Root CA - R3.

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

- Chrome brings its own list, so the number differs from step 2. Each list is decided by someone else: by Google, Mozilla, Microsoft or Apple (the slide "Who puts a root on the list?").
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
