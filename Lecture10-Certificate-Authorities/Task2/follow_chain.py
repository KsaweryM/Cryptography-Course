# Task 2: follow a real chain of trust.
# The three certificates of www.coventry.ac.uk, saved on 15 November 2026:
#   leaf.pem          the website (sent by the server)
#   intermediate.pem  WE1 of Google Trust Services (sent by the server)
#   root.pem          GTS Root R4 (from the trust store of Ubuntu 24.04)
# The library calls are described in README.md.
from cryptography import x509
from cryptography.exceptions import InvalidSignature

files = ["leaf.pem", "intermediate.pem", "root.pem"]
chain = []
for k in range(len(files)):
    # Ready: read the bytes of the PEM file
    f = open(files[k], "rb")
    data = f.read()
    f.close()

    # TODO 1: the certificate in these bytes
    cert = None

    if cert is not None:
        chain.append(cert)

if len(chain) < len(files):
    print("not done yet: TODO 1 (the other TODOs need the chain)")
else:
    for i in range(len(chain)):
        # TODO 2: the subject and the issuer (as text) and the two dates of certificate i
        subject = None
        issuer = None
        start = None
        end = None

        # Ready: print them
        if subject is None or issuer is None or start is None or end is None:
            print(i, "not done yet: TODO 2")
        else:
            print(i, "subject:", subject)
            print("  issuer: ", issuer)
            print("  valid:  ", start.date(), "to", end.date())
    print()

    for i in range(len(chain) - 1):
        # TODO 3: is the issuer of certificate i the subject of certificate i + 1?
        names_fit = None

        if names_fit is None:
            print("not done yet: TODO 3")
        else:
            print("issuer of", i, "== subject of", i + 1, ":", names_fit)

    for i in range(len(chain) - 1):
        # TODO 4: did certificate i + 1 sign certificate i? True or False, with try/except
        signed = None

        if signed is None:
            print("not done yet: TODO 4")
        else:
            print(i + 1, "signed", i, ":", signed)

    # TODO 5: did the root sign itself? Did the leaf sign the intermediate?
    root_signed_root = None
    leaf_signed_inter = None

    if root_signed_root is None or leaf_signed_inter is None:
        print("not done yet: TODO 5")
    else:
        print("the root signed itself:", root_signed_root)
        print("the leaf signed the intermediate:", leaf_signed_inter)
