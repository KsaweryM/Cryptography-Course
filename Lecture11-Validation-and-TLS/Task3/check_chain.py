# Task 3: write the checks 1 to 5 yourself and find the rule that each of six chains breaks.
# The library calls are described in README.md.
import datetime
from cryptography import x509
from cryptography.exceptions import InvalidSignature
from cryptography.x509.oid import ExtendedKeyUsageOID

now = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)   # the time now, in UTC
host = "bob.example"                                                       # the name Alice typed
files = ["case1.pem", "case2.pem", "case3.pem", "case4.pem", "case5.pem", "case6.pem"]

# Ready: the trust store, a single root: the Trusty Root CA
f = open("chains/root.pem", "rb")
root = x509.load_pem_x509_certificate(f.read())
f.close()


def signed_by(child, parent):
    """True if parent signed child, False if not."""
    # TODO 1a: verify_directly_issued_by with try/except
    return None


def name_matches(pattern, name):
    """True if the DNS name pattern from a certificate covers the name Alice typed."""
    # TODO 3a: equal names (ignore upper and lower case), or a wildcard "*.bob.example"
    #          that covers exactly one more label: "www.bob.example" yes, "bob.example" no, "a.b.bob.example" no
    return None


def show(value):
    if value is None:
        return "not done yet"
    if value:
        return "ok"
    return "FAIL"


print("%-10s %-12s %-12s %-12s %-12s %-12s %s" % ("", "1 signatures", "2 dates", "3 name", "4 CA", "5 server",
                                                  "verdict"))
for k in range(len(files)):
    # Ready: the chain the server sent, the leaf first: chain[0] is the leaf, chain[1] the certificate above it, ...
    f = open("chains/" + files[k], "rb")
    chain = x509.load_pem_x509_certificates(f.read())
    f.close()

    # TODO 1b: every chain[i] signed by chain[i + 1], and the last one signed by root
    signatures_ok = None

    # TODO 2: every certificate valid now
    dates_ok = None

    # TODO 3b: the DNS names in the SAN of the leaf, and does one of them match host?
    names = None
    name_ok = None

    # TODO 4: every certificate above the leaf has CA:TRUE in Basic Constraints
    issuers_are_cas = None

    # TODO 5: the leaf's Extended Key Usage contains serverAuth
    for_server = None

    # Ready: print the five results and the first check that fails
    results = [signatures_ok, dates_ok, name_ok, issuers_are_cas, for_server]
    verdict = "OK"
    for c in range(len(results)):
        if results[c] is None:
            verdict = "not done yet"
            break
        if not results[c]:
            verdict = "rejected by check %d" % (c + 1)
            break
    print("%-10s %-12s %-12s %-12s %-12s %-12s %s" % (files[k], show(signatures_ok), show(dates_ok), show(name_ok),
                                                      show(issuers_are_cas), show(for_server), verdict))
