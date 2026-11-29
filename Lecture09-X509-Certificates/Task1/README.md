# Task 1: open a real certificate

![A browser window with the address www.coventry.ac.uk and the icon left of it marked. Below, a certificate viewer with question marks: Issued To (Common Name), Issued By (Common Name and Organisation), Validity Period (Issued On, Expires On), SHA-256 Fingerprint.](figure.svg)

Open the certificate of two websites in your browser and write down who it is for, who signed it and how long it is valid.

## Steps

1. Open `https://www.coventry.ac.uk`, click the icon left of the address and open the certificate:
   - **Chrome, Edge**: "Connection is secure", then "Certificate is valid".
   - **Firefox**: "Connection secure", then "More information", then "View Certificate".
   - **Safari**: "Show Certificate".
2. Write down:
   - **Issued To**: the Common Name (CN),
   - **Issued By**: the CN and the Organisation (O),
   - **Validity**: the first and the last day. How many days is that?
   - **SHA-256 fingerprint**: the first 4 bytes. Is it the same as your neighbour's?
3. Do step 2 again for a website you use every day. Is the CA the same? Is the certificate valid for longer or shorter?

<details>
<summary>Check your answer</summary>

`www.coventry.ac.uk` on 15 November 2026 (you may see a newer certificate with other dates):

```
Issued To     CN = www.coventry.ac.uk
Issued By     CN = WE1, O = Google Trust Services
Validity      13 October 2026 to 11 January 2027      (90 days)
SHA-256       8D:A9:3B:6D:...
```

- Your neighbour has the same fingerprint: the server sends the same certificate to everybody.
- Your second site probably has another CA, e.g. Let's Encrypt, DigiCert, Sectigo.
- No public certificate is valid for years: since 15 March 2026 the limit is 200 days (Lecture 10).

</details>
