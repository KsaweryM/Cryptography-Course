# Task 2: look into a trust store.
# trust_store.pem: the roots that Ubuntu 24.04 trusts (package ca-certificates 20260816,
#   taken from the Mozilla root program), copied on 15 November 2026.
# we1.pem: the intermediate certificate WE1 that the server www.coventry.ac.uk sends.
# The library calls are described in README.md.
from cryptography import x509
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric import ec, rsa

# Ready: load the store (a list of certificates) and WE1
f = open("trust_store.pem", "rb")
store = x509.load_pem_x509_certificates(f.read())
f.close()
f = open("we1.pem", "rb")
we1 = x509.load_pem_x509_certificate(f.read())
f.close()

# TODO 1: how many roots are in the store?
count = None

# TODO 2: how many roots signed themselves (subject == issuer)?
self_signed = None

# TODO 3: how many roots have an RSA key, and how many an EC key?
rsa_count = None
ec_count = None

# TODO 4: in one loop, the oldest root (the earliest notBefore) and the root that expires last
oldest = None
last = None

# TODO 5: the root whose subject is the issuer of WE1, and did it sign WE1 (True or False)?
we1_root = None
signed_we1 = None

# Ready: print the results
if count is None:
    print("not done yet: TODO 1")
else:
    print("roots in the store:", count)
if self_signed is None:
    print("not done yet: TODO 2")
else:
    print("self-signed:", self_signed)
if rsa_count is None or ec_count is None:
    print("not done yet: TODO 3")
else:
    print("RSA keys:", rsa_count, " EC keys:", ec_count)
if oldest is None or last is None:
    print("not done yet: TODO 4")
else:
    print("oldest:", oldest.subject.rfc4514_string(), "from", oldest.not_valid_before.date())
    print("expires last:", last.subject.rfc4514_string(), "on", last.not_valid_after.date())
if we1_root is None or signed_we1 is None:
    print("not done yet: TODO 5")
else:
    key = we1_root.public_key()
    if isinstance(key, rsa.RSAPublicKey):
        key_text = "RSA " + str(key.key_size)
    else:
        key_text = "EC " + key.curve.name
    print("WE1 was issued by:", we1_root.subject.rfc4514_string(), key_text)
    print("signed WE1:", signed_we1)
