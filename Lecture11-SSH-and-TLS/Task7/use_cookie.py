# use_cookie.py: Eve opens Alice's account with the cookie she saw. For Task 7 of Lecture 11.
#
#   python3 use_cookie.py <the cookie value>       e.g. python3 use_cookie.py 3f9a0c1d2b4e5f60
#
# Sends one request to the shop (127.0.0.1:8000) with the header "Cookie: session=<value>", without
# any user name or password, and prints the text of the page it gets back.
# Only the standard library.
#
# You do not need to read this file.

import re
import sys
import urllib.request

if len(sys.argv) != 2:
    print("usage: python3 use_cookie.py <the cookie value>")
    sys.exit(1)
request = urllib.request.Request("http://127.0.0.1:8000/account",
                                 headers={"Cookie": "session=" + sys.argv[1]})
with urllib.request.urlopen(request) as answer:
    page = answer.read().decode()
# the page without the HTML tags, one line per paragraph
text = re.sub(r"<head>.*?</head>", "", page, flags=re.S)
text = re.sub(r"</p>|</h1>", "\n", text)
text = re.sub(r"<[^>]+>", "", text)
lines = text.splitlines()
for i in range(len(lines)):
    if lines[i].strip() != "":
        print(lines[i].strip())
