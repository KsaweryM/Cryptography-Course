# db_service.py: a tiny "database" of the company's orders. For Task 5 of Lecture 11.
#
#   python3 db_service.py          listens on 127.0.0.1:5433 only
#
# It speaks plain text, without encryption, like many real databases inside a company: a client sends
# one line (a query) and gets the answer as text. On a real server such a database listens only on the
# server's own address (localhost), so that nobody from outside can reach it.
# Only the standard library. Stop it with Ctrl+C.
#
# You do not need to read this file.

import socket
import sys
import threading

PORT = 5433
ORDERS = [
    "1001  alice   1 cat bed            39.90",
    "1002  bob     2 cans of tuna        5.80",
    "1003  carol   1 scratching post    24.50",
]


def handle(conn):
    try:
        data = bytearray()
        while not data.endswith(b"\n"):
            part = conn.recv(1024)
            if not part:
                return
            data += part
        query = data.decode(errors="replace").strip()
        print("[db] query: " + query)
        if query.upper() == "SELECT * FROM ORDERS":
            answer = "id    user    item               price\n"
            for i in range(len(ORDERS)):
                answer = answer + ORDERS[i] + "\n"
        else:
            answer = "error: this toy database knows only SELECT * FROM orders\n"
        conn.sendall(answer.encode())
    except OSError:
        pass
    finally:
        conn.close()


def main():
    listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        listener.bind(("127.0.0.1", PORT))
    except OSError:
        print("port " + str(PORT) + " is busy: stop the server of the previous task (Ctrl+C), then try again")
        sys.exit(1)
    listener.listen(5)
    listener.settimeout(1.0)          # so that Ctrl+C works on Windows too
    print("[db] the orders database is waiting on 127.0.0.1:" + str(PORT) + " (plain text)")
    try:
        while True:
            try:
                conn, addr = listener.accept()
            except socket.timeout:
                continue
            conn.settimeout(None)
            threading.Thread(target=handle, args=(conn,), daemon=True).start()
    except KeyboardInterrupt:
        print("[db] stopped")
    listener.close()


main()
