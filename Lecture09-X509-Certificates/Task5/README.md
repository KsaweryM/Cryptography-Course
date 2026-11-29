# Task 5: extensions in your browser

![Two certificate cards side by side: www.coventry.ac.uk, the website, and WE1, the CA that signed it. Under each: SAN: how many names?, Basic Constraints: a CA?, Key Usage?, Extended Key Usage? Every answer is a question mark.](figure.svg)

Find SAN, Basic Constraints, Key Usage and Extended Key Usage in two certificates of one chain: `www.coventry.ac.uk`, the website, and WE1, the CA that signed it. Both are in the same window of Chrome.

## Steps

1. Open `https://www.coventry.ac.uk` in Chrome and its certificate:

   - **a.** Click the icon left of the address.

     ![The address bar of Chrome with coventry.ac.uk; the icon left of the address is marked.](chrome1.svg)

   - **b.** Click **Connection is secure**.

     ![The menu of the site: coventry.ac.uk, then "Connection is secure" (marked), "Cookies and site data", "Site settings".](chrome2.svg)

   - **c.** Click **Certificate details**. A window "Certificate Viewer" opens.

     ![The panel "Security" of coventry.ac.uk: "Connection is secure", then "Certificate details" (marked).](chrome3.svg)

   - **d.** Open the tab **Details**. Under Certificate Hierarchy you see two lines: **WE1** (the CA) at the top and `www.coventry.ac.uk` (the website) below it.

     ![The window "Certificate Viewer: www.coventry.ac.uk" on the tab "Details" (marked). Certificate Hierarchy: WE1 (the CA) at the top, www.coventry.ac.uk (the website) below it, selected. Below: Certificate Fields with Certificate and Extensions, and Field Value.](chrome4.svg)


2. **The website.** Under Certificate Hierarchy click `www.coventry.ac.uk` (the lower line). In Certificate Fields open **Extensions** and find Certificate Subject Alternative Name, Certificate Basic Constraints, Certificate Key Usage and Extended Key Usage. Click one to see its value at the bottom, in Field Value.
3. **The CA.** In the same window click **WE1** (the upper line) and find the same four extensions.
4. Fill in the table, then think: which two extensions make the difference between a CA and a website?

   | | `www.coventry.ac.uk` | WE1 |
   |---|---|---|
   | Subject Alternative Name: which names? | | |
   | Basic Constraints: a CA? | | |
   | Key Usage: what may the key do? | | |
   | Extended Key Usage: for which job? | | |

   (Chrome writes Basic Constraints as "Is a Certification Authority" or "Is not a Certification Authority".)
5. *Optional:* save a certificate as a PEM file and read it in the terminal.
   In the Certificate Viewer, on the tab **Details**, select a certificate in the hierarchy, click **Export...** (bottom right), choose the format "Base64-encoded ASCII, single certificate" and save the file as `cert.pem`. Then, in a terminal in the folder of the file:

   ```
   openssl x509 -in cert.pem -noout -text
   ```

   The same fields as in the browser, extensions under `X509v3 extensions`.

<details>
<summary>Check your answer</summary>

`www.coventry.ac.uk` and WE1, as saved on 15 November 2026:

| | `www.coventry.ac.uk` | WE1 |
|---|---|---|
| Subject Alternative Name | `www.coventry.ac.uk` (one name) | none |
| Basic Constraints | `CA:FALSE` | `CA:TRUE`, path length 0 |
| Key Usage | Digital Signature | Digital Signature, **Certificate Sign**, CRL Sign |
| Extended Key Usage | TLS Web Server Authentication | TLS Web Server Authentication, TLS Web Client Authentication |

- **CA:TRUE** and **Certificate Sign**: WE1 may sign certificates; the website's certificate may not.
- **No SAN**: WE1 is not a website, so it has no addresses.

</details>
