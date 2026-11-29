# Task 6: which certificate fits?
# Four certificates from Trusty CA. Read their extensions and decide what each one may be used for.
# Follow the steps in README.md.
from cryptography import x509
from cryptography.x509.oid import ExtensionOID, ExtendedKeyUsageOID

# Ready: short names of extensions and of purposes (Extended Key Usage). In the bytes of a certificate
# each one is an OID, a number such as 2.5.29.15; these tables turn the OID into a short name.
EXT_NAMES = {
    ExtensionOID.SUBJECT_ALTERNATIVE_NAME: "subjectAltName",
    ExtensionOID.BASIC_CONSTRAINTS: "basicConstraints",
    ExtensionOID.KEY_USAGE: "keyUsage",
    ExtensionOID.EXTENDED_KEY_USAGE: "extendedKeyUsage",
    ExtensionOID.SUBJECT_KEY_IDENTIFIER: "subjectKeyIdentifier",
    ExtensionOID.AUTHORITY_KEY_IDENTIFIER: "authorityKeyIdentifier",
}
PURPOSE_NAMES = {
    ExtendedKeyUsageOID.SERVER_AUTH: "serverAuth",
    ExtendedKeyUsageOID.CLIENT_AUTH: "clientAuth",
    ExtendedKeyUsageOID.CODE_SIGNING: "codeSigning",
    ExtendedKeyUsageOID.EMAIL_PROTECTION: "emailProtection",
}

files = ["cert_A.pem", "cert_B.pem", "cert_C.pem", "cert_D.pem"]

for i in range(len(files)):
    # Ready (step 1): read one certificate from its PEM file; cert is a certificate object
    with open(files[i], "rb") as f:
        cert = x509.load_pem_x509_certificate(f.read())
    print("==", files[i], " subject:", cert.subject.rfc4514_string())

    # TODO step 2: the DNS names in the Subject Alternative Name, a list; [] if there is no SAN
    san_names = None

    # TODO step 3: is it a CA? ca from Basic Constraints (every certificate here has Basic Constraints)
    is_ca = None

    # TODO step 4: what may the key do? Two flags from Key Usage (every certificate here has Key Usage)
    digital_signature = None
    key_cert_sign = None

    # TODO step 5: the purposes from Extended Key Usage as a list of short names (PURPOSE_NAMES);
    #   [] if there is no Extended Key Usage
    purposes = None

    # TODO step 6: the short names (EXT_NAMES) of all critical extensions, as a list
    critical = None

    # Ready: print the results
    if san_names is None:
        print("   not done yet: step 2")
    elif len(san_names) == 0:
        print("   SAN:          none")
    else:
        print("   SAN:         ", san_names)
    if is_ca is None:
        print("   not done yet: step 3")
    else:
        print("   CA:          ", is_ca)
    if digital_signature is None or key_cert_sign is None:
        print("   not done yet: step 4")
    else:
        print("   key usage:    digital_signature", digital_signature, " key_cert_sign", key_cert_sign)
    if purposes is None:
        print("   not done yet: step 5")
    elif len(purposes) == 0:
        print("   ext. usage:   none")
    else:
        print("   ext. usage:  ", purposes)
    if critical is None:
        print("   not done yet: step 6")
    else:
        print("   critical:    ", critical)
