# Task 6: get a certificate by ACME

![A sequence between get_certificate.py (Bob) and ToyCA. 1 new_order for bob.example with an account key; the CA answers with a token. 2 key authorization = token + "." + thumbprint(account key). 3 the file webroot/.well-known/acme-challenge/<token>. 4 validate(order): the CA downloads the file. 5 finalize(order, CSR) gives a certificate for 90 days.](figure.svg)

Prove to a toy ACME CA that you control `bob.example` (the http-01 challenge) and get a 90-day certificate. The CA gives you a token; you put a file with the "key authorization" on your web server at `/.well-known/acme-challenge/<token>`; the CA downloads it and, if the text is right, signs your CSR. Everything runs on your computer: the web server on 127.0.0.1 serves the folder `webroot/`, and the CA believes `bob.example` is that server.

## Steps

In `get_certificate.py` the web server and the CA `ca` are started, and writing the challenge file and the printing are ready. `acme_toy.py` gives three things you call: `ca.new_order`, `ca.validate`, `ca.finalize`, and the function `thumbprint`. Run the file after each step.

### 1. An account and an order

An ACME account is just a key pair: the CA knows Bob by his public account key. With it, Bob asks for a certificate for `bob.example` (an order); the CA answers with a token. Set `account_key` and `order`.

```python
account_key = ec.generate_private_key(ec.SECP256R1())   # a new private key (elliptic curve P-256)
order = ca.new_order("bob.example", account_key)        # acme_toy: a new order for a domain, for this account
order.token                                             # "S6JM86BW...": the token of the http-01 challenge
```

### 2. The key authorization

Set `key_auth`: the token, a dot, and the thumbprint (a hash) of the public account key. The thumbprint ties the answer to the account that asked.

```python
key_auth = order.token + "." + thumbprint(account_key)  # acme_toy: thumbprint gives "ZBiPuY0d..."
```

### 3. The path of the challenge file

Set `path`: `webroot/.well-known/acme-challenge/<token>`. The CA will download exactly this address from `bob.example`; the ready code writes `key_auth` into the file.

```python
path = os.path.join("webroot", ".well-known", "acme-challenge", order.token)
                                                        # a path from its parts: "webroot/.well-known/..."
```

### 4. Ask the CA to validate

Set `answer`. The CA downloads the file from the web server of `bob.example` and compares its text with the key authorization it expects.

```python
answer = ca.validate(order)                             # acme_toy: "valid" or "invalid: ..."
```

### 5. A CSR and the certificate

Set `site_key`, `csr` and `cert`. The website gets its own key, not the account key: the account key only talks to the CA. The CSR asks for the name `CN=bob.example` and the DNS name `bob.example`; the CA signs it only for a valid order.

```python
site_key = ec.generate_private_key(ec.SECP256R1())      # the website's own key
builder = x509.CertificateSigningRequestBuilder()       # an empty CSR; every call returns a new builder
builder = builder.subject_name(x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "bob.example")]))
                                                        # the name CN=bob.example
builder = builder.add_extension(x509.SubjectAlternativeName([x509.DNSName("bob.example")]), critical=False)
                                                        # the DNS names the request asks for
csr = builder.sign(site_key, hashes.SHA256())           # the CSR, signed with the website's key
cert = ca.finalize(order, csr)                          # acme_toy: a 90-day certificate (None if the order is not valid)
```

### 6. The attacker

Play an attacker who found Bob's token, but has another account. In step 2 use the thumbprint of another new key and run again:

```python
key_auth = order.token + "." + thumbprint(ec.generate_private_key(ec.SECP256R1()))
```

What does the CA say, and why? Change step 2 back afterwards.

<details>
<summary>Check your answer</summary>

The token and the thumbprint differ in every run:

```
1. token: S6JM86BWAylUbeYysS3AGjia1b-Whqge4T6U4SKorQI
2. key authorization: S6JM86BWAylUbeYysS3AGjia1b-Whqge4T6U4SKorQI.ZBiPuY0ddMd4NCRxqcgOX7N4UIwK6twfMMNL2tHLPjg
3. file written
   [CA] downloads http://bob.example/.well-known/acme-challenge/S6JM86BWAylUbeYysS3AGjia1b-Whqge4T6U4SKorQI
   [web server] GET /.well-known/acme-challenge/S6JM86BWAylUbeYysS3AGjia1b-Whqge4T6U4SKorQI -> 200
4. the CA says: valid
5. subject: CN=bob.example  issuer: CN=Toy ACME CA R1
   valid: 2026-11-19 to 2027-02-17
```

- The CA found the right text on the web server, so it signed the CSR: a certificate for 90 days.
- Only someone who controls the website can put that file there; certbot does the same steps over the internet.
- Step 6: the CA says `invalid`. The thumbprint ties the answer to the account that asked, so a copied token is worth nothing on another account.
- Simplified: real ACME also signs every request with the account key and uses HTTPS; the http-01 challenge and the thumbprint are real (RFC 8555, RFC 7638).

</details>

## Run

With cryptography 41 or newer:

```
pip install cryptography
python3 get_certificate.py
```
