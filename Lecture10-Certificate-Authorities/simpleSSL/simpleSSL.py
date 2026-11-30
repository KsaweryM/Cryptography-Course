# simpleSSL.py: a small, simplified copy of the program `openssl`, for teaching.
# It knows three commands, with the same names and options as openssl, and prints its results
# in the same form. What it does and how it differs from openssl: README.md next to this file.
#
#   python3 simpleSSL.py s_client -connect www.python.org:443
#   python3 simpleSSL.py x509 -in 0.pem
#   python3 simpleSSL.py verify -untrusted 1.pem 0.pem
#
# Needs Python 3.10 or newer and the library `cryptography` (version 41 or newer).

import datetime
import os
import socket
import ssl
import subprocess
import sys

try:
    from cryptography import x509
    from cryptography.exceptions import InvalidSignature
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric import dsa, ec, ed448, ed25519, rsa
except ImportError:
    print("simpleSSL needs the library cryptography: pip install cryptography")
    sys.exit(1)

USAGE = """usage:
  python3 simpleSSL.py s_client -connect host[:port]
  python3 simpleSSL.py x509 -in file [-text]
  python3 simpleSSL.py verify [-CAfile file] [-untrusted file] ... file
more: README.md next to simpleSSL.py"""


# ---------------------------------------------------------------------------------------------------
# Printing names and dates the way openssl does
# ---------------------------------------------------------------------------------------------------

# the short names openssl prints for attributes that cryptography does not shorten
EXTRA_NAMES = {
    "2.5.4.5": "serialNumber",
    "2.5.4.15": "businessCategory",
    "1.3.6.1.4.1.311.60.2.1.1": "jurisdictionL",
    "1.3.6.1.4.1.311.60.2.1.2": "jurisdictionST",
    "1.3.6.1.4.1.311.60.2.1.3": "jurisdictionC",
    "1.2.840.113549.1.9.1": "emailAddress",
    "2.5.4.97": "organizationIdentifier",
}


def name_text(name):
    # openssl: the attributes in the order they are stored, "C = BE, O = GlobalSign nv-sa, CN = ..."
    parts = []
    rdns = list(name.rdns)
    for i in range(len(rdns)):
        attributes = list(rdns[i])
        for j in range(len(attributes)):
            a = attributes[j]
            dotted = a.oid.dotted_string
            if dotted in EXTRA_NAMES:
                short = EXTRA_NAMES[dotted]
            else:
                short = a.rfc4514_attribute_name
            parts.append(short + " = " + str(a.value))
    return ", ".join(parts)


MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def date_text(d):
    # openssl: "Feb 14 13:03:45 2027 GMT" (the day padded with a space)
    return "%s %2d %02d:%02d:%02d %d GMT" % (MONTHS[d.month - 1], d.day, d.hour, d.minute, d.second, d.year)


def not_before(cert):
    if hasattr(cert, "not_valid_before_utc"):                 # cryptography 42 and newer
        return cert.not_valid_before_utc
    return cert.not_valid_before.replace(tzinfo=datetime.timezone.utc)


def not_after(cert):
    if hasattr(cert, "not_valid_after_utc"):
        return cert.not_valid_after_utc
    return cert.not_valid_after.replace(tzinfo=datetime.timezone.utc)


def basic_constraints(cert):
    # returns (is a CA?, path length or None, found?)
    try:
        bc = cert.extensions.get_extension_for_class(x509.BasicConstraints).value
    except x509.ExtensionNotFound:
        return False, None, False
    return bc.ca, bc.path_length, True


def ca_text(cert):
    ca, pathlen, found = basic_constraints(cert)
    if not found:
        return "CA:FALSE (no Basic Constraints)"
    if not ca:
        return "CA:FALSE"
    if pathlen is None:
        return "CA:TRUE"
    return "CA:TRUE, pathlen:" + str(pathlen)


def self_signed(cert):
    # the subject is the issuer, and the certificate's own key checks its signature
    if cert.subject != cert.issuer:
        return False
    try:
        cert.verify_directly_issued_by(cert)
    except (ValueError, TypeError, InvalidSignature):
        return False
    return True


def same(a, b):
    return a.public_bytes(serialization.Encoding.DER) == b.public_bytes(serialization.Encoding.DER)


# ---------------------------------------------------------------------------------------------------
# Reading certificate files
# ---------------------------------------------------------------------------------------------------

def read_certificates(filename):
    # every certificate in the file: PEM blocks (text around them is skipped) or one DER certificate
    try:
        with open(filename, "rb") as f:
            data = f.read()
    except OSError:
        print("Could not open file or uri for loading certificate from " + filename)
        sys.exit(1)
    if data.startswith(b"\xff\xfe") or data.startswith(b"\xfe\xff"):     # saved as UTF-16 (Windows)
        data = data.decode("utf-16").encode("ascii", "ignore")
    try:
        if b"-----BEGIN CERTIFICATE-----" in data:
            return x509.load_pem_x509_certificates(data)
        return [x509.load_der_x509_certificate(data)]
    except ValueError:
        print("Could not read certificate from " + filename)
        print("Unable to load certificate")
        sys.exit(1)


def system_roots():
    # the roots of this computer, as Python sees them; only self-signed certificates count as roots
    found = []
    context = ssl.create_default_context()
    ders = context.get_ca_certs(binary_form=True)
    for i in range(len(ders)):
        found.append(x509.load_der_x509_certificate(ders[i]))
    if len(found) == 0:                                       # a folder of single files instead of one file
        folder = ssl.get_default_verify_paths().capath
        if folder and os.path.isdir(folder):
            names = sorted(os.listdir(folder))
            for i in range(len(names)):
                path = os.path.join(folder, names[i])
                try:
                    with open(path, "rb") as f:
                        data = f.read()
                    if b"-----BEGIN CERTIFICATE-----" in data:
                        certs = x509.load_pem_x509_certificates(data)
                        for j in range(len(certs)):
                            found.append(certs[j])
                except (OSError, ValueError):
                    pass
    if len(found) == 0 and sys.platform == "darwin":          # macOS: ask the system keychain
        try:
            out = subprocess.run(["security", "find-certificate", "-a", "-p",
                                  "/System/Library/Keychains/SystemRootCertificates.keychain"],
                                 capture_output=True, check=True).stdout
            certs = x509.load_pem_x509_certificates(out)
            for j in range(len(certs)):
                found.append(certs[j])
        except (OSError, ValueError, subprocess.CalledProcessError):
            pass
    roots = []
    for i in range(len(found)):
        if self_signed(found[i]):
            roots.append(found[i])
    return roots


# ---------------------------------------------------------------------------------------------------
# s_client: connect to a website and save the certificates it sends
# ---------------------------------------------------------------------------------------------------

def server_chain(host, port):
    # the certificates exactly as the server sent them; nothing is checked here
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE
    raw = socket.create_connection((host, port), timeout=10)
    conn = context.wrap_socket(raw, server_hostname=host)
    if hasattr(conn, "get_unverified_chain"):                  # Python 3.13 and newer
        chain = conn.get_unverified_chain()
    elif hasattr(conn._sslobj, "get_unverified_chain"):         # Python 3.10 to 3.12
        chain = conn._sslobj.get_unverified_chain()
    else:
        conn.close()
        print("simpleSSL s_client needs Python 3.10 or newer")
        sys.exit(1)
    conn.close()
    certs = []
    for i in range(len(chain)):
        item = chain[i]
        if not isinstance(item, bytes):                         # Python 3.10 to 3.12 give objects
            item = item.public_bytes(ssl._ssl.ENCODING_DER)
        certs.append(x509.load_der_x509_certificate(item))
    return certs


def s_client(args):
    target = None
    i = 0
    while i < len(args):
        if args[i] == "-connect" and i + 1 < len(args):
            target = args[i + 1]
            i = i + 2
        elif args[i] == "-showcerts":                           # openssl needs it; here always on
            i = i + 1
        elif args[i] == "-servername" and i + 1 < len(args):    # openssl needs it; here the name from -connect
            i = i + 2
        else:
            print("s_client: Unknown option: " + args[i])
            print(USAGE)
            sys.exit(1)
    if target is None:
        print("s_client: give the website: -connect www.python.org:443")
        sys.exit(1)
    if target.startswith("https://"):
        target = target[len("https://"):]
    target = target.rstrip("/")
    if ":" in target:
        host = target[:target.rindex(":")]
        port = int(target[target.rindex(":") + 1:])
    else:
        host = target
        port = 443

    try:
        certs = server_chain(host, port)
    except (OSError, ssl.SSLError) as e:
        print("connect:errno: could not connect to " + host + ":" + str(port) + " (" + str(e) + ")")
        sys.exit(1)

    print("CONNECTED to " + host + ":" + str(port))
    print("---")
    print("Certificate chain")
    for i in range(len(certs)):
        filename = str(i) + ".pem"
        with open(filename, "wb") as f:
            f.write(certs[i].public_bytes(serialization.Encoding.PEM))
        print("%2d s:%s" % (i, name_text(certs[i].subject)))
        print("   i:%s" % name_text(certs[i].issuer))
        print("   saved as " + filename)
    print("---")
    print("The server sent %d certificates." % len(certs))
    # an old file from an earlier run would be confusing
    if os.path.exists(str(len(certs)) + ".pem"):
        print("Note: %d.pem is left over from an earlier run; this server did not send it." % len(certs))


# ---------------------------------------------------------------------------------------------------
# x509: print a certificate
# ---------------------------------------------------------------------------------------------------

def key_text(key):
    if isinstance(key, rsa.RSAPublicKey):
        return "rsaEncryption, %d bit" % key.key_size
    if isinstance(key, ec.EllipticCurvePublicKey):
        return "id-ecPublicKey, %d bit, curve %s" % (key.curve.key_size, key.curve.name)
    if isinstance(key, ed25519.Ed25519PublicKey):
        return "ED25519"
    if isinstance(key, ed448.Ed448PublicKey):
        return "ED448"
    if isinstance(key, dsa.DSAPublicKey):
        return "dsaEncryption, %d bit" % key.key_size
    return "unknown"


def hex_colons(data):
    parts = []
    for i in range(len(data)):
        parts.append("%02X" % data[i])
    return ":".join(parts)


def extension_text(ext):
    v = ext.value
    if isinstance(v, x509.BasicConstraints):
        if not v.ca:
            return "CA:FALSE"
        if v.path_length is None:
            return "CA:TRUE"
        return "CA:TRUE, pathlen:" + str(v.path_length)
    if isinstance(v, x509.SubjectAlternativeName):
        names = v.get_values_for_type(x509.DNSName)
        parts = []
        for i in range(len(names)):
            parts.append("DNS:" + names[i])
        return ", ".join(parts)
    if isinstance(v, x509.SubjectKeyIdentifier):
        return hex_colons(v.digest)
    if isinstance(v, x509.AuthorityKeyIdentifier) and v.key_identifier is not None:
        return hex_colons(v.key_identifier)
    if isinstance(v, x509.ExtendedKeyUsage):
        parts = []
        usages = list(v)
        for i in range(len(usages)):
            parts.append(usages[i]._name)
        return ", ".join(parts)
    if isinstance(v, x509.KeyUsage):
        parts = []
        flags = ["digital_signature", "content_commitment", "key_encipherment", "data_encipherment",
                 "key_agreement", "key_cert_sign", "crl_sign"]
        for i in range(len(flags)):
            if getattr(v, flags[i]):
                parts.append(flags[i])
        return ", ".join(parts)
    return "(not shown by simpleSSL)"


def x509_command(args):
    filename = None
    text = False
    i = 0
    while i < len(args):
        if args[i] == "-in" and i + 1 < len(args):
            filename = args[i + 1]
            i = i + 2
        elif args[i] == "-text":
            text = True
            i = i + 1
        elif args[i] == "-noout":                              # openssl needs it; here never any PEM output
            i = i + 1
        else:
            print("x509: Unknown option: " + args[i])
            print(USAGE)
            sys.exit(1)
    if filename is None:
        print("x509: give the file: -in 0.pem")
        sys.exit(1)

    cert = read_certificates(filename)[0]                      # like openssl: the first certificate in the file
    if not text:
        print("subject=" + name_text(cert.subject))
        print("issuer=" + name_text(cert.issuer))
        print("notAfter=" + date_text(not_after(cert)))
        print(ca_text(cert))
        return

    print("Certificate:")
    print("    Version: %d" % (cert.version.value + 1))
    serial_length = (cert.serial_number.bit_length() + 7) // 8
    if serial_length == 0:
        serial_length = 1
    print("    Serial Number: " + hex_colons(cert.serial_number.to_bytes(serial_length, "big")))
    print("    Signature Algorithm: " + cert.signature_algorithm_oid._name)
    print("    Issuer: " + name_text(cert.issuer))
    print("    Validity")
    print("        Not Before: " + date_text(not_before(cert)))
    print("        Not After : " + date_text(not_after(cert)))
    print("    Subject: " + name_text(cert.subject))
    print("    Public Key: " + key_text(cert.public_key()))
    print("    Extensions:")
    exts = list(cert.extensions)
    for i in range(len(exts)):
        name = exts[i].oid._name
        if exts[i].critical:
            name = name + " (critical)"
        print("        " + name + ": " + extension_text(exts[i]))


# ---------------------------------------------------------------------------------------------------
# verify: build the chain from the certificate up to a trusted root and check it
# ---------------------------------------------------------------------------------------------------

def fail(filename, cert, number, depth, message):
    # the three lines that openssl prints when a check fails
    print(name_text(cert.subject))
    print("error %d at %d depth lookup: %s" % (number, depth, message))
    print("error " + filename + ": verification failed")
    sys.exit(2)


def verify(args):
    ca_files = []
    untrusted_files = []
    target = None
    i = 0
    while i < len(args):
        if args[i] == "-CAfile" and i + 1 < len(args):
            ca_files.append(args[i + 1])
            i = i + 2
        elif args[i] == "-untrusted" and i + 1 < len(args):
            untrusted_files.append(args[i + 1])
            i = i + 2
        elif args[i].startswith("-"):
            print("verify: Unknown option: " + args[i])
            print(USAGE)
            sys.exit(1)
        else:
            target = args[i]
            i = i + 1
    if target is None:
        print("verify: give the certificate to check: verify -untrusted 1.pem 0.pem")
        sys.exit(1)

    # whom we trust: only the -CAfile files, or else the roots of this computer
    trusted = []
    if len(ca_files) > 0:
        for i in range(len(ca_files)):
            certs = read_certificates(ca_files[i])
            for j in range(len(certs)):
                trusted.append(certs[j])
    else:
        trusted = system_roots()

    # helpers to build the chain: not trusted on their own
    untrusted = []
    for i in range(len(untrusted_files)):
        certs = read_certificates(untrusted_files[i])
        for j in range(len(certs)):
            untrusted.append(certs[j])

    # 1. build the chain: from the certificate up, one issuer at a time
    chain = [read_certificates(target)[0]]
    anchored = False                                            # did we reach a trusted certificate?
    while len(chain) < 10:
        current = chain[-1]
        depth = len(chain) - 1

        # is the current certificate itself trusted? (a root given on its own)
        is_trusted = False
        for j in range(len(trusted)):
            if same(trusted[j], current):
                is_trusted = True
        if is_trusted:
            anchored = True
            break

        if self_signed(current):
            if depth == 0:
                fail(target, current, 18, depth, "self-signed certificate")
            fail(target, current, 19, depth, "self-signed certificate in certificate chain")

        # look for the issuer: first among the trusted certificates, then among the helpers
        parent = None
        wrong_key = False
        candidates = trusted + untrusted
        for j in range(len(candidates)):
            if parent is None and candidates[j].subject == current.issuer and not same(candidates[j], current):
                try:
                    current.verify_directly_issued_by(candidates[j])
                    parent = candidates[j]
                except (ValueError, TypeError, InvalidSignature):
                    wrong_key = True                            # the right name, but not the key that signed
        if parent is None:
            if wrong_key:
                fail(target, current, 7, depth, "certificate signature failure")
            fail(target, current, 20, depth, "unable to get local issuer certificate")
        chain.append(parent)

    if not anchored:
        fail(target, chain[-1], 20, len(chain) - 1, "unable to get local issuer certificate")

    # 2. the trusted end must be a root: a certificate that signed itself
    if not self_signed(chain[-1]):
        fail(target, chain[-1], 2, len(chain) - 1, "unable to get issuer certificate")

    # 3. every certificate above the first one must be a CA
    for d in range(1, len(chain)):
        ca, pathlen, found = basic_constraints(chain[d])
        if not ca:
            fail(target, chain[d], 24, d, "invalid CA certificate")

    # 4. the dates: from the root down, like openssl
    now = datetime.datetime.now(datetime.timezone.utc)
    for d in range(len(chain) - 1, -1, -1):
        if now < not_before(chain[d]):
            fail(target, chain[d], 9, d, "certificate is not yet valid")
        if now > not_after(chain[d]):
            fail(target, chain[d], 10, d, "certificate has expired")

    print(target + ": OK")


# ---------------------------------------------------------------------------------------------------

def main():
    if len(sys.argv) < 2:
        print(USAGE)
        sys.exit(1)
    command = sys.argv[1]
    args = sys.argv[2:]
    if command == "s_client":
        s_client(args)
    elif command == "x509":
        x509_command(args)
    elif command == "verify":
        verify(args)
    else:
        print("Invalid command '" + command + "'; simpleSSL knows: s_client, x509, verify")
        print(USAGE)
        sys.exit(1)


main()
