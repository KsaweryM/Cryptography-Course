# Task 6: are Bob's and Carol's certificates revoked? Three CRLs say they come from Trusty Issuing CA 1:
# trust only a list that the CA signed and that is still fresh. Steps are in README.md. You fill in the None's;
# everything else is ready.
import warnings
from cryptography.utils import CryptographyDeprecationWarning
warnings.filterwarnings("ignore", category=CryptographyDeprecationWarning)   # cryptography 42 and newer warn
#   about the old names of dates (not_valid_after, next_update, ...); this course keeps them for cryptography 41
import datetime
from cryptography import x509
from cryptography.x509.oid import NameOID

now = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)   # the time now, in UTC

# Ready: the CA that issued both certificates and signs the lists, and the two certificates
f = open("files/issuing_ca.pem", "rb")
ca = x509.load_pem_x509_certificate(f.read())
f.close()
certs = []
for name in ["bob.pem", "carol.pem"]:
    f = open("files/" + name, "rb")
    certs.append(x509.load_pem_x509_certificate(f.read()))
    f.close()

lists = ["crl.pem", "old_crl.pem", "fake_crl.pem"]
for k in range(len(lists)):
    # Ready: read the list
    f = open("files/" + lists[k], "rb")
    crl = x509.load_pem_x509_crl(f.read())
    f.close()

    # Step 2: did the CA sign this list? True or False
    signature_ok = None

    # Step 3: is the list still fresh: now before its Next Update? True or False
    fresh = None

    # Ready: print the verdict on the list; use it only if both checks pass
    if signature_ok is None or fresh is None:
        print("%-13s not done yet: steps 2 and 3" % lists[k])
        continue
    if not signature_ok:
        print("%-13s REJECT the list: bad signature" % lists[k])
        continue
    if not fresh:
        print("%-13s REJECT the list: too old (next update was %s)" % (lists[k], crl.next_update.date()))
        continue
    print("%-13s list OK (next update %s)" % (lists[k], crl.next_update.date()))

    for cert in certs:
        # Step 4: the entry of this certificate's serial number in the list (None if there is none),
        #         and revoked: True or False
        entry = None
        revoked = None

        # Step 5: only for a revoked certificate: the date of the revocation and the reason
        date = None
        reason = None

        # Ready: print the answer
        label = "    %-14s serial %#x " % (cert.subject.get_attributes_for_oid(NameOID.COMMON_NAME)[0].value, cert.serial_number)
        if revoked is None:
            print(label, "not done yet: step 4")
        elif not revoked:
            print(label, "not revoked")
        elif date is None or reason is None:
            print(label, "REVOKED, not done yet: step 5")
        else:
            print(label, "REVOKED on", str(date) + ", reason:", reason)
