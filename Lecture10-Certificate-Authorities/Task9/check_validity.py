# Task 9: is this validity allowed? Check certificates against the CA/Browser Forum limits.
# certs/ holds 8 certificates: coventry.pem and python-org.pem are real (saved on 15 November 2026),
#   the other six were made for this task (some are dated in the future).
# The library calls are described in README.md.
import datetime
from cryptography import x509
from cert_ready import validity_days


def max_days(issued):
    # TODO 1: the longest validity (in days) allowed for a certificate issued on `issued`,
    #   from the table in README.md; None before 1 March 2018 (all dates in UTC, without a time zone)
    return None


files = ["coventry.pem", "python-org.pem", "shop-2019.pem", "shop-2021.pem",
         "api-2026.pem", "blog-2026.pem", "mail-2027.pem", "vpn-2029.pem"]

# Ready: a first test of max_days (it should say 200)
test = max_days(datetime.datetime(2026, 4, 1))
if test is None:
    print("not done yet: TODO 1")
else:
    print("limit for a certificate issued on 1 April 2026:", test)

for i in range(len(files)):
    f = open("certs/" + files[i], "rb")
    cert = x509.load_pem_x509_certificate(f.read())
    f.close()
    days = validity_days(cert)    # ready: counted as the Baseline Requirements do

    # TODO 2: the limit on the day the certificate was issued, and is days allowed?
    limit = None
    allowed = None

    # Ready: print the result
    if limit is None or allowed is None:
        print("%-15s not done yet: TODO 2" % files[i])
    else:
        if allowed:
            verdict = "OK"
        else:
            verdict = "TOO LONG"
        print("%-15s %s %4d days, limit %3d : %s" % (files[i], cert.not_valid_before.date(), days, limit, verdict))
