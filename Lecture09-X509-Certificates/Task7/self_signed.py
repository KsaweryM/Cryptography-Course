# Task 7: a self-signed certificate for Bob's test server
# Bob's test server test.bob.example runs only inside his office.
# A certificate from a CA would put this name on a public list, so Bob does not ask a CA.
# Bob makes the certificate himself, signs it with his own private key,
# and installs it on the staff's laptops.
from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes, serialization
from cert_tools import load_private_key, make_cert, colon_hex
from signing import verify

bob_private = load_private_key("bob_private.pem")      # the key pair of the test server

name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "test.bob.example")])


# TODO 1: make the self-signed certificate: the subject and the issuer are both name,
#         the public key is bob_private.public_key(), and bob_private signs it:
#         make_cert(subject, issuer, public_key, signing_key)
cert = None


def check(cert):
    # TODO 2: check the signature with the public key inside the same certificate:
    #   the signed bytes are cert.tbs_certificate_bytes, the signature is cert.signature,
    #   the key is cert.public_key(). Return verify(public_key, data, signature).
    return None


# TODO 3: save the certificate for the server as PEM, in the file test_server.crt:
#         open("test_server.crt", "wb").write(cert.public_bytes(serialization.Encoding.PEM))
#         Then compute its fingerprint: colon_hex(cert.fingerprint(hashes.SHA256()))
fingerprint = None


# The printing is ready: each line says "not done yet" until its TODO is done.
if cert is None:
    print("not done yet: TODO 1")
else:
    print("subject:", cert.subject.rfc4514_string())
    print("issuer: ", cert.issuer.rfc4514_string())
    print("issuer == subject:", cert.issuer == cert.subject)
    if check(cert) is None:
        print("not done yet: TODO 2")
    else:
        print("signature checked with its own key:", check(cert))
if fingerprint is None:
    print("not done yet: TODO 3")
else:
    with open("test_server.crt") as f:
        print("test_server.crt starts with:", f.readline().strip())
    print("fingerprint:", fingerprint)
