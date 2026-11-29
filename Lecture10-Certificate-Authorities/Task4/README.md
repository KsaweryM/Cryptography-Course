# Task 4: check four CSRs

![Bob sends bob.csr (bob.example, Bob's key, signed by Bob's key). On the way it becomes bob-changed.csr (bad.example, Bob's key, Bob's old signature). The attacker sends attacker.csr (bob.example, the attacker's key, signed by the attacker's key). You, the CA: is the signature valid?](figure.svg)

You play the CA. Check the signatures of four certificate signing requests (CSRs) and see what a valid one proves:

- `carol.csr`: a new customer, Carol; you make it in step 2;
- `bob.csr`: Bob's request for `bob.example`;
- `bob-changed.csr`: the same request, changed by the attacker on the way (`bob.example` became `bad.example`);
- `attacker.csr`: the attacker's own request for `bob.example`, with the attacker's key.

## Steps

Open `check_csrs.py` next to this README. You fill in the `None`s; everything else is ready. Run the file after every step.

**Step 1. Read what is ready.** The starter loads the CSR files and prints what each one asks for:

```python
csrs.append(x509.load_pem_x509_csr(f.read()))    # the bytes of a PEM file -> a CSR object
```

Run the file: you see the name of each CSR, e.g. `bob.csr : CN=bob.example ['bob.example']`, then `not done yet` for the steps below.

**Step 2. Carol's CSR: `carol_key` and `carol_csr`.** Carol makes her key pair (as in Task 3) and a CSR for `carol.example`. A CSR is built like a certificate, but it has only the name and the key, and Carol signs it herself:

```python
carol_key = ec.generate_private_key(ec.SECP256R1())
builder = x509.CertificateSigningRequestBuilder()                     # an empty CSR
builder = builder.subject_name(x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "carol.example")]))
builder = builder.add_extension(x509.SubjectAlternativeName([x509.DNSName("carol.example")]), critical=False)
carol_csr = builder.sign(carol_key, hashes.SHA256())                  # Carol signs; her public key goes inside
```

Run the file: `carol.csr : CN=carol.example ['carol.example']`. The file `carol.csr` is saved next to the others.

**Step 3. Is the signature valid: `valid`.** A CSR checks its own signature with the public key inside it, in one property (no brackets: it is a value, not a call):

```python
valid = csrs[k].is_signature_valid
```

Run the file. Which CSR fails?

**Step 4. The same key: `same_key`.** The file prints the first bytes of the public key in `bob.csr` and in `attacker.csr`. Are the two keys the same? Compare the two key objects with `==`:

```python
same_key = csrs[1].public_key() == csrs[3].public_key()
```

**Step 5. Think.** The attacker's CSR has a valid signature and asks for Bob's name. What does a valid CSR prove, and what must the CA still check before it issues a certificate?

<details>
<summary>Check your answer</summary>

```
carol.csr : CN=carol.example ['carol.example']
bob.csr : CN=bob.example ['bob.example']
bob-changed.csr : CN=bad.example ['bad.example']
attacker.csr : CN=bob.example ['bob.example']

carol.csr signature valid: True
bob.csr signature valid: True
bob-changed.csr signature valid: False
attacker.csr signature valid: True

key in bob.csr:      048f75c67b428d7a ...
key in attacker.csr: 04d68b5e2671558e ...
the same key: False
```

- The changed request fails: any change on the way breaks the signature.
- The attacker's request for Bob's name is valid, only with another key: the attacker signed it with their own private key.
- A CSR proves that the sender holds the private key of the key inside, not that the name is theirs. The CA must check the name (step 3 of the life of a certificate: DV, OV or EV) before it issues anything.

*Optional*, in a terminal: `openssl req -in carol.csr -noout -text -verify` shows Carol's CSR and checks its signature.

</details>

## Run

With cryptography 41 or newer, in a terminal opened in this folder:

```
pip install cryptography
python3 check_csrs.py
```
