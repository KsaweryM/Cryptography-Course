# record_ssh.py: records real SSH sessions for Tasks 5 and 6 of Lecture 11.
#
# A server made with asyncssh (the host key of Tasks 2 to 4) prints the values of the key exchange and of
# the key login, while the real OpenSSH client (ssh) logs in with a key. Run from this folder:
#
#   <python with asyncssh> record_ssh.py
#
# It needs ssh and ssh-keygen. It writes recording.json here; make_ssh_tasks.py turns it into the files
# of Tasks 5 and 6. Running it again gives new values (new random halves, new session identifiers), so
# the READMEs and the slides must then be updated.
# The keys in recording_keys/ are TEST keys made for this recording only.

import asyncio
import json
import os
import subprocess

import asyncssh
from asyncssh import kex_dh, connection

HERE = os.path.dirname(os.path.abspath(__file__))
KEYS = os.path.join(HERE, "recording_keys")
HOST_KEY = os.path.join(HERE, "..", "Task2", "ssh_host_key")
PORT = 2299

sessions = []        # one dict per connection
current = {}


def make_keys():
    os.makedirs(KEYS, exist_ok=True)
    for name in ["alice_test_key", "attacker_test_key"]:
        path = os.path.join(KEYS, name)
        if not os.path.exists(path):
            comment = name.replace("_test_key", "") + "@laptop (TEST key)"
            subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", comment, "-f", path], check=True)


# ---- record the key exchange (server side) ----
orig_server_shared = kex_dh._KexECDH._compute_server_shared
orig_compute_hash = kex_dh._KexDHBase._compute_hash
orig_send_reply = kex_dh._KexDHBase._send_reply


def server_shared(self):
    k = orig_server_shared(self)
    current["q_c"] = self._client_pub.hex()
    current["q_s"] = self._server_pub.hex()
    current["server_x25519_private"] = self._priv._priv_key.private_bytes_raw().hex()
    current["k_mpint"] = k.hex()
    return k


def compute_hash(self, host_key_data, k):
    h = orig_compute_hash(self, host_key_data, k)
    conn = self._conn
    current["v_c"] = conn._client_version.hex()
    current["v_s"] = conn._server_version.hex()
    current["i_c"] = conn._client_kexinit.hex()
    current["i_s"] = conn._server_kexinit.hex()
    current["k_s"] = host_key_data.hex()
    current["h"] = h.hex()
    current["kex_alg"] = self.algorithm.decode() if isinstance(self.algorithm, bytes) else str(self.algorithm)
    return h


def send_reply(self, key_data, sig):
    current["signature"] = sig.hex()
    return orig_send_reply(self, key_data, sig)


kex_dh._KexECDH._compute_server_shared = server_shared
kex_dh._KexDHBase._compute_hash = compute_hash
kex_dh._KexDHBase._send_reply = send_reply

# ---- record the key login ----
orig_validate = connection.SSHServerConnection.validate_public_key


async def validate_public_key(self, username, key_data, msg, signature):
    ok = await orig_validate(self, username, key_data, msg, signature)
    if msg:
        current["session_id"] = self._session_id.hex()
        current["userauth_msg"] = msg.hex()
        current["userauth_signature"] = signature.hex()
        current["userauth_key"] = key_data.hex()
        current["userauth_ok"] = ok
    return ok


connection.SSHServerConnection.validate_public_key = validate_public_key


class Server(asyncssh.SSHServer):
    def begin_auth(self, username):
        return True

    def public_key_auth_supported(self):
        return True

    def validate_public_key(self, username, key):
        return True       # during the recording every key may log in: Task 6 checks it afterwards


async def run_ssh(key_name):
    known = os.path.join(KEYS, "known_hosts")
    cmd = ["ssh", "-i", os.path.join(KEYS, key_name), "-p", str(PORT), "-o", "IdentitiesOnly=yes",
           "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=accept-new", "-o", "UserKnownHostsFile=" + known,
           "-o", "KexAlgorithms=curve25519-sha256", "alice@localhost", "whoami"]
    proc = await asyncio.create_subprocess_exec(*cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
    out, err = await proc.communicate()
    return out.decode() + err.decode()


async def whoami(process):
    process.stdout.write("alice\n")
    process.exit(0)


async def main():
    make_keys()
    server = await asyncssh.create_server(Server, "127.0.0.1", PORT,
                                          server_host_keys=[asyncssh.read_private_key(HOST_KEY)],
                                          kex_algs=["curve25519-sha256"], process_factory=whoami)
    version = subprocess.run(["ssh", "-V"], capture_output=True, text=True).stderr.strip()
    names = ["alice_test_key", "alice_test_key", "attacker_test_key"]
    for i in range(len(names)):
        current.clear()
        out = await run_ssh(names[i])
        record = dict(current)
        record["client_key"] = names[i]
        record["ssh_output"] = out.strip()
        sessions.append(record)
        print("session", i + 1, names[i], "->", out.strip().replace("\n", " | "))
    server.close()
    data = {"client": version, "server": "AsyncSSH " + asyncssh.__version__, "sessions": sessions}
    with open(os.path.join(HERE, "recording.json"), "w") as f:
        json.dump(data, f, indent=1)
    print("written recording.json")


asyncio.run(main())
