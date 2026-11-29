# Task 1: six servers, one name

![Alice's program connect.py asks for bob.example, with a trust store that holds only Trusty Root CA. Six servers on 127.0.0.1: good sends bob.example and Trusty Issuing CA 1; expired sends bob.example with notAfter 1 Oct 2026 and the intermediate; wrong_name sends carol.example and the intermediate; unknown_ca sends bob.example issued by Attacker Root CA; self_signed sends bob.example issued by itself; no_intermediate sends bob.example without the intermediate. For each server: OK, or why not?](figure.svg)

Six servers on your own computer all say they are `bob.example`, and each one sends a different certificate. Connect to each one, as Alice's browser would, with a trust store that holds only the Trusty Root CA, and see which server Python accepts and why it rejects the others.

## Functions in `servers.py`

```python
servers = start_servers()   # starts the six servers in the background on 127.0.0.1;
                            # returns [("good", 40123), ("expired", 40124), ...]: (name, port)
ROOT_CA                     # "…/certs/root.pem": the file with the Trusty Root CA, our trust store
```

## The library calls you need

```python
import ssl

context = ssl.create_default_context(cafile=ROOT_CA)
                            # a TLS client that trusts only the certificates in this file
tls = context.wrap_socket(sock, server_hostname="bob.example")
                            # starts TLS on the TCP connection sock; checks that the chain leads to
                            # a root in the trust store, that the dates are fine and that the
                            # certificate is for bob.example; returns the TLS connection
tls.version()               # "TLSv1.3": the TLS version of the connection
tls.close()                 # ends the connection
```

If the certificate is rejected, `wrap_socket` does not return: it raises the exception `ssl.SSLCertVerificationError`, and its field `verify_message` says why:

```python
try:
    tls = context.wrap_socket(sock, server_hostname="bob.example")
    ...                                   # accepted
except ssl.SSLCertVerificationError as e:
    print(e.verify_message)               # rejected, e.g. "certificate has expired"
```

## Steps

In `connect.py`, replace the `None`s. Starting the servers, the TCP connection `sock` to each one, closing it and printing are ready.

1. `context`: a client context with the trust store `ROOT_CA`.
2. `result` for an accepted server: `"OK, "` and the TLS version, e.g. `"OK, TLSv1.3"`. Close `tls`.
3. `result` for a rejected server: `"REJECTED: "` and `e.verify_message`. Use `try`/`except` as above.

<details>
<summary>Check your answer</summary>

```
good             OK, TLSv1.3
expired          REJECTED: certificate has expired
wrong_name       REJECTED: Hostname mismatch, certificate is not valid for 'bob.example'.
unknown_ca       REJECTED: unable to get local issuer certificate
self_signed      REJECTED: self-signed certificate
no_intermediate  REJECTED: unable to get local issuer certificate
```

- One server is accepted, five are rejected, each for a different mistake.
- `unknown_ca` and `no_intermediate` give the same message: in both cases Python could not find a path to a root in the trust store. In the first there is no such path; in the second the server forgot to send the intermediate.
- The time now and the trust store are inputs too: the same `good` server is rejected after its `notAfter`, or by a client whose trust store does not hold the Trusty Root CA.

</details>

The certificates come from the Trusty CA, a private test CA, so they live two years (to 2028) and the task works during the whole course. A public certificate issued today may live at most 200 days (Lecture 10).

## Run

Python 3, standard library only; works offline:

```
python3 connect.py
```
