# Task 2: follow the chain

![Three certificate cards from left to right: root.pem (GTS Root R4, issued by itself, valid 2016-06-22 to 2036-06-22, EC P-384), intermediate.pem (WE1 of Google, issued by GTS Root R4, valid 2023-12-13 to 2029-02-20, EC P-256) and leaf.pem (www.coventry.ac.uk, issued by WE1, valid 2026-10-13 to 2027-01-11, EC P-256). Arrows with question marks: did the certificate above sign the next one?](figure.svg)

`leaf.pem`, `intermediate.pem` and `root.pem` are the chain of www.coventry.ac.uk, saved on 15 November 2026. Check, link by link, that the names and the signatures fit together. In step 6 you can check the chain you saved in Task 1 instead.

## The library calls you need

```python
from cryptography import x509
from cryptography.exceptions import InvalidSignature

leaf = x509.load_pem_x509_certificate(data)   # the certificate in the bytes of a PEM file
leaf.subject.rfc4514_string()      # "CN=www.coventry.ac.uk": the subject name as text
leaf.issuer.rfc4514_string()       # "CN=WE1,O=Google Trust Services,C=US": the issuer name as text
leaf.not_valid_before              # 2026-10-13 02:29:16 (UTC): notBefore
leaf.not_valid_after               # 2027-01-11 ... (UTC): notAfter
leaf.issuer == inter.subject       # True if the two names are the same
leaf.verify_directly_issued_by(inter)
                                   # checks that the issuer name of leaf is the subject of inter
                                   # and that the signature on leaf verifies with the key of inter;
                                   # returns nothing if all is right, raises an exception if not
```

`verify_directly_issued_by` answers with an exception, not with `False`. To get `True` or `False`:

```python
try:
    leaf.verify_directly_issued_by(inter)
    ok = True
except (ValueError, InvalidSignature):   # ValueError: the names differ; InvalidSignature: the signature is wrong
    ok = False
```

## Steps

In `follow_chain.py`, replace the `None`s. Reading the files, the loops over the certificates and over the links, and the printing are ready.

1. `cert`: the certificate in the bytes `data`; the ready code appends it to `chain` (the leaf first).
2. `subject`, `issuer`, `start`, `end`: the names (as text) and the two dates of `chain[i]`.
3. `names_fit`: is the issuer of `chain[i]` the subject of `chain[i + 1]`?
4. `signed`: did `chain[i + 1]` sign `chain[i]`? Use `try`/`except` as above.
5. `root_signed_root`: did the root (`chain[-1]`, the last one) sign itself? `leaf_signed_inter`: did the leaf (`chain[0]`) sign the intermediate (`chain[1]`)?
6. *Optional:* your own chain from Task 1. Put your PEM files next to `follow_chain.py` and change the list `files` at the top, the leaf first, e.g. `files = ["my-leaf.pem", "my-intermediate.pem", "my-root.pem"]`. A chain of four certificates works too.

<details>
<summary>Check your answer</summary>

```
0 subject: CN=www.coventry.ac.uk
  issuer:  CN=WE1,O=Google Trust Services,C=US
  valid:   2026-10-13 to 2027-01-11
1 subject: CN=WE1,O=Google Trust Services,C=US
  issuer:  CN=GTS Root R4,O=Google Trust Services LLC,C=US
  valid:   2023-12-13 to 2029-02-20
2 subject: CN=GTS Root R4,O=Google Trust Services LLC,C=US
  issuer:  CN=GTS Root R4,O=Google Trust Services LLC,C=US
  valid:   2016-06-22 to 2036-06-22

issuer of 0 == subject of 1 : True
issuer of 1 == subject of 2 : True
1 signed 0 : True
2 signed 1 : True
the root signed itself: True
the leaf signed the intermediate: False
```

- Both links hold: the names match and each certificate is signed by the next one.
- The root signs itself; that proves nothing, the trust in it comes from the trust store.
- The leaf did not sign the intermediate: a chain works in one direction only.
- Your own chain (step 6): the same pattern, with other names and perhaps another number of links.

</details>

## Run

With cryptography 41 or newer:

```
pip install cryptography
python3 follow_chain.py
```
