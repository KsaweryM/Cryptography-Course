# Task 8: get a certificate the way Let's Encrypt gives one: ACME with the http-01 challenge.
# Steps are in README.md. You fill in the None's; everything else is ready.
import warnings
warnings.filterwarnings("ignore")     # newer versions of cryptography warn about old names of dates; the results are the same
import os                                                       # paths and folders
from cryptography import x509                                  # names, extensions, CSRs
from cryptography.hazmat.primitives import hashes, serialization  # SHA-256; saving to PEM
from cryptography.hazmat.primitives.asymmetric import ec        # elliptic curve keys
from cryptography.x509.oid import NameOID                       # attribute types such as COMMON_NAME
from acme_toy import thumbprint, start_web_server, ToyCA        # ready: the toy CA and Bob's web server

# Ready: Bob's web server serves the folder webroot/, and bob.example points to it
port = start_web_server("webroot")
ca = ToyCA({"bob.example": port})

# TODO step 1: an account key, and a new order for "bob.example" from the CA
account_key = None
order = None

if order is None:
    print("not done yet: step 1")
else:
    print("1. token:", order.token)

# TODO step 2: the key authorization: the token, a dot, the thumbprint of the account key
key_auth = None

if key_auth is None:
    print("not done yet: step 2")
else:
    print("2. key authorization:", key_auth)

# TODO step 3: the path of the challenge file webroot/.well-known/acme-challenge/<token>, with os.path.join
path = None

# Ready: write key_auth into that file
if path is None or key_auth is None:
    print("not done yet: step 3")
else:
    os.makedirs(os.path.dirname(path), exist_ok=True)           # make the folders on the way, if missing
    with open(path, "w") as f:
        f.write(key_auth)
    print("3. file written")

# TODO step 4: ask the CA to validate the order
answer = None

if answer is None:
    print("not done yet: step 4")
else:
    print("4. the CA says:", answer)

# Ready: the website's own key and its CSR for bob.example, as in Task 3
site_key = ec.generate_private_key(ec.SECP256R1())
builder = x509.CertificateSigningRequestBuilder()
builder = builder.subject_name(x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "bob.example")]))
builder = builder.add_extension(x509.SubjectAlternativeName([x509.DNSName("bob.example")]), critical=False)
csr = builder.sign(site_key, hashes.SHA256())

# TODO step 5: the certificate: send the order and the CSR to the CA
cert = None

if cert is None and answer != "valid":
    print("not done yet: step 5 (it needs a valid order)")
elif cert is None:
    print("not done yet: step 5")
else:
    print("5. subject:", cert.subject.rfc4514_string(), " issuer:", cert.issuer.rfc4514_string())
    print("   valid:", cert.not_valid_before.date(), "to", cert.not_valid_after.date())
    # Ready: save the certificate and the chain of the toy CA, for simpleSSL (step 5 in README.md)
    names = ["bob.pem", "toy-ca.pem", "toy-root.pem"]
    certs = [cert, ca.cert, ca.root]
    for k in range(len(names)):
        with open(names[k], "wb") as f:
            f.write(certs[k].public_bytes(serialization.Encoding.PEM))
    print("   saved: bob.pem, toy-ca.pem (the CA), toy-root.pem (its root)")

# ---------------------------------------------------------------------------------------------------
# The attacker (step 6): they saw the token, but they have their own account key
# ---------------------------------------------------------------------------------------------------
order2 = ca.new_order("bob.example", account_key) if account_key is not None else None   # ready: a new order
attacker_key = ec.generate_private_key(ec.SECP256R1())                                   # ready: their account key

# TODO step 6: the attacker's key authorization: the token of order2, a dot, the thumbprint of attacker_key
attacker_auth = None

if order2 is None or attacker_auth is None:
    print("not done yet: step 6")
else:
    path2 = os.path.join("webroot", ".well-known", "acme-challenge", order2.token)
    with open(path2, "w") as f:
        f.write(attacker_auth)
    print("6. another account's thumbprint: the CA says:", ca.validate(order2).split(":")[0])
