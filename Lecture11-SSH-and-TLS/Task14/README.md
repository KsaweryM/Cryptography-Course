# Task 14 (optional): bleed a toy server

![A heartbeat message: type 1, length 4, payload bird; the server copies 4 bytes from its memory and sends back bird. Then a lying message: type 1, length 700, payload bird (still only 4 bytes); the server's memory after bird holds older data: a login request, a cookie, a private key. What does the server send back?](figure.svg)

The TLS heartbeat says: "are you still there? send me back these bytes", with the bytes and their
length. In 2014 OpenSSL believed the length written in the message, not the number of bytes that really
arrived, and copied that many bytes from its memory into the answer: up to 64 KB at a time, again and
again. This bug was called **Heartbleed**. Here a toy server in Python has the same bug; all the data in
its memory is made up.

## Goal

Ask the toy server for more bytes than you sent and find a password in its memory; then fix the server
with one condition.

## Ready for you

- `heartbleed_server.py`: the toy server, on port 4430. A heartbeat travels in a record:

  ```
  record length (2 bytes) | type (1 byte: 1 = request, 2 = answer) | payload length (2 bytes) | payload
  ```

  The server puts every record it receives at the start of its memory (64 KB, where older data still
  lies) and answers with `payload length` bytes copied from there.
- `bleed.py`: the starter file. The function `heartbeat(payload, payload_length)` sends one request
  (the bytes `payload`, but the length you claim) and returns the payload of the answer, or `None` if
  there is no answer. `readable(data)` prints bytes as text (a run of zero bytes as `[N zero bytes]`).

## Steps

Start the server in one terminal: `python3 heartbleed_server.py`. Run `python3 bleed.py` in another
after every TODO. On Windows, type `python` instead of `python3`.

1. **TODO 1: an honest heartbeat.** Send the 4 bytes `b"bird"` with the function `heartbeat` and say they
   are 4 bytes long. Print the answer.

2. **TODO 2: lie about the length.** Send the same 4 bytes, but claim that there are many more (say 700).
   Print how many bytes came back and the readable text of them. Look at the server's window too: what
   does it print about the two lengths?

3. **TODO 3: find the password.** Look for `b"password="` in the leak and print the text from there up to
   the next zero byte.

4. **TODO 4: fix the server** (in `heartbleed_server.py`). The record says how many payload bytes really
   came: `record_length - 3`. If the message claims more than that, the server must not answer at all:
   print the line given in the file and go on with the next record. Stop the server (Ctrl+C), start it
   again, and run `bleed.py` once more.

<details><summary>Hint</summary>

```python
reply = heartbeat(b"bird", 4)
leak = heartbeat(b"bird", 700)
pos = leak.find(b"password=")
end = leak.find(b"\x00", pos)

# in heartbleed_server.py
if payload_length > record_length - 3:
    print("[server] the length is a lie: no answer")
    continue
```

</details>

## Expected output

<details>
<summary>Check your answer</summary>

```
1. honest: b'bird'
2. we sent 4 bytes and got back 700
bird[57 zero bytes]POST /login HTTP/1.1.
Host: shop.example.
Content-Type: application/x-www-form-urlencoded.
.
user=bob&password=tuna4ever[116 zero bytes]GET /account HTTP/1.1.
Host: shop.example.
Cookie: session=7f3e9a01c4d2b865.
.
[141 zero bytes]-----BEGIN PRIVATE KEY----- (made up for Task 14)
MIGHAgEAMBMGByqGSM49AgEGCCqGSM49AwEHBG0wawIBAQQgVGhpcyBpcyBub3QgYSByZWFsIGtleS4uLg==
-----END PRIVATE KEY-----
[22 zero bytes]
3. found: password=tuna4ever
```

The server's window: `[server] heartbeat: the record has 4 payload bytes, the message says 700`.

After the fix:

```
1. honest: b'bird'
2. no answer: the server refused the lie (the fixed server does that)
```

and the server prints `[server] the length is a lie: no answer`.

- Four bytes sent, 700 received: another user's password and cookie, and a private key, all left in the
  server's memory by earlier requests.
- TLS and its algorithms were not broken: one check was missing in the program. The real fix of
  OpenSSL (version 1.0.1g, April 2014) does exactly what your TODO 4 does.

</details>

## Run

```
python3 heartbleed_server.py
python3 bleed.py
```

If Ctrl+C does not stop a program on Windows, close its terminal window.

About 8 minutes. Python 3.8 or newer, only the standard library. Works offline; the server listens on
127.0.0.1 only.
