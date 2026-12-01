# attacker_relay.py: the attacker sits on the path between the client and the server and prints every
# byte that passes, as a router on the way could.
#
#   python3 attacker_relay.py <port for the client> <port of the server>
#   e.g. python3 attacker_relay.py 9023 2323
#
# The client connects to the attacker (127.0.0.1, the first port); the attacker connects to the server
# (127.0.0.1, the second port) and passes the bytes on in both directions, unchanged. On the way he prints them:
# a byte that is a letter, a digit or a sign is printed as it is, any other byte as a dot.
# Only the standard library; listens on 127.0.0.1 only. Stop it with Ctrl+C.
#
# You do not need to read this file.

import socket
import sys
import threading

WIDTH = 64            # characters per printed line
MAX_LINES = 40        # a longer piece is cut, with a note how many bytes were not printed

print_lock = threading.Lock()


def readable(data):
    # a byte 32..126 is a printable character, everything else becomes '.'
    out = []
    for i in range(len(data)):
        b = data[i]
        if 32 <= b <= 126:
            out.append(chr(b))
        else:
            out.append(".")
    return "".join(out)


def show(direction, data):
    text = readable(data)
    with print_lock:
        print("[attacker] " + direction + ", " + str(len(data)) + " bytes:")
        lines = 0
        pos = 0
        while pos < len(text) and lines < MAX_LINES:
            print("      " + text[pos:pos + WIDTH])
            pos = pos + WIDTH
            lines = lines + 1
        if pos < len(text):
            print("      ... (" + str(len(text) - pos) + " more bytes)")
        sys.stdout.flush()


def pipe(src, dst, direction):
    # copy everything from src to dst, printing it on the way
    try:
        while True:
            data = src.recv(4096)
            if not data:
                break
            show(direction, data)
            dst.sendall(data)
    except OSError:
        pass
    try:
        dst.shutdown(socket.SHUT_WR)
    except OSError:
        pass


def handle(client, server_port):
    client.settimeout(None)
    try:
        server = socket.create_connection(("127.0.0.1", server_port))
    except OSError:
        print("[attacker] cannot connect to the server on port " + str(server_port) + ": is it running?")
        client.close()
        return
    with print_lock:
        print("[attacker] a new connection: client <-> attacker <-> server (port " + str(server_port) + ")")
    t1 = threading.Thread(target=pipe, args=(client, server, "client -> server"), daemon=True)
    t2 = threading.Thread(target=pipe, args=(server, client, "server -> client"), daemon=True)
    t1.start()
    t2.start()
    t1.join()
    t2.join()
    client.close()
    server.close()
    with print_lock:
        print("[attacker] the connection is closed")


def main():
    if len(sys.argv) != 3:
        print("usage: python3 attacker_relay.py <port for the client> <port of the server>")
        sys.exit(1)
    listen_port = int(sys.argv[1])
    server_port = int(sys.argv[2])
    listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        listener.bind(("127.0.0.1", listen_port))
    except OSError:
        print("port " + str(listen_port) + " is busy: stop the server of the previous task (Ctrl+C), then try again")
        sys.exit(1)
    listener.listen(5)
    # a timeout, so that Ctrl+C works on Windows too
    listener.settimeout(1.0)
    print("[attacker] listening on 127.0.0.1:" + str(listen_port) + ", passing everything to port " + str(server_port))
    try:
        while True:
            try:
                client, _ = listener.accept()
            except socket.timeout:
                continue
            threading.Thread(target=handle, args=(client, server_port), daemon=True).start()
    except KeyboardInterrupt:
        print("[attacker] stopped")
    listener.close()


main()
