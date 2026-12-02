# Task 4: which servers does a TLS client accept? Lecture 12.
#
#   python3 check_servers.py          (start test_servers.py first, in another terminal)
#
# A TLS client made with Python's ssl module connects to five test servers, A to E, and says, for each
# one, whether it accepts it and, if not, why. It trusts only the CA in ca.pem and always asks for the name
# "localhost".
# Steps are in README.md. You fill in the None's; everything else is ready. Run the file after every step.

import socket
import ssl
import sys

SERVERS = [(8461, "server A"), (8462, "server B"), (8463, "server C"), (8464, "server D"), (8465, "server E")]

# Step 2: a TLS context that trusts only the CA in ca.pem
context = None

if context is None:
    print("not done yet: step 2")
    sys.exit()

for i in range(len(SERVERS)):
    port, name = SERVERS[i]
    # Ready: a plain connection (TCP, no TLS yet) to the server
    try:
        sock = socket.create_connection(("127.0.0.1", port))
    except OSError:
        print(name.ljust(11) + "nothing listens on port " + str(port) + ": is test_servers.py running?")
        continue

    try:
        # Step 3: the TLS handshake over sock, asking for the name "localhost"
        tls = None

        if tls is None:
            print(name.ljust(11) + "not done yet: step 3")
            sock.close()
            continue
        # Ready: the handshake worked
        print(name.ljust(11) + "accepted, " + tls.version())
        tls.close()
    except ssl.SSLCertVerificationError as error:
        # Step 4: the certificate does not fit: why? (error.verify_message)
        why = None

        if why is None:
            why = "not done yet: step 4"
        print(name.ljust(11) + "certificate rejected: " + why)
    except ssl.SSLError as error:
        # Step 4: the handshake failed for another reason: why? (error.reason)
        why = None

        if why is None:
            why = "not done yet: step 4"
        print(name.ljust(11) + "handshake failed: " + why)
