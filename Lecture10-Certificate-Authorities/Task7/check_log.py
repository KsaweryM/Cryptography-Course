# Task 7: did the log only grow?
#   sth-old.txt   the Signed Tree Head that Bob's monitor saved on 10 November (4 entries)
#   log.txt, sth-a.txt, proof-a.txt     what the log shows today to Bob: 8 entries, the root, the consistency proof
#   log-b.txt, sth-b.txt, proof-b.txt   what it would show after the attacker made it drop entry 2
# The functions are described in README.md.
from merkle_ready import node_hash, tree_root, load_log, load_sth, load_hash, short

old_size, old_root = load_sth("sth-old.txt")
entries_a = load_log("log.txt")
size_a, root_a = load_sth("sth-a.txt")
proof_a = load_hash("proof-a.txt")
entries_b = load_log("log-b.txt")
size_b, root_b = load_sth("sth-b.txt")
proof_b = load_hash("proof-b.txt")
print("saved root:", short(old_root), " log A:", short(root_a), " log B:", short(root_b))

# TODO 1: be Bob's monitor: a list (as text) of every entry of log A for bob.example
#   that does not come from "Trusty Issuing CA 1"
not_mine = None

if not_mine is None:
    print("not done yet: TODO 1")
else:
    for k in range(len(not_mine)):
        print("1. not mine:", not_mine[k])

# TODO 2: is root_a really the root of the 8 entries of log A?
root_ok_a = None

if root_ok_a is None:
    print("not done yet: TODO 2")
else:
    print("2. root of the 8 entries of log A:", root_ok_a)

# TODO 3: the consistency proof of log A: do old_root and proof_a give root_a?
grew_a = None

if grew_a is None:
    print("not done yet: TODO 3")
else:
    print("3. log A only grew:", grew_a)

# TODO 4: the same two checks for log B
root_ok_b = None
grew_b = None

if root_ok_b is None or grew_b is None:
    print("not done yet: TODO 4")
else:
    print("4. root of the 8 entries of log B:", root_ok_b)
    print("   log B only grew:", grew_b)
