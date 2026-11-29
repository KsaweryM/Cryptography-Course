# Task 2: check a chain in Python

![Three certificate cards from left to right, all three in the one file coventry-chain.pem: the root (GTS Root R4, issued by itself, valid 2016-06-22 to 2036-06-22, EC P-384), the intermediate (WE1 of Google, issued by GTS Root R4, valid 2023-12-13 to 2029-02-20, EC P-256) and the website (www.coventry.ac.uk, issued by WE1, valid 2026-10-13 to 2027-01-11, EC P-256). Arrows with question marks: did the certificate above sign the next one?](figure.svg)

`coventry-chain.pem` holds the whole chain of www.coventry.ac.uk in one PEM file (Lecture 9): the website's certificate, WE1 and the root GTS Root R4. Read it in Python and check, link by link, that the names and the signatures fit together.

Two more files are ready for step 5: `github-chain.pem`, the real chain of github.com (saved on 29 November 2026), and `fake-chain.pem`, a chain the attacker made.

## Steps

Open `follow_chain.py` next to this README. You fill in the four `None`s; everything else is ready.

**Step 1. Read what is ready.** The starter reads the file and turns it into a list of certificates with the library `cryptography`:

```python
with open(filename, "rb") as f:                          # "rb": read the file as bytes
    chain = x509.load_pem_x509_certificates(f.read())    # every PEM block -> one certificate object
```

`chain[0]` is the website's certificate, `chain[1]` the intermediate, `chain[-1]` (the last one) the root. Run the program: it prints the three certificates with their subject, issuer and dates, then `not done yet` for the steps below.

**Step 2. Do the names fit: `names_fit`.** A certificate names its issuer; the next certificate up must have that name as its subject. Compare the two names with `==`, as you compared names in Lecture 9:

```python
names_fit = chain[i].issuer == chain[i + 1].subject
```

Run the program: `issuer of 0 == subject of 1 : True`, and the same for 1 and 2.

**Step 3. Did the one above sign it: `signed`.** The library checks a link in one call. It is written on the child, with the parent in brackets:

```python
chain[i].verify_directly_issued_by(chain[i + 1])    # child.verify_directly_issued_by(parent)
```

It checks the issuer name and the signature on the child with the public key of the parent. It returns nothing; if something does not fit, it raises an error (`ValueError` for the names, `InvalidSignature` for the signature). Catch both, as in Lecture 9:

```python
try:
    chain[i].verify_directly_issued_by(chain[i + 1])
    signed = True
except (ValueError, InvalidSignature):
    signed = False
```

Run the program: `1 signed 0 : True` and `2 signed 1 : True`.

![The parent chain[1] (WE1, with WE1's public key) checks the signature of the child chain[0] (www.coventry.ac.uk, signed with WE1's private key): chain[0].verify_directly_issued_by(chain[1]).](verify.svg)

**Step 4. Two more links: `root_signed_root` and `leaf_signed_inter`.** The same `try` / `except` as in step 3, with other certificates:

- `root_signed_root`: the child is the root, the parent is the root too (`chain[-1]` and `chain[-1]`).
- `leaf_signed_inter`: the child is the intermediate, the parent is the website's certificate (`chain[1]` and `chain[0]`): the wrong way round.

**Step 5. Two more chains.** At the top of `follow_chain.py` change the line

```python
filename = "coventry-chain.pem"
```

to `filename = "github-chain.pem"` and run the program. Then change it to `filename = "fake-chain.pem"` and run it again.

![The real chain: GTS Root R4 signed WE1, WE1 signed www.coventry.ac.uk. The fake chain: the same names, but the middle "WE1" has the attacker's key; GTS Root R4 never signed it, and it did not sign www.coventry.ac.uk. The names fit, the signatures do not.](fake-chain.svg)

**Step 6. Think.**
- In `fake-chain.pem` all the names fit. Why is the chain still wrong, and which check catches it?
- The root signed itself: why does that prove nothing?

<details>
<summary>Check your answer</summary>

```
3 certificates in coventry-chain.pem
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

- Both links hold: the names match and each certificate is signed by the one above it.
- The website's certificate did not sign the intermediate: a chain works in one direction only, from the root down.

Step 5, `github-chain.pem` (saved on 29 November 2026): another CA, Sectigo, and the same pattern.

```
3 certificates in github-chain.pem
0 subject: CN=github.com
  issuer:  CN=Sectigo Public Server Authentication CA DV E36,O=Sectigo Limited,C=GB
  valid:   2026-10-30 to 2027-01-27
1 subject: CN=Sectigo Public Server Authentication CA DV E36,O=Sectigo Limited,C=GB
  issuer:  CN=Sectigo Public Server Authentication Root E46,O=Sectigo Limited,C=GB
  valid:   2021-03-22 to 2036-03-21
2 subject: CN=Sectigo Public Server Authentication Root E46,O=Sectigo Limited,C=GB
  issuer:  CN=Sectigo Public Server Authentication Root E46,O=Sectigo Limited,C=GB
  valid:   2021-03-22 to 2046-03-21

issuer of 0 == subject of 1 : True
issuer of 1 == subject of 2 : True
1 signed 0 : True
2 signed 1 : True
the root signed itself: True
the leaf signed the intermediate: False
```

Step 5, `fake-chain.pem`:

```
3 certificates in fake-chain.pem
0 subject: CN=www.coventry.ac.uk
  issuer:  CN=WE1,O=Google Trust Services,C=US
  ...
1 subject: CN=WE1,O=Google Trust Services,C=US
  issuer:  CN=GTS Root R4,O=Google Trust Services LLC,C=US
  ...
issuer of 0 == subject of 1 : True
issuer of 1 == subject of 2 : True
1 signed 0 : False
2 signed 1 : False
the root signed itself: True
the leaf signed the intermediate: False
```

- Step 6: the attacker made their own "WE1": the same name, but the attacker's key, signed by the attacker. Names are just text that anybody can write, so `names_fit` is `True` everywhere.
- The signatures give it away: the real certificate of Coventry was signed with the key of the real WE1, not with the attacker's key (`1 signed 0 : False`), and GTS Root R4 never signed the fake WE1 (`2 signed 1 : False`). Only the signature check binds the links together.
- Step 6: anybody can sign their own certificate, so the root's signature proves nothing; the trust in the root comes from the trust store (Task 1).

</details>

## Run

With cryptography 41 or newer, in a terminal opened in this folder:

```
pip install cryptography
python3 follow_chain.py
```
