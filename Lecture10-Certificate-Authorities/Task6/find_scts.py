# Task 6: find the Signed Certificate Timestamps (SCTs) in real certificates.
#   coventry.pem    the certificate of www.coventry.ac.uk, saved on 15 November 2026
#   python-org.pem  the certificate of www.python.org, saved on 15 November 2026
#   my-shop.pem     a certificate made with x509.CertificateBuilder, never sent to a log
# The library calls are described in README.md.
from cryptography import x509
from ct_logs import LOGS, sct_time

files = ["coventry.pem", "python-org.pem", "my-shop.pem"]

for i in range(len(files)):
    # Ready: load the certificate and print its names and its notBefore
    f = open(files[i], "rb")
    cert = x509.load_pem_x509_certificate(f.read())
    f.close()
    print(files[i], ":", cert.subject.rfc4514_string(), "issued by", cert.issuer.rfc4514_string())
    print("  valid from:", cert.not_valid_before, "UTC")

    # TODO 1: the SCTs of this certificate (the value of its SCT extension); an empty list [] if it has none
    scts = None

    if scts is None:
        print("  not done yet: TODO 1 (TODO 2 and TODO 3 need the SCTs)")
    else:
        print("  SCTs:", len(scts))

        for k in range(len(scts)):
            # TODO 2: the name of the log of SCT k, and the time of SCT k
            log_name = None
            time = None

            if log_name is None or time is None:
                print("    not done yet: TODO 2")
            else:
                print("   ", log_name, "at", time, "UTC")

        for k in range(len(scts)):
            # TODO 3: how many minutes lie between notBefore of the certificate and the time of SCT k
            minutes = None

            if minutes is None:
                print("    not done yet: TODO 3")
            else:
                print("    SCT", k + 1, "came", round(minutes, 1), "minutes after notBefore")

    # TODO 4: how many days the certificate is valid (from notBefore to notAfter)
    days = None

    if days is None:
        print("  not done yet: TODO 4")
    else:
        print("  valid for", round(days), "days")
    print()
