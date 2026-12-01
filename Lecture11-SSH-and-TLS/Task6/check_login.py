# Task 6: be the server. Lecture 11.
#
#   python3 check_login.py
#
# Three login requests reached the server: login_1.json, login_2.json, login_3.json. For each one,
# decide like the SSH server: is the key in authorized_keys, and does the signature fit this session?
# Fill in the TODOs in order; run the file after each one. The steps are in README.md.

import sys

from cryptography.exceptions import InvalidSignature

from ssh_ready import ssh_string, split_signature, ed25519_key, fingerprint, read_key_lines, load_json, short

allowed = read_key_lines("authorized_keys")          # the key blobs in authorized_keys
files = ["login_1.json", "login_2.json", "login_3.json"]

for n in range(len(files)):
    req = load_json(files[n])
    print(files[n] + ": " + req["user"] + ", key " + fingerprint(req["key"]) + ", session " + short(req["session_id"]))

    # -----------------------------------------------------------------------------------------------
    # TODO 1: is req["key"] one of the blobs in the list allowed? If not, print
    #   "   REJECT: this key is not in authorized_keys" and go on with the next file.
    in_list = None
    # -----------------------------------------------------------------------------------------------
    if in_list is None:
        print("not done yet: TODO 1")
        sys.exit()

    # -----------------------------------------------------------------------------------------------
    # TODO 2: the bytes that the client signed (RFC 4252, section 7), in this order, in a bytearray data:
    #   string session_id, the byte 50, string user, string service, string method,
    #   the byte 1 (TRUE: a signature follows), string algorithm, string key
    data = None
    # -----------------------------------------------------------------------------------------------
    if data is None:
        print("not done yet: TODO 2")
        sys.exit()

    # -----------------------------------------------------------------------------------------------
    # TODO 3: check the signature over data with the key from the request (TODO 1 found it in the list).
    #   Print "   ACCEPT: alice is logged in" or "   REJECT: the signature does not fit this session".
    accepted = None
    # -----------------------------------------------------------------------------------------------
    if accepted is None:
        print("not done yet: TODO 3")
        sys.exit()
