# Task 11: check CertificateVerify and Finished. Lecture 11.
#
#   python3 check_cv.py                   the handshake of RFC 8448, section 3
#   python3 check_cv.py --change-hello    the same, but the attacker changed one byte of the ServerHello
#
# You are the client. The server sent its certificate, a signature over the conversation
# (CertificateVerify) and a MAC over the conversation (Finished). Check both.
# Fill in the TODOs in order; run the file after each one. The steps are in README.md.

import hashlib
import hmac
import sys

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding

from tls_ready import load_rfc, certificate_from_message, signature_from_message, show

rfc = load_rfc()
client_hello = rfc["ClientHello"]
server_hello = rfc["ServerHello"]
if "--change-hello" in sys.argv:
    # the attacker changes one byte of the server's random number (byte 10 of the ServerHello)
    changed = bytearray(server_hello)
    changed[10] = changed[10] ^ 0x01
    server_hello = bytes(changed)
    print("(the attacker changed one byte of the ServerHello)")
encrypted_extensions = rfc["EncryptedExtensions"]
certificate = rfc["Certificate"]
certificate_verify = rfc["CertificateVerify"]
finished = rfc["server_Finished"]

cert = certificate_from_message(certificate)
print("certificate for:", cert.subject.rfc4514_string(), " key: RSA", cert.public_key().key_size, "bits")

# ---------------------------------------------------------------------------------------------------
# TODO 1: the transcript hash: SHA-256 of all handshake messages BEFORE CertificateVerify, in order:
#   ClientHello, ServerHello, EncryptedExtensions, Certificate (the variables above). Then show it.
transcript = None
# ---------------------------------------------------------------------------------------------------
if transcript is None:
    print("not done yet: TODO 1")
    sys.exit()

# ---------------------------------------------------------------------------------------------------
# TODO 2: what the server signed (RFC 8446, section 4.4.3): 64 spaces (bytes 0x20), the text
#   "TLS 1.3, server CertificateVerify", one zero byte, then the transcript hash.
signed = None
# ---------------------------------------------------------------------------------------------------
if signed is None:
    print("not done yet: TODO 2")
    sys.exit()

# ---------------------------------------------------------------------------------------------------
# TODO 3: check the signature with the public key from the certificate (scheme 0x0804: RSA-PSS with
#   SHA-256 and a salt of 32 bytes). Print "CertificateVerify: OK, ..." or "CertificateVerify: BAD SIGNATURE".
cv_ok = None
# ---------------------------------------------------------------------------------------------------
if cv_ok is None:
    print("not done yet: TODO 3")
    sys.exit()

# ready: the key for the server's Finished (in RFC 8448, made from the server's handshake secret)
finished_key = rfc["server_finished_key"]

# ---------------------------------------------------------------------------------------------------
# TODO 4: Finished is a MAC (HMAC-SHA256 with finished_key) over the hash of the conversation so far,
#   now also with CertificateVerify. Compare it with the server's value, finished[4:], and print
#   "Finished: OK, ..." or "Finished: DIFFERENT, ..." (the exact lines are in README.md).
finished_ok = None
# ---------------------------------------------------------------------------------------------------
if finished_ok is None:
    print("not done yet: TODO 4")
    sys.exit()
