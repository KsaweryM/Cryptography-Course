# Task 3: check six chains yourself

![Six chains, leaf first. case1: bob.example signed by Trusty Issuing CA 1. case2: bob.example signed by Trusty Issuing CA 0, valid until 30 Jun 2026. case3: *.bob.example signed by Trusty Issuing CA 1. case4: bob.example signed by attacker.example, signed by Trusty Issuing CA 1. case5: bob.example signed by a second Trusty Issuing CA 1. case6: bob.example for clientAuth only, signed by Trusty Issuing CA 1. The trust store holds Trusty Root CA. Your checks: 1 signatures up to the root, 2 dates of every certificate, 3 the name with the wildcard rule, 4 every issuer is a CA, 5 the leaf is for a server.](figure.svg)

Alice typed `bob.example`, and six servers sent her six chains. In Task 1 Python did all the checks for you; now write the checks 1 to 5 yourself and find the one rule that each chain breaks.

## The library calls you need

```python
from cryptography import x509
from cryptography.exceptions import InvalidSignature
from cryptography.x509.oid import ExtendedKeyUsageOID

chain = x509.load_pem_x509_certificates(data)   # all certificates in a PEM file, as a list (ready in the file)
leaf = chain[0]                                  # the leaf comes first, then the certificate above it, ...

leaf.verify_directly_issued_by(inter)  # checks that the issuer name of leaf is the subject of inter and that
                                       # the signature on leaf verifies with the key of inter; returns nothing
                                       # if all is right, raises ValueError or InvalidSignature if not
leaf.not_valid_before                  # 2026-11-01 00:00:00 (UTC): notBefore
leaf.not_valid_after                   # 2028-11-01 00:00:00 (UTC): notAfter

san = leaf.extensions.get_extension_for_class(x509.SubjectAlternativeName).value
san.get_values_for_type(x509.DNSName)  # ["bob.example"]: the DNS names in the SAN

bc = inter.extensions.get_extension_for_class(x509.BasicConstraints).value
bc.ca                                  # True: CA:TRUE in Basic Constraints

eku = leaf.extensions.get_extension_for_class(x509.ExtendedKeyUsage).value
ExtendedKeyUsageOID.SERVER_AUTH in eku # True if the Extended Key Usage contains serverAuth
```

Every certificate in this task has these three extensions. `now`, the time now in UTC, is ready in the file; compare it with `<=`.

## Steps

In `check_chain.py`, replace the `None`s. Loading the root and the chains and printing the five results are ready; the program prints the first check that fails.

1. `signed_by(child, parent)`: `True` if `parent` signed `child`, `False` if not:

   ```python
   try:
       child.verify_directly_issued_by(parent)
       return True
   except (ValueError, InvalidSignature):   # ValueError: the names differ; InvalidSignature: the signature is wrong
       return False
   ```

   Then `signatures_ok`: `True` if every `chain[i]` is `signed_by` `chain[i + 1]` and the last one, `chain[-1]`, is `signed_by` `root`. Start with `True` and set `False` when one link fails.
2. `dates_ok`: `True` if every certificate `c` of the chain has `c.not_valid_before <= now <= c.not_valid_after`.
3. `name_matches(pattern, name)`: `True` if the names are equal, ignoring case (`.lower()`), or if `pattern` is a wildcard that covers exactly one label in front of the rest:

   | pattern | name | |
   |---|---|---|
   | `bob.example` | `BOB.example` | yes |
   | `*.bob.example` | `www.bob.example` | yes |
   | `*.bob.example` | `bob.example` | no: nothing in place of the star |
   | `*.bob.example` | `a.b.bob.example` | no: two labels |

   Useful: `pattern.startswith("*.")`, `pattern[1:]` (all but the first character: `".bob.example"`), `name.endswith(rest)`, `name[:len(name) - len(rest)]` (what the star stands for), `"." in label`.

   Then `names`: the DNS names in the SAN of the leaf, and `name_ok`: does one of them match `host`?
4. `issuers_are_cas`: `True` if every certificate above the leaf, `chain[1]`, `chain[2]`, ..., has `CA:TRUE`.
5. `for_server`: `True` if the Extended Key Usage of the leaf contains `serverAuth`.

<details>
<summary>Check your answer</summary>

```
           1 signatures 2 dates      3 name       4 CA         5 server     verdict
case1.pem  ok           ok           ok           ok           ok           OK
case2.pem  ok           FAIL         ok           ok           ok           rejected by check 2
case3.pem  ok           ok           FAIL         ok           ok           rejected by check 3
case4.pem  ok           ok           ok           FAIL         ok           rejected by check 4
case5.pem  FAIL         ok           ok           ok           ok           rejected by check 1
case6.pem  ok           ok           ok           ok           FAIL         rejected by check 5
```

- case 2: the leaf is fine, but its intermediate, Trusty Issuing CA 0, ended on 30 June 2026: every certificate on the path must be valid now.
- case 3: `*.bob.example` does not cover the bare name `bob.example`.
- case 4: every signature, date and name is fine. The attacker used a real leaf, `attacker.example` with `CA:FALSE`, as a CA: only check 4 stops the attack.
- case 5: the attacker made their own "Trusty Issuing CA 1" with the right name, but cannot make the root's signature on it.
- case 6: a certificate for a client (`clientAuth` only) on a server.
- Each check catches a chain that passes all the others. OpenSSL agrees (`openssl verify -purpose sslserver -verify_hostname bob.example`): errors 10 (expired), 62 (hostname mismatch), 79 (invalid CA certificate), 7 (signature failure) and 26 (unsuitable purpose).

</details>

The Trusty CA is a private test CA, so its certificates live two years; a public certificate issued today may live at most 200 days (Lecture 10).

## Run

With cryptography 41 or newer; works offline:

```
pip install cryptography
python3 check_chain.py
```
