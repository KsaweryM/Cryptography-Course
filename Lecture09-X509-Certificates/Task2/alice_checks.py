# Task 2: which certificate does Alice accept?
# Alice typed bob.example. Four simple certificates arrive over the attacker's network. Each one is
# the bytes "name=...;key=..." with a signature. Alice has the public key of Trusty CA.
from signing import load_public_key, verify
from simple_certs import load_certs, cert_name, cert_key

ca_public = load_public_key("trusty_ca_public.pem")     # Alice got it with her browser, not from the network
typed = "bob.example"                                  # what Alice typed in the address bar

certs, signatures = load_certs("certificates.txt")     # certificate k has signature signatures[k]

for k in range(len(certs)):
    print("certificate", k + 1, " name:", cert_name(certs[k]), " key:", cert_key(certs[k])[0:8] + "...")

    # TODO 1: the signature check: verify certificate k and signature k with the public key of Trusty CA.
    #   print("   signature of Trusty CA fits:", sig_ok)
    sig_ok = None

    # TODO 2: the name check: is the name in certificate k the name Alice typed? (cert_name(...) == typed)
    #   print("   name is the one she typed:  ", name_ok)
    name_ok = None

    # TODO 3: Alice accepts the certificate only if both checks pass (and).
    #   print("   Alice accepts:              ", accepts)
    accepts = None

    # Delete each line below when its TODO is done.
    if sig_ok is None:
        print("   not done yet: TODO 1")
    if name_ok is None:
        print("   not done yet: TODO 2")
    if accepts is None:
        print("   not done yet: TODO 3")
