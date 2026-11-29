# Task 3: build your own PKI: a root CA, an intermediate CA and a leaf for bob.example.
# Follow the steps in README.md; each TODO below names its step.
import datetime
from cryptography import x509                                  # certificates, names, extensions
from cryptography.exceptions import InvalidSignature            # raised when a signature is wrong
from cryptography.hazmat.primitives import hashes, serialization  # SHA-256; saving to PEM
from cryptography.hazmat.primitives.asymmetric import ec        # elliptic curve keys
from cryptography.x509.oid import NameOID                       # attribute types such as COMMON_NAME
from cert_ready import browser_check                            # ready: a client like Alice's browser

now = datetime.datetime.now(datetime.timezone.utc)              # the current time in UTC

# Ready: the Key Usage of a CA: its key signs certificates (key_cert_sign) and revocation lists (crl_sign)
ca_key_usage = x509.KeyUsage(digital_signature=True, content_commitment=False, key_encipherment=False,
                             data_encipherment=False, key_agreement=False, key_cert_sign=True,
                             crl_sign=True, encipher_only=False, decipher_only=False)

# ---------------------------------------------------------------------------------------------------
# Ready, a worked example: the root CA "Trusty Root CA", self-signed, a CA, 20 years
# ---------------------------------------------------------------------------------------------------
root_key = ec.generate_private_key(ec.SECP256R1())             # a new private key (curve P-256)
root_name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "Trusty Root CA")])
                                                                # a name is a list of attributes: "CN=Trusty Root CA"
builder = x509.CertificateBuilder()                             # an empty certificate
builder = builder.subject_name(root_name)                       # who the certificate is for
builder = builder.issuer_name(root_name)                        # who signs it: self-signed, so the root itself
builder = builder.public_key(root_key.public_key())             # the public key it certifies
builder = builder.serial_number(x509.random_serial_number())    # a random serial number
builder = builder.not_valid_before(now)                         # notBefore: valid from now
builder = builder.not_valid_after(now + datetime.timedelta(days=20 * 365))   # notAfter: 20 years
builder = builder.add_extension(x509.BasicConstraints(ca=True, path_length=None), critical=True)
                                                                # a CA: may sign certificates
builder = builder.add_extension(ca_key_usage, critical=True)    # its key may sign certificates and CRLs
builder = builder.add_extension(x509.SubjectKeyIdentifier.from_public_key(root_key.public_key()), critical=False)
                                                                # SKI: the ID of the root's own key
root = builder.sign(root_key, hashes.SHA256())                  # self-signed: the root's own PRIVATE key signs

# ---------------------------------------------------------------------------------------------------
# The intermediate CA "Trusty Issuing CA 1": signed by the root, a CA, 5 years
# ---------------------------------------------------------------------------------------------------
# TODO step 1: a new private key for the intermediate
inter_key = None

# TODO step 2: its name "CN=Trusty Issuing CA 1"
inter_name = None

# TODO step 3: the fields: subject, issuer, public key, serial number, notBefore, notAfter
builder = x509.CertificateBuilder()

# TODO step 4: the extensions: Basic Constraints, Key Usage, SKI, AKI

# TODO step 5: sign it (with which key?)
inter = None

# ---------------------------------------------------------------------------------------------------
# The leaf "bob.example": signed by the intermediate, not a CA, 90 days
# ---------------------------------------------------------------------------------------------------
# TODO step 6: steps 1 to 5 again for the leaf, with the differences from the table in README.md
leaf_key = None
leaf = None

# Ready: save and print the three certificates
names = ["root.pem", "intermediate.pem", "leaf.pem"]
certs = [root, inter, leaf]
for k in range(len(certs)):
    if certs[k] is None:
        print(names[k], ": not done yet")
        continue
    f = open(names[k], "wb")
    f.write(certs[k].public_bytes(serialization.Encoding.PEM))
    f.close()
    try:
        is_ca = certs[k].extensions.get_extension_for_class(x509.BasicConstraints).value.ca
    except x509.ExtensionNotFound:
        is_ca = "no Basic Constraints"
    print(names[k], ":", certs[k].subject.rfc4514_string(), "<-", certs[k].issuer.rfc4514_string(), "| CA:", is_ca)

# Ready: the three links to check (child, parent)
children = [leaf, inter, root]
parents = [inter, root, root]
labels = ["inter signed leaf:", "root signed inter:", "root signed root: "]
for k in range(len(children)):
    if children[k] is None or parents[k] is None:
        print(labels[k], "not done yet")
        continue
    # TODO step 7: did parents[k] sign children[k]? signed = True or False, with try/except
    signed = None

    if signed is None:
        print(labels[k], "not done yet: step 7")
    else:
        print(labels[k], signed)

# TODO step 8: browser_check with the chain [leaf, inter], then with [leaf] only, for "bob.example"
answer_both = None
answer_leaf = None

if answer_both is None or answer_leaf is None:
    print("not done yet: step 8")
else:
    print("browser, leaf + intermediate:", answer_both)
    print("browser, leaf only:          ", answer_leaf)

# ---------------------------------------------------------------------------------------------------
# Finished early? The leaf signs a certificate for another name (step 9 in README.md)
# ---------------------------------------------------------------------------------------------------
# TODO step 9: with leaf_key, sign a certificate for "bank.example", then let the browser check it
fake_key = None
fake = None
answer_fake = None

if fake is None or answer_fake is None:
    print("not done yet: step 9 (optional)")
else:
    try:
        fake.verify_directly_issued_by(leaf)
        print("leaf signed bank.example:", True)
    except (ValueError, InvalidSignature):
        print("leaf signed bank.example:", False)
    print("browser, bank.example signed by the leaf:", answer_fake)
