# Task 1: the attacker reads an app's connection

![The shop's phone app (app.py) connects to port 8080, where the attacker (attacker_relay.py) waits, as a router on the path would; he passes everything on to the shop's API server (api_server.py, port 8000) and prints it. The app logs in as alice with the made-up password cat123, gets a token and asks for alice's orders with it. What does the attacker see, and what can he do with it?](figure.svg)

The cat shop has a phone app. The app talks to the shop's API server: it sends the user name and the
password, gets a **token** (a random code that stands for "alice is logged in"), and then asks for the
orders with the token. Nobody looks at this connection: no browser, no address bar, no padlock. It uses
plain HTTP, without encryption. The attacker runs a router on the path between the phone and the server.

## Goal

Run the app through the attacker on the path and see what he sees; then let him use what he saw.

## Ready for you

- `api_server.py`: the shop's API server, on port 8000, plain HTTP. Made-up user `alice`, password `cat123`.
- `app.py`: the app, as a small program: logs in, gets a token, asks for the orders.
- `attacker_relay.py`: the attacker on the path. He waits for the app on one port, connects to the server
  on another, passes every byte on unchanged and prints it: a letter, a digit or a sign as it is, any
  other byte as a dot.
- `use_token.py`: the attacker's tool: asks the server for the orders with a token only, no password.

There is no code to write in this task. Everything listens on 127.0.0.1 only.

## Steps

Open three terminals in this folder. On Windows, type `python` instead of `python3`.

1. **The server:** `python3 api_server.py`
2. **The attacker:** `python3 attacker_relay.py 8080 8000`
3. **The app,** through the attacker: `python3 app.py 8080`
4. **The attacker's window.** Find the password, the token in the server's answer, and the token again
   in the next request of the app.
5. **The attacker uses the token:** `python3 use_token.py <the token>`. He sends no user name and no
   password. What does he get? Try once more with a made-up token, for example `0000000000000000`.

Stop the programs with Ctrl+C. If Ctrl+C does not stop a program on Windows, close its terminal window.

## Expected output

<details>
<summary>Check your answer</summary>

The attacker's window (shortened; your token is different):

```
[attacker] client -> server, 215 bytes:
      POST /login HTTP/1.1..Accept-Encoding: identity..Content-Length:
      ...
      nt-Type: application/json..Connection: close....{"user": "alice"
      , "password": "cat123"}
[attacker] server -> client, 173 bytes:
      ...
      t-Length: 29....{"token": "49dff6a0b8aeadbf"}
...
      :8080..User-Agent: Python-urllib/3.12..Authorization: Bearer 49d
      ff6a0b8aeadbf..Connection: close....
```

```
$ python3 use_token.py 49dff6a0b8aeadbf
{"user": "alice", "orders": ["1001  1 cat bed  39.90", "1004  2 cans of tuna  5.80"]}
$ python3 use_token.py 0000000000000000
401 {"error": "log in first"}
```

- The password is in the app's first request, in clear text.
- The token is in the server's answer and in every next request of the app.
- With the token alone, the attacker reads alice's orders: no password needed. With a made-up token he
  gets nothing.
- So the whole connection must be protected, not only the password, and it does not matter whether a
  browser or any other program makes it.

</details>

## Run

```
python3 api_server.py
python3 attacker_relay.py 8080 8000
python3 app.py 8080
python3 use_token.py <the token>
```

About 8 minutes. Python 3.8 or newer, only the standard library. Works offline.
