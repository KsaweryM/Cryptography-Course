# app.py: the shop's phone app, here as a small program. For Task 1 of Lecture 12.
#
#   python3 app.py <port>          e.g. python3 app.py 8080 (through the attacker)
#
# Logs in as alice with the made-up password cat123, gets a token, and asks for alice's orders with it.
# Plain HTTP, without encryption. Only the standard library.
#
# You do not need to read this file.

import json
import sys
import urllib.request

if len(sys.argv) != 2:
    print("usage: python3 app.py <port>")
    sys.exit(1)
base = "http://127.0.0.1:" + sys.argv[1]
login = json.dumps({"user": "alice", "password": "cat123"}).encode()
request = urllib.request.Request(base + "/login", data=login, headers={"Content-Type": "application/json"})
with urllib.request.urlopen(request) as answer:
    token = json.loads(answer.read().decode())["token"]
print("logged in; the server gave the token " + token)
request = urllib.request.Request(base + "/orders", headers={"Authorization": "Bearer " + token})
with urllib.request.urlopen(request) as answer:
    orders = json.loads(answer.read().decode())["orders"]
print("alice's orders:")
for i in range(len(orders)):
    print("  " + orders[i])
