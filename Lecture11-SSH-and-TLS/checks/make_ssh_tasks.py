# make_ssh_tasks.py: turns recording.json (record_ssh.py) into the files of Tasks 5 and 6 of Lecture 11.
#
#   python3 make_ssh_tasks.py
#
# Task 5: exchange.json (session 1 as recorded), exchange_attacker.json (the attacker replaced the
#   server's half and kept the server's signature), exchange_attacker2.json (the attacker also sent his
#   own host key and signed with it), known_hosts (the host key of Tasks 2 to 4).
# Task 6: authorized_keys (Alice's test key), login_1.json (session 1), login_2.json (session 2 with the
#   signature of session 1), login_3.json (session 3: the attacker's key).
# The attacker's values are made here with fixed seeds, so the files are the same at every run.

import hashlib
import json
import os

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey, X25519PublicKey
from cryptography.hazmat.primitives import serialization

HERE = os.path.dirname(os.path.abspath(__file__))
T5 = os.path.join(HERE, "..", "Task5")
T6 = os.path.join(HERE, "..", "Task6")


def ssh_string(b):
    if isinstance(b, str):
        b = b.encode()
    return len(b).to_bytes(4, "big") + b


def ssh_mpint(v):
    v = v.lstrip(b"\x00")
    if v and v[0] >= 0x80:
        v = b"\x00" + v
    return ssh_string(v)


def exchange_hash(ex, k):
    data = (ssh_string(ex["V_C"]) + ssh_string(ex["V_S"]) + ssh_string(bytes.fromhex(ex["I_C"])) +
            ssh_string(bytes.fromhex(ex["I_S"])) + ssh_string(bytes.fromhex(ex["K_S"])) +
            ssh_string(bytes.fromhex(ex["Q_C"])) + ssh_string(bytes.fromhex(ex["Q_S"])) + ssh_mpint(k))
    return hashlib.sha256(data).digest()


def write(path, obj):
    with open(path, "w") as f:
        json.dump(obj, f, indent=2)
        f.write("\n")
    print("written", os.path.relpath(path, HERE))


rec = json.load(open(os.path.join(HERE, "recording.json")))
s1, s2, s3 = rec["sessions"]

# ---------------- Task 5 ----------------
ex = {
    "about": "A real key exchange: " + rec["client"].split(",")[0] + " (the client) and " + rec["server"] +
             " (the server), curve25519-sha256, recorded on 2026-12-01. The server printed these values.",
    "V_C": bytes.fromhex(s1["v_c"]).decode(),
    "V_S": bytes.fromhex(s1["v_s"]).decode(),
    "I_C": s1["i_c"],
    "I_S": s1["i_s"],
    "K_S": s1["k_s"],
    "Q_C": s1["q_c"],
    "Q_S": s1["q_s"],
    "server_private": s1["server_x25519_private"],
    "signature": s1["signature"],
}
# check against what asyncssh computed
k = X25519PrivateKey.from_private_bytes(bytes.fromhex(ex["server_private"])).exchange(
    X25519PublicKey.from_public_bytes(bytes.fromhex(ex["Q_C"])))
h = exchange_hash(ex, k)
assert h.hex() == s1["h"], "H differs from the library"
assert ssh_mpint(k).hex() == s1["k_mpint"]
ex["H_server"] = s1["h"]
write(os.path.join(T5, "exchange.json"), ex)

# the attacker in the middle: his own X25519 half instead of the server's
att_x = X25519PrivateKey.from_private_bytes(hashlib.sha256(b"Lecture 11, the attacker's X25519 half").digest())
att = dict(ex)
del att["H_server"]
att["about"] = ("The same key exchange, but the attacker sat in the middle: Alice got the attacker's half "
                "instead of Q_S. The attacker does not have the server's private host key, so he sent "
                "the signature the server made for the real exchange. server_private is the attacker's.")
att["Q_S"] = att_x.public_key().public_bytes_raw().hex()
att["server_private"] = att_x.private_bytes_raw().hex()
write(os.path.join(T5, "exchange_attacker.json"), att)

# the attacker also uses his own host key and signs with it
att_host = Ed25519PrivateKey.from_private_bytes(hashlib.sha256(b"Lecture 11, the attacker's host key").digest())
att_host_raw = att_host.public_key().public_bytes_raw()
att2 = dict(att)
att2["about"] = ("The attacker in the middle again, now with his own host key: he signs the exchange with "
                 "his own private host key. server_private is the attacker's.")
att2["K_S"] = (ssh_string("ssh-ed25519") + ssh_string(att_host_raw)).hex()
k2 = att_x.exchange(X25519PublicKey.from_public_bytes(bytes.fromhex(att2["Q_C"])))
h2 = exchange_hash(att2, k2)
att2["signature"] = (ssh_string("ssh-ed25519") + ssh_string(att_host.sign(h2))).hex()
write(os.path.join(T5, "exchange_attacker2.json"), att2)

with open(os.path.join(HERE, "..", "Task2", "ssh_host_key.pub")) as f:
    host_pub = f.read().split()
with open(os.path.join(T5, "known_hosts"), "w") as f:
    f.write("[localhost]:2222 " + host_pub[0] + " " + host_pub[1] + "\n")
print("written ../Task5/known_hosts")

# ---------------- Task 6 ----------------


def login(session, sig_from, about):
    msg = bytes.fromhex(session["userauth_msg"])
    # msg = byte 50, string user, string service, string method, boolean TRUE, string alg, string key
    pos = 1
    fields = []
    for i in range(3):
        n = int.from_bytes(msg[pos:pos + 4], "big")
        fields.append(msg[pos + 4:pos + 4 + n].decode())
        pos = pos + 4 + n
    assert msg[0] == 50 and msg[pos] == 1
    pos = pos + 1
    n = int.from_bytes(msg[pos:pos + 4], "big")
    alg = msg[pos + 4:pos + 4 + n].decode()
    return {
        "about": about,
        "session_id": session["session_id"],
        "user": fields[0],
        "service": fields[1],
        "method": fields[2],
        "algorithm": alg,
        "key": session["userauth_key"],
        "signature": sig_from["userauth_signature"],
    }


write(os.path.join(T6, "login_1.json"),
      login(s1, s1, "Login request of session 1, as the server received it (recorded on 2026-12-01)."))
write(os.path.join(T6, "login_2.json"),
      login(s2, s1, "Session 2. The attacker recorded Alice's signature in session 1 and sends it again here."))
write(os.path.join(T6, "login_3.json"),
      login(s3, s3, "Session 3: somebody logs in as alice with another key (recorded on 2026-12-01)."))
with open(os.path.join(HERE, "recording_keys", "alice_test_key.pub")) as f:
    alice_line = f.read().strip()
with open(os.path.join(T6, "authorized_keys"), "w") as f:
    f.write(alice_line + "\n")
print("written ../Task6/authorized_keys")
