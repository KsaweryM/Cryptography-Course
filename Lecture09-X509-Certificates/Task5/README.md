# Task 5: extensions in your browser

## The situation

You know three extensions now: the Subject Alternative Name (SAN) says for which addresses the certificate is, Basic Constraints says whether the key may sign other certificates, and Key Usage with Extended Key Usage say what the key may be used for. Every website certificate has them. Here you find them in real certificates: first of a website, then of the CA that signed the university's certificate.

![Two certificate cards side by side. A website certificate of your choice and WE1, the CA that signed www.coventry.ac.uk. Under each: SAN: how many names?, Basic Constraints: a CA?, Key Usage?, Extended Key Usage? Every answer is a question mark.](figure.svg)

## Goal

Find SAN, Basic Constraints, Key Usage and Extended Key Usage in the browser, for a website and for a CA, and compare them. No code in this task.

Predict first: which of the two certificates says `CA:TRUE`?

## Ready for you

- A web browser. The extensions are in the details of a certificate (the words differ a little between browsers and versions):
  - **Chrome and Edge**: the icon left of the address, then "Connection is secure", then "Certificate is valid", then the **Details** tab. The extensions are listed under "Certificate Fields", at the end. The **Certificate Hierarchy** at the top shows the chain: click a certificate there to see its fields.
  - **Firefox**: the padlock, then "Connection secure", then "More information", then "View Certificate". Every certificate of the chain has its own tab at the top of the page.
  - **Safari**: the padlock, then "Show Certificate". The chain is shown at the top; click a certificate, then "Details".

## Steps

1. Open a website you use often, for example a shop, a bank or a news site, and its certificate.
2. **Subject Alternative Name**: how many names are there? Is the address without `www` among them? Is there a name with `*`?
3. **Basic Constraints**: is it a CA (`CA:TRUE` or `CA:FALSE`)? Some browsers show "Is not a Certificate Authority".
4. **Key Usage** and **Extended Key Usage**: what may the key do, and for which purpose?
5. Now open `https://www.coventry.ac.uk` and, in the chain, the certificate **above** the university's: **WE1**, the CA that signed it. Answer steps 3 and 4 for WE1.

## Expected output

Your notes for two certificates: a website and WE1.

<details>
<summary>Check your answer</summary>

The website you chose: usually several names in the SAN (often with and without `www`, sometimes a `*`), `CA:FALSE`, Key Usage `Digital Signature`, Extended Key Usage `TLS Web Server Authentication` (serverAuth), sometimes also client authentication.

WE1, as saved on 15 November 2026:

```
Basic Constraints:   critical, CA:TRUE, pathlen:0
Key Usage:           critical, Digital Signature, Certificate Sign, CRL Sign
Extended Key Usage:  TLS Web Server Authentication, TLS Web Client Authentication
SAN:                 none
```

- **CA:TRUE** and **Certificate Sign**: WE1 may sign certificates; the website's certificate may not. That is the difference between a CA and a website, written in two extensions.
- **No SAN**: WE1 is not a website, so it has no addresses.
- `pathlen:0` and the chain above WE1 (GTS Root R4): Lecture 10.

</details>

## Run

Nothing to run: only a browser and an internet connection. About 6 minutes.
