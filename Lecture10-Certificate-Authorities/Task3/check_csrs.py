# Task 3: play the CA and check certificate signing requests (CSRs).
#   bob.csr          Bob's request for bob.example
#   bob-changed.csr  the same request after the attacker changed bytes in it on the way
#   attacker.csr     the attacker's own request for bob.example, made with the attacker's own key
# Steps are in README.md. You fill in the None's; everything else is ready.
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID

# TODO step 2: Carol is a new customer: her key, and her CSR for "carol.example"
carol_key = None
carol_csr = None

# Ready (step 1): save Carol's CSR as carol.csr, then load the four CSRs, Carol's first
if carol_csr is not None:
    f = open("carol.csr", "wb")
    f.write(carol_csr.public_bytes(serialization.Encoding.PEM))
    f.close()
names = ["carol.csr", "bob.csr", "bob-changed.csr", "attacker.csr"]
csrs = [carol_csr]
for k in range(1, len(names)):
    f = open(names[k], "rb")
    csrs.append(x509.load_pem_x509_csr(f.read()))       # the bytes of a PEM file -> a CSR object
    f.close()

# Ready: what each CSR asks for
for k in range(len(csrs)):
    if csrs[k] is None:
        print(names[k], ": not done yet: step 2")
        continue
    san = csrs[k].extensions.get_extension_for_class(x509.SubjectAlternativeName).value
    print(names[k], ":", csrs[k].subject.rfc4514_string(), san.get_values_for_type(x509.DNSName))
print()

for k in range(len(csrs)):
    if csrs[k] is None:
        continue
    # TODO step 3: is the signature on csrs[k] valid?
    valid = None

    if valid is None:
        print(names[k], ": not done yet: step 3")
    else:
        print(names[k], "signature valid:", valid)
print()

# Ready: the first bytes of the public key in bob.csr and in attacker.csr
point = serialization.PublicFormat.UncompressedPoint
print("key in bob.csr:     ", csrs[1].public_key().public_bytes(serialization.Encoding.X962, point).hex()[:16], "...")
print("key in attacker.csr:", csrs[3].public_key().public_bytes(serialization.Encoding.X962, point).hex()[:16], "...")

# TODO step 4: do bob.csr (csrs[1]) and attacker.csr (csrs[3]) hold the same public key?
same_key = None

if same_key is None:
    print("not done yet: step 4")
else:
    print("the same key:", same_key)
