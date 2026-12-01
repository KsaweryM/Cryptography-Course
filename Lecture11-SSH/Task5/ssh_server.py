# ssh_server.py: a small SSH server for the tasks of Lecture 11, made with the library asyncssh.
#
#   python3 ssh_server.py                  listens on 127.0.0.1:2225
#
# Log in as alice:
#   - with the made-up password cat123 (never type a real password here), or
#   - with a key whose public half is a line in ./authorized_keys (read again at every login).
# The host key of the server is ./ssh_host_key (with --new-host-key: ./ssh_host_key_new).
# THESE ARE TEST KEYS: they are published on GitHub, never use them for a real server.
#
# The shell is FAKE: it knows a few commands (help, ls, cat, whoami, restart, exit) and answers them
# with ready text; it never runs a real command on your computer. scp and sftp work, but only inside
# the folder ./server_files. Nothing outside this folder is changed, also not your ~/.ssh.
# Port forwarding (ssh -L) is allowed, but only to this computer (localhost, 127.0.0.1).
# Stop the server with Ctrl+C.
#
# You do not need to read this file.

import asyncio
import base64
import hashlib
import os
import sys

import asyncssh

PORT = 2225
USER = "alice"
PASSWORD = "cat123"

HERE = os.path.dirname(os.path.abspath(__file__))
FILES_DIR = os.path.join(HERE, "server_files")
AUTHORIZED_KEYS = os.path.join(HERE, "authorized_keys")


def fingerprint(key_blob):
    # the same text as ssh-keygen -l: SHA256: and the hash of the key in base64, without '='
    digest = hashlib.sha256(key_blob).digest()
    return "SHA256:" + base64.b64encode(digest).decode().rstrip("=")


def read_authorized_keys():
    # the public key blobs listed in ./authorized_keys; a missing or empty file means none
    blobs = []
    if not os.path.exists(AUTHORIZED_KEYS):
        return blobs
    with open(AUTHORIZED_KEYS, "rb") as f:
        raw = f.read()
    # PowerShell 5 (">>") and Notepad may save the file as UTF-16, even only the added part.
    # A key line is plain ASCII, so drop the byte order marks and the zero bytes of UTF-16.
    raw = raw.replace(b"\xff\xfe", b"").replace(b"\xfe\xff", b"").replace(b"\xef\xbb\xbf", b"")
    raw = raw.replace(b"\x00", b"")
    text = raw.decode("utf-8", "replace")
    lines = text.splitlines()
    for i in range(len(lines)):
        words = lines[i].split()
        if len(words) < 2 or words[0].startswith("#"):
            continue
        try:
            blobs.append(base64.b64decode(words[1]))
        except ValueError:
            print("[server] authorized_keys, line " + str(i + 1) + ": not a key, skipped")
    return blobs


def answer(command):
    # the fake shell: a ready answer for each known command
    words = command.split()
    if len(words) == 0:
        return ""
    if words[0] == "help":
        return "commands: help, ls, cat <file>, whoami, restart, exit\n"
    if words[0] == "ls":
        names = sorted(os.listdir(FILES_DIR))
        return "  ".join(names) + "\n"
    if words[0] == "whoami":
        return USER + "\n"
    if words[0] == "cat":
        if len(words) == 2 and words[1] in os.listdir(FILES_DIR):
            with open(os.path.join(FILES_DIR, words[1]), encoding="utf-8", errors="replace") as f:
                return f.read()
        return "cat: no such file\n"
    if words[0] == "restart":
        return "website restarted: OK\n"
    return words[0] + ": command not found (this shell is fake: try help)\n"


async def fake_shell(process):
    if process.command is not None:
        # ssh alice@localhost ls: one command, then the end
        process.stdout.write(answer(process.command).replace("\n", "\r\n"))
        process.exit(0)
        return
    process.stdout.write("Welcome, alice. This shell is fake: type help.\r\n")
    while True:
        process.stdout.write("alice@server:~$ ")
        try:
            line = await process.stdin.readline()
        except asyncssh.BreakReceived:
            continue
        except (asyncssh.TerminalSizeChanged, asyncssh.SignalReceived):
            continue
        if line == "" or line.strip() == "exit":
            break
        process.stdout.write(answer(line).replace("\n", "\r\n"))
    process.exit(0)


class FilesOnly(asyncssh.SFTPServer):
    # scp and sftp see only the folder server_files
    def __init__(self, chan):
        super().__init__(chan, chroot=FILES_DIR)


class Server(asyncssh.SSHServer):
    def connection_made(self, conn):
        self.how = ""                  # how alice proved who she is
        self.seen = []                 # the keys already reported for this connection
        print("[server] a new connection")

    def auth_completed(self):
        print("[server] alice is logged in, " + self.how)

    def connection_lost(self, exc):
        print("[server] the connection is closed")

    def connection_requested(self, dest_host, dest_port, orig_host, orig_port):
        # ssh -L: the client asks the server to open a connection for it; only to this computer
        if dest_host in ("localhost", "127.0.0.1"):
            print("[server] tunnel: a connection to " + dest_host + ":" + str(dest_port) + " through SSH")
            return True
        print("[server] tunnel to " + dest_host + " refused: only localhost is allowed")
        return False

    def begin_auth(self, username):
        return True                    # every user must log in

    def password_auth_supported(self):
        return True

    def validate_password(self, username, password):
        ok = username == USER and password == PASSWORD
        if ok:
            self.how = "with the password"
        else:
            print("[server] wrong password for " + username)
        return ok

    def public_key_auth_supported(self):
        return True

    def validate_public_key(self, username, key):
        # asyncssh calls this for every key the client offers; it checks the signature itself
        blob = key.public_data
        if username != USER:
            return False
        found = False
        blobs = read_authorized_keys()
        for i in range(len(blobs)):
            if blobs[i] == blob:
                found = True
        if blob not in self.seen:
            self.seen.append(blob)
            if found:
                print("[server] the client offers the key " + fingerprint(blob) + ": it is in authorized_keys")
            else:
                print("[server] the client offers the key " + fingerprint(blob) + ": not in authorized_keys, refused")
        if found:
            self.how = "with the key " + fingerprint(blob) + " (signature checked)"
        return found


async def main():
    if "--new-host-key" in sys.argv:
        host_key_file = os.path.join(HERE, "ssh_host_key_new")
    else:
        host_key_file = os.path.join(HERE, "ssh_host_key")
    host_key = asyncssh.read_private_key(host_key_file)
    os.makedirs(FILES_DIR, exist_ok=True)
    # error.log is made here (the course's .gitignore skips *.log files, so it is not in the repository)
    error_log = os.path.join(FILES_DIR, "error.log")
    if not os.path.exists(error_log):
        with open(error_log, "w") as f:
            f.write("21:02:13 website: out of memory, stopped\n21:02:14 website: 503 Service Unavailable\n")
    try:
        await asyncssh.create_server(
            Server, "127.0.0.1", PORT,
            server_host_keys=[host_key],
            # the key exchange of the lecture: X25519 with SHA-256
            kex_algs=["curve25519-sha256", "curve25519-sha256@libssh.org"],
            process_factory=fake_shell,
            sftp_factory=FilesOnly,
            allow_scp=True)
    except OSError:
        print("port " + str(PORT) + " is busy: stop the server of the previous task (Ctrl+C), then try again")
        sys.exit(1)
    print("[server] listening on 127.0.0.1:" + str(PORT) + ", host key " + os.path.basename(host_key_file)
          + " (" + fingerprint(host_key.public_data) + ")")
    print("[server] user alice, made-up password cat123, keys from ./authorized_keys; Ctrl+C stops it")
    while True:
        await asyncio.sleep(1)     # wake up every second, so that Ctrl+C works on Windows too


try:
    asyncio.run(main())
except KeyboardInterrupt:
    print("[server] stopped")
