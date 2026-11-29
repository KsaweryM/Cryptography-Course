# Task 2: which certificate does Alice accept?

![Alice with the public key of Trusty CA and the address she typed, bob.example. Four certificates arrive over the network. Certificate 1: name bob.example, key 2fa8b9a6..., signed by Trusty CA. Certificate 2: name bob.example, the attacker's key 456918eb..., the signature of certificate 1. Certificate 3: name bob.example, the attacker's key, signed by the attacker. Certificate 4: name attacker.example, the attacker's key, signed by Trusty CA. Under every certificate: signature fits? name fits? accepted?](figure.svg)

Alice typed `bob.example` and has the public key of Trusty CA. Four certificates arrive over the network, where the attacker sits; each one is just the bytes `name=...;key=...` and a signature. Play Alice: check each certificate by the signature of Trusty CA and by the name.

## Steps

Open `alice_checks.py` next to this README. You fill in the three `None`s inside the loop; everything else is ready.

**Step 1. Read what is ready.** The starter reads the key of Trusty CA from a PEM file with the library `cryptography`:

```python
from cryptography.hazmat.primitives import serialization

with open("trusty_ca_public.pem", "rb") as f:                  # "rb": read the file as bytes
    ca_public = serialization.load_pem_public_key(f.read())    # PEM text -> a public key object
```

`ca_public` is now a key object: it holds the key and has methods (functions) such as `verify`. The starter also reads the four certificates: `certs[k]` (the signed bytes), `signatures[k]` and `names[k]`, for `k` from 0 to 3.

**Step 2. The signature check: `sig_ok`.** A public key checks a signature with its method `verify`. It gets the signature first, then the signed bytes:

```python
ca_public.verify(signatures[k], certs[k])
```

`verify` returns nothing. If the signature does not fit, it raises the error `InvalidSignature` (imported at the top of the file). You catch the error with `try` / `except`:

```python
try:
    ca_public.verify(signatures[k], certs[k])   # if this raises InvalidSignature ...
    sig_ok = True                               # ... this line is skipped
except InvalidSignature:
    sig_ok = False                              # ... and Python jumps here
```

Run the program: certificate 1 should say `True`.

**Step 3. The name check: `name_ok`.** `True` if `names[k]` is equal to `typed`, the name Alice typed (`==` works on text in Python).

**Step 4. `accepts`.** Alice accepts only if both checks pass: `sig_ok and name_ok`.

**Step 5. Think.** Which certificates does Alice accept? For each one she rejects, which check stops it, and why?

<details>
<summary>Check your answer</summary>

```
certificate 1  name: bob.example  key: 2fa8b9a6...
   signature of Trusty CA fits: True
   name is the one she typed:   True
   Alice accepts:               True
certificate 2  name: bob.example  key: 456918eb...
   signature of Trusty CA fits: False
   name is the one she typed:   True
   Alice accepts:               False
certificate 3  name: bob.example  key: 456918eb...
   signature of Trusty CA fits: False
   name is the one she typed:   True
   Alice accepts:               False
certificate 4  name: attacker.example  key: 456918eb...
   signature of Trusty CA fits: True
   name is the one she typed:   False
   Alice accepts:               False
```

- Certificate 2: the attacker put their key into Bob's certificate and kept the signature. The signed bytes changed, so the signature no longer fits.
- Certificate 3: the attacker signed it themselves. Alice checks with the key of Trusty CA, never with a key from the certificate, so it fails.
- Certificate 4 is the trap: a real certificate from Trusty CA, but for `attacker.example`. Only the name check stops it.

</details>

## Run

```
pip install cryptography
python3 alice_checks.py
```

Python 3 and the library `cryptography` (version 41 or newer).
