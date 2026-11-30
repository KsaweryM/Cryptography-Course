# Task 5: log in with a certificate

![Three clients connect to Bob's server bob.example: Alice with a certificate CN = Alice issued by Bob Staff CA; Alice with no certificate; the attacker with a certificate CN = Alice issued by "Alice", made by the attacker. For clients, the server trusts only Bob Staff CA. What does the server say to each? Steps: 1 trust the server's root, 2 load your certificate and key, 3 connect and read the answer.](figure.svg)

Bob's server `bob.example` has no passwords: it uses mutual TLS. During the handshake it asks the client for a certificate and lets in only clients whose certificate was issued by Bob Staff CA, Bob's private CA for his staff. Log in three times: as Alice with her certificate, without a certificate, and as the attacker, whose self-made certificate also says `CN = Alice`.

## Functions in `server.py`

```python
port = start_server()     # starts Bob's server in the background on 127.0.0.1 and returns its port;
                          # the server greets the client by the name in its certificate:
                          # "hello, Alice: you are logged in"
```

## The library calls you need

As in Task 1, plus one call for the client's own certificate:

```python
context = ssl.create_default_context(cafile="certs/server_root.pem")
                          # a TLS client that trusts only this root (for the SERVER's certificate)
context.load_cert_chain("certs/alice.pem", "certs/alice.key")
                          # the client's own certificate and private key, sent when the server asks
sock = socket.create_connection(("127.0.0.1", port))   # a TCP connection
tls = context.wrap_socket(sock, server_hostname="bob.example")   # TLS on it, as in Task 1
tls.recv(100)             # b"hello, Alice: you are logged in": at most 100 bytes from the server
tls.recv(100).decode()    # the same as text
```

If the server rejects the client, `wrap_socket` or `recv` raises `ssl.SSLError`; its field `reason` says why. In TLS 1.3 the client sends its certificate at the end of the handshake, so `wrap_socket` may succeed and the rejection arrives only when you read: put both calls inside the same `try`.

```python
try:
    tls = context.wrap_socket(sock, server_hostname="bob.example")
    answer = tls.recv(100).decode()
    tls.close()
except ssl.SSLError as e:
    answer = "rejected: " + e.reason
```

## Steps

In `client.py`, replace the `None`s. Starting the server, the loop over the three clients and the printing are ready.

1. `context`: a client context that trusts `certs/server_root.pem`, the root of Bob's server.
2. If `cert_file` is not `None`: give the context our certificate `cert_file` and key `key_file`.
3. `answer`: connect for the name `bob.example` and read the server's answer as text, or `"rejected: "` and the reason.

<details>
<summary>Check your answer</summary>

```
Alice           hello, Alice: you are logged in
no certificate  rejected: TLSV13_ALERT_CERTIFICATE_REQUIRED
attacker        rejected: TLSV1_ALERT_UNKNOWN_CA
```

- Alice is let in; the other two are rejected, for two different reasons.
- Without a certificate the server sends the alert `certificate_required`.
- The attacker's certificate says `CN = Alice` too, but the server checks who issued it before it reads the name: the issuer is not Bob Staff CA, so the server answers with the alert `unknown_ca`.

</details>

## Run

Python 3, standard library only; works offline:

```
python3 client.py
```
