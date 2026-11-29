# Task 5: check four CSRs

![Bob sends bob.csr (bob.example, Bob's key, signed by Bob's key). On the way it becomes bob-changed.csr (bad.example, Bob's key, Bob's old signature). The attacker sends attacker.csr (bob.example, the attacker's key, signed by the attacker's key). You, the CA: is the signature valid?](figure.svg)

You play the CA. Check the signatures of four certificate signing requests (CSRs) and see what a valid one proves:

- `carol.csr`: a new customer, Carol; you make it in step 1;
- `bob.csr`: Bob's request for `bob.example`;
- `bob-changed.csr`: the same request, changed by the attacker on the way (`bob.example` became `bad.example`);
- `attacker.csr`: the attacker's own request for `bob.example`, with the attacker's key.

## The library calls you need

For Bob's request, for example:

```python
from cryptography import x509
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID

key = ec.generate_private_key(ec.SECP256R1())     # a new private key (elliptic curve P-256)
builder = x509.CertificateSigningRequestBuilder() # an empty CSR; every call returns a new builder
builder = builder.subject_name(x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "bob.example")]))
                                                  # the name CN=bob.example
builder = builder.add_extension(x509.SubjectAlternativeName([x509.DNSName("bob.example")]), critical=False)
                                                  # the DNS names the request asks for
csr = builder.sign(key, hashes.SHA256())          # the CSR, signed with key (its public half goes inside)
csr.subject.rfc4514_string()                      # "CN=bob.example"
san = csr.extensions.get_extension_for_class(x509.SubjectAlternativeName).value
san.get_values_for_type(x509.DNSName)             # ['bob.example']: the DNS names, a list
csr.is_signature_valid                            # True if the signature verifies with the key inside the same CSR
x509.SubjectKeyIdentifier.from_public_key(csr.public_key()).digest.hex()
                                                  # "86e4df0f...": a short ID of the key in the CSR
                                                  # (the SHA-1 of the key), in hex
```

## Steps

In `check_csrs.py`, replace the `None`s. Saving Carol's CSR as `carol.csr`, loading the four CSRs into `csrs` (Carol's first), the loops and the printing are ready.

1. `carol_key`, `carol_csr`: Carol's new key and her CSR for `carol.example`.
2. `subject`, `dns_names`: the subject (as text) and the DNS names of `csrs[k]`.
3. `valid`: is the signature on `csrs[k]` valid?
4. `bob_id`, `attacker_id`: the key ID of the key in `bob.csr` (`csrs[1]`) and in `attacker.csr` (`csrs[3]`).
5. The attacker's CSR is valid and asks for Bob's name. What does a valid CSR prove, and what must the CA still check?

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

key in bob.csr:      86e4df0ff8dca9b1cfd49b0a74a9c6b817c2b44d
key in attacker.csr: f6948d252971fc297e2c5e744a271f6255594d9c
```

- The changed request fails: any change breaks the signature.
- The attacker's request for Bob's name is valid, only with another key.
- A CSR proves that the sender holds the private key, not that the name is theirs: the CA must check the name (DV, OV or EV) before it issues anything.

`openssl req -in carol.csr -noout -text -verify` shows Carol's CSR.

</details>

## Run

With cryptography 41 or newer:

```
pip install cryptography
python3 check_csrs.py
```
