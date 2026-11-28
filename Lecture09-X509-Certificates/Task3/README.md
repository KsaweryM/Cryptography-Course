# Task 3: the fields of real certificates

## The situation

You know the fields of a certificate now: version, serial number, issuer, subject, validity and the public key, plus the signature algorithm. Bob's certificate was made up for this course. Here you find the same fields in real certificates, the ones your browser checks every day, and compare them.

![A table to fill in. Rows: version, serial number (how many bytes?), issuer, subject (a company name?), validity (how many days?), public key (algorithm and size), signature algorithm. Columns: www.coventry.ac.uk, your site 1, your site 2. Every cell holds a question mark.](figure.svg)

## Goal

For `www.coventry.ac.uk` and two websites of your choice, find every field from the lecture in the browser and fill in the table. No code in this task.

Predict first: will all three certificates use the same kind of public key?

## Ready for you

- A web browser and the table below (copy it to paper or a text file).
- Where the fields are (the words differ a little between browsers and versions):
  - **Chrome and Edge**: the icon left of the address, then "Connection is secure", then "Certificate is valid", then the **Details** tab. Click a field in "Certificate Fields" to see its value at the bottom.
  - **Firefox**: the padlock, then "Connection secure", then "More information", then "View Certificate". The page shows Subject Name, Issuer Name, Validity, Public Key Info and, under "Miscellaneous", Serial Number, Signature Algorithm and Version.
  - **Safari**: the padlock, then "Show Certificate", then "Details".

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

1. Open `https://www.coventry.ac.uk` and the certificate's details.
2. Fill in the column of the university, row by row. Count the bytes of the serial number: two hex digits are one byte.
3. Choose two other websites you use, for example a bank, a shop or a news site, and fill in their columns.
4. Compare the three columns: which fields are the same everywhere, and which differ?

## Expected output

A filled table with three columns.

<details>
<summary>Check your answer</summary>

The column of `www.coventry.ac.uk`, as it was on 15 November 2026 (it is renewed every few weeks, so the serial number and the dates may be newer):

| field | www.coventry.ac.uk |
|---|---|
| version | 3 |
| serial number | `0E 24 81 FE 79 14 19 CA 0E AA AD F6 65 94 2B 2C`: 16 bytes |
| issuer | CN = WE1, O = Google Trust Services |
| subject | only a name: CN = www.coventry.ac.uk |
| validity | 13 October 2026 to 11 January 2027: 90 days |
| public key | EC P-256 (elliptic curve, 256 bits) |
| signature algorithm | ECDSA with SHA-256 |

What you probably saw in the other columns:

- **The same everywhere**: version 3, and the same list of fields. One format, X.509, for every website.
- **Different keys**: some sites use an elliptic-curve key (EC P-256, Lecture 5), others RSA with 2048 bits or more (Lecture 3). The signature algorithm follows the issuer's key: ECDSA or RSA, with SHA-256 or SHA-384.
- **Different subjects**: some certificates hold only the domain name, others also the name and country of the company (for example www.bbc.co.uk: `O = BRITISH BROADCASTING CORPORATION`). Why: Lecture 10.
- **Different validity**: often 90 days, sometimes longer, but never more than 200 days for a certificate issued since 15 March 2026.

</details>

## Run

Nothing to run: only a browser and an internet connection. About 8 minutes.
