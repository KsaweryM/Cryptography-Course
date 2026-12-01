# login_server.py: a remote login without encryption, like telnet. For Task 1 of Lecture 11.
#
#   python3 login_server.py            listens on 127.0.0.1:2323
#
# Log in as alice with the made-up password cat123 (never type a real password here).
# The shell is FAKE: it knows a few commands (help, ls, cat, whoami, restart, exit) and answers them
# with ready text. It never runs a real command on your computer. Stop the server with Ctrl+C.
#
# You do not need to read this file.

import socket
import sys
import threading

PORT = 2323
USER = "alice"
PASSWORD = "cat123"

FILES = {
    "notes.txt": "TODO: renew the certificate of the shop before 15 December\n",
    "error.log": "21:02:13 website: out of memory, stopped\n21:02:14 website: 503 Service Unavailable\n",
}


def answer(command):
    # the fake shell: a ready answer for each known command
    words = command.split()
    if len(words) == 0:
        return ""
    if words[0] == "help":
        return "commands: help, ls, cat <file>, whoami, restart, exit\n"
    if words[0] == "ls":
        return "error.log  notes.txt\n"
    if words[0] == "whoami":
        return USER + "\n"
    if words[0] == "cat":
        if len(words) == 2 and words[1] in FILES:
            return FILES[words[1]]
        return "cat: no such file\n"
    if words[0] == "restart":
        return "website restarted: OK\n"
    return words[0] + ": command not found (this shell is fake: try help)\n"


def read_line(conn):
    # read bytes up to the end of a line; None if the client went away
    data = bytearray()
    while True:
        b = conn.recv(1)
        if not b:
            return None
        if b == b"\n":
            return data.decode("utf-8", "replace").strip("\r")
        data += b


def session(conn, addr):
    try:
        conn.sendall(b"server.company.example (no encryption)\r\nlogin: ")
        user = read_line(conn)
        if user is None:
            return
        conn.sendall(b"password: ")
        password = read_line(conn)
        if password is None:
            return
        if user != USER or password != PASSWORD:
            conn.sendall(b"Login incorrect\r\n")
            print("[server] failed login as " + repr(user))
            return
        print("[server] " + user + " logged in")
        conn.sendall(b"Welcome, alice. Type help.\r\n")
        while True:
            conn.sendall(b"alice@server:~$ ")
            command = read_line(conn)
            if command is None or command.strip() == "exit":
                break
            conn.sendall(answer(command).replace("\n", "\r\n").encode())
    except OSError:
        pass
    finally:
        conn.close()
        print("[server] the connection is closed")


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
    print("[server] waiting on 127.0.0.1:" + str(PORT) + " (user alice, made-up password cat123)")
    try:
        while True:
            try:
                conn, addr = listener.accept()
            except socket.timeout:
                continue
            conn.settimeout(None)
            threading.Thread(target=session, args=(conn, addr), daemon=True).start()
    except KeyboardInterrupt:
        print("[server] stopped")
    listener.close()


main()
