# A toy ACME certificate authority and a tiny web server for Task 8. Treat it as a black box.
#
# Simplified: real ACME (RFC 8555) sends every request to the CA over HTTPS as JSON signed with the
# account key (JWS). Here the requests are plain Python calls. The http-01 challenge itself is real:
# the CA downloads http://<domain>/.well-known/acme-challenge/<token> and compares the text with
# the key authorization  token + "." + thumbprint(account key).
#
#   thumbprint(account_key)    the JWK thumbprint of the public account key (RFC 7638), base64url
#   start_web_server(folder)   serves the files of `folder` on 127.0.0.1 (a free port); returns the port
#   ca = ToyCA(dns)            a CA "Toy ACME CA R1"; dns says which port answers for which domain
#   order = ca.new_order(domain, account_key)    order.token is the token of the http-01 challenge
#   ca.validate(order)         downloads the challenge file and returns "valid" or "invalid"
#   ca.finalize(order, csr)    a 90-day certificate for a valid order (None otherwise)

import base64
import datetime
import functools
import hashlib
import http.server
import os
import secrets
import threading
import urllib.request
import warnings
from cryptography.utils import CryptographyDeprecationWarning
warnings.filterwarnings("ignore", category=CryptographyDeprecationWarning)   # cryptography 42 and newer warn
#   about the old names of dates (not_valid_after, next_update, ...); this course keeps them for cryptography 41

from cryptography import x509
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID


def _b64url(data):
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def thumbprint(account_key):
    numbers = account_key.public_key().public_numbers()
    x = _b64url(numbers.x.to_bytes(32, "big"))
    y = _b64url(numbers.y.to_bytes(32, "big"))
    jwk = '{"crv":"P-256","kty":"EC","x":"' + x + '","y":"' + y + '"}'   # RFC 7638: sorted, no spaces
    return _b64url(hashlib.sha256(jwk.encode()).digest())


class _Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args):
        if len(args) >= 2:
            print("   [web server] GET", self.path, "->", args[1])

    def log_error(self, fmt, *args):
        pass


def start_web_server(folder):
    os.makedirs(folder, exist_ok=True)
    handler = functools.partial(_Quiet, directory=folder)
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    return server.server_address[1]


def _key_usage(ca):
    return x509.KeyUsage(digital_signature=True, content_commitment=False, key_encipherment=False,
                         data_encipherment=False, key_agreement=False, key_cert_sign=ca, crl_sign=ca,
                         encipher_only=False, decipher_only=False)


# path_length: for a CA, how many CAs may stand below it (None: any number); for a leaf always None
def _make_cert(cn, public_key, issuer_name, issuer_public, signing_key, ca, days, dns_names=None, path_length=None):
    start = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(minutes=5)
    b = x509.CertificateBuilder()
    b = b.subject_name(x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, cn)]))
    b = b.issuer_name(issuer_name).public_key(public_key)
    b = b.serial_number(x509.random_serial_number())
    b = b.not_valid_before(start).not_valid_after(start + datetime.timedelta(days=days))
    b = b.add_extension(x509.BasicConstraints(ca=ca, path_length=path_length), critical=True)
    b = b.add_extension(_key_usage(ca), critical=True)
    b = b.add_extension(x509.SubjectKeyIdentifier.from_public_key(public_key), critical=False)
    b = b.add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(issuer_public), critical=False)
    if not ca:
        b = b.add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH]), critical=False)
    if dns_names:
        alt = []
        for d in dns_names:
            alt.append(x509.DNSName(d))
        b = b.add_extension(x509.SubjectAlternativeName(alt), critical=False)
    return b.sign(signing_key, hashes.SHA256())


def _dns_names(csr):
    try:
        san = csr.extensions.get_extension_for_class(x509.SubjectAlternativeName).value
    except x509.ExtensionNotFound:
        return []
    return san.get_values_for_type(x509.DNSName)


class Order:
    def __init__(self, domain, account_key):
        self.domain = domain
        self.account_key = account_key
        self.token = secrets.token_urlsafe(32)
        self.status = "pending"


class ToyCA:
    def __init__(self, dns):
        self.dns = dns
        self.root_key = ec.generate_private_key(ec.SECP256R1())
        root_name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "Toy ACME Root")])
        self.root = _make_cert("Toy ACME Root", self.root_key.public_key(), root_name,
                               self.root_key.public_key(), self.root_key, True, 3650)   # the root: no path length limit
        self.key = ec.generate_private_key(ec.SECP256R1())
        self.cert = _make_cert("Toy ACME CA R1", self.key.public_key(), self.root.subject,
                               self.root_key.public_key(), self.root_key, True, 1825,
                               path_length=0)                  # the issuing CA: only end certificates below it

    def new_order(self, domain, account_key):
        return Order(domain, account_key)

    def validate(self, order):
        if order.domain not in self.dns:
            order.status = "invalid"
            return "invalid: no web server answers for " + order.domain
        url = ("http://127.0.0.1:" + str(self.dns[order.domain]) +
               "/.well-known/acme-challenge/" + order.token)
        print("   [CA] downloads http://" + order.domain + "/.well-known/acme-challenge/" + order.token)
        expected = order.token + "." + thumbprint(order.account_key)
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        try:
            got = opener.open(url, timeout=5).read().decode().rstrip()
        except Exception as e:
            order.status = "invalid"
            return "invalid: " + str(e) + " (an invalid order stays invalid: ask for a new one)"
        if got != expected:
            order.status = "invalid"
            return "invalid: the file says " + repr(got)
        order.status = "valid"
        return "valid"

    def finalize(self, order, csr):
        if order.status != "valid":
            print("   [CA] refuses: the order is", order.status)
            return None
        if not csr.is_signature_valid:
            print("   [CA] refuses: the signature of the CSR is wrong")
            return None
        if _dns_names(csr) != [order.domain]:
            print("   [CA] refuses: the CSR asks for", _dns_names(csr), "not", [order.domain])
            return None
        return _make_cert(order.domain, csr.public_key(), self.cert.subject, self.key.public_key(),
                          self.key, False, 90, dns_names=[order.domain])
