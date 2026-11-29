# Task 5: play the CA and check certificate signing requests (CSRs).
#   bob.csr          Bob's request for bob.example
#   bob-changed.csr  the same request after the attacker changed bytes in it on the way
#   attacker.csr     the attacker's own request for bob.example, made with the attacker's own key
# The library calls are described in README.md.
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID

# TODO 1: Carol is a new customer: her key, and her CSR for "carol.example"
#   (the name CN=carol.example and the DNS name carol.example in the Subject Alternative Name)
carol_key = None
carol_csr = None

# Ready: save Carol's CSR as carol.csr and load the other three, Carol's first
if carol_csr is not None:
    f = open("carol.csr", "wb")
    f.write(carol_csr.public_bytes(serialization.Encoding.PEM))
    f.close()
names = ["carol.csr", "bob.csr", "bob-changed.csr", "attacker.csr"]
csrs = [carol_csr]
for k in range(1, len(names)):
    f = open(names[k], "rb")
    csrs.append(x509.load_pem_x509_csr(f.read()))
    f.close()

for k in range(len(csrs)):
    if csrs[k] is None:
        print(names[k], ": not done yet: TODO 1")
        continue
    # TODO 2: the subject (as text) and the list of DNS names of csrs[k]
    subject = None
    dns_names = None

    if subject is None or dns_names is None:
        print(names[k], ": not done yet: TODO 2")
    else:
        print(names[k], ":", subject, dns_names)
print()

for k in range(len(csrs)):
    if csrs[k] is None:
        print(names[k], ": not done yet: TODO 1")
        continue
    # TODO 3: is the signature on csrs[k] valid?
    valid = None

    if valid is None:
        print(names[k], ": not done yet: TODO 3")
    else:
        print(names[k], "signature valid:", valid)
print()

# TODO 4: the key identifier (in hex) of the public key in bob.csr (csrs[1]) and in attacker.csr (csrs[3])
bob_id = None
attacker_id = None

if bob_id is None or attacker_id is None:
    print("not done yet: TODO 4")
else:
    print("key in bob.csr:     ", bob_id)
    print("key in attacker.csr:", attacker_id)
