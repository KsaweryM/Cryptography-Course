# Task 4: check a CRL

![Trusty Issuing CA 1 issued bob.pem (bob.example, serial 0x1001) and carol.pem (carol.example, serial 0x1002). Three lists: crl.pem, valid 15 Nov 2026 to 31 Dec 2027, revokes 0FFE (superseded) and 1002 (keyCompromise), signed by Trusty Issuing CA 1; old_crl.pem, valid 1 Oct to 8 Oct 2026, revokes 0FFE, signed by Trusty Issuing CA 1; fake_crl.pem, valid 15 Nov 2026 to 31 Dec 2027, revokes 0FFE, signed with a key, but whose? For each list: 1 is the signature the CA's, 2 is it still fresh, then 3 look up Bob's and Carol's serial numbers.](figure.svg)

Carol's private key leaked, so on 10 November 2026 her CA, Trusty Issuing CA 1, revoked her certificate; Bob's certificate is fine. Three Certificate Revocation Lists (CRLs) say they come from this CA: the current one, an old one from October and one made by the attacker. Use only a list that the CA signed and that is still fresh, and find out whose certificate is revoked.

## The library calls you need

```python
from cryptography import x509

crl = x509.load_pem_x509_crl(data)          # the CRL in the bytes of a PEM file (ready in the file)
crl.is_signature_valid(ca.public_key())     # True if the list was signed with the CA's private key, else False
crl.next_update                             # 2027-12-31 00:00:00 (UTC): Next Update; after it the list is too old

entry = crl.get_revoked_certificate_by_serial_number(cert.serial_number)
                                            # the entry of this serial number, or None if it is not in the list
entry.revocation_date                       # 2026-11-10 09:30:00 (UTC): when it was revoked
entry.extensions.get_extension_for_class(x509.CRLReason).value.reason.name
                                            # "key_compromise": the reason
```

`now`, the time now in UTC, is ready in the file; compare it with `<`. `x is None` asks whether `x` is `None`.

## Steps

In `check_crl.py`, replace the `None`s. Loading the CA, the two certificates and the lists, the loops and the printing are ready.

1. `signature_ok`: did the CA (`ca`) sign this list?
2. `fresh`: is `now` before the list's Next Update?

   Run the file: only a list that passes both checks is used.
3. `entry`: the entry of the certificate's serial number in the list. `revoked`: `True` if there is an entry, `False` if `entry` is `None`.
4. Only when `revoked` is `True`: `date`, the date of the revocation, and `reason`, its reason.

<details>
<summary>Check your answer</summary>

```
crl.pem       list OK (next update 2027-12-31)
    bob.example    serial 0x1001  not revoked
    carol.example  serial 0x1002  REVOKED on 2026-11-10 09:30:00, reason: key_compromise
old_crl.pem   REJECT the list: too old (next update was 2026-10-08)
fake_crl.pem  REJECT the list: bad signature
```

- The good list says that Bob is fine and Carol is revoked.
- Without steps 1 and 2, the old list and the fake list would both say that Carol is fine: neither lists her serial number. The old one is from before the revocation; the attacker simply left her out of the fake one.
- Real lists live a few days (the list of Google's CA WE1: about 10 days). `crl.pem` lasts until the end of 2027 only so that this task works during the whole course.

</details>

## Run

With cryptography 41 or newer; works offline:

```
pip install cryptography
python3 check_crl.py
```
