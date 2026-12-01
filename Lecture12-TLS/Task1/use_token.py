# use_token.py: the attacker asks for alice's orders with the token he saw. For Task 1 of Lecture 12.
#
#   python3 use_token.py <the token>       e.g. python3 use_token.py 3f9a0c1d2b4e5f60
#
# Sends one request to the API server (127.0.0.1:8000) with only the token, no user name and no
# password, and prints the answer. Only the standard library.
#
# You do not need to read this file.

import sys
import urllib.error
import urllib.request

if len(sys.argv) != 2:
    print("usage: python3 use_token.py <the token>")
    sys.exit(1)
request = urllib.request.Request("http://127.0.0.1:8000/orders", headers={"Authorization": "Bearer " + sys.argv[1]})
try:
    with urllib.request.urlopen(request) as answer:
        print(answer.read().decode())
except urllib.error.HTTPError as error:
    print(error.code, error.read().decode())
