# Task 8: what Eve sees in HTTPS

![The same shop, now over HTTPS: shop_https.py on port 8443 with a certificate for localhost and shop.localhost, signed by Lecture 11 Test CA (ca.pem). Eve (eve_relay.py) waits on port 9443 and passes everything on to 8443. Alice's browser and client.py connect to Eve's port. What can Eve still read? What does the browser say about the certificate?](figure.svg)

The cat shop now uses **HTTPS**: the same HTTP requests inside a **TLS** connection. The shop's
certificate is signed by a small test CA, *Lecture 11 Test CA*, whose certificate is `ca.pem`. Your
browser does not know this CA (it is not on its list), so it will warn you; a Python client that trusts
`ca.pem` will not. Eve sits in the middle again.

## Goal

See what Eve sees in HTTPS; see what your browser says; and with a small TLS client in Python find out
which TLS version and cipher suite the two sides agreed on, and what happens with a wrong name.

## Ready for you

- `shop_https.py`: the shop of Task 7 over HTTPS, on port 8443. It prints, for every connection, the TLS
  version, the cipher suite and the name the client asked for (SNI).
- `shop_cert.pem`, `shop_key.pem`: the shop's certificate (for `localhost` and `shop.localhost`) and its
  private key. **`shop_key.pem` is a test key, published on GitHub: never use it for a real website.**
- `ca.pem`: the certificate of *Lecture 11 Test CA*, which signed the shop's certificate.
- `eve_relay.py`: Eve, the same program as before.
- `client.py`: the starter file, a TLS client with Python's `ssl` module.

## Steps

Two terminals in this folder: `python3 shop_https.py` and `python3 eve_relay.py 9443 8443`. On Windows,
type `python` instead of `python3`.

**Step 1. The browser, through Eve.** Open **https://localhost:9443/**. The browser warns that the
certificate is not trusted: it does not know *Lecture 11 Test CA*. You do not need to go on; if you want
to, accept the risk for this page only (and the made-up password `cat123`). Look at Eve's window: can you
read anything at all? Find the word `localhost` in the very first message of the browser: that is
**SNI**, the name of the website, sent in clear text so that the server can choose its certificate.
(Chrome sends it for `localhost`; if your browser does not, step 2 shows the name in Eve's window anyway.)

**Step 2. A TLS client in Python: TODO 1 to 4 in `client.py`.** Run `python3 client.py localhost` after
every TODO. It connects to Eve's port 9443.

1. **TODO 1.** A TLS context that trusts only the CA in `ca.pem` (module `ssl`).
2. **TODO 2.** The handshake: wrap the plain socket and ask for the name `name`: it goes into SNI and must
   be in the certificate. If the certificate does not fit, print `certificate rejected:` and the reason
   (`ssl.SSLCertVerificationError` has it in `verify_message`), and stop.
3. **TODO 3.** Print what the two sides agreed on: the TLS version, the name of the cipher suite and the
   names in the certificate (`subjectAltName`).
4. **TODO 4.** Now HTTP inside TLS: send the request `GET /` for the host `localhost`, read the answer and
   print its first line.

<details><summary>Hint</summary>

```python
context = ssl.create_default_context(cafile="ca.pem")
tls = context.wrap_socket(sock, server_hostname=name)      # in try / except ssl.SSLCertVerificationError
print("version:", tls.version())
print("cipher suite:", tls.cipher()[0])
print("names in the certificate:", tls.getpeercert()["subjectAltName"])
tls.sendall(b"GET / HTTP/1.0\r\nHost: localhost\r\n\r\n")
answer = tls.recv(4096)
print("first line of the answer:", answer.split(b"\r\n")[0].decode())
```

</details>

Look at Eve's window again: the shop's answer was a whole web page. What did Eve get?

**Step 3. A wrong name.** Run `python3 client.py bank.localhost`. The certificate is valid and signed by
the CA we trust, so why does the client refuse it?

## Expected output

<details>
<summary>Check your answer</summary>

`python3 client.py localhost`:

```
version: TLSv1.3
cipher suite: TLS_AES_256_GCM_SHA384
names in the certificate: (('DNS', 'shop.localhost'), ('DNS', 'localhost'))
first line of the answer: HTTP/1.0 200 OK
```

`python3 client.py bank.localhost`:

```
certificate rejected: Hostname mismatch, certificate is not valid for 'bank.localhost'.
```

The start of Eve's window (the bytes differ at every run, except the name):

```
[Eve] client -> server, 517 bytes:
      ...........T.........i...:)...Yh<,...._.f.. b4..j.]...excBN.....
      .. ...z...U'.>.......,.0.........+./...$.(.k.#.'.g.....9.....3..
      ...=.<.5./.....u.........localhost..............................
      ...
[Eve] server -> client, 811 bytes:
      ...
```

The shop's window: `[shop] TLS: TLSv1.3, TLS_AES_256_GCM_SHA384, the client asked for the name localhost`.

- Eve can read only the name of the website (SNI); the password, the cookie and the pages are noise.
- Your browser warned because *Lecture 11 Test CA* is not on its list; `client.py` trusts `ca.pem`, so
  it accepts the certificate.
- With `bank.localhost` the certificate is still signed by the trusted CA, but it is for other names:
  a certificate proves a name, so a wrong name is an error.
- The cipher suite may differ on your computer (for example `TLS_AES_128_GCM_SHA256` or
  `TLS_CHACHA20_POLY1305_SHA256`); the version should be `TLSv1.3`.

</details>

## Run

```
python3 shop_https.py
python3 eve_relay.py 9443 8443
python3 client.py localhost
python3 client.py bank.localhost
```

If Ctrl+C does not stop a program on Windows, close its terminal window.

About 10 minutes. Python 3.8 or newer, only the standard library (`ssl`, `socket`); any web browser.
Works offline. The certificates are valid until 31 December 2028.
