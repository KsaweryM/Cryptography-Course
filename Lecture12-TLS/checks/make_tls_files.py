# make_tls_files.py: the test CA and the certificates of Tasks 2, 4 and 5 of Lecture 12.
#
#   python3 make_tls_files.py
#
# Task 2 and Task 5: ca.pem ("Lecture 12 Test CA"), shop_cert.pem (localhost, shop.localhost), shop_key.pem.
# Task 4: ca.pem and the test servers' files in Task4/servers/ (neutral names, so that the files do not
# give the answer away):
#   a.pem   other.example, signed by the test CA                      (server A, wrong name)
#   b.pem   localhost, signed by the test CA, valid until 2028        (server B, good; server D uses it too)
#   c.pem   localhost, signed by the test CA, valid only in 2024      (server C, expired)
#   e.pem   localhost, signed by "Some Unknown CA" (not in ca.pem)    (server E, unknown CA)
#   (each with its key in <name>_key.pem)
# and the attacker's own certificate in Task4/attacker_cert.pem (self-signed, for localhost).
# TEST KEYS: published on GitHub, never use them for anything real. Every run makes new keys; the tasks
# print no key bytes, so the READMEs stay correct.

import datetime
import os
import shutil

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID, ExtendedKeyUsageOID

HERE = os.path.dirname(os.path.abspath(__file__))
LECTURE = os.path.join(HERE, "..")
START = datetime.datetime(2026, 11, 1, tzinfo=datetime.timezone.utc)
END = datetime.datetime(2028, 12, 31, 23, 59, 59, tzinfo=datetime.timezone.utc)
KEY_NOTE = b"# TEST KEY of Lecture 12 (published on GitHub): never use it for anything real\n"


def make_ca(name):
    key = ec.generate_private_key(ec.SECP256R1())
    subject = x509.Name([x509.NameAttribute(NameOID.ORGANIZATION_NAME, "Cryptography Course"),
                         x509.NameAttribute(NameOID.COMMON_NAME, name)])
    cert = (x509.CertificateBuilder().subject_name(subject).issuer_name(subject)
            .public_key(key.public_key()).serial_number(x509.random_serial_number())
            .not_valid_before(START).not_valid_after(END)
            .add_extension(x509.BasicConstraints(ca=True, path_length=0), critical=True)
            .add_extension(x509.KeyUsage(digital_signature=False, content_commitment=False, key_encipherment=False,
                                         data_encipherment=False, key_agreement=False, key_cert_sign=True,
                                         crl_sign=True, encipher_only=False, decipher_only=False), critical=True)
            .add_extension(x509.SubjectKeyIdentifier.from_public_key(key.public_key()), critical=False)
            .sign(key, hashes.SHA256()))
    return key, cert


def make_leaf(ca_key, ca_cert, names, start, end):
    key = ec.generate_private_key(ec.SECP256R1())
    dns = []
    for i in range(len(names)):
        dns.append(x509.DNSName(names[i]))
    cert = (x509.CertificateBuilder()
            .subject_name(x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, names[0])]))
            .issuer_name(ca_cert.subject).public_key(key.public_key()).serial_number(x509.random_serial_number())
            .not_valid_before(start).not_valid_after(end)
            .add_extension(x509.SubjectAlternativeName(dns), critical=False)
            .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
            .add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH]), critical=False)
            .add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(ca_key.public_key()), critical=False)
            .sign(ca_key, hashes.SHA256()))
    return key, cert


def write(path, cert, key=None):
    with open(path, "wb") as f:
        f.write(cert.public_bytes(serialization.Encoding.PEM))
    if key is not None:
        with open(path.replace(".pem", "_key.pem"), "wb") as f:
            f.write(KEY_NOTE)
            f.write(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                      serialization.NoEncryption()))


ca_key, ca = make_ca("Lecture 12 Test CA")
other_key, other_ca = make_ca("Some Unknown CA")

out = os.path.join(HERE, "tls")
os.makedirs(out, exist_ok=True)
write(os.path.join(out, "ca.pem"), ca)
shop_key, shop = make_leaf(ca_key, ca, ["shop.localhost", "localhost"], START, END)
write(os.path.join(out, "shop.pem"), shop, shop_key)
for task in ["Task2", "Task5"]:
    shutil.copy(os.path.join(out, "ca.pem"), os.path.join(LECTURE, task, "ca.pem"))
    shutil.copy(os.path.join(out, "shop.pem"), os.path.join(LECTURE, task, "shop_cert.pem"))
    shutil.copy(os.path.join(out, "shop_key.pem"), os.path.join(LECTURE, task, "shop_key.pem"))

servers = os.path.join(LECTURE, "Task4", "servers")
os.makedirs(servers, exist_ok=True)
shutil.copy(os.path.join(out, "ca.pem"), os.path.join(LECTURE, "Task4", "ca.pem"))
k, c = make_leaf(ca_key, ca, ["other.example"], START, END)
write(os.path.join(servers, "a.pem"), c, k)
k, c = make_leaf(ca_key, ca, ["localhost"], START, END)
write(os.path.join(servers, "b.pem"), c, k)
k, c = make_leaf(ca_key, ca, ["localhost"], datetime.datetime(2024, 1, 1, tzinfo=datetime.timezone.utc),
                 datetime.datetime(2024, 12, 31, tzinfo=datetime.timezone.utc))
write(os.path.join(servers, "c.pem"), c, k)
k, c = make_leaf(other_key, other_ca, ["localhost"], START, END)
write(os.path.join(servers, "e.pem"), c, k)

# the attacker's own certificate for localhost, signed by himself
att_key = ec.generate_private_key(ec.SECP256R1())
att_name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "localhost")])
att = (x509.CertificateBuilder().subject_name(att_name).issuer_name(att_name)
       .public_key(att_key.public_key()).serial_number(x509.random_serial_number())
       .not_valid_before(START).not_valid_after(END)
       .add_extension(x509.SubjectAlternativeName([x509.DNSName("localhost")]), critical=False)
       .sign(att_key, hashes.SHA256()))
write(os.path.join(LECTURE, "Task4", "attacker_cert.pem"), att, att_key)
os.replace(os.path.join(LECTURE, "Task4", "attacker_cert_key.pem"), os.path.join(LECTURE, "Task4", "attacker_key.pem"))
print("written: ca.pem and the shop certificate into Task2 and Task5; ca.pem, servers/ and the attacker's certificate into Task4")
