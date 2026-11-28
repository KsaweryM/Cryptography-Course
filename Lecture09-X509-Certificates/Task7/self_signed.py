# Task 7: a self-signed certificate
# Bob makes a certificate for his test server test.bob.example and signs it with his own key.
# What does its signature prove? The attacker makes one too. Where can trust come from?
from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes
from cert_tools import load_private_key, make_cert, colon_hex
from signing import verify

bob_private = load_private_key("bob_private.pem")
attacker_private = load_private_key("attacker_private.pem")

name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "test.bob.example")])

# Bob read this out to Alice on the phone (idea 1 on the slide "Idea 1: Alice phones Bob"): the SHA-256 fingerprint of his certificate.
BOB_FP = "2C:C2:1F:E2:52:34:76:65:A2:26:72:6C:A6:1C:94:63:EA:3F:A5:7C:70:64:61:3C:D8:FF:08:43:39:38:81:FE"


# TODO 1: Bob makes his self-signed certificate: the subject and the issuer are both name,
#         the public key is bob_private.public_key(), and bob_private signs it:
#         make_cert(subject, issuer, public_key, signing_key)
bob_cert = None

# TODO 2: print the subject and the issuer (.rfc4514_string()) and whether they are equal (==):
#         print("subject:", ...)   print("issuer: ", ...)   print("issuer == subject:", ...)


def check(cert):
    # TODO 3: verify the signature of cert with the public key inside the same cert:
    #   the signed bytes are cert.tbs_certificate_bytes, the signature is cert.signature,
    #   the key is cert.public_key(). Return the result of verify(public_key, data, signature).
    return None


# TODO 4: the attacker makes their own self-signed certificate with the same name, their public key
#         and their private key.
attacker_cert = None

# TODO 5: Alice knows BOB_FP. For both certificates: compute the fingerprint,
#         colon_hex(cert.fingerprint(hashes.SHA256())), and compare it with BOB_FP (==).
bob_fp_ok = None
attacker_fp_ok = None

# The printing is ready: each line says "not done yet" until its TODO is done.
if bob_cert is None:
    print("not done yet: TODO 1 and TODO 2")
if bob_cert is None or check(bob_cert) is None:
    print("not done yet: TODO 3")
else:
    print("Bob's certificate, signature OK:     ", check(bob_cert))
if attacker_cert is None:
    print("not done yet: TODO 4")
elif check(attacker_cert) is not None:
    print("Attacker's certificate, signature OK:", check(attacker_cert))
if bob_fp_ok is None:
    print("not done yet: TODO 5")
else:
    print("Bob's certificate, fingerprint = BOB_FP:     ", bob_fp_ok)
    print("Attacker's certificate, fingerprint = BOB_FP:", attacker_fp_ok)
