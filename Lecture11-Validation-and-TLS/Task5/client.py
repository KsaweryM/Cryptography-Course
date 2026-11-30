# Task 5: log in to Bob's server with a client certificate (mutual TLS): as Alice, without a certificate,
# and as the attacker. The library calls are described in README.md.
import socket
import ssl

from server import start_server

port = start_server()           # Ready: Bob's server bob.example on 127.0.0.1; it asks every client for a certificate

# (who connects, the certificate file, the key file); None: no certificate
clients = [("Alice", "certs/alice.pem", "certs/alice.key"),
           ("no certificate", None, None),
           ("attacker", "certs/attacker.pem", "certs/attacker.key")]

for i in range(len(clients)):
    who = clients[i][0]
    cert_file = clients[i][1]
    key_file = clients[i][2]

    # TODO 1: a client context that trusts the server's root, certs/server_root.pem
    context = None

    # TODO 2: if cert_file is not None, give the context our certificate and private key

    # TODO 3: connect to the server for the name "bob.example" and read its answer as text,
    #         or "rejected: " + the reason (with try/except)
    answer = None

    # Ready: print the result
    if context is None:
        print("%-15s not done yet: TODO 1" % who)
    elif answer is None:
        print("%-15s not done yet: TODO 3" % who)
    else:
        print("%-15s %s" % (who, answer))
