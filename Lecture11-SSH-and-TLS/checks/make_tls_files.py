# make_tls_files.py: the test CA and the certificate of the shop for Tasks 8 and 13 of Lecture 11.
#
#   python3 make_tls_files.py
#
# Writes ca.pem (the certificate of "Lecture 11 Test CA"), shop_cert.pem (localhost, shop.localhost)
# and shop_key.pem (the shop's private key) into Task8/ and Task13/. TEST KEYS: published on GitHub.
# Keys from fixed seeds would not work for ECDSA here, so every run makes new keys: after a run, the
# fingerprints and serial numbers in the READMEs change (the tasks print no key bytes).
# The certificates are valid until 31 December 2028.

import datetime
import os
import shutil

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID, ExtendedKeyUsageOID

HERE = os.path.dirname(os.path.abspath(__file__))
START = datetime.datetime(2026, 11, 1, tzinfo=datetime.timezone.utc)
END = datetime.datetime(2028, 12, 31, 23, 59, 59, tzinfo=datetime.timezone.utc)

ca_key = ec.generate_private_key(ec.SECP256R1())
ca_name = x509.Name([x509.NameAttribute(NameOID.ORGANIZATION_NAME, "Cryptography Course"),
                     x509.NameAttribute(NameOID.COMMON_NAME, "Lecture 11 Test CA")])
ca = (x509.CertificateBuilder().subject_name(ca_name).issuer_name(ca_name)
      .public_key(ca_key.public_key()).serial_number(0x1100).not_valid_before(START).not_valid_after(END)
      .add_extension(x509.BasicConstraints(ca=True, path_length=0), critical=True)
      .add_extension(x509.KeyUsage(digital_signature=False, content_commitment=False, key_encipherment=False,
                                   data_encipherment=False, key_agreement=False, key_cert_sign=True,
                                   crl_sign=True, encipher_only=False, decipher_only=False), critical=True)
      .add_extension(x509.SubjectKeyIdentifier.from_public_key(ca_key.public_key()), critical=False)
      .sign(ca_key, hashes.SHA256()))

shop_key = ec.generate_private_key(ec.SECP256R1())
shop = (x509.CertificateBuilder()
        .subject_name(x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "shop.localhost")]))
        .issuer_name(ca_name).public_key(shop_key.public_key()).serial_number(0x1101)
        .not_valid_before(START).not_valid_after(END)
        .add_extension(x509.SubjectAlternativeName([x509.DNSName("shop.localhost"), x509.DNSName("localhost")]),
                       critical=False)
        .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
        .add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH]), critical=False)
        .add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(ca_key.public_key()), critical=False)
        .sign(ca_key, hashes.SHA256()))

out = os.path.join(HERE, "tls")
os.makedirs(out, exist_ok=True)
with open(os.path.join(out, "ca.pem"), "wb") as f:
    f.write(ca.public_bytes(serialization.Encoding.PEM))
with open(os.path.join(out, "shop_cert.pem"), "wb") as f:
    f.write(shop.public_bytes(serialization.Encoding.PEM))
with open(os.path.join(out, "shop_key.pem"), "wb") as f:
    f.write(b"# TEST KEY of Lecture 11 (published on GitHub): never use it for a real website\n")
    f.write(shop_key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                   serialization.NoEncryption()))
for task in ["Task8", "Task13"]:
    for name in ["ca.pem", "shop_cert.pem", "shop_key.pem"]:
        shutil.copy(os.path.join(out, name), os.path.join(HERE, "..", task, name))
print("written ca.pem, shop_cert.pem, shop_key.pem into Task8 and Task13")
