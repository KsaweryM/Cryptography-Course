# Task 9: is this validity allowed? Check certificates against the CA/Browser Forum limits.
# certs/ holds 8 certificates: coventry.pem and python-org.pem are real (saved on 15 November 2026),
#   the other six were made for this task (some are dated in the future).
# Steps are in README.md. You fill in the None's; everything else is ready.
import warnings
warnings.filterwarnings("ignore")     # newer versions of cryptography warn about old names of dates; the results are the same
import datetime
from cryptography import x509
from cert_ready import validity_days


def max_days(issued):
    # TODO step 2: the longest validity (in days) allowed for a certificate issued on `issued`,
    #   from the table in README.md, the newest date first; None before 1 March 2018
    return None


files = ["coventry.pem", "python-org.pem", "shop-2019.pem", "shop-2021.pem",
         "api-2026.pem", "blog-2026.pem", "mail-2027.pem", "vpn-2029.pem"]

# Ready: a first test of max_days (it should say 200)
test = max_days(datetime.datetime(2026, 4, 1))
if test is None:
    print("not done yet: step 2")
else:
    print("limit for a certificate issued on 1 April 2026:", test)

for i in range(len(files)):
    # Ready (step 1): load the certificate and count its days as the Baseline Requirements do
    with open("certs/" + files[i], "rb") as f:
        cert = x509.load_pem_x509_certificate(f.read())
    days = validity_days(cert)

    # TODO step 3: the limit on the day the certificate was issued, and is days allowed?
    limit = None
    allowed = None

    # Ready: print the result
    if limit is None or allowed is None:
        print("%-15s not done yet: step 3" % files[i])
    else:
        if allowed:
            verdict = "OK"
        else:
            verdict = "TOO LONG"
        print("%-15s %s %4d days, limit %3d : %s" % (files[i], cert.not_valid_before.date(), days, limit, verdict))
