# Task 7: a self-signed certificate for Bob's test server

## The situation

Bob's company has a test version of its website, `test.bob.example`. It runs on a server inside the office, so only the staff can open it. The staff type passwords there, so the page needs HTTPS, and so a certificate. Bob could ask a CA, but every certificate a CA signs goes on a public list, so everyone would see that `test.bob.example` exists; and the CA would have to check the name from the internet again every few months. For a test server inside the office, Bob does not want that. Bob makes the certificate himself: the issuer and the subject are the same name, and he signs it with the server's own private key. Then the company installs this certificate on the staff's laptops, so that their browsers trust it.

![Bob's key pair goes into make_cert(name, name, ...) (step 1). Out comes a certificate card: issuer = subject = CN=test.bob.example, Bob's public key, signed with Bob's private key. The public key inside checks the signature (step 2). The certificate is saved as test_server.crt, a PEM file, and its fingerprint is printed (step 3).](figure.svg)

## Goal

Make the self-signed certificate of `test.bob.example`, check its signature with the key inside it, and save it as a PEM file: the server sends it, the staff's laptops install it.

Predict first: could the attacker make a certificate with the same name that also passes your check?

## Ready for you

- `bob_private.pem`: the key pair of the test server (Bob's private key; the public key comes out of it).
- `cert_tools.py`: `load_private_key(path)`, `make_cert(subject, issuer, public_key, signing_key)`, which builds and signs a certificate as in Task 4 (the serial number and the dates are fixed), and `colon_hex(data)`, which prints bytes as hex with `:` between them.
- `signing.py`: `verify(public_key, data, signature)` returns `True` or `False`.
- In `self_signed.py`: `bob_private`, the name `name` (`CN=test.bob.example`) and the printing of the results.

## Steps

Write your code in place of the `TODO` comments in `self_signed.py`:

1. Make the certificate: the subject and the issuer are both `name`, the public key is `bob_private.public_key()`, and `bob_private` signs it.
2. Write `check(cert)`: verify the signature of `cert` with the public key inside the same `cert`. The signed bytes are `cert.tbs_certificate_bytes`, the signature is `cert.signature`, the key is `cert.public_key()`.
3. Save the certificate as PEM in `test_server.crt`: `cert.public_bytes(serialization.Encoding.PEM)` gives the bytes to write. Then compute its fingerprint: `colon_hex(cert.fingerprint(hashes.SHA256()))`.

## Expected output

The subject and the issuer (equal), the result of the check, the first line of the file and the fingerprint.

<details>
<summary>Check your answer</summary>

```
subject: CN=test.bob.example
issuer:  CN=test.bob.example
issuer == subject: True
signature checked with its own key: True
test_server.crt starts with: -----BEGIN CERTIFICATE-----
fingerprint: 2C:C2:1F:E2:52:34:76:65:A2:26:72:6C:A6:1C:94:63:EA:3F:A5:7C:70:64:61:3C:D8:FF:08:43:39:38:81:FE
```

The answer to the prediction: yes. The attacker can do exactly the same in a second, with the same name and their own key, and their certificate passes the same check. A good signature on a self-signed certificate only proves that whoever made it has the matching private key; it says nothing about who owns the name. So the browser cannot trust it on its own. The trust comes from outside: the company installs this certificate on the staff's laptops (and checks that it is Bob's, for example by this fingerprint). Then their browsers accept it without a warning.

</details>

## Run

```
python3 self_signed.py
```

About 8 minutes. Python 3 and the library `cryptography` (version 41 or newer).
