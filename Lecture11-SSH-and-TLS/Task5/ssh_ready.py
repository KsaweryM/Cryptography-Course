# ssh_ready.py: ready helpers for Tasks 5 and 6 of Lecture 11: reading the recorded files and writing
# values the way SSH writes them (RFC 4251, section 5).
#
# You do not need to read this file.

import base64
import hashlib
import json

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey


def ssh_string(data):
    # an SSH "string": the length in 4 bytes (big-endian), then the bytes themselves
    if isinstance(data, str):
        data = data.encode()
    return len(data).to_bytes(4, "big") + data


def ssh_mpint(value):
    # an SSH "mpint": a big number. value is its bytes, big-endian (e.g. the 32 bytes of X25519).
    # Leading zero bytes are dropped; if the first byte is 0x80 or more, a zero byte is put in front
    # (otherwise the number would look negative). Then it is written as a string.
    i = 0
    while i < len(value) and value[i] == 0:
        i = i + 1
    digits = value[i:]
    if len(digits) > 0 and digits[0] >= 0x80:
        digits = b"\x00" + digits
    return ssh_string(digits)


def read_string(data, pos):
    # the opposite of ssh_string: returns (the bytes, the position after them)
    n = int.from_bytes(data[pos:pos + 4], "big")
    return data[pos + 4:pos + 4 + n], pos + 4 + n


def split_signature(blob):
    # an SSH signature is two strings: the algorithm name and the signature bytes
    alg, pos = read_string(blob, 0)
    sig, pos = read_string(blob, pos)
    return alg.decode(), sig


def ed25519_key(blob):
    # an SSH public key blob is two strings: "ssh-ed25519" and the 32 bytes of the key
    alg, pos = read_string(blob, 0)
    raw, pos = read_string(blob, pos)
    if alg != b"ssh-ed25519":
        raise ValueError("not an Ed25519 key: " + alg.decode())
    return Ed25519PublicKey.from_public_bytes(raw)


def fingerprint(blob):
    # the same text as ssh-keygen -l prints
    return "SHA256:" + base64.b64encode(hashlib.sha256(blob).digest()).decode().rstrip("=")


def key_blob_from_line(line):
    # the key blob from a line of known_hosts, authorized_keys or a .pub file:
    # the base64 word that starts with AAAA
    words = line.split()
    for i in range(len(words)):
        if words[i].startswith("AAAA"):
            return base64.b64decode(words[i])
    return None


def read_key_lines(filename):
    # all key blobs in a file such as known_hosts or authorized_keys
    blobs = []
    with open(filename, encoding="utf-8") as f:
        lines = f.read().splitlines()
    for i in range(len(lines)):
        if lines[i].strip() == "" or lines[i].startswith("#"):
            continue
        blob = key_blob_from_line(lines[i])
        if blob is not None:
            blobs.append(blob)
    return blobs


# the fields of the recorded files that are text; all the other fields are bytes written in hex
TEXT_FIELDS = ["about", "V_C", "V_S", "user", "service", "method", "algorithm"]


def load_json(filename):
    # a recorded file as a dictionary: hex values become bytes, text stays text
    with open(filename, encoding="utf-8") as f:
        data = json.load(f)
    out = {}
    for name in data:
        if name in TEXT_FIELDS:
            out[name] = data[name]
        else:
            out[name] = bytes.fromhex(data[name])
    return out


def short(data):
    # the first 8 and the last 4 bytes in hex, enough to compare by eye
    if len(data) <= 12:
        return data.hex(" ")
    return data[:8].hex(" ") + " ... " + data[-4:].hex(" ") + "  (" + str(len(data)) + " bytes)"
