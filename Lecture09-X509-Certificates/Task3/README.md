# Task 3: the fields of real certificates

![A table to fill in. Rows: version, serial number (how many bytes?), issuer, subject (a company name?), validity (how many days?), public key (algorithm and size), signature algorithm. Columns: www.coventry.ac.uk, your site 1, your site 2. Every cell holds a question mark.](figure.svg)

Find the fields of a certificate in your browser for `www.coventry.ac.uk` and two websites of your choice, and fill in the table.

| field | www.coventry.ac.uk | your site 1 | your site 2 |
|---|---|---|---|
| version | | | |
| serial number: how many bytes? | | | |
| issuer (CN and O) | | | |
| subject: only a name, or a company too? | | | |
| validity: how many days? | | | |
| public key: algorithm and size | | | |
| signature algorithm | | | |

## Steps

1. Open `https://www.coventry.ac.uk` in Chrome and its certificate:

   - **a.** Click the icon left of the address.

     ![The address bar of Chrome with coventry.ac.uk; the icon left of the address is marked.](chrome1.svg)

   - **b.** Click **Connection is secure**.

     ![The menu of the site: coventry.ac.uk, then "Connection is secure" (marked), "Cookies and site data", "Site settings".](chrome2.svg)

   - **c.** Click **Certificate details**. A window "Certificate Viewer" opens.

     ![The panel "Security" of coventry.ac.uk: "Connection is secure", then "Certificate details" (marked).](chrome3.svg)

   - **d.** Open the tab **Details**. Under Certificate Hierarchy, `www.coventry.ac.uk` is selected. Click a field in Certificate Fields to see its value at the bottom, in Field Value.

     ![The window "Certificate Viewer: www.coventry.ac.uk" on the tab "Details" (marked). Certificate Hierarchy: WE1 (the CA) at the top, www.coventry.ac.uk (the website) below it, selected. Below: Certificate Fields with Certificate and Extensions, and Field Value.](chrome4.svg)


2. Fill in the university's column. Two hex digits of the serial number are one byte.
3. Fill in the columns of two other websites you use (a bank, a shop, a news site).
4. Which fields are the same everywhere, and which differ?

<details>
<summary>Check your answer</summary>

`www.coventry.ac.uk` on 15 November 2026 (you may see a newer certificate with another serial number and other dates):

| field | www.coventry.ac.uk |
|---|---|
| version | 3 |
| serial number | `0E 24 81 FE 79 14 19 CA 0E AA AD F6 65 94 2B 2C`: 16 bytes |
| issuer | CN = WE1, O = Google Trust Services |
| subject | only a name: CN = www.coventry.ac.uk |
| validity | 13 October 2026 to 11 January 2027: 90 days |
| public key | EC P-256 (elliptic curve, 256 bits) |
| signature algorithm | ECDSA with SHA-256 |

- **The same everywhere**: version 3 and the same list of fields. One format, X.509, for every website.
- **Different keys**: some sites use EC P-256 (Lecture 5), others RSA with 2048 bits or more (Lecture 3). The signature algorithm follows the issuer's key: ECDSA or RSA, with SHA-256 or SHA-384.
- **Different subjects**: some hold only the domain name, others also the company (www.bbc.co.uk: `O = BRITISH BROADCASTING CORPORATION`).
- **Different validity**: often 90 days, never more than 200 days for a certificate issued since 15 March 2026.

</details>
