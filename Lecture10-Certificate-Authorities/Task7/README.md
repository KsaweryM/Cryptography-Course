# Task 7: OCSP and soft-fail

![Alice's program ocsp_check.py and the OCSP responder of Trusty Issuing CA 1. Four questions: about bob.example serial 0x1001, about carol.example serial 0x1002, again about carol.example, but the attacker drops the request, and once more about carol.example, but the attacker answers with an answer recorded on 5 Nov: good, signed by the CA, This Update 5 Nov 2026, Next Update 12 Nov 2026. 1 the request goes out as DER bytes, 2 is the answer signed by the CA, 3 is it still fresh, 4 good, revoked or no answer, 5 decide with soft-fail and with hard-fail: accept or reject?](figure.svg)

Ask the OCSP responder of Trusty Issuing CA 1 about Bob's certificate and about Carol's, which was revoked on 10 November 2026. In the third case the attacker, who has Carol's stolen key, drops your question; in the fourth the attacker sends back an old answer recorded on 5 November, before the revocation. Check each answer, then decide like a browser: with soft-fail (no answer: accept) and with hard-fail (no answer: reject).

## Functions in `responder.py`

```python
responder = Responder()                 # the OCSP responder of the CA, inside your program (no network)
answer = responder.ask(request_bytes)   # takes the bytes of an OCSP request,
                                        # returns the bytes of a signed OCSP answer
responder.attacker = "blocks"           # the attacker drops the request: ask raises ConnectionError
responder.attacker = "replays"          # the attacker sends back the answer recorded on 5 November
```

Sending the request and reading the answer are ready in `ocsp_check.py`.

## The library calls you need

```python
from cryptography.x509 import ocsp

request = ocsp.OCSPRequestBuilder().add_certificate(cert, ca, hashes.SHA1()).build()
                                        # a request about cert, issued by ca; OCSP names a certificate by
                                        # a SHA-1 hash of its issuer, not for security
request.public_bytes(serialization.Encoding.DER)   # the request as bytes, 69 of them

response.signature                      # the signature on the answer
response.tbs_response_bytes             # the signed part of the answer
response.signature_hash_algorithm       # SHA256()
response.next_update                    # Next Update (UTC): after it the answer is too old
response.certificate_status.name        # "GOOD", "REVOKED" or "UNKNOWN"
```

To check the signature, verify it with the CA's public key, as in Lecture 8; `verify` returns nothing if the signature is right and raises `InvalidSignature` if not:

```python
try:
    ca.public_key().verify(response.signature, response.tbs_response_bytes,
                           ec.ECDSA(response.signature_hash_algorithm))
    signature_ok = True
except InvalidSignature:
    signature_ok = False
```

## Steps

In `ocsp_check.py`, replace the `None`s. Loading the certificates, sending the request, reading the answer `response` (or `None` when none comes) and printing are ready.

1. `request_bytes`: the request about `cert`, as DER bytes.
2. `signature_ok`: did the CA sign `response`? Only when `response` is not `None`.
3. `fresh`: is `now` before the answer's Next Update? Only when `response` is not `None`.
4. `status`: `"GOOD"`, `"REVOKED"` or `"UNKNOWN"` from an answer that is signed and fresh; `"no answer"` when `response` is `None`, not signed by the CA or too old. An old answer is no answer, exactly like an old CRL in Task 4.
5. `soft` and `hard`: `"accept"` or `"reject"`. `"GOOD"` is accepted and `"REVOKED"` or `"UNKNOWN"` rejected by both; `"no answer"` is accepted by soft-fail and rejected by hard-fail.

<details>
<summary>Check your answer</summary>

```
bob.example                                    answer: GOOD      soft-fail: accept  hard-fail: accept
carol.example                                  answer: REVOKED   soft-fail: reject  hard-fail: reject
carol.example  attacker blocks OCSP            answer: no answer soft-fail: accept  hard-fail: reject
carol.example  attacker replays an old answer  answer: no answer soft-fail: accept  hard-fail: reject
```

- With soft-fail, one dropped question turns a revoked certificate into an accepted one; and the attacker, who has Carol's key, is exactly the one who can drop it.
- The old answer really is signed by the CA, so step 2 lets it through; only step 3 stops it. Without step 3 the last line says `answer: GOOD`, and even hard-fail accepts.
- The request is 69 bytes; the answer about 263 bytes for `GOOD` and about 288 for `REVOKED` (an ECDSA signature is 70 to 72 bytes, so the size changes a little from run to run).

</details>

## Run

With cryptography 41 or newer; works offline:

```
pip install cryptography
python3 ocsp_check.py
```
