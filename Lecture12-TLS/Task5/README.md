# Task 5: strip the shop

![Alice's toy browser, the attacker on the path, and the shop. Alice types shop.localhost, so the browser starts with plain HTTP. The shop would answer go to https://, but the plain request reaches the attacker (strip_relay.py, port 8082). He talks HTTPS to the shop (port 8445) and plain HTTP to Alice, and changes every https:// into http://. Does Alice's password go over HTTPS or HTTP?](figure.svg)

The cat shop has HTTPS now. But Alice types `shop.localhost`, not `https://shop.localhost`, so her
browser starts with plain HTTP and the shop answers "go to https://". Alice is on a network the attacker
controls: he runs a router on the path, and Alice's plain HTTP reaches him. He never passes the redirect on: he talks HTTPS to the shop himself
and plain HTTP to Alice. This is **stripping HTTPS** (often called SSL stripping; SSL is the old name of TLS). The defence is
**HSTS**: the shop says over HTTPS "for one year, only HTTPS", and the browser remembers it. After the
login the shop gives the browser a **cookie**: the login token that the browser keeps and sends with every
next request, so that Alice stays logged in.

## Goal

Strip HTTPS from a toy browser's connection; then add HSTS to the browser and run the same attack again.

## Ready for you

- `shop.py`: the shop. `https://shop.localhost` on port 8445 (it plays port 443), with the header
  `Strict-Transport-Security: max-age=31536000` in every answer; `http://shop.localhost` on port 8002
  (it plays port 80) only redirects to `https://`.
- `strip_relay.py`: the attacker, on port 8082. He fetches the pages over HTTPS from the shop, sends
  them to Alice over HTTP with every `https://` changed into `http://`, removes the HSTS header and prints
  everything Alice sends.
- `toy_browser.py`: Alice's toy browser, the starter file. It opens `http://shop.localhost/`, follows the
  redirects, logs in as `alice` with the made-up password `cat123`, and says whether the password went
  over HTTP or HTTPS. With `--attacker` it is on the attacker's network: every **plain HTTP** connection goes to the
  attacker. It does not know HSTS yet: you add it in two functions.
- `ca.pem`, `shop_cert.pem`, `shop_key.pem`: the test CA and the shop's certificate, as in Task 2 (made by the same test CA).
  **`shop_key.pem` is a test key, published on GitHub.**

The names: `shop.localhost` is your own computer; the toy browser never asks a real DNS, it connects to
127.0.0.1.

## Steps

Two terminals in this folder: `python3 shop.py` and `python3 strip_relay.py`. A third one for the
browser. On Windows, type `python` instead of `python3`.

1. **The attack, before any code.** On the attacker's network:

   ```
   python3 toy_browser.py --attacker
   ```

   Read what the browser prints, and what the attacker's window prints. Where did the password go?

2. **TODO 1: remember HSTS** (function `remember_hsts`). After every answer: if the answer came over HTTPS
   and has the header `strict-transport-security`, add the name to the HSTS list (once), save it and
   print the line given in the file. Ignore the header when it came over plain HTTP: anybody on the way
   could have added it, or removed it.

3. **Alice at home.** `python3 toy_browser.py` (without `--attacker`). The shop redirects to HTTPS, sends
   the HSTS header, and your code remembers it in `hsts.txt`.

4. **TODO 2: use HSTS** (function `upgrade`, called before every request). If the address is `http://`
   and its name is in the HSTS list, do not send anything over HTTP: return the same address with
   `https://` instead, and print the line given in the file.

<details><summary>Hint</summary>

```python
# remember_hsts
if parts.scheme == "https" and "strict-transport-security" in headers:
    names = load_hsts()
    if parts.hostname not in names:
        names.append(parts.hostname)
        save_hsts(names)
        print("   HSTS: remember that " + parts.hostname + " is HTTPS only")

# upgrade
if parts.scheme == "http" and parts.hostname in load_hsts():
    new_url = "https://" + url[len("http://"):]
    print("   HSTS: " + parts.hostname + " is HTTPS only, so " + new_url + " instead")
    return new_url
```

</details>

5. **The attack again.** `python3 toy_browser.py --attacker`. What does the attacker's window show now?

To start again from an empty HSTS list: `python3 toy_browser.py --forget`.

## Expected output

<details>
<summary>Check your answer</summary>

Step 1, on the attacker's network, without HSTS:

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
[attacker] Alice's cookie: session=c263fc04ac09ec0b
[attacker] removed the header Strict-Transport-Security
```

Step 3, at home:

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

Step 5, on the attacker's network again:

```
(on the attacker's network: plain HTTP goes to the attacker)
   HSTS: shop.localhost is HTTPS only, so https://shop.localhost/ instead
GET https://shop.localhost/ over HTTPS (encrypted) -> 200
POST https://shop.localhost/login over HTTPS (encrypted) -> 303
GET https://shop.localhost/account over HTTPS (encrypted) -> 200
Alice is logged in.
The password went over HTTPS (encrypted).
```

and the attacker's window shows nothing new.

- Without HSTS, the browser never started TLS, so there was no certificate to check and no warning: the
  attacker got the password and the cookie (the login token).
- With HSTS, the browser does not send a single plain HTTP request to this name. The attacker could still
  catch the HTTPS connection, but without the shop's private key he cannot finish the handshake.
- The weak moment is the very first visit, before the browser has seen the header (the same weak moment as any trust on first use).
  Real browsers have a built-in **preload list** of names that are HTTPS only from the start.

</details>

## Run

```
python3 shop.py
python3 strip_relay.py
python3 toy_browser.py --attacker
python3 toy_browser.py
```

If Ctrl+C does not stop a program on Windows, close its terminal window.

About 8 minutes. Python 3.8 or newer, only the standard library. Works offline; everything listens on
127.0.0.1 only.
