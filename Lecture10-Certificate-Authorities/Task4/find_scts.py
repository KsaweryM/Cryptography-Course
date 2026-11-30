# Task 4: find the Signed Certificate Timestamps (SCTs) in real certificates.
#   coventry.pem    the certificate of www.coventry.ac.uk, saved on 15 November 2026
#   python-org.pem  the certificate of www.python.org, saved on 15 November 2026
#   my-shop.pem     a certificate made with x509.CertificateBuilder, never sent to a log
# Steps are in README.md. You fill in the None's; everything else is ready.
from cryptography import x509
from ct_logs import LOGS, sct_time

files = ["coventry.pem", "python-org.pem", "my-shop.pem"]

for i in range(len(files)):
    # Ready (step 2): load the certificate, print its names, how many days it is valid and its notBefore
    f = open(files[i], "rb")
    cert = x509.load_pem_x509_certificate(f.read())
    f.close()
    days = (cert.not_valid_after - cert.not_valid_before).total_seconds() / 86400
    print(files[i], ":", cert.subject.rfc4514_string(), "issued by", cert.issuer.rfc4514_string())
    print("  valid for", round(days), "days")
    print("  notBefore", cert.not_valid_before, "UTC")

    # TODO step 3: the SCTs of this certificate; an empty list [] if it has none
    scts = None

    if scts is None:
        print("  not done yet: step 3")
    else:
        print("  SCTs:", len(scts))
        for k in range(len(scts)):
            # TODO step 4: the name of the log that signed SCT k
            log_name = None

            if log_name is None:
                print("    not done yet: step 4")
            else:
                print("   ", log_name, "at", sct_time(scts[k]), "UTC")
    print()
