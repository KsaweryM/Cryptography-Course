# Task 7: a self-signed certificate for Bob's test server
# Bob's test server test.bob.example runs only inside his office.
# A certificate from a CA would put this name on a public list, so Bob does not ask a CA.
# Bob makes the certificate himself, signs it with his own private key,
# and installs it on the staff's laptops.
# Follow the steps in README.md.
import datetime

from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.exceptions import InvalidSignature

UTC = datetime.timezone.utc

# Ready: the key pair of the test server (a private key object; bob_private.public_key() is its public half)
with open("bob_private.pem", "rb") as f:
    bob_private = serialization.load_pem_private_key(f.read(), password=None)
# Ready: the name of the server, a list with one attribute: CN = test.bob.example
name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "test.bob.example")])

# Ready: an empty certificate with the serial number and the dates, as in Task 4
builder = x509.CertificateBuilder()
builder = builder.serial_number(0x6B1E5A2C9D3F4E70)
builder = builder.not_valid_before(datetime.datetime(2026, 11, 1, tzinfo=UTC))
builder = builder.not_valid_after(datetime.datetime(2027, 1, 30, tzinfo=UTC))

# TODO step 1: the subject, the issuer and the public key: three more lines builder = builder....

# TODO step 2: sign it with Bob's own private key
cert = None


def check(cert):
    # TODO step 3: True if the signature of cert fits the public key inside the same certificate, otherwise False
    return None


# TODO step 4: the certificate as PEM bytes
pem = None

# TODO step 5: the SHA-256 fingerprint of the certificate (32 bytes)
fingerprint = None


# Ready: save the PEM bytes in test_server.crt and print the results
if cert is None:
    print("not done yet: steps 1 and 2")
else:
    print("subject:", cert.subject.rfc4514_string())
    print("issuer: ", cert.issuer.rfc4514_string())
    print("issuer == subject:", cert.issuer == cert.subject)
    if check(cert) is None:
        print("not done yet: step 3")
    else:
        print("signature checked with its own key:", check(cert))
if pem is None:
    print("not done yet: step 4")
else:
    with open("test_server.crt", "wb") as f:
        f.write(pem)
    with open("test_server.crt") as f:
        print("test_server.crt starts with:", f.readline().strip())
if fingerprint is None:
    print("not done yet: step 5")
else:
    parts = []
    for i in range(len(fingerprint)):
        parts.append("%02X" % fingerprint[i])          # one byte as two hex digits, e.g. "2C"
    print("fingerprint:", ":".join(parts))
