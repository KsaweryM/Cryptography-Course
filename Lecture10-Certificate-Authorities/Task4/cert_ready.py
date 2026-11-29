# A ready helper for this task: a client like Alice's browser. Treat this file as a black box.
# Everything about certificates and keys you do yourself with the library `cryptography`;
# this file only plays the browser, which the library does not do.
#
#   browser_check(leaf_key, chain, root, hostname)
#       a client that trusts only `root` connects to a server that sends `chain` (the leaf first,
#       then the intermediates) and proves it holds `leaf_key`; the client checks the chain and
#       the name `hostname` as a browser would (OpenSSL, strict mode).
#       Returns "OK" or the reason why it said no, in the words of OpenSSL.
#
# Everything runs in memory: no network. The protocol between them is TLS (Lecture 11).

import os
import ssl
import tempfile

from cryptography.hazmat.primitives import serialization


def _pem(cert):
    return cert.public_bytes(serialization.Encoding.PEM).decode()


def browser_check(leaf_key, chain, root, hostname):
    server_ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    with tempfile.TemporaryDirectory() as folder:
        cert_file = os.path.join(folder, "chain.pem")
        key_file = os.path.join(folder, "key.pem")
        with open(cert_file, "w") as f:
            for c in chain:
                f.write(_pem(c))
        with open(key_file, "wb") as f:
            f.write(leaf_key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                           serialization.NoEncryption()))
        server_ctx.load_cert_chain(cert_file, key_file)
    client_ctx = ssl.create_default_context(cadata=_pem(root))
    client_ctx.verify_flags |= ssl.VERIFY_X509_STRICT
    c_in = ssl.MemoryBIO()
    c_out = ssl.MemoryBIO()
    s_in = ssl.MemoryBIO()
    s_out = ssl.MemoryBIO()
    client = client_ctx.wrap_bio(c_in, c_out, server_hostname=hostname)
    server = server_ctx.wrap_bio(s_in, s_out, server_side=True)
    for step in range(10):
        try:
            client.do_handshake()
            return "OK"
        except ssl.SSLWantReadError:
            pass
        except ssl.SSLCertVerificationError as e:
            return e.verify_message
        except ssl.SSLError as e:
            return e.reason
        s_in.write(c_out.read())
        try:
            server.do_handshake()
        except ssl.SSLWantReadError:
            pass
        except ssl.SSLError:
            pass
        c_in.write(s_out.read())
    return "no answer"
