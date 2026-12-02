# Task 2: what the attacker sees over TLS

![The same shop, now with TLS: shop_https.py on port 8443 with a certificate for localhost and shop.localhost, signed by Lecture 12 Test CA (ca.pem). The attacker (attacker_relay.py) waits on port 9443 and passes everything on to 8443. client.py, a small program, connects to the attacker's port. What can the attacker read now? What does the program learn about the connection?](figure.svg)

The shop's server now uses **TLS**: the same HTTP requests, inside a TLS connection (HTTP over TLS is
called HTTPS). The server's certificate is signed by a small test CA, *Lecture 12 Test CA*, whose
certificate is `ca.pem`. A program that trusts `ca.pem` accepts the certificate; a browser, which does not
know this CA, would warn. The attacker on the path is there again, as in Task 1. Write a small TLS client in
Python, connect it to the shop through the attacker, and find out what the program learns about the
connection and what the attacker can still read.

## Steps

Open `client.py` next to this README. You fill in the `None`s; everything else is ready. Run the file after
every step: it prints what it has and `not done yet` for the rest. You need only Python 3, nothing to
install, and no internet. On Windows, type `python` instead of `python3`.

The other files of the folder are ready, and you do not need to read them:

- `shop_https.py`: the shop's server over TLS, on port 8443. For every connection it prints the TLS version,
  the cipher suite and the name the client asked for.
- `shop_cert.pem`, `shop_key.pem`: the server's certificate (for `localhost` and `shop.localhost`) and its
  private key. **`shop_key.pem` is a test key, published on GitHub: never use it for a real website.**
- `ca.pem`: the certificate of *Lecture 12 Test CA*, which signed the server's certificate.
- `attacker_relay.py`: the attacker of Task 1: he passes every byte on and prints it.

**Step 1. Start the shop and the attacker.** Open two terminals in this folder. In the first:

```
python3 shop_https.py
```

```
[shop] https://localhost:8443/ (TLS); user alice, made-up password cat123
```

In the second:

```
python3 attacker_relay.py 9443 8443
```

```
[attacker] listening on 127.0.0.1:9443, passing everything to port 8443
```

The attacker waits on port 9443 and passes everything on to the shop on port 8443, as in Task 1. Leave both
running, and open a third terminal for `client.py`. Run it:

```
python3 client.py localhost
```

It prints `not done yet: step 2`. The word after `client.py` is the name of the server the client wants to
talk to; the file keeps it in the variable `name`.

**Step 2. Whom does the client trust: `context`.** A TLS *context* holds the settings for TLS connections:
which CAs the client trusts, which TLS versions it allows, what it checks. Python makes one with safe settings
in one call; `cafile` names the file of the CAs to trust, and then the client trusts these CAs and no other:

```python
context = ssl.create_default_context(cafile="ca.pem")
```

With these settings, the client will check two things in every handshake: that a CA from `ca.pem` signed the
server's certificate, and that the certificate is for the name the client asked for.

Run the file: `not done yet: step 3`. The ready code below `context` opened a plain connection (TCP, no TLS
yet) to the attacker's port, and closed it at once. The shop's window says
`[shop] a connection failed`: somebody connected and left without a handshake.

**Step 3. The handshake: `tls`.** `wrap_socket` takes the plain connection `sock` and makes it a TLS
connection. It does the whole handshake at once: it sends the client's first message with the name
`server_hostname`, receives the server's certificate and checks it with the settings of `context`:

```python
tls = context.wrap_socket(sock, server_hostname=name)
```

It returns `tls`, which you use as a plain socket: everything you send through it is encrypted, everything
you receive is decrypted. If the certificate does not fit, `wrap_socket` raises
`ssl.SSLCertVerificationError` instead; the ready `except` prints `certificate rejected:` and the reason,
`verify_message`, and stops.

Run the file:

```
handshake done: the certificate is for localhost and a CA in ca.pem signed it
not done yet: step 4
```

The shop's window: `[shop] TLS: TLSv1.3, TLS_AES_256_GCM_SHA384, the client asked for the name localhost`.

**Step 4. What the two sides agreed on: `version`, `suite` and `names`.** After the handshake, `tls` knows
what was agreed, and the certificate the server showed:

```python
version = tls.version()                         # e.g. "TLSv1.3"
suite = tls.cipher()[0]                         # cipher() gives (name, version, bits); [0] is the name
names = tls.getpeercert()["subjectAltName"]     # the certificate as a dictionary; the names in it (Lecture 9)
```

The *cipher suite* is the name of the set of algorithms the two sides agreed on; the slides after this task
read such a name part by part. `getpeercert()` gives the server's certificate, already checked, as a Python
dictionary; `subjectAltName` is the extension with the names the certificate is for.

Run the file:

```
handshake done: the certificate is for localhost and a CA in ca.pem signed it
version: TLSv1.3
cipher suite: TLS_AES_256_GCM_SHA384
names in the certificate: (('DNS', 'shop.localhost'), ('DNS', 'localhost'))
not done yet: step 5
```

The cipher suite may differ on your computer (for example `TLS_AES_128_GCM_SHA256` or
`TLS_CHACHA20_POLY1305_SHA256`); the version should be `TLSv1.3`.

**Step 5. HTTP inside TLS: `request`.** Now the client asks for the shop's main page, with the same HTTP
request a browser sends, as bytes (`b"..."`):

```python
request = b"GET / HTTP/1.0\r\nHost: localhost\r\n\r\n"
```

- `GET / HTTP/1.0`: give me the page `/` (the main page); `HTTP/1.0` is the version of HTTP;
- `Host: localhost`: the name of the website;
- `\r\n` ends a line in HTTP (the `..` in the attacker's window in Task 1), and an empty line, a second
  `\r\n`, ends the request.

The ready code sends it with `tls.sendall(request)`, reads the answer with `tls.recv(4096)` (up to 4096
bytes) and prints its first line. These are the same calls as for a plain socket: TLS changes nothing in
HTTP, it only wraps it.

Run the file: the last line is now `first line of the answer: HTTP/1.0 200 OK` (`200` means "here is the
page"). The shop's window adds `[shop] GET /`.

**Step 6. The attacker's window.** Look at the second terminal, at the last connection (the bytes differ at
every run, except the name; shortened here):

```
[attacker] a new connection: client <-> attacker <-> server (port 8443)
[attacker] client -> server, 517 bytes:
      ...........D.0WO...[.!..=z. AG}..G|.hY.r..% q.9...A-...9...Fr".t
      ..e2_..Ie.4..>.......,.0.........+./...$.(.k.#.'.g.....9.....3..
      ...=.<.5./.....u.........localhost..............................
      ...
[attacker] server -> client, 830 bytes:
      ....z...v...`d`.%=c.6t.....J..#4.._....@... q.9...A-...9...Fr".t
      ...
[attacker] client -> server, 80 bytes:
      ..........E.[.".....R.".c#..wV...%9muIV?....bFu;.w6S.-....e..[.N
      ...
[attacker] client -> server, 57 bytes:
      ....4..E......"3d..M9g.yd..n1$.....)..!%.....5....M+'...S
[attacker] server -> client, 708 bytes:
      .....d9..6J.....\....3....._.....:?..<Dr..c.F..)....0.Yg7N......
      ...
[attacker] the connection is closed
```

The first message of the client (517 bytes) is its first message of the handshake; then come the server's
answer to it and the rest of the handshake. The 57 bytes are your request of step 5, and the 708 bytes the
page.

**Answer:**
- Find the word `localhost` in the client's very first message. Can you find anything else readable?
- Can you find `GET /` or the words `Cat Shop` of the page? The page is a few hundred bytes of HTML in plain
  text on the shop's side.
- In Task 1 the attacker read everything. What does he still learn here?

**Step 7. A wrong name.** Ask for another name, with the same certificate and the same CA:

```
python3 client.py bank.localhost
```

```
certificate rejected: Hostname mismatch, certificate is not valid for 'bank.localhost'.
```

The attacker's window shows `bank.localhost` in the client's first message, the server's answer, then
7 bytes from the client, and the end of the connection.

**Answer:** The certificate is valid and signed by the CA the client trusts. Why does the client refuse it?
What are the 7 bytes?

**Step 8. A browser is just another client.** Open **https://localhost:9443/** in a browser. It warns that
the certificate is not trusted, and the shop's window says `[shop] a connection failed`. The attacker's
window looks the same as for `client.py`: a first message with `localhost`, and noise.

**Answer:** Why does the browser warn, although `client.py` accepted the same certificate?

**Step 9. Think.**
- `client.py` checks two things about the certificate (step 2). What could the attacker do if it checked only
  the CA, and not the name?
- Why must the name be readable in the client's first message, when everything else is not?

<details>
<summary>Check your answer</summary>

`python3 client.py localhost`, after step 5:

```
handshake done: the certificate is for localhost and a CA in ca.pem signed it
version: TLSv1.3
cipher suite: TLS_AES_256_GCM_SHA384
names in the certificate: (('DNS', 'shop.localhost'), ('DNS', 'localhost'))
first line of the answer: HTTP/1.0 200 OK
```

**Step 6.**

- Of the content, the attacker reads only the name the client asked for, `localhost`. The other readable
  letters (`AG}..G|.hY`) are random bytes that happen to be letters; they change at every run.
- No `GET /`, no `Cat Shop`: the request and the page are noise. The attacker still sees *that* the client
  talked to the shop, when, and about how many bytes went each way (57 bytes out, 708 bytes back).
- The name is visible on purpose: one IP address often hosts many websites, so the server must learn the name
  before it sends a certificate. This is called **SNI** (Server Name Indication).

**Step 7.** With `bank.localhost` the certificate is still signed by the trusted CA, but it is for
`shop.localhost` and `localhost` only: a certificate proves a name, so a wrong name is an error. The
client stops the handshake and tells the server why, in a short message: the 7 bytes are this message, an
*alert*.

**Step 8.** `client.py` trusts `ca.pem` because you told it to (step 2). A browser trusts only the CAs on its
own list (Lecture 10), and *Lecture 12 Test CA* is not on it: for the browser, the certificate is signed by
somebody unknown.

**Step 9.**

- Without the name check, any certificate signed by a trusted CA would do: the attacker could get a real
  certificate for his own website, `attacker.example`, and show it to a client that asked for the shop. The
  check of the CA says "somebody the CA checked"; only the name says "the shop".
- The server holds several certificates, one for each website; it must know which one to send before
  anything is encrypted, so the name goes in the client's first message, in clear text (SNI, step 6).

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
