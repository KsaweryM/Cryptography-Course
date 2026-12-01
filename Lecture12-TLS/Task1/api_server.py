# api_server.py: the shop's API server, over plain HTTP without encryption. For Task 1 of Lecture 12.
#
#   python3 api_server.py          listens on 127.0.0.1:8000
#
# The shop's phone app talks to this server: POST /login with the user and the password gives a token;
# GET /orders with the token gives the user's orders. Made-up user alice, made-up password cat123.
# Only the standard library. Stop it with Ctrl+C.
#
# You do not need to read this file.

import json
import secrets
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = 8000
USER = "alice"
PASSWORD = "cat123"
tokens = {}          # token -> user name
ORDERS = {"alice": ["1001  1 cat bed  39.90", "1004  2 cans of tuna  5.80"]}


class Api(BaseHTTPRequestHandler):
    def answer(self, code, obj):
        data = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        try:
            form = json.loads(self.rfile.read(length).decode())
        except ValueError:
            form = {}
        if self.path == "/login" and form.get("user") == USER and form.get("password") == PASSWORD:
            token = secrets.token_hex(8)
            tokens[token] = USER
            print("[api] " + USER + " logged in, token " + token)
            self.answer(200, {"token": token})
        else:
            self.answer(401, {"error": "wrong user or password"})

    def do_GET(self):
        token = self.headers.get("Authorization", "").replace("Bearer ", "")
        if self.path == "/orders" and token in tokens:
            self.answer(200, {"user": tokens[token], "orders": ORDERS[tokens[token]]})
        else:
            self.answer(401, {"error": "log in first"})

    def log_message(self, fmt, *args):
        print("[api] " + self.command + " " + self.path)


def main():
    try:
        server = ThreadingHTTPServer(("127.0.0.1", PORT), Api)
    except OSError:
        print("port " + str(PORT) + " is busy: stop the server of the previous task (Ctrl+C), then try again")
        sys.exit(1)
    print("[api] http://127.0.0.1:" + str(PORT) + " (no encryption); user alice, made-up password cat123")
    try:
        server.serve_forever(poll_interval=0.5)
    except KeyboardInterrupt:
        print("[api] stopped")


main()
