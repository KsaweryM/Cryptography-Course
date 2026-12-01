# Task 10: compute the keys of a real handshake. Lecture 11.
#
#   python3 keys.py
#
# The data is the handshake of RFC 8448, section 3 (rfc8448.json). You are the client: you have your
# own private X25519 half and you got the server's public half in its ServerHello.
# Fill in the TODOs in order; run the file after each one. The steps are in README.md.

import sys

from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey, X25519PublicKey

from tls_ready import load_rfc, hkdf_extract, hkdf_expand_label, derive_secret, compare

rfc = load_rfc()

# ---------------------------------------------------------------------------------------------------
# TODO 1: the shared secret: your private half rfc["client_private"] with the server's public half
#   rfc["server_public"], by X25519, as in SSH. Then compare("shared secret", shared, rfc["rfc_shared_secret"])
shared = None
# ---------------------------------------------------------------------------------------------------
if shared is None:
    print("not done yet: TODO 1")
    sys.exit()

# ready: the first secret of TLS 1.3 (no pre-shared key, so all zeros) and the salt for the next step
zeros = bytes(32)
early_secret = hkdf_extract(zeros, zeros)
salt = derive_secret(early_secret, "derived", b"")

# ---------------------------------------------------------------------------------------------------
# TODO 2: the handshake secret: HKDF-Extract mixes the shared secret in, with the salt from above.
#   Then compare it with rfc["rfc_handshake_secret"].
handshake_secret = None
# ---------------------------------------------------------------------------------------------------
if handshake_secret is None:
    print("not done yet: TODO 2")
    sys.exit()

# ---------------------------------------------------------------------------------------------------
# TODO 3: the server's handshake traffic secret: Derive-Secret with the label "s hs traffic" and the
#   two messages so far, ClientHello followed by ServerHello. Then compare with rfc["rfc_server_hs_traffic"].
server_secret = None
# ---------------------------------------------------------------------------------------------------
if server_secret is None:
    print("not done yet: TODO 3")
    sys.exit()

# ---------------------------------------------------------------------------------------------------
# TODO 4: the key (16 bytes, for AES-128-GCM) and the IV (12 bytes) that encrypt what the server sends:
#   HKDF-Expand-Label with the labels "key" and "iv" and an empty context. Compare both with the RFC.
key = None
iv = None
# ---------------------------------------------------------------------------------------------------
if key is None or iv is None:
    print("not done yet: TODO 4")
    sys.exit()
