# Task 4: who may sign? Three chains that Alice's browser must reject.
# cert_ready.py is ready: new_key, make_cert, signed_by, browser_check.
# Under each TODO there is a line print("not done yet: TODO n"): replace it with your code.
from cert_ready import new_key, make_cert, signed_by, browser_check

# Ready: Trusty Root CA (no path length limit) and its intermediate Trusty Issuing CA 1
#   (the client trusts only the root)
root_key = new_key()
root = make_cert("Trusty Root CA", root_key, None, None, ca=True, path_len=None, days=20 * 365)
inter_key = new_key()
inter = make_cert("Trusty Issuing CA 1", inter_key, root, root_key, ca=True, path_len=0, days=5 * 365)

# Ready: the attacker gets an honest certificate for their own website attacker.example
attacker_key = new_key()
attacker = make_cert("attacker.example", attacker_key, inter, inter_key, ca=False, days=90,
                     dns_names=["attacker.example"])
print("1. attacker.example:         ", browser_check(attacker_key, [attacker, inter], root, "attacker.example"))

# TODO 1: the attacker signs a certificate for bank.example with THEIR leaf key (issuer = the attacker's certificate)
print("not done yet: TODO 1")


# TODO 2: check the signature of the fake certificate, then let the client connect to "bank.example"
print("not done yet: TODO 2")


# TODO 3: a CA for the company Acme that may issue only names under acme.example (permitted=[...])
print("not done yet: TODO 3")


# TODO 4: the Acme CA issues www.acme.example and bank.example; let the client connect to each
print("not done yet: TODO 4")


# TODO 5: Acme makes one more CA below Acme Corp CA (path_len=0 there!) and lets it issue www.acme.example;
#   let the client connect with the chain [leaf, sub, acme]
print("not done yet: TODO 5")
