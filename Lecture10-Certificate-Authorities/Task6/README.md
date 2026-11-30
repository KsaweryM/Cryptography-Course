# Task 6: check a CRL

![Trusty Issuing CA 1 issued bob.pem (bob.example, serial 0x1001) and carol.pem (carol.example, serial 0x1002). Three lists: crl.pem, valid 15 Nov 2026 to 31 Dec 2027, revokes 0FFE (superseded) and 1002 (keyCompromise), signed by Trusty Issuing CA 1; old_crl.pem, valid 1 Oct to 8 Oct 2026, revokes 0FFE, signed by Trusty Issuing CA 1; fake_crl.pem, valid 15 Nov 2026 to 31 Dec 2027, revokes 0FFE, signed with a key, but whose? For each list: step 2 is the signature the CA's, step 3 is it still fresh, then step 4 look up Bob's and Carol's serial numbers.](figure.svg)

Carol's private key leaked, so on 10 November 2026 her CA, Trusty Issuing CA 1, revoked her certificate; Bob's certificate is fine. Three Certificate Revocation Lists (CRLs) say they come from this CA: the current one, an old one from October and one made by the attacker. Use only a list that the CA signed and that is still fresh, and find out whose certificate is revoked.

## Steps

Open `check_crl.py` next to this README. You fill in the `None`s; loading the CA, the two certificates and the
lists, the loops and the printing are ready. Run the file after every step: it prints what it has and
`not done yet` for the rest.

**Step 1. Read a list and a certificate.** Before the code, look at the files with the tool of Task 1 (`crl`
prints a CRL, as `x509` prints a certificate):

```
python3 ../simpleSSL/simpleSSL.py crl -in files/crl.pem
python3 ../simpleSSL/simpleSSL.py x509 -in files/carol.pem -subject -serial
```

```
Certificate Revocation List (CRL):
        Version 2 (0x1)
        Signature Algorithm: ecdsa-with-SHA256
        Issuer: O = Trusty CA, CN = Trusty Issuing CA 1
        Last Update: Nov 15 00:00:00 2026 GMT
        Next Update: Dec 31 00:00:00 2027 GMT
        ...
Revoked Certificates:
    Serial Number: 0FFE
        Revocation Date: Sep  2 00:00:00 2026 GMT
        ...
    Serial Number: 1002
        Revocation Date: Nov 10 09:30:00 2026 GMT
        CRL entry extensions:
            X509v3 CRL Reason Code: 
                Key Compromise
    Signature Algorithm: ecdsa-with-SHA256
    Signature Value:
        30:45:02:20:08:e4:a5:c7:...
```

Find who signed the list (`Issuer`), until when it may be used (`Next Update`), and whether Carol's serial
number is in it. Then read `files/old_crl.pem` the same way: is Carol's serial number there? Reading is not
enough, though: anybody can write a file like this. The program checks what the eye cannot: the signature.

**Step 2. Did the CA sign the list? `signature_ok`.** `crl` is the list read from the file and `ca` the
certificate of Trusty Issuing CA 1. The list checks its signature itself, with the public key you give it:

```python
signature_ok = crl.is_signature_valid(ca.public_key())   # True if the CA's private key signed it, else False
```

**Step 3. Is the list still fresh? `fresh`.** `now`, the time now in UTC, is ready at the top of the file.
After its Next Update a list is too old to be used:

```python
fresh = now < crl.next_update
```

Run the file: each list is either used (`list OK`) or rejected, with the reason.

**Step 4. Is the certificate in the list? `entry` and `revoked`.** Look for the certificate's serial number
in the list. You get its entry, or `None` if the number is not there:

```python
entry = crl.get_revoked_certificate_by_serial_number(cert.serial_number)
revoked = entry is not None                              # True if there is an entry
```

Run the file: for the list that passed, who is revoked?

**Step 5. When and why: `date` and `reason`.** Only when `revoked` is `True`, read the entry:

```python
if revoked:
    date = entry.revocation_date                         # 2026-11-10 09:30:00 (UTC)
    reason = entry.extensions.get_extension_for_class(x509.CRLReason).value.reason.name   # "key_compromise"
```

<details>
<summary>Check your answer</summary>

Step 1: `crl.pem` is from Trusty Issuing CA 1, may be used until 31 December 2027 and lists `1002`,
Carol's serial number (`serial=1002`), revoked on 10 November 2026 for Key Compromise. `old_crl.pem` ended on
8 October 2026 and does not list Carol: it is from before her key leaked.

```
crl.pem       list OK (next update 2027-12-31)
    bob.example    serial 0x1001  not revoked
    carol.example  serial 0x1002  REVOKED on 2026-11-10 09:30:00, reason: key_compromise
old_crl.pem   REJECT the list: too old (next update was 2026-10-08)
fake_crl.pem  REJECT the list: bad signature
```

- The good list says that Bob is fine and Carol is revoked.
- Without steps 2 and 3, the old list and the fake list would both say that Carol is fine: neither lists her serial number. The old one is from before the revocation; the attacker simply left her out of the fake one.
- Real lists live a few days (the list of Google's CA WE1: about 10 days). `crl.pem` lasts until the end of 2027 only so that this task works during the whole course.

</details>

## Run

With cryptography 41 or newer; works offline:

```
pip install cryptography
python3 check_crl.py
```
