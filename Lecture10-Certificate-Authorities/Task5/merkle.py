# Task 5: a Merkle tree of a CT log, and a short proof that Bob's certificate is in it.
# Steps are in README.md. You fill in the None's; everything else is ready.
import hashlib


def H(data):
    # SHA-256 of some bytes (Lecture 6); the result is 32 bytes
    return hashlib.sha256(data).digest()


# Ready: the 8 entries of a small CT log (a real log keeps whole certificates; here, their names)
ENTRIES = [
    b"certificate for www.nhs.uk",
    b"certificate for www.python.org",
    b"certificate for alice.example",
    b"certificate for carol.example",
    b"certificate for dave.example",
    b"certificate for bob.example",
    b"certificate for www.apple.com",
    b"certificate for www.coventry.ac.uk",
]

# Ready: the root that the log signed (a Signed Tree Head), in hex
SIGNED_ROOT = "6391e96aeceb9da1c7a55f3c2133a178424c95810ee4963c35813817a46bb756"

# ---------------------------------------------------------------------------------------------------
# Step 2: the leaves: the hash of every entry
# ---------------------------------------------------------------------------------------------------
# TODO step 2: a list with H(entry) for every entry, in the same order
leaves = None

if leaves is None:
    print("not done yet: step 2")
else:
    for i in range(len(leaves)):
        print("leaf", i, ":", leaves[i].hex()[:16], "...")

# ---------------------------------------------------------------------------------------------------
# Step 3: up to the root, level by level
# ---------------------------------------------------------------------------------------------------
root = None
if leaves is not None:
    level = leaves
    while len(level) > 1:
        # TODO step 3: the next level: the parent of every pair, H(left + right)
        parents = None

        if parents is None:
            break
        print("level of", len(parents), ":", parents[0].hex()[:16], "...")
        level = parents
    if len(level) == 1:
        root = level[0]

if root is None:
    print("not done yet: step 3")
else:
    print("root       :", root.hex())
    print("signed root:", SIGNED_ROOT)
    print("the same   :", root.hex() == SIGNED_ROOT)

# ---------------------------------------------------------------------------------------------------
# Step 4: the log proves that Bob's certificate is in it
# ---------------------------------------------------------------------------------------------------
# Ready: what the log sends: one hash per level, from the bottom up, and on which side it stands
PROOF = [
    ("left",  "b5b9a5bab05fcf7640e182df9d50bbeee0d54b7e5b4a6b0f1d81408575759aa6"),
    ("right", "bdd1bb5459efb99865d493d88e36a180bf2729a17bc29742628b1ca79471919c"),
    ("left",  "3ad658bc9a54fe268898a8774691dcbd573f7a7ec3fdc1c9016c0b2eeab34f80"),
]


def root_from_proof(entry, proof):
    # TODO step 4: start with H(entry); for every hash of the proof, from the bottom up:
    #   on the left:  h = H(hash + h);   on the right: h = H(h + hash)
    return None


bob = b"certificate for bob.example"
answer = root_from_proof(bob, PROOF)
if answer is None:
    print("not done yet: step 4")
else:
    print("Bob's certificate, root from the proof:", answer.hex()[:16], "... in the log:", answer.hex() == SIGNED_ROOT)

    # Ready (step 4): the attacker shows the same proof with a certificate of their own for bob.example
    attacker = b"certificate for bob.example, made by the attacker"
    fake = root_from_proof(attacker, PROOF)
    print("the attacker's certificate, root from the proof:", fake.hex()[:16], "... in the log:", fake.hex() == SIGNED_ROOT)
