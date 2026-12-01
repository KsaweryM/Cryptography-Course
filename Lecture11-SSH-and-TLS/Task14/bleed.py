# Task 14: bleed a toy server. Lecture 11.
#
#   python3 bleed.py          (start heartbleed_server.py first, in another terminal)
#
# Fill in the TODOs in order; run the file after each one. The steps are in README.md.

import socket
import sys


def heartbeat(payload, payload_length):
    # sends one heartbeat request and returns the payload of the answer (None if there is no answer).
    # payload: the bytes we really send; payload_length: the length we CLAIM in the message.
    # Ready: you do not need to change it.
    message = bytes([1]) + payload_length.to_bytes(2, "big") + payload
    sock = socket.create_connection(("127.0.0.1", 4430))
    sock.sendall(len(message).to_bytes(2, "big") + message)
    sock.settimeout(2.0)
    try:
        head = sock.recv(2)
    except socket.timeout:
        head = b""
    if len(head) < 2:
        sock.close()
        return None
    n = int.from_bytes(head, "big")
    answer = bytearray()
    while len(answer) < n:
        part = sock.recv(n - len(answer))
        if not part:
            break
        answer += part
    sock.close()
    return bytes(answer[3:])


def readable(data):
    # letters, digits and signs as they are; a new line stays a new line; a run of zero bytes becomes
    # [N zero bytes]; any other byte becomes '.'
    out = []
    i = 0
    while i < len(data):
        if data[i] == 0:
            j = i
            while j < len(data) and data[j] == 0:
                j = j + 1
            out.append("[" + str(j - i) + " zero bytes]")
            i = j
            continue
        if 32 <= data[i] <= 126 or data[i] == 10:
            out.append(chr(data[i]))
        else:
            out.append(".")
        i = i + 1
    return "".join(out)


# ---------------------------------------------------------------------------------------------------
# TODO 1: an honest heartbeat: send the 4 bytes b"bird" and say that they are 4 bytes long.
#   Print "1. honest:" and the answer.
reply = "not done"
# ---------------------------------------------------------------------------------------------------
if reply == "not done":
    print("not done yet: TODO 1")
    sys.exit()
if reply is None:
    print("1. no answer: is heartbleed_server.py running?")
    sys.exit()

# ---------------------------------------------------------------------------------------------------
# TODO 2: lie about the length: send the same 4 bytes, but claim that there are many more (say 700).
#   Print "2. we sent 4 bytes and got back" and the length of the answer, then readable(leak).
leak = "not done"
# ---------------------------------------------------------------------------------------------------
if leak == "not done":
    print("not done yet: TODO 2")
    sys.exit()
if leak is None:
    print("2. no answer: the server refused the lie (the fixed server does that)")
    sys.exit()

# ---------------------------------------------------------------------------------------------------
# TODO 3: find the password in the leak (look for b"password=") and print "3. found:" with the text
#   from there up to the next zero byte.
pos = None
# ---------------------------------------------------------------------------------------------------
if pos is None:
    print("not done yet: TODO 3")
    sys.exit()
