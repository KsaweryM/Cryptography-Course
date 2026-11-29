# Task 4: Bob's certificate
# Trusty CA issues an X.509 certificate for bob.example: the name, Bob's public key, the dates,
# and the signature of Trusty CA over all of it. Then Alice checks that signature.
# Follow the steps in README.md.
import datetime                                       # dates and times

from cryptography import x509                         # certificates: names, builder, extensions
from cryptography.x509.oid import NameOID             # the attribute types of a name: C, O, CN
from cryptography.hazmat.primitives import hashes, serialization   # SHA-256; reading and writing PEM
from cryptography.hazmat.primitives.asymmetric import ed25519      # the type of an Ed25519 key
from cryptography.exceptions import InvalidSignature  # the error raised by verify

UTC = datetime.timezone.utc                           # a certificate keeps its dates in UTC

# Ready: the four keys, read from PEM files ("rb": read as bytes)
with open("trusty_ca_private.pem", "rb") as f:
    ca_private = serialization.load_pem_private_key(f.read(), password=None)   # only Trusty CA has it
with open("trusty_ca_public.pem", "rb") as f:
    ca_public = serialization.load_pem_public_key(f.read())                    # Alice already has it
with open("bob_public.pem", "rb") as f:
    bob_public = serialization.load_pem_public_key(f.read())
with open("attacker_public.pem", "rb") as f:
    attacker_public = serialization.load_pem_public_key(f.read())

# Ready: the issuer name. A name is a list of attributes: country (C), organisation (O), common name (CN).
issuer = x509.Name([
    x509.NameAttribute(NameOID.COUNTRY_NAME, "GB"),
    x509.NameAttribute(NameOID.ORGANIZATION_NAME, "Trusty CA Ltd"),
    x509.NameAttribute(NameOID.COMMON_NAME, "Trusty CA"),
])

# TODO step 1: the subject: C = GB, O = Bob Ltd, CN = bob.example, in this order, written like issuer above
subject = None

# Ready: an empty certificate, and its first field. Every call returns a new builder,
# so we always write builder = builder.something(...)
builder = x509.CertificateBuilder()
builder = builder.issuer_name(issuer)

# TODO step 2: the other fields, one line per field, like the line above:
#   the subject, the serial number, notBefore, notAfter, Bob's public key


# TODO step 3: Trusty CA signs the builder with its private key
cert = None

# Step 4, ready: save the certificate to bob.pem and print its fields and its fingerprint
if cert is None:
    print("not done yet: steps 1 to 3")
else:
    with open("bob.pem", "wb") as f:                                   # "wb": write bytes
        f.write(cert.public_bytes(serialization.Encoding.PEM))        # the certificate as PEM text
    # the dates: cryptography 42 and newer call them not_valid_before_utc, version 41 not_valid_before
    not_before = getattr(cert, "not_valid_before_utc", None) or cert.not_valid_before
    not_after = getattr(cert, "not_valid_after_utc", None) or cert.not_valid_after
    key_kind = "other"
    if isinstance(cert.public_key(), ed25519.Ed25519PublicKey):        # what kind of key is inside?
        key_kind = "Ed25519"
    fingerprint = cert.fingerprint(hashes.SHA256())                    # SHA-256 of the certificate's bytes
    parts = []
    for i in range(len(fingerprint)):
        parts.append("%02X" % fingerprint[i])                          # one byte as two hex digits
    print("version      ", cert.version.name)
    print("serial       ", hex(cert.serial_number))
    print("issuer       ", cert.issuer.rfc4514_string())
    print("subject      ", cert.subject.rfc4514_string())
    print("not before   ", not_before.strftime("%Y-%m-%d %H:%M:%S UTC"))
    print("not after    ", not_after.strftime("%Y-%m-%d %H:%M:%S UTC"))
    print("public key   ", key_kind)
    print("extensions   ", len(cert.extensions))
    print("SHA-256 fingerprint")
    print("   ", ":".join(parts))

# TODO step 5: Alice checks the signature of cert: ok_ca with ca_public, ok_attacker with attacker_public.
#   True or False, with try / except InvalidSignature
ok_ca = None
ok_attacker = None

# Ready: print the two results
if ok_ca is None:
    print("not done yet: step 5 (Trusty CA's key)")
else:
    print("signature checked with Trusty CA's key:   ", ok_ca)
if ok_attacker is None:
    print("not done yet: step 5 (the attacker's key)")
else:
    print("signature checked with the attacker's key:", ok_attacker)
