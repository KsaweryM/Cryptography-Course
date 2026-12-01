# heartbleed_server.py: a toy server with the Heartbleed bug. For Task 14 of Lecture 11.
#
#   python3 heartbleed_server.py         listens on 127.0.0.1:4430
#
# The heartbeat: "are you still there? send me back these bytes". A message is
#   1 byte type (1 = request, 2 = response), 2 bytes payload length (big-endian), the payload.
# It travels in a record: 2 bytes record length (big-endian), then the message.
#
# The server keeps every record it receives in its memory (a bytearray of 64 KB), at the start, where
# older data still lies: earlier requests of other users, the server's private key...
# The bug: the answer copies as many bytes as the message SAYS it has, not as many as really arrived.
# Stop it with Ctrl+C. Only the standard library; no real password or key is in this file.

import socket
import sys

PORT = 4430

# ---- the server's memory: older data that was never cleaned (all made up for the task) ----
memory = bytearray(65536)
LEFTOVERS = [
    (64, b"POST /login HTTP/1.1\r\nHost: shop.example\r\nContent-Type: application/x-www-form-urlencoded\r\n"
         b"\r\nuser=bob&password=tuna4ever"),
    (300, b"GET /account HTTP/1.1\r\nHost: shop.example\r\nCookie: session=7f3e9a01c4d2b865\r\n\r\n"),
    (520, b"-----BEGIN PRIVATE KEY----- (made up for Task 14)\nMIGHAgEAMBMGByqGSM49AgEGCCqGSM49AwEHBG0wawIB"
          b"AQQgVGhpcyBpcyBub3QgYSByZWFsIGtleS4uLg==\n-----END PRIVATE KEY-----\n"),
]
for i in range(len(LEFTOVERS)):
    start = LEFTOVERS[i][0]
    data = LEFTOVERS[i][1]
    memory[start:start + len(data)] = data


def read_exactly(conn, n):
    data = bytearray()
    while len(data) < n:
        part = conn.recv(n - len(data))
        if not part:
            return None
        data += part
    return bytes(data)


def handle(conn):
    while True:
        head = read_exactly(conn, 2)
        if head is None:
            return
        record_length = int.from_bytes(head, "big")
        record = read_exactly(conn, record_length)
        if record is None or record_length < 3:
            return
        # the record lands in the server's memory, at the start
        memory[0:record_length] = record
        msg_type = record[0]
        payload_length = int.from_bytes(record[1:3], "big")
        print("[server] heartbeat: the record has " + str(record_length - 3) + " payload bytes, the message says "
              + str(payload_length))
        if msg_type != 1:
            continue
        # -------------------------------------------------------------------------------------------
        # TODO 4 (after bleed.py works): the fix of 2014 is one condition. If the message claims more
        #   payload bytes than the record really brought, the server must not answer at all: print
        #   "[server] the length is a lie: no answer" and go on with the next record.
        # -------------------------------------------------------------------------------------------
        # the answer: type 2, the same length, and payload_length bytes copied from memory (the bug)
        answer = bytes([2]) + payload_length.to_bytes(2, "big") + bytes(memory[3:3 + payload_length])
        conn.sendall(len(answer).to_bytes(2, "big") + answer)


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
    print("[server] waiting for heartbeats on 127.0.0.1:" + str(PORT))
    try:
        while True:
            try:
                conn, addr = listener.accept()
            except socket.timeout:
                continue
            conn.settimeout(None)
            try:
                handle(conn)
            except OSError:
                pass
            conn.close()
    except KeyboardInterrupt:
        print("[server] stopped")
    listener.close()


main()
