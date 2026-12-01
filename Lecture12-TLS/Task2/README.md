# Task 2: what the attacker sees over TLS

![The same shop, now with TLS: shop_https.py on port 8443 with a certificate for localhost and shop.localhost, signed by Lecture 12 Test CA (ca.pem). The attacker (attacker_relay.py) waits on port 9443 and passes everything on to 8443. client.py, a small program, connects to the attacker's port. What can the attacker read now? What does the program learn about the connection?](figure.svg)

The shop's server now uses **TLS**: the same HTTP requests, inside a TLS connection (HTTP over TLS is
called HTTPS). The server's certificate is signed by a small test CA, *Lecture 12 Test CA*, whose
certificate is `ca.pem`. A program that trusts `ca.pem` accepts the certificate; a browser, which does not
know this CA, would warn. The attacker on the path is there again.

## Goal

With a small TLS client in Python, connect to the server through the attacker: find out which TLS version
and which set of algorithms (its name is called the *cipher suite*) the two sides agreed on, what the attacker can still read, and what happens with a wrong
name.

## Ready for you

- `shop_https.py`: the shop's server over TLS, on port 8443. It prints, for every connection, the TLS
  version, the name of the set of algorithms and the server name the client asked for.
- `shop_cert.pem`, `shop_key.pem`: the server's certificate (for `localhost` and `shop.localhost`) and its
  private key. **`shop_key.pem` is a test key, published on GitHub: never use it for a real website.**
- `ca.pem`: the certificate of *Lecture 12 Test CA*, which signed the server's certificate.
- `attacker_relay.py`: the attacker on the path: he passes every byte on and prints it.
- `client.py`: the starter file, a TLS client with Python's `ssl` module.

## Steps

Two terminals in this folder: `python3 shop_https.py` and `python3 attacker_relay.py 9443 8443`. On
Windows, type `python` instead of `python3`.

**Step 1. A TLS client in Python: TODO 1 to 4 in `client.py`.** Run `python3 client.py localhost` after
every TODO. It connects to the attacker's port 9443.

1. **TODO 1.** A TLS context that trusts only the CA in `ca.pem` (module `ssl`).
2. **TODO 2.** The handshake: wrap the plain socket and ask for the name `name`: the client sends this
   name to the server at the start, and it must be in the certificate. If the certificate does not fit,
   print `certificate rejected:` and the reason (`ssl.SSLCertVerificationError` has it in
   `verify_message`), and stop.
3. **TODO 3.** Print what the two sides agreed on: the TLS version, the name of the set of algorithms
   (`cipher()[0]`; this name is called the cipher suite) and the names in the certificate
   (`subjectAltName`).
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

**Step 2. The attacker's window.** The server's answer was a whole web page. What did the attacker get?
Find the word `localhost` in the very first message of the client.

**Step 3. A wrong name.** Run `python3 client.py bank.localhost`. The certificate is valid and signed by
the CA we trust, so why does the client refuse it?

**Step 4. A browser is just another client.** Open **https://localhost:9443/** in a browser.
It warns that the certificate is not trusted: it does not know *Lecture 12 Test CA*. The attacker's window
looks the same as for `client.py`.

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

The start of the attacker's window (the bytes differ at every run, except the name):

```
[attacker] client -> server, 517 bytes:
      ...........T.........i...:)...Yh<,...._.f.. b4..j.]...excBN.....
      .. ...z...U'.>.......,.0.........+./...$.(.k.#.'.g.....9.....3..
      ...=.<.5./.....u.........localhost..............................
      ...
[attacker] server -> client, 811 bytes:
      ...
```

The shop's window: `[shop] TLS: TLSv1.3, TLS_AES_256_GCM_SHA384, the client asked for the name localhost`.

- The attacker can read only the name the client asked for (`localhost`); the requests and the pages are
  noise. The name is visible on purpose: one IP address often hosts many websites, so the server must learn
  the name before it sends a certificate. This is called **SNI** (Server Name Indication).
- `client.py` trusts `ca.pem`, so it accepts the certificate; a browser warns because *Lecture 12 Test CA*
  is not on its list.
- With `bank.localhost` the certificate is still signed by the trusted CA, but it is for other names:
  a certificate proves a name, so a wrong name is an error.
- The cipher suite may differ on your computer (for example `TLS_AES_128_GCM_SHA256` or
  `TLS_CHACHA20_POLY1305_SHA256`); the version should be `TLSv1.3`.

</details>

## Run

```
python3 shop_https.py
python3 attacker_relay.py 9443 8443
python3 client.py localhost
python3 client.py bank.localhost
```

If Ctrl+C does not stop a program on Windows, close its terminal window.

About 10 minutes. Python 3.8 or newer, only the standard library (`ssl`, `socket`).
Works offline. The certificates are valid until 31 December 2028.
