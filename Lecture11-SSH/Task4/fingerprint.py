# Task 4: fingerprints and known_hosts. Lecture 11.
#
#   python3 fingerprint.py
#
# Compares the keys that Alice's company remembers (company_known_hosts) with the keys that the three
# servers show today (today/<name>.pub), by their fingerprints. The fingerprint() function is ready and
# gives the same text as "ssh-keygen -lf". Fill in the TODO; the steps are in README.md.

import base64
import hashlib
import sys


def fingerprint(line):
    # ready: the fingerprint of the key in a line of a .pub file or of known_hosts, as ssh-keygen -l
    # prints it (how it is computed is not part of this task)
    words = line.split()
    for i in range(len(words)):
        if words[i].startswith("AAAA"):
            digest = hashlib.sha256(base64.b64decode(words[i])).digest()
            return "SHA256:" + base64.b64encode(digest).decode().rstrip("=")
    return None


with open("company_known_hosts") as f:
    lines = f.read().splitlines()
for i in range(len(lines)):
    name = lines[i].split()[0]
    with open("today/" + name + ".pub") as f:
        today_line = f.read()
    remembered = fingerprint(lines[i])
    shown = fingerprint(today_line)
    # -----------------------------------------------------------------------------------------------
    # TODO 1: compare the two fingerprints and print one line per server: the name, both fingerprints
    #   and "same" or "CHANGED" (the exact format is in README.md, step 2).
    done = None
    # -----------------------------------------------------------------------------------------------
    if done is None:
        print("not done yet: TODO 1")
        sys.exit()
