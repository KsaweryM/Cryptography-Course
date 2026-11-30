"""Ready part of Task 7: the OCSP responder of Trusty Issuing CA 1. You do not need to change this file.

The responder runs inside this program (no network): responder.ask(request) takes the bytes of an
OCSP request and returns the bytes of a signed OCSP response, as a real responder does over HTTP.
responder.attacker says what the attacker, who sits between Alice and the responder, does with the request:
    None        nothing: the request reaches the responder
    "blocks"    the attacker drops it: ask() raises ConnectionError
    "replays"   the attacker drops it and sends back an answer recorded on 5 November 2026, before Carol's
                certificate was revoked: "good", really signed by the CA, but valid only until 12 November
"""
import datetime
import os
import warnings
from cryptography.utils import CryptographyDeprecationWarning
warnings.filterwarnings("ignore", category=CryptographyDeprecationWarning)   # cryptography 42 and newer warn
#   about the old names of dates (not_valid_after, next_update, ...); this course keeps them for cryptography 41

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.x509 import ocsp

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = os.path.join(HERE, "files")


def _load_cert(filename):
    with open(os.path.join(FILES, filename), "rb") as f:
        return x509.load_pem_x509_certificate(f.read())


class Responder:
    """The OCSP responder of Trusty Issuing CA 1. Carol's certificate (serial 0x1002) is revoked."""

    def __init__(self):
        self.ca = _load_cert("issuing_ca.pem")
        with open(os.path.join(FILES, "issuing_ca.key"), "rb") as f:
            self.key = serialization.load_pem_private_key(f.read(), None)
        self.known = [_load_cert("bob.pem"), _load_cert("carol.pem")]
        self.revoked = {0x1002: datetime.datetime(2026, 11, 10, 9, 30)}
        self.attacker = None
        # the answer about Carol that the attacker recorded on 5 November 2026, before the revocation
        builder = ocsp.OCSPResponseBuilder()
        builder = builder.add_response(self.known[1], self.ca, hashes.SHA1(), ocsp.OCSPCertStatus.GOOD,
                                       datetime.datetime(2026, 11, 5, 9, 0), datetime.datetime(2026, 11, 12, 9, 0),
                                       None, None)
        builder = builder.responder_id(ocsp.OCSPResponderEncoding.HASH, self.ca)
        self.recorded = builder.sign(self.key, hashes.SHA256()).public_bytes(serialization.Encoding.DER)

    def ask(self, request_bytes):
        if self.attacker == "blocks":
            raise ConnectionError("no answer from the OCSP responder")
        if self.attacker == "replays":
            return self.recorded
        request = ocsp.load_der_ocsp_request(request_bytes)
        now = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None, microsecond=0)
        builder = ocsp.OCSPResponseBuilder()
        for i in range(len(self.known)):
            cert = self.known[i]
            if cert.serial_number != request.serial_number:
                continue
            if cert.serial_number in self.revoked:
                builder = builder.add_response(cert, self.ca, hashes.SHA1(), ocsp.OCSPCertStatus.REVOKED, now,
                                               now + datetime.timedelta(days=7), self.revoked[cert.serial_number],
                                               x509.ReasonFlags.key_compromise)
            else:
                builder = builder.add_response(cert, self.ca, hashes.SHA1(), ocsp.OCSPCertStatus.GOOD, now,
                                               now + datetime.timedelta(days=7), None, None)
            builder = builder.responder_id(ocsp.OCSPResponderEncoding.HASH, self.ca)
            response = builder.sign(self.key, hashes.SHA256())
            return response.public_bytes(serialization.Encoding.DER)
        return ocsp.OCSPResponseBuilder.build_unsuccessful(
            ocsp.OCSPResponseStatus.UNAUTHORIZED).public_bytes(serialization.Encoding.DER)
