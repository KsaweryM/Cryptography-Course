# Task 1: open a real certificate

## The situation

Every time you open a website with `https://`, the server sends your browser its certificate: a name, a public key and the signature of a certificate authority (CA). The browser checks it in a fraction of a second and shows only a small icon next to the address. Here you open that certificate yourself and read it, first for the university's website, then for a website you use every day.

![A browser window with the address www.coventry.ac.uk and the icon left of it marked. Below, a certificate viewer with question marks: Issued To (Common Name), Issued By (Common Name and Organisation), Validity Period (Issued On, Expires On), SHA-256 Fingerprint.](figure.svg)

## Goal

Find in your browser who a certificate is for, who signed it, and how long it is valid. No code in this task.

Predict first: how long do you think a website certificate is valid: a week, three months, a year, ten years?

## Ready for you

- A web browser: Chrome, Edge, Firefox or Safari. The words in the menus differ a little between browsers and versions.
- How to open the certificate viewer:
  - **Chrome and Edge**: click the icon left of the address, then "Connection is secure", then "Certificate is valid".
  - **Firefox**: click the padlock left of the address, then "Connection secure", then "More information", then "View Certificate".
  - **Safari**: click the padlock, then "Show Certificate".

## Steps

1. Open `https://www.coventry.ac.uk` and open the certificate viewer.
2. **Issued To**: who is the certificate for? Write down its Common Name (CN).
3. **Issued By**: which CA signed it? Write down the Common Name and the Organisation (O).
4. **Validity**: write down the first and the last day. How many days is that, roughly?
5. **Fingerprint**: write down the first 4 bytes of the SHA-256 fingerprint. Compare them with your neighbour's: the same or not?
6. Now open a website you use every day (your e-mail, a shop, a news site) and answer steps 2 to 4 again. Is the CA the same? Is the certificate valid for longer or shorter?

## Expected output

Your notes: one name, one CA, two dates and the start of a fingerprint for each of the two websites.

<details>
<summary>Check your answer</summary>

The certificate of `www.coventry.ac.uk`, as it was on 15 November 2026 (the university renews it before it ends, so you may see a newer one with other dates and another fingerprint):

```
Issued To     CN = www.coventry.ac.uk
Issued By     CN = WE1, O = Google Trust Services
Issued On     13 October 2026
Expires On    11 January 2027      (90 days)
SHA-256       8D:A9:3B:6D:...
```

- Everybody in the room sees the same fingerprint: all of you got the same certificate, the one the server sends to everybody.
- Your second website probably has another CA. Common ones are Let's Encrypt, Google Trust Services, DigiCert, Sectigo and GlobalSign.
- No public website certificate today is valid for years: from 15 March 2026 the limit is 200 days (Lecture 10). Many sites, like the university, use 90 days.

The same three things are in every certificate: **who it is for, who signed it, until when**. In this lecture we look inside, field by field.

</details>

## Run

Nothing to run: only a browser and an internet connection. About 6 minutes.
