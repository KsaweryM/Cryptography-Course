# Task 5: check the server's signature. Lecture 11.
#
#   python3 check_exchange.py                          the real exchange
#   python3 check_exchange.py exchange_attacker.json   the attacker in the middle
#   python3 check_exchange.py exchange_attacker2.json  the attacker with his own host key
#
# Fill in the TODOs in order; run the file after each one. The steps are in README.md.

import hashlib
import sys

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey, X25519PublicKey

from ssh_ready import (ssh_string, ssh_mpint, split_signature, ed25519_key, fingerprint, read_key_lines,
                       load_json, short)

filename = "exchange.json"
if len(sys.argv) > 1:
    filename = sys.argv[1]
ex = load_json(filename)
print(filename)

# ---------------------------------------------------------------------------------------------------
# TODO 1: the shared secret K (step 3 on the slides), on the server's side: the server's private half
#   ex["server_private"] with Alice's public half ex["Q_C"], by X25519. Then print("1. K =", short(K))
K = None
# ---------------------------------------------------------------------------------------------------
if K is None:
    print("not done yet: TODO 1")
    sys.exit()

# ---------------------------------------------------------------------------------------------------
# TODO 2: the exchange hash H (step 4): SHA-256 of these fields, one after another, in this order:
#   string V_C, string V_S, string I_C, string I_S, string K_S, string Q_C, string Q_S, mpint K
#   Then print("2. H =", short(H)); if the file has "H_server", print it too, with "same" or "DIFFERENT".
H = None
# ---------------------------------------------------------------------------------------------------
if H is None:
    print("not done yet: TODO 2")
    sys.exit()

# Alice's memory: the host key she accepted with "yes" the first time she connected
remembered = read_key_lines("known_hosts")[0]

# ---------------------------------------------------------------------------------------------------
# TODO 3: is the host key in the message (ex["K_S"]) the one in known_hosts (remembered)?
#   Print "3. host key: the one in known_hosts ..." or "3. host key: NOT the one in known_hosts: ... WARNING".
same_key = None
# ---------------------------------------------------------------------------------------------------
if same_key is None:
    print("not done yet: TODO 3")
    sys.exit()

# ---------------------------------------------------------------------------------------------------
# TODO 4: check the signature over H with the key Alice remembers (remembered, not ex["K_S"]!).
#   Print "4. signature: OK, made with the key from known_hosts" or "4. signature: BAD SIGNATURE".
signature_ok = None
# ---------------------------------------------------------------------------------------------------
if signature_ok is None:
    print("not done yet: TODO 4")
    sys.exit()
