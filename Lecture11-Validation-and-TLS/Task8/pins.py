# Task 8: Bob's phone app pins api.bob.example. Which renewed certificates will the app still accept?
# The library calls are described in README.md.
import base64
import hashlib
from cryptography import x509
from cryptography.hazmat.primitives import serialization

files = ["api_2026.pem", "api_2027_same_key.pem", "api_2027_new_key.pem", "api_2027_backup_key.pem"]


def load(name):
    f = open("certs/" + name, "rb")
    cert = x509.load_pem_x509_certificate(f.read())
    f.close()
    return cert


def cert_pin(cert):
    """A pin of the whole certificate: base64 of the SHA-256 of its DER bytes, as text."""
    # TODO 1
    return None


def spki_pin(cert):
    """A pin of the public key only: base64 of the SHA-256 of its SubjectPublicKeyInfo DER bytes, as text."""
    # TODO 2
    return None


# Ready: what the app shipped with in 2026: a pin of the 2026 certificate, and two key pins:
# the 2026 key and a backup key that Bob keeps offline and has never used
first = load("api_2026.pem")
app_cert_pin = cert_pin(first)
app_key_pins = [spki_pin(first), "80E24poONJAEyvB/qmN1uvdylRrWLUT6ExA0k7hu+I4="]
if app_cert_pin is None:
    print("app cert pin: not done yet: TODO 1")
else:
    print("app cert pin:", app_cert_pin)
if app_key_pins[0] is None:
    print("app key pins: not done yet: TODO 2")
else:
    print("app key pins:", app_key_pins)

for i in range(len(files)):
    cert = load(files[i])

    # TODO 3: does the certificate pin of cert equal app_cert_pin? True or False
    cert_match = None

    # TODO 4: is the key pin of cert one of app_key_pins? True or False
    key_match = None

    # Ready: print the result
    if cert_match is None or key_match is None:
        print("%-26s not done yet: TODO 3 and 4" % files[i])
    else:
        print("%-26s cert pin: %-6s key pin: %s" % (files[i], "match" if cert_match else "NO",
                                                   "match" if key_match else "NO"))
