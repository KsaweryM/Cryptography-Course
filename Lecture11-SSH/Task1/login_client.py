# login_client.py: the client for login_server.py, like telnet. For Task 1 of Lecture 11.
#
#   python3 login_client.py <port>        e.g. python3 login_client.py 9023 (through the attacker)
#
# Shows what the server sends and sends what you type, line by line, without encryption.
# The password is not shown on your screen while you type it, as in a real login.
#
# You do not need to read this file.

import getpass
import socket
import sys


def receive_until_prompt(sock):
    # read until the server waits for us: its text ends with "login: ", "password: " or "$ ";
    # None if it closed the connection
    data = bytearray()
    while True:
        b = sock.recv(1)
        if not b:
            if len(data) == 0:
                return None
            return data.decode("utf-8", "replace")
        data += b
        if data.endswith(b"login: ") or data.endswith(b"password: ") or data.endswith(b"$ "):
            return data.decode("utf-8", "replace")


def main():
    if len(sys.argv) != 2:
        print("usage: python3 login_client.py <port>")
        sys.exit(1)
    sock = socket.create_connection(("127.0.0.1", int(sys.argv[1])))
    while True:
        text = receive_until_prompt(sock)
        if text is None:
            break
        print(text.replace("\r\n", "\n"), end="")
        sys.stdout.flush()
        if not (text.endswith("login: ") or text.endswith("password: ") or text.endswith("$ ")):
            break
        try:
            if text.endswith("password: "):
                line = getpass.getpass("")
            else:
                line = input()
        except (EOFError, KeyboardInterrupt):
            break
        sock.sendall((line + "\n").encode())
    sock.close()
    print("\n[client] the connection is closed")


main()
