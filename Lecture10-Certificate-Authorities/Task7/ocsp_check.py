# Task 7: ask the CA's OCSP responder about two certificates, then decide like a browser,
# with soft-fail and with hard-fail. Steps are in README.md. You fill in the None's; everything else is ready.
import datetime
from cryptography import x509
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509 import ocsp
from cryptography.x509.oid import NameOID

from responder import Responder

now = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)   # the time now, in UTC
responder = Responder()                    # Ready: the OCSP responder of Trusty Issuing CA 1

# Ready: the CA that issued the certificates and signs the answers
f = open("files/issuing_ca.pem", "rb")
ca = x509.load_pem_x509_certificate(f.read())
f.close()

# (the certificate, what the attacker does with the request: None, "blocks" or "replays")
cases = [("bob.pem", None), ("carol.pem", None), ("carol.pem", "blocks"), ("carol.pem", "replays")]
notes = {None: "", "blocks": "attacker blocks OCSP", "replays": "attacker replays an old answer"}

for k in range(len(cases)):
    f = open("files/" + cases[k][0], "rb")
    cert = x509.load_pem_x509_certificate(f.read())
    f.close()
    responder.attacker = cases[k][1]

    # Step 1: the OCSP request about cert, as DER bytes
    request_bytes = None

    # Ready: send the request and read the answer; response is None when no answer comes back
    response = None
    if request_bytes is not None:
        try:
            response = ocsp.load_der_ocsp_response(responder.ask(request_bytes))
        except ConnectionError:
            response = None

    # Step 2: (only if response is not None) did the CA sign the answer? True or False
    signature_ok = None

    # Step 3: (only if response is not None) is the answer still fresh: now before its Next Update?
    fresh = None

    # Step 4: status: "no answer" if there is no response, "bad signature" if the CA did not sign it,
    #         "too old" if it is not fresh; otherwise what the answer says: "GOOD", "REVOKED" or "UNKNOWN"
    status = None

    # Step 5: the decision of a browser with soft-fail and with hard-fail: "accept" or "reject"
    soft = None
    hard = None

    # Ready: print the result
    label = "%-14s %-31s" % (cert.subject.get_attributes_for_oid(NameOID.COMMON_NAME)[0].value, notes[cases[k][1]])
    if request_bytes is None:
        print(label, "not done yet: step 1")
    elif status is None:
        print(label, "not done yet: steps 2 to 4")
    elif soft is None or hard is None:
        print(label, "answer: %-13s not done yet: step 5" % status)
    else:
        print(label, "answer: %-13s soft-fail: %-6s  hard-fail: %s" % (status, soft, hard))
