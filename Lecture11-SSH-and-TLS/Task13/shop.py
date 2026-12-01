# shop.py: the shop of Task 13 of Lecture 11: HTTPS with HSTS, and a plain HTTP port that only redirects.
#
#   python3 shop.py      https://shop.localhost on 127.0.0.1:8445 (plays port 443)
#                        http://shop.localhost  on 127.0.0.1:8002 (plays port 80): always 301 to https://
#
# Every HTTPS answer carries the header Strict-Transport-Security (HSTS): "for one year, talk to
# shop.localhost only over HTTPS".
# Its certificate (shop_cert.pem, for the names localhost and shop.localhost) is signed by
# "Lecture 11 Test CA" (ca.pem). Your browser does not know this CA, so it shows a warning.
# shop_key.pem is a TEST KEY, published on GitHub: never use it for a real website.
#
# Log in as alice with the made-up password cat123 (never type a real password here). After the login
# the shop gives the browser a cookie; with this cookie the browser stays logged in.
# Only the standard library. Stop it with Ctrl+C.
#
# You do not need to read this file.

import os
import secrets
import sys
import ssl
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = 8445
HTTP_PORT = 8002
HSTS = "max-age=31536000"
USER = "alice"
PASSWORD = "cat123"
sessions = {}        # cookie value -> user name

PAGE = """<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>Cat Shop</title>
<style>body{{font-family:sans-serif;max-width:32em;margin:3em auto}} input{{margin:.3em 0}}</style></head>
<body><h1>Cat Shop</h1>{body}</body></html>
"""

LOGIN = """<p>Please log in.</p>
<form method="post" action="https://shop.localhost/login">
<label>User <input name="user" value="alice"></label><br>
<label>Password <input name="password" type="password"></label><br>
<button>Log in</button></form>
<p><small>Made-up password: cat123. Never type a real password here.</small></p>"""

ACCOUNT = """<p>Hello, {user}! You are logged in.</p>
<p>Your basket: 1 cat bed, 2 cans of tuna.</p>
<p><a href="/logout">Log out</a></p>"""


class Shop(BaseHTTPRequestHandler):
    def send_page(self, code, body, extra_headers):
        data = PAGE.format(body=body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Strict-Transport-Security", HSTS)
        for i in range(len(extra_headers)):
            self.send_header(extra_headers[i][0], extra_headers[i][1])
        self.end_headers()
        self.wfile.write(data)

    def redirect(self, where, extra_headers):
        self.send_response(303)
        self.send_header("Location", where)
        self.send_header("Content-Length", "0")
        self.send_header("Strict-Transport-Security", HSTS)
        for i in range(len(extra_headers)):
            self.send_header(extra_headers[i][0], extra_headers[i][1])
        self.end_headers()

    def logged_in_user(self):
        cookies = self.headers.get("Cookie", "").split(";")
        for i in range(len(cookies)):
            part = cookies[i].strip()
            if part.startswith("session=") and part[8:] in sessions:
                return sessions[part[8:]]
        return None

    def do_GET(self):
        if self.path == "/":
            if self.logged_in_user() is not None:
                self.redirect("/account", [])
            else:
                self.send_page(200, LOGIN, [])
        elif self.path == "/account":
            user = self.logged_in_user()
            if user is None:
                self.redirect("/", [])
            else:
                self.send_page(200, ACCOUNT.format(user=user), [])
        elif self.path == "/logout":
            self.redirect("/", [("Set-Cookie", "session=; Max-Age=0")])
        else:
            self.send_page(404, "<p>No such page.</p>", [])

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        form = urllib.parse.parse_qs(self.rfile.read(length).decode())
        user = form.get("user", [""])[0]
        password = form.get("password", [""])[0]
        if self.path == "/login" and user == USER and password == PASSWORD:
            cookie = secrets.token_hex(8)
            sessions[cookie] = user
            print("[shop] " + user + " logged in, cookie session=" + cookie)
            self.redirect("/account", [("Set-Cookie", "session=" + cookie + "; Secure; HttpOnly")])
        else:
            self.send_page(200, "<p><b>Wrong user or password.</b></p>" + LOGIN, [])

    def log_message(self, fmt, *args):
        print("[shop] " + self.command + " " + self.path)


class RedirectToHTTPS(BaseHTTPRequestHandler):
    # the plain HTTP port: whatever you ask for, go to the same page over HTTPS
    def do_GET(self):
        self.send_response(301)
        self.send_header("Location", "https://shop.localhost" + self.path)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_POST(self):
        self.do_GET()

    def log_message(self, fmt, *args):
        print("[shop] plain HTTP: " + self.command + " " + self.path + " -> 301 to https://shop.localhost" + self.path)


def remember_name(tls_socket, name, context):
    # SNI: the name the client asked for, sent in clear text at the start of the handshake
    tls_socket.asked_name = name


class TLSServer(ThreadingHTTPServer):
    # every connection gets its TLS handshake in its own thread
    def finish_request(self, request, client_address):
        tls = self.context.wrap_socket(request, server_side=True)
        print("[shop] TLS: " + tls.version() + ", " + tls.cipher()[0] + ", the client asked for the name "
              + str(getattr(tls, "asked_name", None)))
        ThreadingHTTPServer.finish_request(self, tls, client_address)

    def handle_error(self, request, client_address):
        print("[shop] a connection failed (for example, the browser did not trust the certificate)")


def main():
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    here = os.path.dirname(os.path.abspath(__file__))
    context.load_cert_chain(os.path.join(here, "shop_cert.pem"), os.path.join(here, "shop_key.pem"))
    context.sni_callback = remember_name
    try:
        server = TLSServer(("127.0.0.1", PORT), Shop)
    except OSError:
        print("port " + str(PORT) + " is busy: stop the server of the previous task (Ctrl+C), then try again")
        sys.exit(1)
    server.context = context
    try:
        plain = ThreadingHTTPServer(("127.0.0.1", HTTP_PORT), RedirectToHTTPS)
    except OSError:
        print("port " + str(HTTP_PORT) + " is busy: stop the server of the previous task (Ctrl+C), then try again")
        sys.exit(1)
    threading.Thread(target=plain.serve_forever, kwargs={"poll_interval": 0.5}, daemon=True).start()
    print("[shop] https://shop.localhost on port " + str(PORT) + " (with HSTS), http:// on port "
          + str(HTTP_PORT) + " (only redirects); user alice, made-up password cat123")
    try:
        server.serve_forever(poll_interval=0.5)
    except KeyboardInterrupt:
        print("[shop] stopped")


main()
