# Task 5: strip the shop. Lecture 12.
#
#   python3 toy_browser.py              Alice at home: the network is honest
#   python3 toy_browser.py --attacker   Alice on the attacker's network: every plain HTTP connection goes to him
#   python3 toy_browser.py --forget     forget the HSTS list (hsts.txt)
#
# A toy browser. Alice types shop.localhost (without https://), the browser follows the redirects and
# logs in with the made-up password cat123. It prints every request and says whether the password
# went over HTTP or HTTPS.
# The toy network: shop.localhost is this computer; port 8002 plays port 80 (http), port 8445 plays
# port 443 (https), and the attacker listens on port 8082.
# HSTS is missing: fill in TODO 1 and TODO 2. The steps are in README.md.

import os
import socket
import ssl
import sys
import urllib.parse

HTTP_PORT = 8002
HTTPS_PORT = 8445
ATTACKER_PORT = 8082
HERE = os.path.dirname(os.path.abspath(__file__))
HSTS_FILE = os.path.join(HERE, "hsts.txt")

attacker = "--attacker" in sys.argv
if "--forget" in sys.argv:
    if os.path.exists(HSTS_FILE):
        os.remove(HSTS_FILE)
    print("the HSTS list is empty now")
    sys.exit()


def load_hsts():
    # the names this browser talks to only over HTTPS, one per line in hsts.txt
    names = []
    if os.path.exists(HSTS_FILE):
        with open(HSTS_FILE) as f:
            lines = f.read().splitlines()
        for i in range(len(lines)):
            if lines[i].strip() != "":
                names.append(lines[i].strip())
    return names


def save_hsts(names):
    with open(HSTS_FILE, "w") as f:
        for i in range(len(names)):
            f.write(names[i] + "\n")


def remember_hsts(url, headers):
    # called after every answer. url: the address we asked; headers: the answer's headers, names in
    # lower case, e.g. headers["strict-transport-security"] == "max-age=31536000"
    parts = urllib.parse.urlsplit(url)
    # -----------------------------------------------------------------------------------------------
    # TODO 1: if the answer came over HTTPS and has the header "strict-transport-security", remember the
    #   name (parts.hostname) in the HSTS list (load_hsts(), save_hsts()), once, and print
    #   "   HSTS: remember that <name> is HTTPS only".
    #   (A header that came over plain HTTP must be ignored: anybody on the way could have added it.)
    if parts.scheme == "https" and "strict-transport-security" in headers:
        print("   (the answer has an HSTS header, but this browser ignores it: not done yet: TODO 1)")
    # -----------------------------------------------------------------------------------------------
    return


def upgrade(url):
    # called before every request: returns the address to really use
    parts = urllib.parse.urlsplit(url)
    # -----------------------------------------------------------------------------------------------
    # TODO 2: if the address is http:// and its name is in the HSTS list, do not send anything over HTTP:
    #   return the same address with https:// instead, and print
    #   "   HSTS: <name> is HTTPS only, so <new address> instead".
    # -----------------------------------------------------------------------------------------------
    return url


def fetch(method, url, body):
    # one HTTP request; returns (status, headers, page). Ready: you do not need to change it.
    parts = urllib.parse.urlsplit(url)
    path = parts.path
    if path == "":
        path = "/"
    if parts.scheme == "https":
        sock = socket.create_connection(("127.0.0.1", HTTPS_PORT))
        context = ssl.create_default_context(cafile=os.path.join(HERE, "ca.pem"))
        sock = context.wrap_socket(sock, server_hostname=parts.hostname)
        how = "HTTPS (encrypted)"
    else:
        if attacker:
            sock = socket.create_connection(("127.0.0.1", ATTACKER_PORT))
        else:
            sock = socket.create_connection(("127.0.0.1", HTTP_PORT))
        how = "HTTP (plain text)"
    request = method + " " + path + " HTTP/1.0\r\nHost: " + parts.hostname + "\r\n"
    if cookie != "":
        request = request + "Cookie: " + cookie + "\r\n"
    if body != "":
        request = request + "Content-Type: application/x-www-form-urlencoded\r\n"
        request = request + "Content-Length: " + str(len(body)) + "\r\n"
    request = request + "\r\n" + body
    sock.sendall(request.encode())
    answer = bytearray()
    while True:
        data = sock.recv(4096)
        if not data:
            break
        answer += data
    sock.close()
    head, page = bytes(answer).split(b"\r\n\r\n", 1)
    lines = head.decode().split("\r\n")
    status = int(lines[0].split()[1])
    headers = {}
    for i in range(1, len(lines)):
        name, value = lines[i].split(":", 1)
        headers[name.strip().lower()] = value.strip()
    print(method + " " + url + " over " + how + " -> " + str(status))
    return status, headers, page.decode()


def form_action(page):
    # the address in <form ... action="..."> of the page
    start = page.find('action="')
    if start < 0:
        return None
    start = start + len('action="')
    return page[start:page.find('"', start)]


cookie = ""
url = "http://shop.localhost/"       # Alice typed shop.localhost: a browser starts with http://
if attacker:
    print("(on the attacker's network: plain HTTP goes to the attacker)")
else:
    print("(at home: an honest network)")

# open the page, following the redirects
for step in range(5):
    url = upgrade(url)
    status, headers, page = fetch("GET", url, "")
    remember_hsts(url, headers)
    if 300 <= status < 400:
        url = urllib.parse.urljoin(url, headers["location"])
        continue
    break

# log in: send the form
action = urllib.parse.urljoin(url, form_action(page))
url = upgrade(action)
password_url = url
status, headers, page = fetch("POST", url, "user=alice&password=cat123")
remember_hsts(url, headers)
if "set-cookie" in headers:
    cookie = headers["set-cookie"].split(";")[0]
if 300 <= status < 400:
    url = upgrade(urllib.parse.urljoin(url, headers["location"]))
    status, headers, page = fetch("GET", url, "")
    remember_hsts(url, headers)

if "Hello, alice" in page:
    print("Alice is logged in.")
if password_url.startswith("https://"):
    print("The password went over HTTPS (encrypted).")
else:
    print("The password went over HTTP: anybody on the way could read it!")
