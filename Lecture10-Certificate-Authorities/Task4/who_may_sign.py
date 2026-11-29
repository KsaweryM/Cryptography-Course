# Task 4: who may sign? Three chains where every signature is correct; what does Alice's browser say?
# Follow the steps in README.md; each TODO below names its step.
import datetime
from cryptography import x509                                  # certificates, names, extensions
from cryptography.exceptions import InvalidSignature            # raised when a signature is wrong
from cryptography.hazmat.primitives import hashes               # SHA-256
from cryptography.hazmat.primitives.asymmetric import ec        # elliptic curve keys
from cryptography.x509.oid import NameOID                       # attribute types such as COMMON_NAME
from cert_ready import browser_check                            # ready: a client like Alice's browser

now = datetime.datetime.now(datetime.timezone.utc)              # the current time in UTC

# Ready: the Key Usage of a CA: its key signs certificates (key_cert_sign) and revocation lists (crl_sign)
ca_key_usage = x509.KeyUsage(digital_signature=True, content_commitment=False, key_encipherment=False,
                             data_encipherment=False, key_agreement=False, key_cert_sign=True,
                             crl_sign=True, encipher_only=False, decipher_only=False)

# ---------------------------------------------------------------------------------------------------
# Ready: Trusty Root CA, self-signed, no path length limit (the client trusts only the root)
# ---------------------------------------------------------------------------------------------------
root_key = ec.generate_private_key(ec.SECP256R1())             # a new private key (curve P-256)
root_name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "Trusty Root CA")])
                                                                # the name "CN=Trusty Root CA"
builder = x509.CertificateBuilder()                             # an empty certificate
builder = builder.subject_name(root_name)                       # who the certificate is for
builder = builder.issuer_name(root_name)                        # who signs it: self-signed, so the root itself
builder = builder.public_key(root_key.public_key())             # the public key it certifies
builder = builder.serial_number(x509.random_serial_number())    # a random serial number
builder = builder.not_valid_before(now)                         # notBefore: valid from now
builder = builder.not_valid_after(now + datetime.timedelta(days=20 * 365))   # notAfter: 20 years
builder = builder.add_extension(x509.BasicConstraints(ca=True, path_length=None), critical=True)
                                                                # a CA, no limit on the CAs below it
builder = builder.add_extension(ca_key_usage, critical=True)    # its key may sign certificates and CRLs
builder = builder.add_extension(x509.SubjectKeyIdentifier.from_public_key(root_key.public_key()), critical=False)
                                                                # SKI: the ID of the root's own key
root = builder.sign(root_key, hashes.SHA256())                  # self-signed: the root's own PRIVATE key signs

# ---------------------------------------------------------------------------------------------------
# Ready, a worked example of a CA signed by another CA: Trusty Issuing CA 1, signed by the root,
#   path_length=0 (only leaves below it), 5 years
# ---------------------------------------------------------------------------------------------------
inter_key = ec.generate_private_key(ec.SECP256R1())            # the intermediate's own key
builder = x509.CertificateBuilder()                             # an empty certificate
builder = builder.subject_name(x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "Trusty Issuing CA 1")]))
                                                                # who the certificate is for
builder = builder.issuer_name(root.subject)                     # who signs it: the root
builder = builder.public_key(inter_key.public_key())            # the public key it certifies
builder = builder.serial_number(x509.random_serial_number())    # a random serial number
builder = builder.not_valid_before(now)                         # notBefore
builder = builder.not_valid_after(now + datetime.timedelta(days=5 * 365))    # notAfter: 5 years
builder = builder.add_extension(x509.BasicConstraints(ca=True, path_length=0), critical=True)
                                                                # a CA; path_length=0: no CA below it, only leaves
builder = builder.add_extension(ca_key_usage, critical=True)    # its key may sign certificates and CRLs
builder = builder.add_extension(x509.SubjectKeyIdentifier.from_public_key(inter_key.public_key()), critical=False)
                                                                # SKI: the ID of its own key
builder = builder.add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(root_key.public_key()), critical=False)
                                                                # AKI: the ID of the key that signs it, the root's
inter = builder.sign(root_key, hashes.SHA256())                 # the root's PRIVATE key signs


# ---------------------------------------------------------------------------------------------------
# Ready, a worked example of a leaf: a website certificate for the name cn, with the key public_key,
#   signed by the CA with the certificate issuer_cert and the private key issuer_key, 90 days
# ---------------------------------------------------------------------------------------------------
def make_leaf(cn, public_key, issuer_cert, issuer_key):
    builder = x509.CertificateBuilder()                         # an empty certificate
    builder = builder.subject_name(x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, cn)]))
                                                                # who the certificate is for: "CN=" + cn
    builder = builder.issuer_name(issuer_cert.subject)          # who signs it: the issuer's subject
    builder = builder.public_key(public_key)                    # the public key it certifies
    builder = builder.serial_number(x509.random_serial_number())   # a random serial number
    builder = builder.not_valid_before(now)                     # notBefore
    builder = builder.not_valid_after(now + datetime.timedelta(days=90))   # notAfter: 90 days
    builder = builder.add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
                                                                # not a CA: must not sign certificates
    builder = builder.add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(issuer_cert.public_key()),
                                    critical=False)             # AKI: the ID of the issuer's key
    builder = builder.add_extension(x509.SubjectAlternativeName([x509.DNSName(cn)]), critical=False)
                                                                # SAN: the website name the client compares
    return builder.sign(issuer_key, hashes.SHA256())            # the issuer's PRIVATE key signs


# Ready: the attacker gets an honest certificate for their own website attacker.example
attacker_key = ec.generate_private_key(ec.SECP256R1())         # the attacker's private key
attacker = make_leaf("attacker.example", attacker_key.public_key(), inter, inter_key)
                                                                # issued by Trusty Issuing CA 1
print("1. attacker.example:         ", browser_check(attacker_key, [attacker, inter], root, "attacker.example"))
                                                                # the client trusts root; the chain: leaf first

# ---------------------------------------------------------------------------------------------------
# Case 1: a leaf signs
# ---------------------------------------------------------------------------------------------------
# TODO step 1: a new key fake_key, and a certificate for bank.example signed with the attacker's leaf
fake_key = None
fake = None

# TODO step 2: did attacker sign fake? fake_signed = True or False, with try/except
fake_signed = None

if fake_signed is None:
    print("not done yet: step 2")
else:
    print("2. the leaf signed the fake: ", fake_signed)

# TODO step 3: what does the client say for "bank.example", with the chain [fake, attacker, inter]?
fake_answer = None

if fake_answer is None:
    print("not done yet: step 3")
else:
    print("   bank.example via attacker:", fake_answer)

# ---------------------------------------------------------------------------------------------------
# Case 2: a CA with Name Constraints
# ---------------------------------------------------------------------------------------------------
# TODO step 4: "Acme Corp CA", signed by the root, path_length=0, 5 years, and Name Constraints:
#   it may issue only names under acme.example
acme_key = None
acme = None

# TODO step 5: one key leaf_key; the Acme CA issues www.acme.example and bank.example with it
leaf_key = None
www_leaf = None
bank_leaf = None

# TODO step 6: what does the client say for each, with the chain [leaf, acme]?
www_answer = None
bank_answer = None

if www_answer is None:
    print("not done yet: step 6 (www.acme.example)")
else:
    print("3. www.acme.example via Acme:", www_answer)
if bank_answer is None:
    print("not done yet: step 6 (bank.example)")
else:
    print("4. bank.example via Acme:    ", bank_answer)

# ---------------------------------------------------------------------------------------------------
# Case 3: a CA below a CA with path_length=0
# ---------------------------------------------------------------------------------------------------
# TODO step 7: "Acme Sub CA", a CA signed by Acme Corp CA (path_length=None), 5 years;
#   sub_leaf: it issues www.acme.example with leaf_key
sub_key = None
sub = None
sub_leaf = None

# TODO step 8: what does the client say, with the chain [sub_leaf, sub, acme]? Which field stops it?
sub_answer = None

if sub_answer is None:
    print("not done yet: step 8")
else:
    print("5. a CA below Acme Corp CA:  ", sub_answer)
