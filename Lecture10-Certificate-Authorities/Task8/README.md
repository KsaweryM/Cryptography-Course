# Task 8: get a certificate by ACME

![A sequence between get_certificate.py (Bob) and ToyCA. 1 new_order for bob.example with an account key; the CA answers with a token. 2 key authorization = token + "." + thumbprint(account key). 3 the file webroot/.well-known/acme-challenge/<token>. 4 validate(order): the CA downloads the file. 5 finalize(order, CSR) gives a certificate for 90 days.](figure.svg)

Prove to a toy ACME CA that you control `bob.example` (the http-01 challenge: the token check of the slides "How the CA checks bob.example") and get a 90-day certificate. Everything runs on your computer: Bob's web server on 127.0.0.1 serves the folder `webroot/`, and the toy CA believes that `bob.example` is that server.

## Steps

Open `get_certificate.py` next to this README. You fill in the `None`s; everything else is ready. Run the file after every step.

**Step 1. An account and an order: `account_key` and `order`.** At the top, Bob's web server and the CA `ca` are already started. An ACME account is just a key pair: the CA knows Bob by his account key. With it Bob orders a certificate for `bob.example`, and the CA answers with a random **token**:

```python
account_key = ec.generate_private_key(ec.SECP256R1())
order = ca.new_order("bob.example", account_key)
```

Run the file: `1. token: ...`.

![Step 1: get_certificate.py sends new_order("bob.example", account key) to the toy CA, which answers with a token.](step1.svg)

**Step 2. The answer to the challenge: `key_auth`.** The answer (the "key authorization") is the token, a dot, and the thumbprint (a hash) of Bob's account key. The function `thumbprint` is ready:

```python
key_auth = order.token + "." + thumbprint(account_key)
```

![Step 2: key authorization = token + "." + thumbprint(account key).](step2.svg)

**Step 3. Where the answer goes: `path`.** The CA will download `http://bob.example/.well-known/acme-challenge/<token>`. On Bob's server that is this file in `webroot/`:

```python
path = os.path.join("webroot", ".well-known", "acme-challenge", order.token)
```

Run the file: `3. file written`. The ready code wrote `key_auth` into that file.

![Step 3: the file webroot/.well-known/acme-challenge/<token>.](step3.svg)

**Step 4. Ask the CA to check: `answer`.**

```python
answer = ca.validate(order)
```

Run the file. You see the CA download the file and the web server answer `200` (found), then `4. the CA says: valid`.

![Step 4: validate(order): the CA downloads http://bob.example/.well-known/acme-challenge/<token>.](step4.svg)

**Step 5. The certificate: `cert`.** The website's own key and its CSR are ready (made as in Task 3). Send the CSR for the valid order:

```python
cert = ca.finalize(order, csr)
```

Run the file: a certificate for `bob.example`, valid 90 days. The file also saves it as `bob.pem`, with the
certificate of the toy CA (`toy-ca.pem`) and of its root (`toy-root.pem`). Look at your new certificate and check
it with the tool of Task 1, as a browser that trusts the toy root would:

```
python3 ../simpleSSL/simpleSSL.py x509 -in bob.pem -subject -issuer -dates -ext subjectAltName
python3 ../simpleSSL/simpleSSL.py verify -CAfile toy-root.pem -untrusted toy-ca.pem bob.pem
```

Who issued it, for which name, and for how long?

![Step 5: finalize(order, CSR) gives a certificate for 90 days.](step5.svg)

**Step 6. The attacker: `attacker_auth`.** The attacker saw Bob's token, but has their own account key, `attacker_key` (ready), and writes their answer for a new order `order2`:

```python
attacker_auth = order2.token + "." + thumbprint(attacker_key)
```

Run the file. What does the CA say, and why?

![Step 6: the attacker writes order2.token + "." + thumbprint(attacker_key); the CA says invalid.](step6.svg)

<details>
<summary>Check your answer</summary>

The token and the thumbprint are new in every run:

```
1. token: 5nrOoxMeHEjrTeov9A3vGOU7ZCJ0NL7jlVeQ7QwSRa4
2. key authorization: 5nrOoxMeHEjrTeov9A3vGOU7ZCJ0NL7jlVeQ7QwSRa4.slhvS6K8ltQqEtcnhWpOzNESU991XTxbw6j3zKaus5c
3. file written
   [CA] downloads http://bob.example/.well-known/acme-challenge/5nrOoxMeHEjrTeov9A3vGOU7ZCJ0NL7jlVeQ7QwSRa4
   [web server] GET /.well-known/acme-challenge/5nrOoxMeHEjrTeov9A3vGOU7ZCJ0NL7jlVeQ7QwSRa4 -> 200
4. the CA says: valid
5. subject: CN=bob.example  issuer: CN=Toy ACME CA R1
   valid: 2026-11-30 to 2027-02-28
   saved: bob.pem, toy-ca.pem (the CA), toy-root.pem (its root)
   [CA] downloads http://bob.example/.well-known/acme-challenge/0TK_wwHkU6I_wjMyFdXnIUB6LDQbw2dGNkSWmvujjBo
   [web server] GET /.well-known/acme-challenge/0TK_wwHkU6I_wjMyFdXnIUB6LDQbw2dGNkSWmvujjBo -> 200
6. another account's thumbprint: the CA says: invalid
```

- The CA found the right text on Bob's web server, so it signed the CSR. Only someone who controls the website can put that file there; certbot does the same steps over the internet.
- Step 5 with simpleSSL: `issuer=CN = Toy ACME CA R1`, `DNS:bob.example` in the Subject Alternative Name, 90 days
  from `notBefore` to `notAfter`; `verify` says `bob.pem: OK`: the chain bob.pem, Toy ACME CA R1, Toy ACME Root holds.
- Step 6: the CA expects the thumbprint of the account that ordered, so the attacker's answer is `invalid`. A copied token is worth nothing on another account.
- Simplified: real ACME also signs every request with the account key and uses HTTPS; the http-01 challenge and the thumbprint are real (RFC 8555, RFC 7638).

</details>

## Run

With cryptography 41 or newer, in a terminal opened in this folder:

```
pip install cryptography
python3 get_certificate.py
```
