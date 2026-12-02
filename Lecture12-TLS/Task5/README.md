# Task 5: strip the shop

![Alice's toy browser, the attacker on the path, and the shop. Alice types shop.localhost, so the browser starts with plain HTTP. The shop would answer go to https://, but the plain request reaches the attacker (strip_relay.py, port 8082). He talks HTTPS to the shop (port 8445) and plain HTTP to Alice, and changes every https:// into http://. Does Alice's password go over HTTPS or HTTP?](figure.svg)

The cat shop has HTTPS now. But Alice types `shop.localhost`, not `https://shop.localhost`, so her
browser starts with plain HTTP and the shop answers "go to https://". Alice is on a network the attacker
controls: he runs a router on the path, and Alice's plain HTTP reaches him. He never passes the redirect on:
he talks HTTPS to the shop himself and plain HTTP to Alice. This is **stripping HTTPS** (often called SSL
stripping; SSL is the old name of TLS). The defence is **HSTS**: the shop says over HTTPS "for one year, only
HTTPS", and the browser remembers it. After the login the shop gives the browser a **cookie**: the login
token that the browser keeps and sends with every next request, so that Alice stays logged in.

Strip HTTPS from a toy browser's connection; then add HSTS to the browser and run the same attack again.

## Steps

Open `toy_browser.py` next to this README. It is Alice's toy browser, and it does not know HSTS yet: you add
it in two functions, `remember_hsts` and `upgrade`. You fill in the `None`s; everything else is ready. Run
the file after every step. You need only Python 3, nothing to install, and no internet. On Windows, type
`python` instead of `python3`.

The other files of the folder are ready, and you do not need to read them:

- `shop.py`: the shop. `https://shop.localhost` on port 8445 (it plays port 443), with the header
  `Strict-Transport-Security: max-age=31536000` in every answer; `http://shop.localhost` on port 8002
  (it plays port 80) only redirects to `https://`.
- `strip_relay.py`: the attacker, on port 8082. He fetches the pages over HTTPS from the shop, sends
  them to Alice over plain HTTP with every `https://` changed into `http://`, removes the HSTS header and
  prints everything Alice sends.
- `ca.pem`, `shop_cert.pem`, `shop_key.pem`: the test CA and the shop's certificate, as in Task 2 (made by
  the same test CA). **`shop_key.pem` is a test key, published on GitHub.**

The names: `shop.localhost` is your own computer; the toy browser never asks a real DNS, it connects to
127.0.0.1.

**Step 1. The attack, before any code.** Open two terminals in this folder. In the first, start the shop:

```
python3 shop.py
```

```
[shop] https://shop.localhost on port 8445 (with HSTS), http:// on port 8002 (only redirects); user alice, made-up password cat123
```

In the second, the attacker:

```
python3 strip_relay.py
```

```
[attacker] waiting for Alice's plain HTTP on 127.0.0.1:8082
```

Leave both running. In a third terminal, run the toy browser on the attacker's network:

```
python3 toy_browser.py --attacker
```

The toy browser opens `http://shop.localhost/` (Alice typed no `https://`), follows the redirects, sends the
login form with the user `alice` and the made-up password `cat123`, and says at the end whether the password
went over HTTP or HTTPS. With `--attacker`, every **plain HTTP** connection goes to the attacker, as on his
network; HTTPS connections still go to the shop. It prints one line for every request: the method, the
address, how it went, and the answer's code (`200` here is the page, `301` and `303` mean "go to another
address"):

```
(on the attacker's network: plain HTTP goes to the attacker)
GET http://shop.localhost/ over HTTP (plain text) -> 200
POST http://shop.localhost/login over HTTP (plain text) -> 303
GET http://shop.localhost/account over HTTP (plain text) -> 200
Alice is logged in.
The password went over HTTP: anybody on the way could read it!
```

The attacker's window:

```
[attacker] GET http://shop.localhost/ (plain HTTP from Alice)
[attacker] removed the header Strict-Transport-Security
[attacker] changed https:// into http:// (1 times)
[attacker] POST http://shop.localhost/login (plain HTTP from Alice)
[attacker] Alice sent: user=alice&password=cat123
[attacker] removed the header Strict-Transport-Security
[attacker] GET http://shop.localhost/account (plain HTTP from Alice)
[attacker] Alice's cookie: session=35388836cd3701aa
[attacker] removed the header Strict-Transport-Security
```

**Answer:**
- The shop answers `http://` with a redirect to `https://` (`301`). Why did the browser never get it?
- What did the attacker get? Alice's browser checks certificates: why did it show no warning?

**Step 2. Did the shop say "only HTTPS": `sets_hsts`.** The browser calls `remember_hsts(url, headers)`
after every answer. `parts`, ready at its top, is the address cut into parts: `parts.scheme` is `"http"` or
`"https"`, `parts.hostname` is the name, e.g. `"shop.localhost"`. `headers` is a dictionary of the answer's
headers, their names in lower case. The browser must take the rule only from an answer that came over HTTPS:

```python
sets_hsts = parts.scheme == "https" and "strict-transport-security" in headers
```

A header that came over plain HTTP must be ignored: anybody on the way could have added it, or removed it.

Run the file at home, without `--attacker` (an honest network: plain HTTP goes to the shop):

```
python3 toy_browser.py
```

```
(at home: an honest network)
GET http://shop.localhost/ over HTTP (plain text) -> 301
GET https://shop.localhost/ over HTTPS (encrypted) -> 200
   (HSTS: not done yet: step 3)
POST https://shop.localhost/login over HTTPS (encrypted) -> 303
   (HSTS: not done yet: step 3)
GET https://shop.localhost/account over HTTPS (encrypted) -> 200
   (HSTS: not done yet: step 3)
Alice is logged in.
The password went over HTTPS (encrypted).
```

At home, the shop's redirect reaches the browser, and every answer over HTTPS has the HSTS header.

**Step 3. Remember the name: `new_names`.** The HSTS list of the browser is the file `hsts.txt`, one name per
line; the ready code reads it into the list `names`. Make the new list: the same, with the name added at its
end, but only if it is not there yet:

```python
new_names = names
if parts.hostname not in names:
    new_names = names + [parts.hostname]
```

The ready code saves the list when it changed, and prints a line. Run the file at home again:

```
(at home: an honest network)
GET http://shop.localhost/ over HTTP (plain text) -> 301
GET https://shop.localhost/ over HTTPS (encrypted) -> 200
   HSTS: remember that shop.localhost is HTTPS only
POST https://shop.localhost/login over HTTPS (encrypted) -> 303
GET https://shop.localhost/account over HTTPS (encrypted) -> 200
Alice is logged in.
The password went over HTTPS (encrypted).
```

Open `hsts.txt` in this folder: it holds `shop.localhost`. Only the first answer printed the line: for the
next two, the name was already in the list.

**Step 4. Is remembering enough?** Alice goes back to the attacker's network:

```
python3 toy_browser.py --attacker
```

**Answer:** The browser remembers that `shop.localhost` is HTTPS only. Where did the password go? Why?

**Step 5. Use the list: `on_list` and `new_url`.** The browser calls `upgrade(url)` before every request, and
sends the request to the address it returns. If the address is `http://` and its name is in the HSTS list,
the browser must not send anything over HTTP:

```python
on_list = parts.scheme == "http" and parts.hostname in load_hsts()
```

and it uses the same address with `https://` instead (`url[len("http://"):]` is the address without its
first 7 letters, `http://`):

```python
new_url = "https://" + url[len("http://"):]
```

The ready code prints a line and returns `new_url`.

**Step 6. The attack again.** Still on the attacker's network:

```
python3 toy_browser.py --attacker
```

What does the browser print now, and what does the attacker's window show?

To start again from an empty HSTS list: `python3 toy_browser.py --forget`.

**Step 7. Think.**
- Which visit of Alice is still not protected by HSTS?
- With HSTS, the attacker can still catch Alice's HTTPS connection to `shop.localhost`. What stops him then?

Stop the programs with Ctrl+C. If Ctrl+C does not stop a program on Windows, close its terminal window.

<details>
<summary>Check your answer</summary>

**Step 1.**

- The browser's first request went over plain HTTP, so it went to the attacker, not to the shop. The attacker
  fetched the page from the shop over HTTPS himself and sent it to Alice over HTTP, with `https://` changed
  into `http://`. The redirect never reached Alice: she got `200` and the page at once.
- The attacker got the password and the cookie (the login token): with the cookie he is logged in as alice.
  The browser never started TLS, so there was no certificate to check and nothing to warn about.

**Step 4.**

```
(on the attacker's network: plain HTTP goes to the attacker)
GET http://shop.localhost/ over HTTP (plain text) -> 200
POST http://shop.localhost/login over HTTP (plain text) -> 303
GET http://shop.localhost/account over HTTP (plain text) -> 200
Alice is logged in.
The password went over HTTP: anybody on the way could read it!
```

The password went to the attacker again. The browser has the rule in `hsts.txt`, but nothing uses it yet: it
still sends `http://` as typed. Remembering is only half of HSTS; step 5 is the other half.

**Step 6.**

```
(on the attacker's network: plain HTTP goes to the attacker)
   HSTS: shop.localhost is HTTPS only, so https://shop.localhost/ instead
GET https://shop.localhost/ over HTTPS (encrypted) -> 200
POST https://shop.localhost/login over HTTPS (encrypted) -> 303
GET https://shop.localhost/account over HTTPS (encrypted) -> 200
Alice is logged in.
The password went over HTTPS (encrypted).
```

and the attacker's window shows nothing new: the browser does not send a single plain HTTP request to this
name.

**Step 7.**

- The very first visit, before the browser has seen the header (the same weak moment as any trust on first
  use): if Alice is on the attacker's network then, the attacker removes the header, as in step 1, and the
  browser learns nothing. Real browsers have a built-in **preload list** of names that are HTTPS only from
  the start.
- The certificate. The attacker can catch the HTTPS connection, but he must then finish the handshake as
  `shop.localhost`, and he does not have the shop's private key: with his own certificate the browser
  refuses, as `careless_app.py` with `CHECK = True` in Task 4.

</details>

## Run

```
python3 shop.py
python3 strip_relay.py
python3 toy_browser.py --attacker
python3 toy_browser.py
```

About 8 minutes. Python 3.8 or newer, only the standard library. Works offline; everything listens on
127.0.0.1 only.
