# make_tls_tasks.py: the data of Tasks 10, 11 and 12 of Lecture 11, taken from RFC 8448, section 3
# ("Simple 1-RTT Handshake"). Download the RFC text first:
#   curl -o rfc8448.txt https://www.rfc-editor.org/rfc/rfc8448.txt
#   python3 parse8448.py rfc8448.txt        (writes rfc8448_s3.json: every value of section 3)
#   python3 make_tls_tasks.py               (writes rfc8448.json into Task10, Task11, Task12)
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(HERE, "rfc8448_s3.json")))
def g(step, field, n=0):
    hits = [h for s, f, h in d if step in s and f == field]
    return hits[n]
out = {
  "about": "RFC 8448, section 3: a real TLS 1.3 handshake (X25519, TLS_AES_128_GCM_SHA256, an RSA certificate "
           "for the name 'rsa'), with all its secrets. 'rfc_...' values are what the RFC says you should get.",
  "client_private": g("client: create", "private key"),
  "client_public": g("client: create", "public key"),
  "server_public": g("server: create", "public key"),
  "ClientHello": g("construct a ClientHello", "ClientHello"),
  "ServerHello": g("construct a ServerHello", "ServerHello"),
  "EncryptedExtensions": g("EncryptedExtensions", "EncryptedExtensions"),
  "Certificate": g("construct a Certificate ", "Certificate"),
  "CertificateVerify": g("CertificateVerify", "CertificateVerify"),
  "server_Finished": g("server: construct a Finished", "Finished"),
  "rfc_shared_secret": g('extract secret "handshake"', "IKM"),
  "rfc_handshake_secret": g('extract secret "handshake"', "secret"),
  "rfc_server_hs_traffic": g('derive secret "tls13 s hs traffic"', "expanded"),
  "rfc_server_hs_key": g("derive write traffic keys for handshake data", "key expanded"),
  "rfc_server_hs_iv": g("derive write traffic keys for handshake data", "iv expanded"),
  "server_finished_key": g("server: calculate finished", "expanded"),
  "server_hs_key": g("derive write traffic keys for handshake data", "key expanded"),
  "server_hs_iv": g("derive write traffic keys for handshake data", "iv expanded"),
  "server_handshake_record": g("server: send handshake record", "complete record", 1),
  "server_app_key": g("server: derive write traffic keys for application data", "key expanded"),
  "server_app_iv": g("server: derive write traffic keys for application data", "iv expanded"),
  "server_app_record_1": [h for s, f, h in d if s.startswith("server: send application_data") and f == "complete record"][0],
}
for t in ["Task10", "Task11", "Task12"]:
    with open(os.path.join(HERE, "..", t, "rfc8448.json"), "w") as f:
        json.dump(out, f, indent=2); f.write("\n")
print("written rfc8448.json into Task10, Task11, Task12")
