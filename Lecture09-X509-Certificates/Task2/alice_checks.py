# Task 2: which certificate does Alice accept?
# Alice typed bob.example. Four simple certificates arrive over the attacker's network. Each one is
# the bytes "name=...;key=..." with a signature. Alice has the public key of Trusty CA.
# Follow the steps in README.md.

# The library "cryptography": serialization reads and writes keys, InvalidSignature is the error
# that verify raises when a signature does not fit.
from cryptography.hazmat.primitives import serialization
from cryptography.exceptions import InvalidSignature

# Ready (step 1): the public key of Trusty CA, read from a PEM file.
# Alice got it with her browser, not from the network.
with open("trusty_ca_public.pem", "rb") as f:          # "rb": read the file as bytes
    ca_public = serialization.load_pem_public_key(f.read())   # PEM text -> a public key object

typed = "bob.example"                                  # what Alice typed in the address bar

# Ready: the four certificates. Every line of certificates.txt is
#   name=<name>;key=<public key in hex> <signature in hex>
certs = []                                             # certs[k]: the signed bytes of certificate k
signatures = []                                        # signatures[k]: its signature (64 bytes)
names = []                                             # names[k]: the name in it, e.g. "bob.example"
keys = []                                              # keys[k]: the key in it, as hex text
with open("certificates.txt") as f:
    lines = f.read().splitlines()
for k in range(len(lines)):
    parts = lines[k].split(" ")                        # [certificate, signature]
    certs.append(parts[0].encode())                    # text -> bytes: a signature is over bytes
    signatures.append(bytes.fromhex(parts[1]))         # hex text -> bytes
    fields = parts[0].split(";")                       # ["name=bob.example", "key=2fa8..."]
    names.append(fields[0][len("name="):])
    keys.append(fields[1][len("key="):])

for k in range(len(certs)):
    print("certificate", k + 1, " name:", names[k], " key:", keys[k][0:8] + "...")

    # TODO step 2: the signature check. Does signatures[k] fit certs[k] for the key of Trusty CA?
    #   sig_ok = True or False, with try / except InvalidSignature
    sig_ok = None

    # TODO step 3: the name check. Is names[k] the name Alice typed? True or False
    name_ok = None

    # TODO step 4: Alice accepts the certificate only if both checks pass
    accepts = None

    # Ready: print the three results
    if sig_ok is None:
        print("   not done yet: step 2")
    else:
        print("   signature of Trusty CA fits:", sig_ok)
    if name_ok is None:
        print("   not done yet: step 3")
    else:
        print("   name is the one she typed:  ", name_ok)
    if accepts is None:
        print("   not done yet: step 4")
    else:
        print("   Alice accepts:              ", accepts)
