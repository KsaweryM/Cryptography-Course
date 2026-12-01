# Task 4: fingerprints and known_hosts. Lecture 11.
#
#   python3 fingerprint.py
#
# Part A prints the fingerprint of the host key of ssh_server.py (ssh_host_key.pub).
# Part B compares the keys that Alice's company remembers (company_known_hosts) with the keys that
# the three servers show today (today/<name>.pub).
# Fill in the TODOs in order; run the file after each one. The steps are in README.md.

import base64
import hashlib
import sys


def key_text(line):
    # the key in a line of a .pub file or of known_hosts: the base64 word that starts with AAAA
    words = line.split()
    for i in range(len(words)):
        if words[i].startswith("AAAA"):
            return words[i]
    return None


def fingerprint(line):
    text = key_text(line)
    # -----------------------------------------------------------------------------------------------
    # TODO 1: text is the key written in base64. Turn it back into bytes (README, step 2).
    blob = None
    # -----------------------------------------------------------------------------------------------
    if blob is None:
        print("not done yet: TODO 1")
        sys.exit()
    # -----------------------------------------------------------------------------------------------
    # TODO 2: the SHA-256 hash of these bytes (32 bytes).
    digest = None
    # -----------------------------------------------------------------------------------------------
    if digest is None:
        print("not done yet: TODO 2")
        sys.exit()
    # -----------------------------------------------------------------------------------------------
    # TODO 3: write the hash in base64 as text, drop the '=' at the end and put "SHA256:" in front.
    result = None
    # -----------------------------------------------------------------------------------------------
    if result is None:
        print("not done yet: TODO 3")
        sys.exit()
    return result


# ---- Part A: the host key of ssh_server.py ----
with open("ssh_host_key.pub") as f:
    print("ssh_host_key.pub:", fingerprint(f.read()))

# ---- Part B: which server has changed its key? ----
print()
with open("company_known_hosts") as f:
    lines = f.read().splitlines()
for i in range(len(lines)):
    name = lines[i].split()[0]
    with open("today/" + name + ".pub") as f:
        today_line = f.read()
    remembered = fingerprint(lines[i])
    shown = fingerprint(today_line)
    # -----------------------------------------------------------------------------------------------
    # TODO 4: compare the two fingerprints and print one line per server: the name, both fingerprints
    #   and "same" or "CHANGED" (the exact format is in README.md).
    done = None
    # -----------------------------------------------------------------------------------------------
    if done is None:
        print("not done yet: TODO 4")
        sys.exit()
