# Task 6: get a certificate the way Let's Encrypt gives one: ACME with the http-01 challenge.
# Follow the steps in README.md; each TODO below names its step.
import os                                                       # paths and folders
from cryptography import x509                                  # names, extensions, CSRs
from cryptography.hazmat.primitives import hashes               # SHA-256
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
    f = open(path, "w")
    f.write(key_auth)
    f.close()
    print("3. file written")

# TODO step 4: ask the CA to validate the order
answer = None

if answer is None:
    print("not done yet: step 4")
else:
    print("4. the CA says:", answer)

# TODO step 5: a new key for the website, a CSR for "bob.example" (the name CN=bob.example and the DNS name
#   bob.example), and the certificate from finalize
site_key = None
csr = None
cert = None

if csr is None:
    print("not done yet: step 5")
elif cert is None:
    print("5. no certificate: the order is not valid")
else:
    print("5. subject:", cert.subject.rfc4514_string(), " issuer:", cert.issuer.rfc4514_string())
                                                                # the names of the certificate as text
    print("   valid:", cert.not_valid_before.date(), "to", cert.not_valid_after.date())
                                                                # notBefore and notAfter, only the dates

# Step 6: no new code; change step 2 as README.md says and run again
