# Task 7: OCSP and soft-fail

![Alice's program ocsp_check.py and the OCSP responder of Trusty Issuing CA 1. Four questions: about bob.example serial 0x1001, about carol.example serial 0x1002, again about carol.example, but the attacker drops the request, and once more about carol.example, but the attacker answers with an answer recorded on 5 Nov: good, signed by the CA, This Update 5 Nov 2026, Next Update 12 Nov 2026. 1 the request goes out as DER bytes, 2 is the answer signed by the CA, 3 is it still fresh, 4 the status: good, revoked, unknown, no answer, bad signature or too old, 5 decide with soft-fail and with hard-fail: accept or reject?](figure.svg)

Ask the OCSP responder of Trusty Issuing CA 1 about Bob's certificate and about Carol's, which was revoked on 10 November 2026. In the third case the attacker, who has Carol's stolen key, drops your question; in the fourth the attacker sends back an old answer recorded on 5 November, before the revocation. Check each answer, then decide like a browser: with soft-fail (no answer: accept) and with hard-fail (no answer: reject).

## Steps

Open `ocsp_check.py` next to this README. You fill in the `None`s; loading the certificates, sending the
request, reading the answer `response` (or `None` when none comes) and printing are ready. Run the file after
every step: it prints what it has and `not done yet` for the rest.

The responder of the CA runs inside your program (no network), in the ready file `responder.py`:

```python
responder = Responder()                 # the OCSP responder of the CA
answer = responder.ask(request_bytes)   # bytes of an OCSP request in, bytes of a signed OCSP answer out
responder.attacker = "blocks"           # the attacker drops the request: ask raises ConnectionError
responder.attacker = "replays"          # the attacker sends back the answer recorded on 5 November
```

The loop sets `responder.attacker` for each of the four cases; you do not change it.

**Step 1. The question: `request_bytes`.** An OCSP request names one certificate (`cert`) and the CA that
issued it (`ca`). OCSP names a certificate by a SHA-1 hash of its issuer; that is a name, not a security check.
The request goes out as DER bytes:

```python
request = ocsp.OCSPRequestBuilder().add_certificate(cert, ca, hashes.SHA1()).build()
request_bytes = request.public_bytes(serialization.Encoding.DER)     # 69 bytes
```

Run the file: the requests go out, and the ready code reads the answers.

![Step 1: four requests go out; the attacker drops the third, and answers the fourth with an old answer.](step1.svg)

**Step 2. Did the CA sign the answer? `signature_ok`.** Only when `response` is not `None`. Verify the
signature on the signed part of the answer with the CA's public key, as in Lecture 8; `verify` returns nothing
if the signature is right and raises `InvalidSignature` if not:

```python
if response is not None:
    try:
        ca.public_key().verify(response.signature, response.tbs_response_bytes,
                               ec.ECDSA(response.signature_hash_algorithm))
        signature_ok = True
    except InvalidSignature:
        signature_ok = False
```

![Step 2: the answers come back; the old one comes from the attacker. Is each one signed by the CA?](step2.svg)

**Step 3. Is the answer still fresh? `fresh`.** Only when `response` is not `None`. `now`, the time now in UTC,
is ready at the top of the file. After its Next Update an answer is too old, as a list in Task 6:

```python
if response is not None:
    fresh = now < response.next_update
```

![Step 3: the old answer says good and is signed by the CA, but its Next Update is 12 November 2026.](step3.svg)

**Step 4. What the answer says: `status`.** Only a signed, fresh answer counts; otherwise say why there is
none:

```python
if response is None:
    status = "no answer"
elif not signature_ok:
    status = "bad signature"
elif not fresh:
    status = "too old"
else:
    status = response.certificate_status.name     # "GOOD", "REVOKED" or "UNKNOWN"
```

Run the file: one status for each case.

![Step 4: the status of each answer.](step4.svg)

**Step 5. Decide like a browser: `soft` and `hard`.** `"GOOD"` is accepted and `"REVOKED"` or `"UNKNOWN"`
rejected by both. Every other status means that there is no usable answer: soft-fail accepts, hard-fail rejects.

```python
if status == "GOOD":
    soft = "accept"
    hard = "accept"
elif status == "REVOKED" or status == "UNKNOWN":
    soft = "reject"
    hard = "reject"
else:
    soft = "accept"
    hard = "reject"
```

![Step 5: soft-fail and hard-fail, accept or reject?](step5.svg)

<details>
<summary>Check your answer</summary>

```
bob.example                                    answer: GOOD          soft-fail: accept  hard-fail: accept
carol.example                                  answer: REVOKED       soft-fail: reject  hard-fail: reject
carol.example  attacker blocks OCSP            answer: no answer     soft-fail: accept  hard-fail: reject
carol.example  attacker replays an old answer  answer: too old       soft-fail: accept  hard-fail: reject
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
