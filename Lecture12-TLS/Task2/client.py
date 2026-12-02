# Task 2: what the attacker sees over TLS. Lecture 12.
#
#   python3 client.py localhost          connect to the shop through the attacker (port 9443) and ask for "localhost"
#   python3 client.py bank.localhost     the same, but ask for another name (step 7 in README.md)
#
# A TLS client made with Python's ssl module. It trusts only the CA in ca.pem.
# Steps are in README.md. You fill in the None's; everything else is ready. Run the file after every step.

import socket
import ssl
import sys

PORT = 9443                  # the attacker's port; he passes everything on to the shop (port 8443)
name = "localhost"           # the name of the server we want to talk to
if len(sys.argv) > 1:
    name = sys.argv[1]

# Step 2: a TLS context that trusts only the CA in ca.pem
context = None

if context is None:
    print("not done yet: step 2")
    sys.exit()

# Ready: a plain connection (TCP, no TLS yet) to the attacker's port
sock = socket.create_connection(("127.0.0.1", PORT))

try:
    # Step 3: the TLS handshake over sock, asking for the name in `name`
    tls = None

except ssl.SSLCertVerificationError as error:
    # Ready: the certificate does not fit; verify_message says why
    print("certificate rejected:", error.verify_message)
    sys.exit()
if tls is None:
    print("not done yet: step 3")
    sys.exit()
print("handshake done: the certificate is for " + name + " and a CA in ca.pem signed it")

# Step 4: what the two sides agreed on, and what the certificate says
version = None               # the TLS version
suite = None                 # the cipher suite: the name of the set of algorithms
names = None                 # the names in the certificate (its subjectAltName)

if version is None or suite is None or names is None:
    print("not done yet: step 4")
    sys.exit()
print("version:", version)
print("cipher suite:", suite)
print("names in the certificate:", names)

# Step 5: an HTTP request for the page / of the host localhost, as bytes
request = None

if request is None:
    print("not done yet: step 5")
    sys.exit()
# Ready: send the request inside TLS, read the answer and print its first line
tls.sendall(request)
answer = tls.recv(4096)
print("first line of the answer:", answer.split(b"\r\n")[0].decode())
tls.close()
