# simpleSSL.py: a small copy of the program `openssl`, for teaching.
# It knows four commands of openssl, needs fewer options and prints what openssl prints (s_client leaves
# out the details of the TLS handshake that are not about certificates; verify adds an explanation in plain
# words below the lines of openssl).
# Each command and the openssl command it stands for: README.md next to this file.
#
#   python3 simpleSSL.py s_client -connect www.nhs.uk:443
#   python3 simpleSSL.py x509 -in 0.pem
#   python3 simpleSSL.py verify -untrusted 1.pem 0.pem
#   python3 simpleSSL.py crl -in crl.pem
#
# Needs Python 3.10 or newer and the library `cryptography` (version 41 or newer).

import datetime
import os
import socket
import ssl
import subprocess
import sys
import warnings

warnings.filterwarnings("ignore")

try:
    from cryptography import x509
    from cryptography.exceptions import InvalidSignature
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import dsa, ec, ed448, ed25519, rsa
except ImportError:
    print("simpleSSL needs the library cryptography: pip install cryptography")
    sys.exit(1)

USAGE = """usage:
  python3 simpleSSL.py s_client -connect host[:port]
  python3 simpleSSL.py x509 -in file [-text] [-subject] [-issuer] [-startdate] [-enddate] [-dates]
                                     [-serial] [-fingerprint] [-ext name,name...] [-pem]
  python3 simpleSSL.py verify [-CAfile file] [-untrusted file] ... file
  python3 simpleSSL.py crl -in file
more: README.md next to simpleSSL.py"""


# ===================================================================================================
# Small helpers: hex, names, dates
# ===================================================================================================

def hex_join(data, upper):
    parts = []
    for i in range(len(data)):
        if upper:
            parts.append("%02X" % data[i])
        else:
            parts.append("%02x" % data[i])
    return ":".join(parts)


def hex_lines(data, per_line, indent, upper):
    # openssl: per_line bytes in a line, a colon after every byte but the last one
    lines = []
    i = 0
    while i < len(data):
        chunk = []
        for j in range(i, min(i + per_line, len(data))):
            if upper:
                text = "%02X" % data[j]
            else:
                text = "%02x" % data[j]
            if j < len(data) - 1:
                text = text + ":"
            chunk.append(text)
        lines.append(" " * indent + "".join(chunk))
        i = i + per_line
    return lines


# the short names openssl prints for name attributes
SHORT_NAMES = {
    "2.5.4.3": "CN", "2.5.4.6": "C", "2.5.4.7": "L", "2.5.4.8": "ST", "2.5.4.9": "street",
    "2.5.4.10": "O", "2.5.4.11": "OU", "2.5.4.5": "serialNumber", "2.5.4.15": "businessCategory",
    "2.5.4.17": "postalCode", "2.5.4.4": "SN", "2.5.4.42": "GN", "2.5.4.12": "title",
    "2.5.4.97": "organizationIdentifier", "2.5.4.46": "dnQualifier", "2.5.4.65": "pseudonym",
    "2.5.4.44": "generationQualifier", "2.5.4.43": "initials",
    "1.2.840.113549.1.9.1": "emailAddress", "0.9.2342.19200300.100.1.25": "DC",
    "0.9.2342.19200300.100.1.1": "UID",
    "1.3.6.1.4.1.311.60.2.1.1": "jurisdictionL", "1.3.6.1.4.1.311.60.2.1.2": "jurisdictionST",
    "1.3.6.1.4.1.311.60.2.1.3": "jurisdictionC",
}


def escape_value(value):
    # openssl "oneline": a value with one of , + " \ < > ; (or a space at either end, a # at the start)
    # is put in quotes; bytes above 127 (UTF-8) and control characters are printed as \XX
    special = ",+\"\\<>;"
    out = []
    quote = False
    raw = value.encode("utf-8")
    for i in range(len(raw)):
        c = raw[i]
        ch = chr(c)
        if c > 127 or c < 32 or c == 127:
            out.append("\\%02X" % c)
        elif ch in special:
            quote = True
            out.append(ch)
        elif (ch == " " or ch == "#") and i == 0:
            quote = True
            out.append(ch)
        elif ch == " " and i == len(raw) - 1:
            quote = True
            out.append(ch)
        else:
            out.append(ch)
    if quote:
        return '"' + "".join(out) + '"'
    return "".join(out)


def name_text(name):
    # openssl: the attributes in the order they are stored, "C = BE, O = GlobalSign nv-sa, CN = ..."
    parts = []
    rdns = list(name.rdns)
    for i in range(len(rdns)):
        attributes = list(rdns[i])
        texts = []
        for j in range(len(attributes)):
            a = attributes[j]
            dotted = a.oid.dotted_string
            if dotted in SHORT_NAMES:
                short = SHORT_NAMES[dotted]
            else:
                short = dotted
            value = a.value
            if isinstance(value, bytes):
                value = value.decode("latin-1")
            texts.append(short + " = " + escape_value(value))
        parts.append(" + ".join(texts))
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


def der(cert):
    return cert.public_bytes(serialization.Encoding.DER)


def pem(cert):
    return cert.public_bytes(serialization.Encoding.PEM).decode()


def basic_constraints(cert):
    # returns (is a CA?, found?)
    try:
        bc = cert.extensions.get_extension_for_class(x509.BasicConstraints).value
    except x509.ExtensionNotFound:
        return False, False
    return bc.ca, True


def self_signed(cert):
    # the subject is the issuer, and the certificate's own key checks its signature
    if cert.subject != cert.issuer:
        return False
    try:
        cert.verify_directly_issued_by(cert)
    except (ValueError, TypeError, InvalidSignature):
        return False
    return True


# ===================================================================================================
# Reading certificate files and the roots of this computer
# ===================================================================================================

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
                try:
                    with open(os.path.join(folder, names[i]), "rb") as f:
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


# ===================================================================================================
# Checking a chain, as openssl does it (used by verify and by s_client)
# ===================================================================================================

ERRORS = {
    2: "unable to get issuer certificate",
    7: "certificate signature failure",
    9: "certificate is not yet valid",
    10: "certificate has expired",
    18: "self-signed certificate",
    19: "self-signed certificate in certificate chain",
    20: "unable to get local issuer certificate",
    21: "unable to verify the first certificate",
    25: "path length constraint exceeded",
    79: "invalid CA certificate",
}


def check_chain(leaf, untrusted, trusted):
    # Builds the chain from leaf up and checks it. Returns (chain, events, code):
    #   events: what openssl's callback prints, a list of (depth, error number or 0)
    #   code:   0 if the chain holds, else the number of the last error
    chain = [leaf]
    events = []
    code = 0
    anchored = False
    build_error = None                                  # (depth, error) when the chain cannot be finished
    while len(chain) < 10:
        current = chain[-1]
        depth = len(chain) - 1
        is_trusted = False
        for j in range(len(trusted)):
            if der(trusted[j]) == der(current):
                is_trusted = True
        if is_trusted:
            anchored = True
            break
        if self_signed(current):
            if depth == 0:
                build_error = (depth, 18)
            else:
                build_error = (depth, 19)
            break
        parent = None
        wrong_key = False
        candidates = trusted + untrusted
        for j in range(len(candidates)):
            if parent is None and candidates[j].subject == current.issuer and der(candidates[j]) != der(current):
                try:
                    current.verify_directly_issued_by(candidates[j])
                    parent = candidates[j]
                except (ValueError, TypeError, InvalidSignature):
                    wrong_key = True
        if parent is None:
            if wrong_key:
                build_error = (depth, 7)
            else:
                build_error = (depth, 20)
            break
        chain.append(parent)

    if build_error is not None:
        events.append(build_error)
        code = build_error[1]
        if build_error[1] == 20 and len(chain) == 1:
            events.append((0, 21))
            code = 21
    elif anchored and not self_signed(chain[-1]):
        events.append((len(chain) - 1, 2))
        code = 2

    # from the top down: is every issuer a CA, are the dates right; then the "OK" line of each depth
    now = datetime.datetime.now(datetime.timezone.utc)
    for d in range(len(chain) - 1, -1, -1):
        if d > 0:
            ca, found = basic_constraints(chain[d])
            if not ca:
                events.append((d, 79))
                code = 79
            elif found:
                pathlen = chain[d].extensions.get_extension_for_class(x509.BasicConstraints).value.path_length
                # the CAs below this one, without the end certificate (depth 0) and without self-issued ones
                below = 0
                for k in range(1, d):
                    if chain[k].subject != chain[k].issuer:
                        below = below + 1
                if pathlen is not None and below > pathlen:
                    events.append((d, 25))
                    code = 25
        if now < not_before(chain[d]):
            events.append((d, 9))
            code = 9
        if now > not_after(chain[d]):
            events.append((d, 10))
            code = 10
        events.append((d, 0))
    return chain, events, code


# ===================================================================================================
# verify
# ===================================================================================================

# the errors in plain words (simpleSSL only; openssl prints the short text of ERRORS)
PLAIN = {
    2: "the chain ends at a trusted certificate that is not a root (it did not sign itself)",
    7: "the issuer has the right name, but its key did not make this signature",
    9: "not valid yet: its start date (notBefore) is in the future",
    10: "expired: its end date (notAfter) is in the past",
    18: "the certificate signed itself, and it is not a trusted root",
    19: "the chain ends at a root that is not trusted",
    20: "the certificate that signed this one was not found",
    21: "the certificate that signed this one was not found",
    25: "too many CAs below this CA: its pathlen allows fewer",
    79: "this certificate signed another one, but it is not a CA (CA:FALSE)",
}


def short_name(name):
    # the CN of a name, or the whole name if it has no CN
    values = name.get_attributes_for_oid(x509.oid.NameOID.COMMON_NAME)
    if len(values) > 0:
        return str(values[0].value)
    return name_text(name)


def explain(chain, sources, error, trusted_label):
    # simpleSSL only: the chain as it was built, link by link, and where it stopped
    lines = ["", "simpleSSL explains:"]
    if error is not None:
        depth, number = error
        lines.append("  error %d = %s" % (number, PLAIN[number]))
        lines.append("  at %d depth = at depth %d: %s (%s)" % (depth, depth, short_name(chain[depth].subject),
                                                          sources[depth]))
        lines.append("")
    lines.append("  The chain, from the certificate you check upwards (depth 0, 1, 2, ...):")
    for d in range(len(chain)):
        c = chain[d]
        lines.append("  depth %d  %s  (%s)" % (d, short_name(c.subject), sources[d]))
        if self_signed(c):
            if error is not None and error[0] == d and error[1] in (18, 19):
                lines.append("           signed by: itself; but it is not a trusted root")
            else:
                lines.append("           signed by: itself; it is a root, trusted because it is on the list")
        elif d + 1 < len(chain):
            lines.append("           signed by: %s" % short_name(c.issuer))
            lines.append("           -> found above, the signature is right")
        elif error is not None and error[1] == 2:
            lines.append("           signed by: %s" % short_name(c.issuer))
            lines.append("           -> not looked for: this certificate was given as trusted, but it is not a root")
        elif error is not None and error[1] == 7:
            lines.append("           signed by: %s" % short_name(c.issuer))
            lines.append("           -> a certificate with this name was found, but its key did not make this signature")
        else:
            lines.append("           signed by: %s" % short_name(c.issuer))
            lines.append("           -> not found: not given with -untrusted, not among %s" % trusted_label)
        if error is not None and error[0] == d and error[1] in (9, 10, 25, 79):
            lines.append("           -> " + PLAIN[error[1]])
    lines.append("")
    if error is None:
        lines.append("  Every link holds, and the chain ends at a trusted root: OK.")
    elif error[1] in (20, 21):
        lines.append("  The chain stops at depth %d. The certificate that signed it is missing:" % error[0])
        lines.append("  " + short_name(chain[error[0]].issuer))
    elif error[1] == 2:
        lines.append("  %s is trusted, but it is not a root." % short_name(chain[error[0]].subject))
        lines.append("  A chain must end at a root.")
    else:
        lines.append("  The chain does not hold at depth %d: %s." % (error[0], PLAIN[error[1]]))
    return lines


def verify(args):
    ca_files = []
    untrusted_files = []
    target = None
    no_store = False
    i = 0
    while i < len(args):
        if args[i] == "-CAfile" and i + 1 < len(args):
            ca_files.append(args[i + 1])
            i = i + 2
        elif args[i] == "-untrusted" and i + 1 < len(args):
            untrusted_files.append(args[i + 1])
            i = i + 2
        elif args[i] in ("-no-CAfile", "-no-CApath", "-no-CAstore"):     # forget the roots of this computer
            no_store = True
            i = i + 1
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

    # every certificate with the place it came from, for the explanation
    trusted = []
    trusted_from = []
    if len(ca_files) > 0:                               # only these files
        trusted_label = "the certificates of -CAfile"
        for i in range(len(ca_files)):
            certs = read_certificates(ca_files[i])
            for j in range(len(certs)):
                trusted.append(certs[j])
                trusted_from.append(ca_files[i] + ", trusted by -CAfile")
    elif not no_store:                                  # the roots of this computer
        trusted_label = "the roots of this computer"
        trusted = system_roots()
        for j in range(len(trusted)):
            trusted_from.append("from the roots of this computer")
    else:
        trusted_label = "the trusted roots (there are none)"
    untrusted = []
    untrusted_from = []
    for i in range(len(untrusted_files)):
        certs = read_certificates(untrusted_files[i])
        for j in range(len(certs)):
            untrusted.append(certs[j])
            untrusted_from.append(untrusted_files[i] + ", given with -untrusted")

    leaf = read_certificates(target)[0]
    chain, events, code = check_chain(leaf, untrusted, trusted)
    sources = []
    for d in range(len(chain)):
        source = None
        if d == 0:
            source = target
        for j in range(len(trusted)):
            if source is None and der(trusted[j]) == der(chain[d]):
                source = trusted_from[j]
        for j in range(len(untrusted)):
            if source is None and der(untrusted[j]) == der(chain[d]):
                source = untrusted_from[j]
        if source is None:
            source = "?"
        sources.append(source)

    # openssl verify stops at the first error and prints it in three lines
    error = None
    for i in range(len(events)):
        if error is None and events[i][1] != 0:
            error = events[i]
    if error is not None:
        depth, number = error
        print(name_text(chain[depth].subject))
        print("error %d at %d depth lookup: %s" % (number, depth, ERRORS[number]))
        print("error " + target + ": verification failed")
    else:
        print(target + ": OK")
    lines = explain(chain, sources, error, trusted_label)
    for i in range(len(lines)):
        print(lines[i])
    if error is not None:
        sys.exit(2)


# ===================================================================================================
# x509 -text: the certificate in words, line by line as openssl prints it
# ===================================================================================================

EXTENSION_NAMES = {
    "2.5.29.14": "X509v3 Subject Key Identifier",
    "2.5.29.15": "X509v3 Key Usage",
    "2.5.29.16": "X509v3 Private Key Usage Period",
    "2.5.29.17": "X509v3 Subject Alternative Name",
    "2.5.29.18": "X509v3 Issuer Alternative Name",
    "2.5.29.19": "X509v3 Basic Constraints",
    "2.5.29.30": "X509v3 Name Constraints",
    "2.5.29.31": "X509v3 CRL Distribution Points",
    "2.5.29.32": "X509v3 Certificate Policies",
    "2.5.29.33": "X509v3 Policy Mappings",
    "2.5.29.35": "X509v3 Authority Key Identifier",
    "2.5.29.36": "X509v3 Policy Constraints",
    "2.5.29.37": "X509v3 Extended Key Usage",
    "2.5.29.54": "X509v3 Inhibit Any Policy",
    "1.3.6.1.5.5.7.1.1": "Authority Information Access",
    "1.3.6.1.5.5.7.1.24": "TLS Feature",
    "1.3.6.1.4.1.11129.2.4.2": "CT Precertificate SCTs",
    "1.3.6.1.4.1.11129.2.4.3": "CT Precertificate Poison",
    "2.16.840.1.113730.1.1": "Netscape Cert Type",
    "2.16.840.1.113730.1.13": "Netscape Comment",
}

# the names that `-ext` accepts, as in openssl
EXTENSION_SHORT = {
    "subjectKeyIdentifier": "2.5.29.14", "keyUsage": "2.5.29.15", "subjectAltName": "2.5.29.17",
    "issuerAltName": "2.5.29.18", "basicConstraints": "2.5.29.19", "nameConstraints": "2.5.29.30",
    "crlDistributionPoints": "2.5.29.31", "certificatePolicies": "2.5.29.32",
    "authorityKeyIdentifier": "2.5.29.35", "policyConstraints": "2.5.29.36", "extendedKeyUsage": "2.5.29.37",
    "inhibitAnyPolicy": "2.5.29.54", "authorityInfoAccess": "1.3.6.1.5.5.7.1.1",
    "ct_precert_scts": "1.3.6.1.4.1.11129.2.4.2", "tlsfeature": "1.3.6.1.5.5.7.1.24",
}

EKU_NAMES = {
    "1.3.6.1.5.5.7.3.1": "TLS Web Server Authentication",
    "1.3.6.1.5.5.7.3.2": "TLS Web Client Authentication",
    "1.3.6.1.5.5.7.3.3": "Code Signing",
    "1.3.6.1.5.5.7.3.4": "E-mail Protection",
    "1.3.6.1.5.5.7.3.8": "Time Stamping",
    "1.3.6.1.5.5.7.3.9": "OCSP Signing",
    "2.5.29.37.0": "Any Extended Key Usage",
    "1.3.6.1.4.1.311.10.3.3": "Microsoft Server Gated Crypto",
    "2.16.840.1.113730.4.1": "Netscape Server Gated Crypto",
    "1.3.6.1.5.5.7.3.5": "IPSec End System",
    "1.3.6.1.5.5.7.3.6": "IPSec Tunnel",
    "1.3.6.1.5.5.7.3.7": "IPSec User",
}

SIGNATURE_NAMES = {
    "1.2.840.113549.1.1.5": "sha1WithRSAEncryption",
    "1.2.840.113549.1.1.11": "sha256WithRSAEncryption",
    "1.2.840.113549.1.1.12": "sha384WithRSAEncryption",
    "1.2.840.113549.1.1.13": "sha512WithRSAEncryption",
    "1.2.840.113549.1.1.14": "sha224WithRSAEncryption",
    "1.2.840.113549.1.1.4": "md5WithRSAEncryption",
    "1.2.840.113549.1.1.10": "rsassaPss",
    "1.2.840.10045.4.1": "ecdsa-with-SHA1",
    "1.2.840.10045.4.3.2": "ecdsa-with-SHA256",
    "1.2.840.10045.4.3.3": "ecdsa-with-SHA384",
    "1.2.840.10045.4.3.4": "ecdsa-with-SHA512",
    "1.3.101.112": "ED25519",
    "1.3.101.113": "ED448",
}

CURVES = {
    "secp256r1": ("prime256v1", "P-256"),
    "secp384r1": ("secp384r1", "P-384"),
    "secp521r1": ("secp521r1", "P-521"),
    "secp224r1": ("secp224r1", "P-224"),
}


def general_name_text(g):
    if isinstance(g, x509.DNSName):
        return "DNS:" + g.value
    if isinstance(g, x509.UniformResourceIdentifier):
        return "URI:" + g.value
    if isinstance(g, x509.RFC822Name):
        return "email:" + g.value
    if isinstance(g, x509.IPAddress):
        return "IP Address:" + str(g.value)
    if isinstance(g, x509.DirectoryName):
        # openssl: "DirName:/C=US/O=..." (the slash form)
        parts = []
        rdns = list(g.value.rdns)
        for i in range(len(rdns)):
            attributes = list(rdns[i])
            for j in range(len(attributes)):
                dotted = attributes[j].oid.dotted_string
                if dotted in SHORT_NAMES:
                    short = SHORT_NAMES[dotted]
                else:
                    short = dotted
                parts.append("/" + short + "=" + str(attributes[j].value))
        return "DirName:" + "".join(parts)
    if isinstance(g, x509.RegisteredID):
        return "Registered ID:" + g.value.dotted_string
    if isinstance(g, x509.OtherName):
        return "othername: " + g.type_id.dotted_string + "::<unsupported>"
    return str(g)


def name_constraint_text(g):
    if isinstance(g, x509.IPAddress):
        net = g.value
        return "IP:" + str(net.network_address) + "/" + str(net.netmask)
    return general_name_text(g)


def printable(data):
    # openssl ASN1_STRING_print: characters that cannot be printed become "."
    out = []
    for i in range(len(data)):
        c = data[i]
        if c > 126 or (c < 32 and c != 10 and c != 13):
            out.append(".")
        else:
            out.append(chr(c))
    return "".join(out)


def sct_lines(scts, indent):
    lines = []
    items = list(scts)
    for i in range(len(items)):
        s = items[i]
        lines.append(" " * indent + "Signed Certificate Timestamp:")
        lines.append(" " * (indent + 4) + "Version   : v1 (0x0)")
        log_id = hex_lines(s.log_id, 16, indent + 16, True)
        lines.append(" " * (indent + 4) + "Log ID    : " + log_id[0].strip())
        for j in range(1, len(log_id)):
            lines.append(log_id[j])
        t = s.timestamp
        lines.append(" " * (indent + 4) + "Timestamp : %s %2d %02d:%02d:%02d.%03d %d GMT"
                     % (MONTHS[t.month - 1], t.day, t.hour, t.minute, t.second, t.microsecond // 1000, t.year))
        if len(s.extension_bytes) == 0:
            lines.append(" " * (indent + 4) + "Extensions: none")
        else:
            ext = hex_lines(s.extension_bytes, 16, indent + 16, True)
            lines.append(" " * (indent + 4) + "Extensions: " + ext[0].strip())
            for j in range(1, len(ext)):
                lines.append(ext[j])
        hash_name = s.signature_hash_algorithm.name.upper()
        if s.signature_algorithm == x509.certificate_transparency.SignatureAlgorithm.ECDSA:
            algorithm = "ecdsa-with-" + hash_name
        else:
            algorithm = hash_name.lower() + "WithRSAEncryption"
        lines.append(" " * (indent + 4) + "Signature : " + algorithm)
        sig = hex_lines(s.signature, 16, indent + 16, True)
        for j in range(len(sig)):
            lines.append(sig[j])
    return lines


def der_children(data, start, end):
    # the elements of DER bytes between start and end: (tag, content start, content end)
    out = []
    p = start
    while p < end:
        tag = data[p]
        length = data[p + 1]
        p = p + 2
        if length & 0x80:
            n = length & 0x7f
            length = int.from_bytes(data[p:p + n], "big")
            p = p + n
        out.append((tag, p, p + length))
        p = p + length
    return out


def user_notices(cert):
    # the User Notices of the Certificate Policies, read from the certificate's own bytes (cryptography
    # gives the text, but not its type, and openssl prints a BMPString differently from a UTF8String)
    notices = []
    tbs = cert.tbs_certificate_bytes
    top = der_children(tbs, 0, len(tbs))
    fields = der_children(tbs, top[0][1], top[0][2])
    for i in range(len(fields)):
        if fields[i][0] != 0xa3:
            continue
        seq = der_children(tbs, fields[i][1], fields[i][2])
        exts = der_children(tbs, seq[0][1], seq[0][2])
        for j in range(len(exts)):
            parts = der_children(tbs, exts[j][1], exts[j][2])
            if tbs[parts[0][1]:parts[0][2]] != bytes.fromhex("551d20"):
                continue
            value = tbs[parts[-1][1]:parts[-1][2]]
            policies = der_children(value, 0, len(value))
            policies = der_children(value, policies[0][1], policies[0][2])
            for k in range(len(policies)):
                info = der_children(value, policies[k][1], policies[k][2])
                if len(info) < 2:
                    continue
                qualifiers = der_children(value, info[1][1], info[1][2])
                for m in range(len(qualifiers)):
                    q = der_children(value, qualifiers[m][1], qualifiers[m][2])
                    if value[q[0][1]:q[0][2]] != bytes.fromhex("2b06010505070202"):
                        continue
                    notice = {"organization": None, "explicit": None}
                    items = der_children(value, q[1][1], q[1][2])
                    for n in range(len(items)):
                        if items[n][0] == 0x30:
                            ref = der_children(value, items[n][1], items[n][2])
                            notice["organization"] = value[ref[0][1]:ref[0][2]]
                        else:
                            notice["explicit"] = value[items[n][1]:items[n][2]]
                    notices.append(notice)
    return notices


def raw_extension_values(cert):
    # the bytes of every extension's value, in the order of the certificate
    values = []
    tbs = cert.tbs_certificate_bytes
    top = der_children(tbs, 0, len(tbs))
    fields = der_children(tbs, top[0][1], top[0][2])
    for i in range(len(fields)):
        if fields[i][0] != 0xa3:
            continue
        seq = der_children(tbs, fields[i][1], fields[i][2])
        exts = der_children(tbs, seq[0][1], seq[0][2])
        for j in range(len(exts)):
            parts = der_children(tbs, exts[j][1], exts[j][2])
            values.append(tbs[parts[-1][1]:parts[-1][2]])
    return values


def c_string(data):
    # openssl prints these strings with "%.*s": they end at the first zero byte
    if b"\x00" in data:
        data = data[:data.index(b"\x00")]
    return data.decode("utf-8", "replace")


def extension_lines(ext, indent, notices=None, raw_value=None):
    # the value of one extension, as openssl prints it, every line starting with `indent` spaces
    v = ext.value
    pad = " " * indent
    oid = ext.oid.dotted_string
    if isinstance(v, x509.BasicConstraints):
        if not v.ca:
            return [pad + "CA:FALSE"]
        if v.path_length is None:
            return [pad + "CA:TRUE"]
        return [pad + "CA:TRUE, pathlen:" + str(v.path_length)]
    if isinstance(v, x509.SubjectKeyIdentifier):
        return [pad + hex_join(v.digest, True)]
    if isinstance(v, x509.AuthorityKeyIdentifier):
        lines = []
        if v.key_identifier is not None:
            if v.authority_cert_issuer is not None or v.authority_cert_serial_number is not None:
                lines.append(pad + "keyid:" + hex_join(v.key_identifier, True))
            else:
                lines.append(pad + hex_join(v.key_identifier, True))
        if v.authority_cert_issuer is not None:
            for i in range(len(v.authority_cert_issuer)):
                lines.append(pad + general_name_text(v.authority_cert_issuer[i]))
        if v.authority_cert_serial_number is not None:
            n = v.authority_cert_serial_number
            lines.append(pad + "serial:" + hex_join(n.to_bytes(max(1, (n.bit_length() + 7) // 8), "big"), True))
        return lines
    if isinstance(v, x509.KeyUsage):
        names = []
        if v.digital_signature:
            names.append("Digital Signature")
        if v.content_commitment:
            names.append("Non Repudiation")
        if v.key_encipherment:
            names.append("Key Encipherment")
        if v.data_encipherment:
            names.append("Data Encipherment")
        if v.key_agreement:
            names.append("Key Agreement")
        if v.key_cert_sign:
            names.append("Certificate Sign")
        if v.crl_sign:
            names.append("CRL Sign")
        if v.key_agreement and v.encipher_only:
            names.append("Encipher Only")
        if v.key_agreement and v.decipher_only:
            names.append("Decipher Only")
        return [pad + ", ".join(names)]
    if isinstance(v, x509.ExtendedKeyUsage):
        names = []
        usages = list(v)
        for i in range(len(usages)):
            dotted = usages[i].dotted_string
            if dotted in EKU_NAMES:
                names.append(EKU_NAMES[dotted])
            else:
                names.append(dotted)
        return [pad + ", ".join(names)]
    if isinstance(v, (x509.SubjectAlternativeName, x509.IssuerAlternativeName)):
        names = []
        items = list(v)
        for i in range(len(items)):
            names.append(general_name_text(items[i]))
        return [pad + ", ".join(names)]
    if isinstance(v, x509.CertificatePolicies):
        lines = []
        policies = list(v)
        for i in range(len(policies)):
            p = policies[i]
            if p.policy_identifier.dotted_string == "2.5.29.32.0":
                lines.append(pad + "Policy: X509v3 Any Policy")
            else:
                lines.append(pad + "Policy: " + p.policy_identifier.dotted_string)
            if p.policy_qualifiers is not None:
                for j in range(len(p.policy_qualifiers)):
                    q = p.policy_qualifiers[j]
                    if isinstance(q, str):
                        lines.append(pad + "  CPS: " + q)
                    else:
                        raw = {"organization": None, "explicit": None}
                        if notices is not None and len(notices) > 0:
                            raw = notices.pop(0)
                        lines.append(pad + "  User Notice:")
                        if q.notice_reference is not None:
                            organization = q.notice_reference.organization
                            if raw["organization"] is not None:
                                organization = c_string(raw["organization"])
                            lines.append(pad + "    Organization: " + organization)
                            numbers = []
                            for k in range(len(q.notice_reference.notice_numbers)):
                                numbers.append(str(q.notice_reference.notice_numbers[k]))
                            lines.append(pad + "    Number" + ("s" if len(numbers) > 1 else "") + ": " + ", ".join(numbers))
                        if q.explicit_text is not None:
                            text = q.explicit_text
                            if raw["explicit"] is not None:
                                text = c_string(raw["explicit"])
                            lines.append(pad + "    Explicit Text: " + text)
        return lines
    if isinstance(v, x509.CRLDistributionPoints):
        lines = []
        points = list(v)
        for i in range(len(points)):
            p = points[i]
            if p.full_name is not None:
                lines.append(pad + "Full Name:")
                for j in range(len(p.full_name)):
                    lines.append(pad + "  " + general_name_text(p.full_name[j]))
            if p.crl_issuer is not None:
                lines.append(pad + "CRL Issuer:")
                for j in range(len(p.crl_issuer)):
                    lines.append(pad + "  " + general_name_text(p.crl_issuer[j]))
        return lines
    if isinstance(v, x509.AuthorityInformationAccess):
        lines = []
        items = list(v)
        for i in range(len(items)):
            method = items[i].access_method.dotted_string
            if method == "1.3.6.1.5.5.7.48.1":
                label = "OCSP"
            elif method == "1.3.6.1.5.5.7.48.2":
                label = "CA Issuers"
            else:
                label = method
            lines.append(pad + label + " - " + general_name_text(items[i].access_location))
        return lines
    if isinstance(v, x509.PrecertificateSignedCertificateTimestamps):
        return sct_lines(v, indent)
    if isinstance(v, x509.NameConstraints):
        lines = []
        if v.permitted_subtrees is not None:
            lines.append(pad + "Permitted:")
            for i in range(len(v.permitted_subtrees)):
                lines.append(pad + "  " + name_constraint_text(v.permitted_subtrees[i]))
        if v.excluded_subtrees is not None:
            lines.append(pad + "Excluded:")
            for i in range(len(v.excluded_subtrees)):
                lines.append(pad + "  " + name_constraint_text(v.excluded_subtrees[i]))
        return lines
    if isinstance(v, x509.PolicyConstraints):
        parts = []
        if v.require_explicit_policy is not None:
            parts.append("Require Explicit Policy:" + str(v.require_explicit_policy))
        if v.inhibit_policy_mapping is not None:
            parts.append("Inhibit Policy Mapping:" + str(v.inhibit_policy_mapping))
        return [pad + ", ".join(parts)]
    if isinstance(v, x509.InhibitAnyPolicy):
        return [pad + str(v.skip_certs)]
    if isinstance(v, x509.TLSFeature):
        names = []
        items = list(v)
        for i in range(len(items)):
            if items[i].value == 5:
                names.append("status_request")
            else:
                names.append(str(items[i].value))
        return [pad + ", ".join(names)]
    if isinstance(v, x509.PrecertPoison):
        return [pad + "NULL"]
    # an extension that openssl cannot read: its bytes, unprintable ones as "."
    if raw_value is None:
        raw_value = v.value
    return [pad + printable(raw_value)]


def public_key_lines(cert):
    key = cert.public_key()
    lines = []
    if isinstance(key, rsa.RSAPublicKey):
        n = key.public_numbers().n
        e = key.public_numbers().e
        modulus = n.to_bytes((n.bit_length() + 8) // 8, "big")     # a leading 00 when the top bit is set
        lines.append(" " * 12 + "Public Key Algorithm: rsaEncryption")
        lines.append(" " * 16 + "Public-Key: (%d bit)" % key.key_size)
        lines.append(" " * 16 + "Modulus:")
        lines = lines + hex_lines(modulus, 15, 20, False)
        lines.append(" " * 16 + "Exponent: %d (0x%x)" % (e, e))
    elif isinstance(key, ec.EllipticCurvePublicKey):
        point = key.public_bytes(serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint)
        lines.append(" " * 12 + "Public Key Algorithm: id-ecPublicKey")
        lines.append(" " * 16 + "Public-Key: (%d bit)" % key.curve.key_size)
        lines.append(" " * 16 + "pub:")
        lines = lines + hex_lines(point, 15, 20, False)
        names = CURVES.get(key.curve.name, (key.curve.name, None))
        lines.append(" " * 16 + "ASN1 OID: " + names[0])
        if names[1] is not None:
            lines.append(" " * 16 + "NIST CURVE: " + names[1])
    elif isinstance(key, (ed25519.Ed25519PublicKey, ed448.Ed448PublicKey)):
        if isinstance(key, ed25519.Ed25519PublicKey):
            label = "ED25519"
        else:
            label = "ED448"
        raw = key.public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
        lines.append(" " * 12 + "Public Key Algorithm: " + label)
        lines.append(" " * 16 + label + " Public-Key:")
        lines.append(" " * 16 + "pub:")
        lines = lines + hex_lines(raw, 15, 20, False)
    else:
        lines.append(" " * 12 + "Public Key Algorithm: unknown")
    return lines


def signature_name(cert):
    dotted = cert.signature_algorithm_oid.dotted_string
    if dotted in SIGNATURE_NAMES:
        return SIGNATURE_NAMES[dotted]
    return dotted


def text_lines(cert):
    lines = ["Certificate:", "    Data:"]
    lines.append("        Version: %d (0x%x)" % (cert.version.value + 1, cert.version.value))
    serial = cert.serial_number
    if serial >= 0 and serial < 2 ** 63:
        lines.append("        Serial Number: %d (0x%x)" % (serial, serial))
    else:
        lines.append("        Serial Number:")
        lines.append(" " * 12 + hex_join(abs(serial).to_bytes(max(1, (abs(serial).bit_length() + 7) // 8), "big"), False))
    lines.append("        Signature Algorithm: " + signature_name(cert))
    lines.append("        Issuer: " + name_text(cert.issuer))
    lines.append("        Validity")
    lines.append("            Not Before: " + date_text(not_before(cert)))
    lines.append("            Not After : " + date_text(not_after(cert)))
    lines.append("        Subject: " + name_text(cert.subject))
    lines.append("        Subject Public Key Info:")
    lines = lines + public_key_lines(cert)
    exts = list(cert.extensions)
    if len(exts) > 0:
        lines.append("        X509v3 extensions:")
        notices = user_notices(cert)
        raws = raw_extension_values(cert)
        for i in range(len(exts)):
            lines.append(" " * 12 + extension_name(exts[i]) + ": " + ("critical" if exts[i].critical else ""))
            lines = lines + extension_lines(exts[i], 16, notices, raws[i])
    lines.append("    Signature Algorithm: " + signature_name(cert))
    lines.append("    Signature Value:")
    lines = lines + hex_lines(cert.signature, 18, 8, False)
    return lines


def extension_name(ext):
    dotted = ext.oid.dotted_string
    if dotted in EXTENSION_NAMES:
        return EXTENSION_NAMES[dotted]
    return dotted


# ===================================================================================================
# x509
# ===================================================================================================

def x509_command(args):
    # without field options: what `openssl x509 -in FILE -noout -text` prints
    filename = None
    wanted = []                                         # the fields, in the order they were given
    pem_too = False
    i = 0
    while i < len(args):
        a = args[i]
        if a == "-in" and i + 1 < len(args):
            filename = args[i + 1]
            i = i + 2
        elif a in ("-text", "-subject", "-issuer", "-startdate", "-enddate", "-dates", "-serial", "-fingerprint"):
            wanted.append(a)
            i = i + 1
        elif a == "-ext" and i + 1 < len(args):
            wanted.append("-ext " + args[i + 1])
            i = i + 2
        elif a == "-noout":                             # always so here, unless -pem
            i = i + 1
        elif a == "-pem":                               # print the PEM block too, as openssl without -noout
            pem_too = True
            i = i + 1
        else:
            print("x509: Unknown option: " + a)
            print(USAGE)
            sys.exit(1)
    if filename is None:
        print("x509: give the file: -in 0.pem")
        sys.exit(1)
    if len(wanted) == 0:
        wanted.append("-text")

    cert = read_certificates(filename)[0]               # like openssl: the first certificate in the file
    for i in range(len(wanted)):
        w = wanted[i]
        if w == "-text":
            lines = text_lines(cert)
            for j in range(len(lines)):
                print(lines[j])
        elif w == "-subject":
            print("subject=" + name_text(cert.subject))
        elif w == "-issuer":
            print("issuer=" + name_text(cert.issuer))
        elif w == "-startdate":
            print("notBefore=" + date_text(not_before(cert)))
        elif w == "-enddate":
            print("notAfter=" + date_text(not_after(cert)))
        elif w == "-dates":
            print("notBefore=" + date_text(not_before(cert)))
            print("notAfter=" + date_text(not_after(cert)))
        elif w == "-serial":
            n = cert.serial_number
            print("serial=" + hex_join(n.to_bytes(max(1, (n.bit_length() + 7) // 8), "big"), True).replace(":", ""))
        elif w == "-fingerprint":
            print("SHA1 Fingerprint=" + hex_join(cert.fingerprint(hashes.SHA1()), True))
        else:
            names = w[len("-ext "):].split(",")
            oids = []
            for j in range(len(names)):
                if names[j] not in EXTENSION_SHORT:
                    print("Invalid extension name " + names[j])
                    sys.exit(1)
                oids.append(EXTENSION_SHORT[names[j]])
            exts = list(cert.extensions)
            found = 0
            for j in range(len(exts)):
                if exts[j].oid.dotted_string in oids:
                    found = found + 1
                    print(extension_name(exts[j]) + ": " + ("critical" if exts[j].critical else ""))
                    lines = extension_lines(exts[j], 4, user_notices(cert), raw_extension_values(cert)[j])
                    for k in range(len(lines)):
                        print(lines[k])
            if found == 0:
                print("No extensions in certificate")
                print("(simpleSSL: this certificate has none of the extensions you asked for)")
    if pem_too:
        sys.stdout.write(pem(cert))


# ===================================================================================================
# crl: a Certificate Revocation List in words, as `openssl crl -in FILE -noout -text` prints it
# ===================================================================================================

REASONS = {
    "unspecified": "Unspecified", "key_compromise": "Key Compromise", "ca_compromise": "CA Compromise",
    "affiliation_changed": "Affiliation Changed", "superseded": "Superseded",
    "cessation_of_operation": "Cessation Of Operation", "certificate_hold": "Certificate Hold",
    "remove_from_crl": "Remove From CRL", "privilege_withdrawn": "Privilege Withdrawn",
    "aa_compromise": "AA Compromise",
}


def crl_date(crl_value, name):
    # cryptography 42 and newer: the *_utc names
    if hasattr(crl_value, name + "_utc"):
        return getattr(crl_value, name + "_utc")
    d = getattr(crl_value, name)
    if d is None:
        return None
    return d.replace(tzinfo=datetime.timezone.utc)


def crl_command(args):
    filename = None
    i = 0
    while i < len(args):
        if args[i] == "-in" and i + 1 < len(args):
            filename = args[i + 1]
            i = i + 2
        elif args[i] in ("-noout", "-text"):            # always so here
            i = i + 1
        else:
            print("crl: Unknown option: " + args[i])
            print(USAGE)
            sys.exit(1)
    if filename is None:
        print("crl: give the file: -in crl.pem")
        sys.exit(1)
    try:
        with open(filename, "rb") as f:
            data = f.read()
    except OSError:
        print("Could not open file or uri for loading CRL from " + filename)
        sys.exit(1)
    try:
        if b"-----BEGIN X509 CRL-----" in data:
            crl = x509.load_pem_x509_crl(data)
        else:
            crl = x509.load_der_x509_crl(data)
    except ValueError:
        print("Could not read CRL from " + filename)
        sys.exit(1)

    lines = ["Certificate Revocation List (CRL):"]
    lines.append("        Version 2 (0x1)")
    dotted = crl.signature_algorithm_oid.dotted_string
    sig_name = SIGNATURE_NAMES.get(dotted, dotted)
    lines.append("        Signature Algorithm: " + sig_name)
    lines.append("        Issuer: " + name_text(crl.issuer))
    lines.append("        Last Update: " + date_text(crl_date(crl, "last_update")))
    nxt = crl_date(crl, "next_update")
    if nxt is None:
        lines.append("        Next Update: NONE")
    else:
        lines.append("        Next Update: " + date_text(nxt))
    exts = list(crl.extensions)
    if len(exts) > 0:
        lines.append("        CRL extensions:")
        for i in range(len(exts)):
            v = exts[i].value
            critical = "critical" if exts[i].critical else ""
            if isinstance(v, x509.CRLNumber):
                lines.append("            X509v3 CRL Number: " + critical)
                lines.append("                " + str(v.crl_number))
            elif isinstance(v, x509.IssuingDistributionPoint):
                lines.append("            X509v3 Issuing Distribution Point: " + critical)
                if v.full_name is not None:
                    lines.append("                Full Name:")
                    for j in range(len(v.full_name)):
                        lines.append("                  " + general_name_text(v.full_name[j]))
                if v.only_contains_user_certs:
                    lines[-1] = lines[-1] + "                Only User Certificates"
                    lines.append("")
                if v.only_contains_ca_certs:
                    lines[-1] = lines[-1] + "                Only CA Certificates"
                    lines.append("")
            else:
                lines.append("            " + extension_name(exts[i]) + ": " + critical)
                lines = lines + extension_lines(exts[i], 16)
    revoked = list(crl)
    if len(revoked) == 0:
        lines.append("No Revoked Certificates.")
    else:
        lines.append("Revoked Certificates:")
        for i in range(len(revoked)):
            r = revoked[i]
            n = r.serial_number
            lines.append("    Serial Number: " + n.to_bytes(max(1, (n.bit_length() + 7) // 8), "big").hex().upper())
            lines.append("        Revocation Date: " + date_text(crl_date(r, "revocation_date")))
            entry_exts = list(r.extensions)
            if len(entry_exts) > 0:
                lines.append("        CRL entry extensions:")
                for j in range(len(entry_exts)):
                    v = entry_exts[j].value
                    critical = "critical" if entry_exts[j].critical else ""
                    if isinstance(v, x509.CRLReason):
                        lines.append("            X509v3 CRL Reason Code: " + critical)
                        lines.append("                " + REASONS.get(v.reason.name, v.reason.name))
                    elif isinstance(v, x509.InvalidityDate):
                        lines.append("            Invalidity Date: " + critical)
                        d = v.invalidity_date.replace(tzinfo=datetime.timezone.utc)
                        lines.append("                " + date_text(d))
                    else:
                        lines.append("            " + entry_exts[j].oid.dotted_string + ": " + critical)
    lines.append("    Signature Algorithm: " + sig_name)
    lines.append("    Signature Value:")
    lines = lines + hex_lines(crl.signature, 18, 8, False)
    for i in range(len(lines)):
        print(lines[i])


# ===================================================================================================
# s_client: connect, print what openssl prints about the certificates, save them as 0.pem, 1.pem, ...
# ===================================================================================================

def s_client(args):
    # what `openssl s_client -connect HOST:443 -showcerts` prints, without the details of the TLS
    # handshake that are not about certificates; it also saves the certificates and quits by itself
    target = None
    i = 0
    while i < len(args):
        if args[i] == "-connect" and i + 1 < len(args):
            target = args[i + 1]
            i = i + 2
        elif args[i] == "-showcerts":                   # always on here
            i = i + 1
        elif args[i] == "-servername" and i + 1 < len(args):     # here always the name from -connect
            i = i + 2
        else:
            print("s_client: Unknown option: " + args[i])
            print(USAGE)
            sys.exit(1)
    if target is None:
        print("s_client: give the website: -connect www.nhs.uk:443")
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
        sock = socket.create_connection((host, port), timeout=10)
    except OSError as e:
        print("connect:errno=%s" % getattr(e, "errno", ""))
        print("")
        print("simpleSSL explains:")
        if isinstance(e, socket.gaierror):
            print("  the name " + host + " was not found: a typo in the name, or no internet?")
        elif isinstance(e, socket.timeout):
            print("  no answer from " + host + ":" + str(port) + ": no internet, or a firewall?")
        else:
            print("  could not connect to " + host + ":" + str(port) + ": " + str(e))
        sys.exit(1)
    print("CONNECTED(%08X)" % sock.fileno())
    sys.stdout.flush()

    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE                # the chain is checked below, as openssl does it
    try:
        conn = context.wrap_socket(sock, server_hostname=host)
    except (OSError, ssl.SSLError) as e:
        print("error: %s" % e)
        sys.exit(1)
    if hasattr(conn, "get_unverified_chain"):            # Python 3.13 and newer
        raw_chain = conn.get_unverified_chain()
    elif hasattr(conn._sslobj, "get_unverified_chain"):  # Python 3.10 to 3.12
        raw_chain = conn._sslobj.get_unverified_chain()
    else:
        print("simpleSSL s_client needs Python 3.10 or newer")
        sys.exit(1)
    sent = []
    for i in range(len(raw_chain)):
        item = raw_chain[i]
        if not isinstance(item, bytes):
            item = item.public_bytes(ssl._ssl.ENCODING_DER)
        sent.append(x509.load_der_x509_certificate(item))
    version = conn.version()
    cipher_name = conn.cipher()[0]
    conn.close()

    # 1. the check of the chain with the roots of this computer, line by line as openssl prints it
    chain, events, code = check_chain(sent[0], sent[1:], system_roots())
    for i in range(len(events)):
        depth, number = events[i]
        print("depth=%d %s" % (depth, name_text(chain[depth].subject)))
        if number != 0:
            print("verify error:num=%d:%s" % (number, ERRORS[number]))
        print("verify return:1")

    # 2. the certificates the server sent; each one is also saved as 0.pem, 1.pem, ...
    print("---")
    print("Certificate chain")
    for i in range(len(sent)):
        c = sent[i]
        key = c.public_key()
        if isinstance(key, rsa.RSAPublicKey):
            key_name = "rsaEncryption, %d (bit)" % key.key_size
        elif isinstance(key, ec.EllipticCurvePublicKey):
            key_name = "id-ecPublicKey, %d (bit)" % key.curve.key_size
        else:
            key_name = signature_name(c)
        sigalg = signature_name(c)
        if sigalg.endswith("WithRSAEncryption"):
            sigalg = "RSA-" + sigalg[:-len("WithRSAEncryption")].upper()
        print("%2d s:%s" % (i, name_text(c.subject)))
        print("   i:%s" % name_text(c.issuer))
        print("   a:PKEY: %s; sigalg: %s" % (key_name, sigalg))
        print("   v:NotBefore: %s; NotAfter: %s" % (date_text(not_before(c)), date_text(not_after(c))))
        sys.stdout.write(pem(c))
        with open(str(i) + ".pem", "w") as f:
            f.write(pem(c))
    # files of an earlier run with more certificates would be mixed up with these ones: remove them
    removed = []
    k = len(sent)
    while os.path.exists(str(k) + ".pem"):
        os.remove(str(k) + ".pem")
        removed.append(str(k) + ".pem")
        k = k + 1

    # 3. the summary
    print("---")
    print("Server certificate")
    print("subject=" + name_text(sent[0].subject))
    print("issuer=" + name_text(sent[0].issuer))
    print("---")
    if code == 0:
        print("Verification: OK")
    else:
        print("Verification error: " + ERRORS[code])
    print("---")
    print("New, %s, Cipher is %s" % (version, cipher_name))
    print("Verify return code: %d (%s)" % (code, "ok" if code == 0 else ERRORS[code]))
    print("---")
    print("DONE")
    if len(removed) > 0:
        print("")
        print("simpleSSL: removed " + ", ".join(removed) + ", left from an earlier run with more certificates")



# ===================================================================================================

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
    elif command == "crl":
        crl_command(args)
    else:
        print("Invalid command '" + command + "'; simpleSSL knows: s_client, x509, verify, crl")
        print(USAGE)
        sys.exit(1)


main()
