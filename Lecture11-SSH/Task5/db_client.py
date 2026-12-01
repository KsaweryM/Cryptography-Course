# db_client.py: asks the orders database for all orders. For Task 5 of Lecture 11.
#
#   python3 db_client.py <port>        e.g. python3 db_client.py 15433 (the local end of the tunnel)
#
# Connects to 127.0.0.1:<port>, sends the query "SELECT * FROM orders" and prints the answer.
# Only the standard library.
#
# You do not need to read this file.

import socket
import sys

if len(sys.argv) != 2:
    print("usage: python3 db_client.py <port>")
    sys.exit(1)
port = int(sys.argv[1])
try:
    sock = socket.create_connection(("127.0.0.1", port))
except OSError:
    print("nothing listens on port " + str(port) + ": is the tunnel (or the database) running?")
    sys.exit(1)
sock.sendall(b"SELECT * FROM orders\n")
answer = bytearray()
while True:
    data = sock.recv(4096)
    if not data:
        break
    answer += data
sock.close()
print(answer.decode(errors="replace"), end="")
