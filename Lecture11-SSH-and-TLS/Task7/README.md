# Task 7: Eve in the shop

![Alice's browser opens http://localhost:8080/, Eve's port. Eve (eve_relay.py) passes everything on to the shop (shop_http.py, port 8000) and prints it. Alice logs in with the made-up password cat123; the shop gives her browser a cookie. What does Eve's window show, and what can Eve do with it?](figure.svg)

Alice shops in a small online cat shop in the evening, in the same cafe, on the same Wi-Fi as Eve. The
shop uses plain **HTTP**, without encryption. After the login the shop gives Alice's browser a
**cookie**, and the browser shows it with every next request: whoever shows the cookie is logged in.

## Goal

Log in to the shop in your browser through Eve; then let Eve open Alice's account with the cookie she saw.

## Ready for you

- `shop_http.py`: the shop, on port 8000, plain HTTP. User `alice`, made-up password `cat123`.
- `eve_relay.py`: Eve, the same program as in Tasks 1 and 2.
- `use_cookie.py`: Eve's tool: it asks the shop for the account page with only a cookie, no password.

There is no code to write in this task. Everything listens on 127.0.0.1 only.

> Use the made-up password **`cat123`**. Never type a real password here.

## Steps

Open two terminals in this folder. On Windows, type `python` instead of `python3`.

1. **The shop:** `python3 shop_http.py`
2. **Eve:** wait for the browser on 8080, pass everything to the shop on 8000:

   ```
   python3 eve_relay.py 8080 8000
   ```

3. **Alice:** open **http://localhost:8080/** in your browser (through Eve). Log in as `alice` with
   `cat123`. Your browser may warn that the login form is not secure: it is right, read on.

4. **Eve's window.** Find:
   - the request that carries the password (it starts with `POST /login`);
   - the answer with `Set-Cookie: session=...`: copy the value after `session=` (16 characters);
   - a later request of the browser with `Cookie: session=...`.

5. **Eve uses the cookie.** In a third terminal, with the value you copied:

   ```
   python3 use_cookie.py <the value>
   ```

   Eve sends no user name and no password. What page does she get? Try once more with a made-up value,
   for example `0000000000000000`.

Stop the programs with Ctrl+C.

## Expected output

<details>
<summary>Check your answer</summary>

Eve's window (shortened; the browser sends many more headers, and your cookie value is different):

```
[Eve] client -> server, ... bytes:
      POST /login HTTP/1.1..Host: localhost:8080..Connection: keep-ali
      ...
      8,en;q=0.7....user=alice&password=cat123
[Eve] server -> client, 186 bytes:
      HTTP/1.0 303 See Other..Server: BaseHTTP/0.6 Python/3.12.3..Date
      : Tue, 01 Dec 2026 14:42:31 GMT..Location: /account..Content-Len
      gth: 0..Set-Cookie: session=4592e6dbb48866f5; HttpOnly....
...
      ...Cookie: session=4592e6dbb48866f5....
```

```
$ python3 use_cookie.py 4592e6dbb48866f5
Cat Shop
Hello, alice! You are logged in.
Your basket: 1 cat bed, 2 cans of tuna.
Log out
```

- The password is at the end of the `POST` request, in clear text.
- The cookie is in the shop's answer and then in every request of the browser.
- With the cookie alone, Eve is logged in as Alice: no password needed. With a made-up value she gets
  only the login page.
- So it is not enough to protect the password: the whole conversation must be protected.

</details>

## Run

```
python3 shop_http.py
python3 eve_relay.py 8080 8000
python3 use_cookie.py <the cookie value>
```

If Ctrl+C does not stop a program on Windows, close its terminal window.

About 8 minutes. Python 3.8 or newer, only the standard library; any web browser. Works offline.
