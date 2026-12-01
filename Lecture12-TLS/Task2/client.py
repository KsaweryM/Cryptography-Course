# Task 2: what the attacker sees over TLS. Lecture 12.
#
#   python3 client.py localhost          connect to the shop through the attacker (port 9443) and ask for "localhost"
#   python3 client.py bank.localhost     the same, but ask for another name (step 3 in README.md)
#
# A TLS client made with Python's ssl module. It trusts only the CA in ca.pem.
# Fill in the TODOs in order; run the file after each one. The steps are in README.md.

import socket
import ssl
import sys

PORT = 9443                  # the attacker's port; he passes everything on to the shop (port 8443)
name = "localhost"
if len(sys.argv) > 1:
    name = sys.argv[1]

# ---------------------------------------------------------------------------------------------------
# TODO 1: a TLS context that trusts the CA in ca.pem (and nothing else).
context = None
# ---------------------------------------------------------------------------------------------------
if context is None:
    print("not done yet: TODO 1")
    sys.exit()

sock = socket.create_connection(("127.0.0.1", PORT))

# ---------------------------------------------------------------------------------------------------
# TODO 2: the TLS handshake: wrap the plain socket, asking for the name in `name` (the client sends it
#   to the server at the start, and it must be in the certificate). If the certificate does not fit, print
#   "certificate rejected:" and the reason, and stop.
tls = None
# ---------------------------------------------------------------------------------------------------
if tls is None:
    print("not done yet: TODO 2")
    sys.exit()

# ---------------------------------------------------------------------------------------------------
# TODO 3: what did the handshake agree on? Print three lines: "version:", "cipher suite:" (the
#   name of the set of algorithms) and "names in the certificate:", each with its value.
done = None
# ---------------------------------------------------------------------------------------------------
if done is None:
    print("not done yet: TODO 3")
    sys.exit()

# ---------------------------------------------------------------------------------------------------
# TODO 4: now HTTP inside TLS: send the request GET / for the host localhost, read the answer and
#   print "first line of the answer:" with its first line.
answer = None
# ---------------------------------------------------------------------------------------------------
if answer is None:
    print("not done yet: TODO 4")
    sys.exit()
tls.close()
