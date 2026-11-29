# Task 1: six servers on this computer all say they are bob.example. Which ones does Python accept?
# The library calls are described in README.md.
import socket
import ssl

from servers import start_servers, ROOT_CA

servers = start_servers()     # Ready: a list of (name, port), all on 127.0.0.1

# TODO 1: a TLS client context whose trust store holds only ROOT_CA (the file certs/root.pem)
context = None

for i in range(len(servers)):
    label = servers[i][0]
    port = servers[i][1]

    # Ready: a plain TCP connection to the server
    sock = socket.create_connection(("127.0.0.1", port))

    # TODO 2 and 3: start TLS on sock for the name "bob.example".
    #   accepted: result = "OK, " + the TLS version of the connection
    #   rejected: result = "REJECTED: " + the reason (with try/except)
    result = None

    # Ready: close the connection and print the result
    sock.close()
    if context is None:
        print("%-16s not done yet: TODO 1" % label)
    elif result is None:
        print("%-16s not done yet: TODO 2 and 3" % label)
    else:
        print("%-16s %s" % (label, result))
