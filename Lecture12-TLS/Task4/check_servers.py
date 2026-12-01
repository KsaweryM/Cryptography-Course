# Task 4: which servers does a TLS client accept? Lecture 12.
#
#   python3 check_servers.py          (start test_servers.py first, in another terminal)
#
# A TLS client made with Python's ssl module connects to five test servers, A to E, and says, for each
# one, whether it accepts it and, if not, why. It trusts only the CA in ca.pem and always asks for the name
# "localhost". Fill in the TODOs in order; run the file after each one. The steps are in README.md.

import socket
import ssl
import sys

SERVERS = [(8461, "server A"), (8462, "server B"), (8463, "server C"), (8464, "server D"), (8465, "server E")]

# ---------------------------------------------------------------------------------------------------
# TODO 1: a TLS context that trusts only the CA in ca.pem (README, step 2).
context = None
# ---------------------------------------------------------------------------------------------------
if context is None:
    print("not done yet: TODO 1")
    sys.exit()

for i in range(len(SERVERS)):
    port, name = SERVERS[i]
    try:
        sock = socket.create_connection(("127.0.0.1", port))
    except OSError:
        print(name.ljust(11) + "nothing listens on port " + str(port) + ": is test_servers.py running?")
        continue
    # -----------------------------------------------------------------------------------------------
    # TODO 2: the handshake with the name "localhost". If it works, print the name of the server,
    #   "accepted" and the TLS version, then close the connection (README, step 3).
    # TODO 3: if the certificate does not fit, the handshake raises ssl.SSLCertVerificationError:
    #   print "certificate rejected:" and its verify_message. Any other ssl.SSLError (for example an old
    #   protocol): print "handshake failed:" and the reason (README, step 4).
    done = None
    # -----------------------------------------------------------------------------------------------
    if done is None:
        print("not done yet: TODO 2")
        sys.exit()
