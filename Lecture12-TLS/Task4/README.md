# Task 4: which servers does a TLS client accept?

![One TLS client, check_servers.py, which trusts only ca.pem and asks for the name localhost, connects to five test servers, A to E, on ports 8461 to 8465. Which ones does it accept, and why does it refuse the others? Below: careless_app.py connects to the attacker (attacker_relay.py, port 9462), who shows his own certificate and passes everything on to server B.](figure.svg)

A TLS client checks a lot before it sends a single byte of data. You will not write these checks:
Python's `ssl` library makes them. You connect to five small test servers, read what the library says,
and then see what happens when a program turns the checks off.

## Goal

Find out which of five test servers a TLS client accepts and why it refuses the others; then see what an
attacker on the path gets from an app that does not check certificates.

## Ready for you

- `test_servers.py`: five TLS servers on 127.0.0.1, servers A to E on ports 8461 to 8465. Their keys and
  certificates are in `servers/`: **test keys, published on GitHub: never use them for anything real.**
- `ca.pem`: the certificate of *Lecture 12 Test CA*, the only CA the client trusts.
- `check_servers.py`: the starter file. The loop over the five servers and the plain connection are ready.
- `attacker_relay.py`: the attacker on the path, on port 9462. He shows the client **his own**
  certificate for `localhost` (`attacker_cert.pem`, made by himself; `attacker_key.pem` is a test key)
  and passes everything on to server B, printing it in plain text.
- `careless_app.py`: an app that logs in over TLS, with the certificate checks turned off.

## Steps

On Windows, type `python` instead of `python3`.

1. **Start the servers** in one terminal: `python3 test_servers.py`. Leave it open: it prints what each
   server sees.

2. **TODO 1.** Make a TLS context that trusts only the CA in `ca.pem` (module `ssl`, as in Task 2).

3. **TODO 2.** For each server, make the TLS handshake over the ready socket, asking for the name
   `localhost`. If it works, print the server's name, `accepted` and the TLS version, then close.

4. **TODO 3.** Two kinds of errors can come out of the handshake. A certificate that does not fit raises
   `ssl.SSLCertVerificationError`: print `certificate rejected:` and its `verify_message`. Any other
   `ssl.SSLError`: print `handshake failed:` and its `reason`.

   Run `python3 check_servers.py`. For each refused server, say in your own words what is wrong with it.
   Look at the servers' window too: what does each server learn about why the client left?

<details><summary>Hint</summary>

```python
context = ssl.create_default_context(cafile="ca.pem")

try:
    tls = context.wrap_socket(sock, server_hostname="localhost")
    print(name.ljust(11) + "accepted, " + tls.version())
    tls.close()
except ssl.SSLCertVerificationError as error:
    print(name.ljust(11) + "certificate rejected: " + error.verify_message)
except ssl.SSLError as error:
    print(name.ljust(11) + "handshake failed: " + error.reason)
```

</details>

5. **A careless client.** Many real apps had this bug: the programmer turned the checks off "for a test"
   and forgot them. Add these two lines after TODO 1, run `check_servers.py` again and compare. Then
   remove the two lines.

   ```python
   context.check_hostname = False
   context.verify_mode = ssl.CERT_NONE
   ```

6. **What the attacker gets from it.** Leave `test_servers.py` running. In a second terminal start the
   attacker: `python3 attacker_relay.py`. In a third terminal run the careless app:
   `python3 careless_app.py`. The app still says it is connected over TLS. What is in the attacker's
   window? Then open `careless_app.py`, change `CHECK = False` to `CHECK = True`, and run it again.

## Expected output

<details>
<summary>Check your answer</summary>

Step 4, `python3 check_servers.py`:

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
  one name.
- **Server B**: the certificate is for `localhost`, signed by the CA the client trusts, and valid today.
- **Server C**: the CA signed it, but only for 2024: it has expired.
- **Server D**: the server offers only TLS 1.0 and 1.1, which the library refuses today; the client stops
  before any certificate is checked.
- **Server E**: signed by a CA that is not in `ca.pem`; anybody can make such a certificate.
- The client tells the server why it leaves, with a short alert message: the servers' window shows it.
- If `test_servers.py` says that server D cannot start on your computer, your OpenSSL cannot even offer
  TLS 1.0 any more: that is the same lesson.

Step 5, the careless client accepts four servers: also the wrong name, the expired one and the unknown
CA. Only server D is still refused (the TLS version is not a check of the certificate):

```
server A   accepted, TLSv1.3
server B   accepted, TLSv1.3
server C   accepted, TLSv1.3
server D   handshake failed: TLSV1_ALERT_PROTOCOL_VERSION
server E   accepted, TLSv1.3
```

Step 6, `python3 careless_app.py` with `CHECK = False`:

```
connected over TLSv1.3, the answer: welcome, alice
```

The attacker's window:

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

With `CHECK = True`: `certificate rejected: self-signed certificate`, and the attacker's window says
`the client refused my certificate`.

- The connection was encrypted, but with the attacker: he had one TLS connection with the app and another
  with the server, and read everything in between. Encryption without checking the certificate protects
  against nobody on the path.

</details>

## Run

```
python3 test_servers.py
python3 check_servers.py
python3 attacker_relay.py
python3 careless_app.py
```

If Ctrl+C does not stop a program on Windows, close its terminal window.

About 15 minutes. Python 3.8 or newer, only the standard library (`ssl`, `socket`). Works offline.
