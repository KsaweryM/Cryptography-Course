# Task 1: the attacker reads an app's connection

![The shop's phone app (app.py) connects to port 8080, where the attacker (attacker_relay.py) waits, as a router on the path would; he passes everything on to the shop's API server (api_server.py, port 8000) and prints it. The app logs in as alice with the made-up password cat123, gets a token and asks for alice's orders with it. What does the attacker see, and what can he do with it?](figure.svg)

The cat shop has a phone app. The app talks to the shop's API server: it sends the user name and the
password, gets a **token** (a random code that stands for "alice is logged in"), and then asks for the
orders with the token. Nobody looks at this connection: no browser, no address bar, no padlock. It uses
plain HTTP, without encryption. The attacker runs a router on the path between the phone and the server.
Run the app through the attacker, see what he sees, and then let him use what he saw.

## Steps

There is no code to write in this task: you run four ready programs and read what they print. You need
only Python 3, nothing to install, and no internet: everything runs on your computer and listens on
127.0.0.1 only. On Windows, type `python` instead of `python3`.

Open **three terminals** in this folder (on Windows: three cmd or PowerShell windows). Each program in steps
1 and 2 keeps running and prints what it sees, so it needs its own window.

### 1. Start the shop's server

In the first terminal:

```
python3 api_server.py
```

It prints one line and waits:

```
[api] http://127.0.0.1:8000 (no encryption); user alice, made-up password cat123
```

The server listens on port 8000. It knows one user, `alice`, with the password `cat123`. Leave it running.

### 2. Start the attacker

In the second terminal:

```
python3 attacker_relay.py 8080 8000
```

```
[attacker] listening on 127.0.0.1:8080, passing everything to port 8000
```

The two numbers are two ports: the attacker waits for the app on port **8080** and connects to the server on
port **8000**. Every byte that comes from one side, he passes on to the other side unchanged, and prints it.
So the app and the server notice nothing: this is what a router on the path does. Leave it running.

### 3. Run the app through the attacker

In the third terminal:

```
python3 app.py 8080
```

`8080` tells the app where to connect: to the attacker's port, as if the attacker were the router between the
phone and the shop. The app prints (your token is different: the server makes a new random one at every
login):

```
logged in; the server gave the token 0cb264be1e27c777
alice's orders:
  1001  1 cat bed  39.90
  1004  2 cans of tuna  5.80
```

For the app, everything worked: it logged in and got the orders. It does not know that the attacker was in
the middle.

### 4. Read the attacker's window

Go to the second terminal. The attacker printed every byte of both connections of the app (the first to log
in, the second to ask for the orders):

```
[attacker] a new connection: client <-> attacker <-> server (port 8000)
[attacker] client -> server, 215 bytes:
      POST /login HTTP/1.1..Accept-Encoding: identity..Content-Length:
       39..Host: 127.0.0.1:8080..User-Agent: Python-urllib/3.12..Conte
      nt-Type: application/json..Connection: close....{"user": "alice"
      , "password": "cat123"}
[attacker] server -> client, 144 bytes:
      HTTP/1.0 200 OK..Server: BaseHTTP/0.6 Python/3.12.3..Date: Wed,
      02 Dec 2026 10:30:24 GMT..Content-Type: application/json..Conten
      t-Length: 29....
[attacker] server -> client, 29 bytes:
      {"token": "0cb264be1e27c777"}
[attacker] the connection is closed
[attacker] a new connection: client <-> attacker <-> server (port 8000)
[attacker] client -> server, 164 bytes:
      GET /orders HTTP/1.1..Accept-Encoding: identity..Host: 127.0.0.1
      :8080..User-Agent: Python-urllib/3.12..Authorization: Bearer 0cb
      264be1e27c777..Connection: close....
[attacker] server -> client, 229 bytes:
      HTTP/1.0 200 OK..Server: BaseHTTP/0.6 Python/3.12.3..Date: Wed,
      02 Dec 2026 10:30:24 GMT..Content-Type: application/json..Conten
      t-Length: 85....{"user": "alice", "orders": ["1001  1 cat bed  3
      9.90", "1004  2 cans of tuna  5.80"]}
[attacker] the connection is closed
```

How to read it:

- `client -> server` is what the app sent; `server -> client` is what the server answered.
- The bytes are printed 64 to a line, so a word may be cut at the end of a line (`Conte` / `nt-Type`).
- A letter, a digit or a sign is printed as it is; any other byte as a dot. The dots in `..` are the two
  bytes that end a line in HTTP (carriage return and new line); `....` ends the header of a request or an
  answer, and its body follows.
- `POST /login` is the request that logs in; its body, `{"user": "alice", "password": "cat123"}`, is in
  JSON, a common text format for data.
- `Authorization: Bearer 0cb264be1e27c777` is how the app shows its token in the second request: "the
  bearer of this token is logged in".

**Answer:**
- In which message, and in which line, is the password?
- In which message does the server give the token? Where does the token come again?
- Is there anything in the attacker's window that he cannot read?

### 5. The attacker uses the token

In the third terminal, run the attacker's tool with the token you found in step 4 (write your token, not the
one of this example):

```
python3 use_token.py 0cb264be1e27c777
```

`use_token.py` sends the server one request for the orders, with only the token: no user name and no
password. It prints the server's answer:

```
{"user": "alice", "orders": ["1001  1 cat bed  39.90", "1004  2 cans of tuna  5.80"]}
```

Now try a made-up token:

```
python3 use_token.py 0000000000000000
```

```
401 {"error": "log in first"}
```

`401` is the HTTP code for "you are not logged in".

Stop the programs of steps 1 and 2 with Ctrl+C. If Ctrl+C does not stop a program on Windows, close its
terminal window.

**Answer:**
- What did the attacker get with the token, and what did he need for it?
- Why does the made-up token give nothing?
- Suppose the app sent only the password encrypted, and everything else as now. Would alice be safe?

<details>
<summary>Check your answer</summary>

**Step 4.**

- The password is in the app's very first message (`client -> server`, 215 bytes), in the body of
  `POST /login`, in clear text: `"password": "cat123"`.
- The token is in the server's answer to the login (`{"token": "0cb264be1e27c777"}`), and again in every
  next request of the app, in the line `Authorization: Bearer ...`.
- The attacker reads everything: every byte of both directions is either text or a line end. Plain HTTP hides
  nothing.

**Step 5.**

- With the token alone, the attacker reads alice's orders. He needed no user name and no password: for the
  server, whoever shows the token is alice.
- The server gave out only the token `0cb264be1e27c777`; a made-up token is on no list of the server. The
  token is 16 hex digits, 64 bits, chosen at random: nobody guesses it. The attacker can only copy it, and he
  can because it went over the network in clear text.
- No. The attacker would not learn the password, but he would still read the token in the answer and in
  every request, and use it as in step 5; he would also read the orders themselves. So the **whole
  connection** must be protected, in both directions, not only the password. And it does not matter that no
  browser and no person looks at this connection: the attacker reads it all the same.

The server's window (first terminal) shows only the requests: `[api] alice logged in, token ...`, then
`POST /login` and three times `GET /orders`: from the app, from the attacker's tool with the real token, and
with the made-up one. Nothing tells the server that the second one came from the attacker.

</details>

## Run

```
python3 api_server.py
python3 attacker_relay.py 8080 8000
python3 app.py 8080
python3 use_token.py <the token>
```

About 8 minutes. Python 3.8 or newer, only the standard library. Works offline.
