# Task 12: decrypt a real record. Lecture 11.
#
#   python3 decrypt.py
#
# Two records that the server of RFC 8448 (section 3) sent, and the keys to open them (ready, in
# rfc8448.json). Eve sees only these bytes; you have the keys.
# Fill in the TODOs in order; run the file after each one. The steps are in README.md.

import sys

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from tls_ready import load_rfc, split_messages, certificate_from_message, show

rfc = load_rfc()


def make_nonce(iv, seq):
    # -----------------------------------------------------------------------------------------------
    # TODO 2: the nonce of record number seq (RFC 8446, section 5.3): seq written as 12 bytes, big-endian,
    #   XOR the IV, byte by byte. Return it as bytes.
    # -----------------------------------------------------------------------------------------------
    return None


def open_record(record, key, iv, seq):
    # -----------------------------------------------------------------------------------------------
    # TODO 1: split the record: the first 5 bytes are the header (type, version, length) and are
    #   sent in clear text; the rest is the ciphertext with the 16-byte tag at the end.
    header = None
    ciphertext = None
    # -----------------------------------------------------------------------------------------------
    if header is None:
        print("not done yet: TODO 1")
        sys.exit()
    show("header", header)
    print("record type", header[0], "(23 = application data), length", int.from_bytes(header[3:5], "big"))
    nonce = make_nonce(iv, seq)
    if nonce is None:
        print("not done yet: TODO 2")
        sys.exit()
    show("nonce", nonce)
    # -----------------------------------------------------------------------------------------------
    # TODO 3: decrypt and check the tag with AES-GCM; the header is the associated data (not encrypted,
    #   but the tag protects it too). A wrong key, nonce, header or byte raises InvalidTag.
    plaintext = None
    # -----------------------------------------------------------------------------------------------
    if plaintext is None:
        print("not done yet: TODO 3")
        sys.exit()
    # -----------------------------------------------------------------------------------------------
    # TODO 4: the last byte of the plaintext is the real type of the content (22 = handshake,
    #   23 = application data). Print "real content type:" with it and return the plaintext without it.
    content = None
    # -----------------------------------------------------------------------------------------------
    if content is None:
        print("not done yet: TODO 4")
        sys.exit()
    return content


# ---- record 1: the server's first encrypted record (sequence number 0, handshake keys) ----
print("== record 1 ==")
content = open_record(rfc["server_handshake_record"], rfc["server_hs_key"], rfc["server_hs_iv"], 0)
messages = split_messages(content)
for i in range(len(messages)):
    print("  ", messages[i][0], len(messages[i][1]), "bytes")
    if messages[i][0] == "Certificate":
        print("     certificate for:", certificate_from_message(messages[i][1]).subject.rfc4514_string())

# ---- record 2: application data (sequence number 1 with the application keys) ----
print("== record 2 ==")
content = open_record(rfc["server_app_record_1"], rfc["server_app_key"], rfc["server_app_iv"], 1)
show("the data", content)
print("   ", len(content), "bytes")

# ---- what if the receiver used a wrong sequence number? ----
print("== record 2 with sequence number 0 ==")
try:
    open_record(rfc["server_app_record_1"], rfc["server_app_key"], rfc["server_app_iv"], 0)
except InvalidTag:
    print("InvalidTag: wrong nonce, the record is rejected")
