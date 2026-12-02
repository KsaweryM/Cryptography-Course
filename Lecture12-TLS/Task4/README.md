# Task 4: which servers does a TLS client accept?

![One TLS client, check_servers.py, which trusts only ca.pem and asks for the name localhost, connects to five test servers, A to E, on ports 8461 to 8465. Which ones does it accept, and why does it refuse the others? Below: careless_app.py connects to the attacker (attacker_relay.py, port 9462), who shows his own certificate and passes everything on to server B.](figure.svg)

A TLS client checks a lot before it sends a single byte of data. You will not write these checks:
Python's `ssl` library makes them. Connect one client to five small test servers, A to E, read what the
library says about each, and find out what is wrong with the ones it refuses. Then see what happens when a
program turns the checks off, and what an attacker on the path gets from it.

## Steps

Open `check_servers.py` next to this README. You fill in the `None`s; everything else is ready. Run the file
after every step: it prints what it has and `not done yet` for the rest. You need only Python 3, nothing to
install, and no internet. On Windows, type `python` instead of `python3`.

The other files of the folder are ready:

- `test_servers.py`: the five TLS servers, A to E, on 127.0.0.1, ports 8461 to 8465. What is wrong with each
  of them, you find out in this task. Their keys and certificates are in `servers/`: **test keys, published
  on GitHub: never use them for anything real.**
- `ca.pem`: the certificate of *Lecture 12 Test CA*, the same as in Task 2: the only CA the client trusts.
- `attacker_relay.py` and `careless_app.py`: for steps 5 and 6.

**Step 1. Start the servers.** In a terminal in this folder:

```
python3 test_servers.py
```

```
[server A] waiting on 127.0.0.1:8461
[server B] waiting on 127.0.0.1:8462
[server C] waiting on 127.0.0.1:8463
[server D] waiting on 127.0.0.1:8464
[server E] waiting on 127.0.0.1:8465
```

Leave it running: it prints what each server sees. If it says that server D cannot start on your computer,
read the end of "Check your answer". Open a second terminal in this folder and run the client:

```
python3 check_servers.py
```

It prints `not done yet: step 2`. Read the ready loop in the file: for each server it opens a plain
connection (TCP, no TLS yet), `sock`; you add TLS on top of it.

**Step 2. Whom does the client trust: `context`.** As in Task 2, a TLS context that trusts the CA in `ca.pem`
and no other:

```python
context = ssl.create_default_context(cafile="ca.pem")
```

Run the file: `not done yet: step 3` for each of the five servers. They all answered the plain connection.

**Step 3. The handshake: `tls`.** As in Task 2, `wrap_socket` makes the handshake over `sock` and checks the
certificate with the settings of `context`. The client always asks for the name `localhost`:

```python
tls = context.wrap_socket(sock, server_hostname="localhost")
```

If the handshake works, the ready code prints `accepted` and the TLS version. If not, `wrap_socket` raises an
error, and the program jumps to one of the two ready `except` blocks below. Run the file:

```
server A   certificate rejected: not done yet: step 4
server B   accepted, TLSv1.3
server C   certificate rejected: not done yet: step 4
server D   handshake failed: not done yet: step 4
server E   certificate rejected: not done yet: step 4
```

One server is accepted. Three are rejected because of their certificates, and server D for some other
reason.

**Step 4. Why: `why`, twice.** Each error carries its reason. There are two kinds:

- `ssl.SSLCertVerificationError`: the handshake went well, but the certificate does not fit. The reason is
  in `verify_message`. In the first `except`:

  ```python
  why = error.verify_message
  ```

- any other `ssl.SSLError`: the handshake itself failed, before any certificate was checked. The reason is
  in `reason`. In the second `except`:

  ```python
  why = error.reason
  ```

Run the file. Now every refused server has a reason.

**Answer:**
- For each refused server, say in your own words what is wrong with it.
- Look at the servers' window (first terminal). What does each server learn about why the client left?
- Server A has a correct certificate from the trusted CA. Why is that not enough?

**Step 5. A careless client.** Many real apps had this bug: the programmer turned the checks off "for a
test" and forgot them. Add these two lines right after the line of step 2:

```python
context.check_hostname = False          # do not check that the certificate is for "localhost"
context.verify_mode = ssl.CERT_NONE     # do not check the certificate at all: no CA, no dates
```

Run `check_servers.py` again and compare with step 4. Then remove the two lines.

**Answer:** Which servers does the careless client accept now? Which one does it still refuse, and why?

**Step 6. What the attacker gets from it.** Leave `test_servers.py` running. In a second terminal start the
attacker:

```
python3 attacker_relay.py
```

```
[attacker] waiting on 127.0.0.1:9462 with my own certificate; the real server B is on port 8462
```

The attacker waits on port 9462. To a client he shows **his own** certificate for `localhost`
(`attacker_cert.pem`, which he made and signed himself; `attacker_key.pem` is a test key). Then he opens his
own TLS connection to server B, passes everything on, and prints it in plain text.

`careless_app.py` is an app with the two lines of step 5 (`CHECK = False` at the top of the file). It
connects to the attacker's port, as if it were the shop, and logs in as `alice` with the made-up password
`cat123`. In a third terminal:

```
python3 careless_app.py
```

```
connected over TLSv1.3, the answer: welcome, alice
```

The app says it is connected over TLS. Look at the attacker's window. Then open `careless_app.py`, change
`CHECK = False` to `CHECK = True`, and run it again.

**Answer:**
- What is in the attacker's window? The connection was encrypted: how could he read it?
- What does the app say with `CHECK = True`, and what does the attacker's window say?

Stop the programs with Ctrl+C. If Ctrl+C does not stop a program on Windows, close its terminal window.

<details>
<summary>Check your answer</summary>

**Step 4**, `python3 check_servers.py`:

```
server A   certificate rejected: Hostname mismatch, certificate is not valid for 'localhost'.
server B   accepted, TLSv1.3
server C   certificate rejected: certificate has expired
server D   handshake failed: TLSV1_ALERT_PROTOCOL_VERSION
server E   certificate rejected: unable to get local issuer certificate
```

The servers' window, for the four refused ones:

```
[server A] the handshake failed: [SSL: SSLV3_ALERT_BAD_CERTIFICATE] sslv3 alert bad certificate
[server C] the handshake failed: [SSL: SSLV3_ALERT_CERTIFICATE_EXPIRED] sslv3 alert certificate expired
[server D] the handshake failed: [SSL: UNSUPPORTED_PROTOCOL] unsupported protocol
[server E] the handshake failed: [SSL: TLSV1_ALERT_UNKNOWN_CA] tlsv1 alert unknown ca
```

- **Server A**: a correct certificate from the trusted CA, but for `other.example`: a certificate proves
  one name, and the client asked for `localhost`.
- **Server B**: the certificate is for `localhost`, signed by the CA the client trusts, and valid today.
- **Server C**: the CA signed it, but only for 2024: it has expired.
- **Server D**: the server offers only TLS 1.0 and 1.1, which the library refuses today; the handshake stops
  before any certificate is checked, so this is the second kind of error.
- **Server E**: signed by a CA that is not in `ca.pem`; anybody can make such a certificate.
- The client tells the server why it leaves, with a short message called an *alert*: `bad certificate`,
  `certificate expired`, `unknown ca`. The servers' window shows it.
- If `test_servers.py` says that server D cannot start on your computer, your OpenSSL cannot even offer
  TLS 1.0 any more: that is the same lesson.

**Step 5**, the careless client accepts four servers: also the wrong name, the expired one and the unknown
CA. Only server D is still refused: the TLS version is not a check of the certificate, and the two lines
turned off only the checks of the certificate.

```
server A   accepted, TLSv1.3
server B   accepted, TLSv1.3
server C   accepted, TLSv1.3
server D   handshake failed: TLSV1_ALERT_PROTOCOL_VERSION
server E   accepted, TLSv1.3
```

**Step 6**, `python3 careless_app.py` with `CHECK = False`: the attacker's window:

```
[attacker] the client accepted MY certificate
[attacker] client -> server, 87 bytes, in plain text:
      POST /login HTTP/1.0
      Host: localhost
      Content-Length: 26
      user=alice&password=cat123
[attacker] server -> client, 60 bytes, in plain text:
      HTTP/1.0 200 OK
      Content-Type: text/plain
      welcome, alice
```

- The connection was encrypted, but with the attacker: he had one TLS connection with the app and another
  with server B, and read everything in between. The app had no way to notice, because it did not look at
  the certificate. Encryption without checking the certificate protects against nobody on the path.

With `CHECK = True`: the app prints `certificate rejected: self-signed certificate`, and the attacker's
window says `the client refused my certificate: ... unknown ca`. The attacker signed his certificate
himself, and he cannot get a certificate for `localhost` from *Lecture 12 Test CA*.

</details>

## Run

```
python3 test_servers.py
python3 check_servers.py
python3 attacker_relay.py
python3 careless_app.py
```

About 15 minutes. Python 3.8 or newer, only the standard library (`ssl`, `socket`). Works offline.
