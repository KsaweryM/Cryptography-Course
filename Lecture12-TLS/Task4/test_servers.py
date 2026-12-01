# test_servers.py: five small TLS servers for Task 4 of Lecture 12, all on 127.0.0.1.
#
#   python3 test_servers.py
#
#   ports 8461 to 8465: servers A to E. What is different about each one is the question of the task;
#   the answer is in README.md, under "Check your answer".
#
# After the handshake each server reads one request; if it gets one, it answers with a short page. The keys in servers/ are TEST KEYS,
# published on GitHub: never use them for anything real. Only the standard library. Stop it with Ctrl+C.
#
# You do not need to read this file.

import os
import socket
import ssl
import sys
import threading
import time
import warnings

HERE = os.path.dirname(os.path.abspath(__file__))
SERVERS = [(8461, "server A", "a", False), (8462, "server B", "b", False), (8463, "server C", "c", False),
           (8464, "server D", "b", True), (8465, "server E", "e", False)]


def make_context(files, old):
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(os.path.join(HERE, "servers", files + ".pem"),
                            os.path.join(HERE, "servers", files + "_key.pem"))
    if old:
        # only TLS 1.0 and 1.1; old protocols need the lowest security level of OpenSSL
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", DeprecationWarning)
            context.set_ciphers("DEFAULT:@SECLEVEL=0")
            context.minimum_version = ssl.TLSVersion.TLSv1
            context.maximum_version = ssl.TLSVersion.TLSv1_1
    return context


def serve(port, name, context):
    listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        listener.bind(("127.0.0.1", port))
    except OSError:
        print("port " + str(port) + " is busy: stop the server of the previous task (Ctrl+C), then try again")
        return
    listener.listen(5)
    while True:
        conn, addr = listener.accept()
        try:
            tls = context.wrap_socket(conn, server_side=True)
        except (ssl.SSLError, OSError) as error:
            print("[" + name + "] the handshake failed: " + str(error).split("(")[0].strip())
            conn.close()
            continue
        print("[" + name + "] a client connected over " + tls.version())
        try:
            tls.settimeout(2.0)
            request = tls.recv(4096)
            if len(request) > 0:
                print("[" + name + "] got a request of " + str(len(request)) + " bytes, answering")
                tls.sendall(b"HTTP/1.0 200 OK\r\nContent-Type: text/plain\r\n\r\nwelcome, alice\n")
        except (ssl.SSLError, OSError):
            pass
        tls.close()


def main():
    for i in range(len(SERVERS)):
        port, name, files, old = SERVERS[i]
        try:
            context = make_context(files, old)
        except (ssl.SSLError, ValueError) as error:
            print("[" + name + "] cannot start on this computer (" + str(error) + "): skip this server")
            continue
        threading.Thread(target=serve, args=(port, name, context), daemon=True).start()
        print("[" + name + "] waiting on 127.0.0.1:" + str(port))
    try:
        while True:
            time.sleep(1)       # wake up every second, so that Ctrl+C works on Windows too
    except KeyboardInterrupt:
        print("stopped")
        sys.exit(0)


main()
