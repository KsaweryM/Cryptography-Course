# Task 4: check three CertificateVerify signatures, as a TLS 1.3 client does.
# The library calls are described in README.md.
from cryptography import x509
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec

from files.values import TODAY_HASH, SIG_BOB_TODAY, SIG_ATTACKER, SIG_BOB_OLD

# Ready: Bob's certificate, the one that all three servers sent
f = open("files/bob.pem", "rb")
bob_cert = x509.load_pem_x509_certificate(f.read())
f.close()

# Ready: the transcript hash of the handshake Alice is doing now (32 bytes)
transcript_hash = bytes.fromhex(TODAY_HASH)

# Ready: (who sent it, the signature in its CertificateVerify)
messages = [("Bob, today", bytes.fromhex(SIG_BOB_TODAY)),
            ("attacker with Bob's certificate", bytes.fromhex(SIG_ATTACKER)),
            ("attacker replays Bob's old signature", bytes.fromhex(SIG_BOB_OLD))]

# TODO 1: the 130 bytes a TLS 1.3 server signs
content = None

if content is None:
    print("not done yet: TODO 1")
else:
    print("signed content: %d bytes" % len(content))
    print("bytes 64 to 97:", content[64:98])

    for i in range(len(messages)):
        who = messages[i][0]
        signature = messages[i][1]

        # TODO 2: is signature a valid signature over content, made with the private key of bob_cert?
        ok = None

        if ok is None:
            print("%-37s not done yet: TODO 2" % who)
        elif ok:
            print("%-37s signature OK" % who)
        else:
            print("%-37s signature BAD" % who)
