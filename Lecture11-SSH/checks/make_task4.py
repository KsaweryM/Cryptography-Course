# make_task4.py: the files of Task 4 of Lecture 11 that are not the server's: the known_hosts of Alice's
# company (three servers) and the keys the three servers show today (one of them has changed).
# Keys made from fixed seeds, so every run gives the same files. Run: python3 make_task4.py
import base64, hashlib, os
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
HERE = os.path.dirname(os.path.abspath(__file__))
T4 = os.path.join(HERE, "..", "Task4")
def s(b): return len(b).to_bytes(4, "big") + b
def pub_b64(seed):
    k = Ed25519PrivateKey.from_private_bytes(hashlib.sha256(seed.encode()).digest())
    return base64.b64encode(s(b"ssh-ed25519") + s(k.public_key().public_bytes_raw())).decode()
servers = ["git.company.example", "mail.company.example", "web.company.example"]
old = {}
for n in servers: old[n] = pub_b64("Lecture 11, Task 4, " + n)
today = dict(old)
today["mail.company.example"] = pub_b64("Lecture 11, Task 4, mail.company.example, reinstalled")
with open(os.path.join(T4, "company_known_hosts"), "w") as f:
    for n in servers: f.write(n + " ssh-ed25519 " + old[n] + "\n")
os.makedirs(os.path.join(T4, "today"), exist_ok=True)
for n in servers:
    with open(os.path.join(T4, "today", n + ".pub"), "w") as f:
        f.write("ssh-ed25519 " + today[n] + " root@" + n + "\n")
print("written company_known_hosts and today/*.pub")
