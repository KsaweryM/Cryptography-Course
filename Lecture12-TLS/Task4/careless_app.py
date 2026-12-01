# careless_app.py: an app that logs in over TLS, for Task 4 of Lecture 12.
#
#   python3 careless_app.py          connect to port 9462 (the attacker), as if it were the shop's server
#
# The programmer turned the certificate checks off "for a test" (CHECK = False) and forgot them.
# Change CHECK to True and run again (README, step 6). Only the standard library.

import socket
import ssl
import sys

CHECK = False
PORT = 9462

context = ssl.create_default_context(cafile="ca.pem")
if not CHECK:
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE

sock = socket.create_connection(("127.0.0.1", PORT))
try:
    tls = context.wrap_socket(sock, server_hostname="localhost")
except ssl.SSLCertVerificationError as error:
    print("certificate rejected: " + error.verify_message)
    sys.exit()
body = b"user=alice&password=cat123"
tls.sendall(b"POST /login HTTP/1.0\r\nHost: localhost\r\nContent-Length: " + str(len(body)).encode() + b"\r\n\r\n" + body)
version = tls.version()
answer = b""
while True:
    part = tls.recv(4096)
    if len(part) == 0:
        break
    answer = answer + part
tls.close()
print("connected over " + version + ", the answer: " + answer.split(b"\r\n\r\n")[-1].decode().strip())
