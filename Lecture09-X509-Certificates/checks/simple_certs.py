# Ready for you: reading the simple certificates of Task 2. You do not need to read this file.
#
#   load_certs(path)  -> two lists, certs and signatures: certificate k (bytes) has signature k (bytes)
#   cert_name(cert)   -> the name in a certificate as text, for example "bob.example"
#   cert_key(cert)    -> the public key in a certificate as hex text
#
# A simple certificate is only the bytes  name=<name>;key=<public key in hex>  and the CA's signature.
# A real X.509 certificate has more fields (Task 4), but the idea is the same.
# In certificates.txt every line is one certificate, a space, and its signature in hex.


def load_certs(path):
    certs = []
    signatures = []
    with open(path) as f:
        lines = f.read().splitlines()
    for i in range(len(lines)):
        parts = lines[i].split(" ")          # [certificate, signature]
        certs.append(parts[0].encode())
        signatures.append(bytes.fromhex(parts[1]))
    return certs, signatures


def cert_name(cert):
    text = cert.decode()                     # "name=bob.example;key=2fa8..."
    start = len("name=")
    end = text.find(";")                     # like strchr in C
    return text[start:end]


def cert_key(cert):
    text = cert.decode()
    return text[text.find("key=") + len("key="):]
