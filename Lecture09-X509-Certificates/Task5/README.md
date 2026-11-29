# Task 5: extensions in your browser

![Two certificate cards side by side. A website certificate of your choice and WE1, the CA that signed www.coventry.ac.uk. Under each: SAN: how many names?, Basic Constraints: a CA?, Key Usage?, Extended Key Usage? Every answer is a question mark.](figure.svg)

Find SAN, Basic Constraints, Key Usage and Extended Key Usage in two certificates in your browser: a website's and WE1, the CA that signed `www.coventry.ac.uk`.

## Steps

1. Open a website you use often and its certificate details:
   - **Chrome, Edge**: the icon left of the address, "Connection is secure", "Certificate is valid", then the **Details** tab. The extensions are at the end of "Certificate Fields"; the **Certificate Hierarchy** at the top shows the chain.
   - **Firefox**: the padlock, "Connection secure", "More information", "View Certificate". Every certificate of the chain has its own tab.
   - **Safari**: the padlock, "Show Certificate". Click a certificate of the chain, then "Details".
2. **Subject Alternative Name**: how many names? Is the address without `www` there? A name with `*`?
3. **Basic Constraints**: `CA:TRUE` or `CA:FALSE`? (Some browsers say "Is not a Certificate Authority".)
4. **Key Usage** and **Extended Key Usage**: what may the key do?
5. Open `https://www.coventry.ac.uk` and, in the chain, the certificate **above** the university's: **WE1**. Answer steps 3 and 4 for it.
6. *Optional:* save a certificate as a PEM file and read it in the terminal.
   - **Chrome, Edge**: the **Details** tab, **Export...**, format "Base64-encoded ASCII, single certificate", save as `cert.pem`.
   - **Firefox**: on the certificate page, under "Miscellaneous", **Download PEM (cert)**.

   ```
   openssl x509 -in cert.pem -noout -text
   ```

   The same fields as in the browser, extensions under `X509v3 extensions`. (A binary `.cer` file, e.g. from Safari: add `-inform DER`.)

<details>
<summary>Check your answer</summary>

The website: usually several names in the SAN (often with and without `www`, sometimes a `*`), `CA:FALSE`, Key Usage `Digital Signature`, Extended Key Usage `TLS Web Server Authentication` (serverAuth), sometimes also client authentication.

WE1, as saved on 15 November 2026:

```
Basic Constraints:   critical, CA:TRUE, pathlen:0
Key Usage:           critical, Digital Signature, Certificate Sign, CRL Sign
Extended Key Usage:  TLS Web Server Authentication, TLS Web Client Authentication
SAN:                 none
```

- **CA:TRUE** and **Certificate Sign**: WE1 may sign certificates; the website's certificate may not.
- **No SAN**: WE1 is not a website, so it has no addresses.

</details>
