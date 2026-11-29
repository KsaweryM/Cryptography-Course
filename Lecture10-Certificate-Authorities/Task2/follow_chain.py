# Task 2: check a chain of trust in Python.
# coventry-chain.pem holds the three certificates of www.coventry.ac.uk, saved on 15 November 2026:
#   the website, WE1 of Google Trust Services, and the root GTS Root R4.
# Steps are in README.md. You fill in the four None's; everything else is ready.
from cryptography import x509
from cryptography.exceptions import InvalidSignature

filename = "coventry-chain.pem"   # step 5: "github-chain.pem", then "fake-chain.pem"

# Ready (step 1): read the file and turn it into a list of certificates
with open(filename, "rb") as f:                    # "rb": read the file as bytes
    chain = x509.load_pem_x509_certificates(f.read())   # every PEM block -> one certificate object

# Ready: print every certificate
print(len(chain), "certificates in", filename)
for i in range(len(chain)):
    print(i, "subject:", chain[i].subject.rfc4514_string())
    print("  issuer: ", chain[i].issuer.rfc4514_string())
    print("  valid:  ", chain[i].not_valid_before.date(), "to", chain[i].not_valid_after.date())
print()

for i in range(len(chain) - 1):
    # TODO step 2: is the issuer of certificate i the subject of certificate i + 1?
    names_fit = None

    if names_fit is None:
        print("not done yet: step 2")
    else:
        print("issuer of", i, "== subject of", i + 1, ":", names_fit)

for i in range(len(chain) - 1):
    # TODO step 3: did certificate i + 1 sign certificate i? True or False, with try/except
    signed = None

    if signed is None:
        print("not done yet: step 3")
    else:
        print(i + 1, "signed", i, ":", signed)

# TODO step 4: did the root (chain[-1]) sign itself? Did the website's certificate (chain[0]) sign chain[1]?
root_signed_root = None
leaf_signed_inter = None

if root_signed_root is None or leaf_signed_inter is None:
    print("not done yet: step 4")
else:
    print("the root signed itself:", root_signed_root)
    print("the leaf signed the intermediate:", leaf_signed_inter)
