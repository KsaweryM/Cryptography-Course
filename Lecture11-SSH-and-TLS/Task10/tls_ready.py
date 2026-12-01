# tls_ready.py: ready helpers for Tasks 10, 11 and 12 of Lecture 11 (TLS 1.3, RFC 8446, with SHA-256).
#
# You do not need to read this file.

import hashlib
import hmac
import json

from cryptography import x509


def load_rfc(filename="rfc8448.json"):
    # the values of RFC 8448, section 3, as bytes (the text "about" stays text)
    with open(filename, encoding="utf-8") as f:
        data = json.load(f)
    out = {}
    for name in data:
        if name == "about":
            out[name] = data[name]
        else:
            out[name] = bytes.fromhex(data[name])
    return out


def hkdf_extract(salt, ikm):
    # HKDF-Extract (RFC 5869): mixes the input key material ikm into one strong 32-byte secret
    return hmac.new(salt, ikm, hashlib.sha256).digest()


def hkdf_expand_label(secret, label, context, length):
    # HKDF-Expand-Label (RFC 8446, section 7.1): from one secret, a new key of `length` bytes for the
    # purpose named by `label` ("key", "iv", "s hs traffic", ...); `context` is usually a hash
    full_label = b"tls13 " + label.encode()
    info = length.to_bytes(2, "big") + bytes([len(full_label)]) + full_label + bytes([len(context)]) + context
    out = bytearray()
    block = b""
    counter = 1
    while len(out) < length:
        block = hmac.new(secret, block + info + bytes([counter]), hashlib.sha256).digest()
        out += block
        counter = counter + 1
    return bytes(out[:length])


def derive_secret(secret, label, messages):
    # Derive-Secret (RFC 8446, section 7.1): the label and the hash of the messages so far
    return hkdf_expand_label(secret, label, hashlib.sha256(messages).digest(), 32)


def show(name, value):
    # one line: the name and the value in hex (shortened if long)
    text = value.hex(" ")
    if len(value) > 16:
        text = value[:16].hex(" ") + " ..."
    print(name.ljust(22) + text)


def compare(name, mine, rfc):
    # print my value and whether RFC 8448 has the same
    show(name, mine)
    if mine == rfc:
        print(" " * 22 + "same as in RFC 8448")
    else:
        print(" " * 22 + "DIFFERENT from RFC 8448: " + rfc[:16].hex(" ") + " ...")


HANDSHAKE_TYPES = {1: "ClientHello", 2: "ServerHello", 4: "NewSessionTicket", 8: "EncryptedExtensions",
                   11: "Certificate", 13: "CertificateRequest", 15: "CertificateVerify", 20: "Finished"}


def split_messages(data):
    # handshake messages one after another: 1 byte type, 3 bytes length, the body.
    # Returns a list of (type name, the whole message).
    out = []
    pos = 0
    while pos + 4 <= len(data):
        n = int.from_bytes(data[pos + 1:pos + 4], "big")
        name = HANDSHAKE_TYPES.get(data[pos], "type " + str(data[pos]))
        out.append((name, data[pos:pos + 4 + n]))
        pos = pos + 4 + n
    return out


def certificate_from_message(message):
    # the first certificate in a Certificate message (RFC 8446, section 4.4.2)
    # type(1) length(3) context_length(1)=0 list_length(3) cert_length(3) cert ...
    n = int.from_bytes(message[8:11], "big")
    return x509.load_der_x509_certificate(message[11:11 + n])


def signature_from_message(message):
    # a CertificateVerify message: type(1) length(3) scheme(2) signature_length(2) signature
    scheme = int.from_bytes(message[4:6], "big")
    n = int.from_bytes(message[6:8], "big")
    return scheme, message[8:8 + n]
