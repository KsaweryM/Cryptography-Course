# A ready helper for Task 9. Treat this file as a black box.
# Everything else about certificates you do yourself with the library `cryptography`.
#
#   validity_days(cert)   how many days the certificate is valid, counted as the Baseline Requirements
#                         do: from notBefore to notAfter, both ends count (so one second is added),
#                         and every started day counts as a whole day

import warnings
from cryptography.utils import CryptographyDeprecationWarning
warnings.filterwarnings("ignore", category=CryptographyDeprecationWarning)   # cryptography 42 and newer warn
#   about the old names of dates (not_valid_after, next_update, ...); this course keeps them for cryptography 41


def validity_days(cert):
    seconds = int((cert.not_valid_after - cert.not_valid_before).total_seconds()) + 1
    days = seconds // 86400
    if seconds % 86400 != 0:
        days = days + 1
    return days
