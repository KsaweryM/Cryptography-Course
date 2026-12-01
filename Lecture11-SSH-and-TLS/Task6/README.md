# Task 6: be the server

![The SSH server receives three key logins for the user alice. Each brings a session identifier, Alice's or another public key, and a signature. The server has authorized_keys with one line, Alice's key. Login 1: session 93 52 3c..., Alice's key. Login 2: session 2c ca a2..., Alice's key. Login 3: session 91 52 d0..., another key. Which ones get in?](figure.svg)

In Task 3 the server logged Alice in with her key and wrote `signature checked`. Here you are the server.
In a key login the client signs a short message that contains the **session identifier**: the exchange
hash `H` of the first key exchange of this connection, different in every connection. The server checks
the signature with the public key from `authorized_keys`.

Three login requests were recorded from real connections (the OpenSSH client and an `asyncssh` server).
Read the `about` line of each file: it says where the request comes from.

## Goal

Check three key logins like an SSH server: is the key in `authorized_keys`, and does the signature fit
this session?

## Ready for you

- `authorized_keys`: one line, Alice's public key (a **test key** made for this recording).
- `login_1.json`, `login_2.json`, `login_3.json`: the three requests. Each has `session_id`, `user`,
  `service` (`ssh-connection`), `method` (`publickey`), `algorithm` (`ssh-ed25519`), `key` (the public key
  blob) and `signature`, and an `about` line.
- `ssh_ready.py`: helpers, you do not need to read it: `ssh_string(data)` (the length in 4 bytes, then the
  bytes), `split_signature(blob)`, `ed25519_key(blob)`, `fingerprint(blob)`, `read_key_lines(file)`,
  `load_json(file)`, `short(data)`.
- `check_login.py`: the starter file. The loop over the three files and the printing of each request are
  ready.

## Steps

Run `python3 check_login.py` after every TODO (on Windows `python` instead of `python3`).

1. **TODO 1: is the key on the list?** `allowed` is the list of key blobs from `authorized_keys`. Go over
   it with an index loop and compare each with `req["key"]`. If the key is not there, print
   `   REJECT: this key is not in authorized_keys` and go on with the next file: the server does not even
   look at the signature.

2. **TODO 2: the bytes that the client signed** (RFC 4252, section 7). In a `bytearray`, in this order:

   ```
   string session_id
   byte   50              (the number of the message "user authentication request", RFC 4252, section 6)
   string user
   string service
   string method
   byte   1               (TRUE: a signature follows)
   string algorithm
   string key
   ```

   The session identifier is the first field: this is what ties the signature to one connection.

3. **TODO 3: check the signature** over these bytes with the key from the request (TODO 1 already made
   sure it is in `authorized_keys`). Print `   ACCEPT: alice is logged in`, or
   `   REJECT: the signature does not fit this session` when the check fails.

<details><summary>Hint</summary>

```python
in_list = False
for i in range(len(allowed)):
    if allowed[i] == req["key"]:
        in_list = True

data = bytearray()
data += ssh_string(req["session_id"])
data += bytes([50])
data += ssh_string(req["user"])
# ... service, method ...
data += bytes([1])
# ... algorithm, key ...

alg, sig = split_signature(req["signature"])
ed25519_key(req["key"]).verify(sig, bytes(data))   # in try / except InvalidSignature
```

</details>

Before you run the last step, guess: which of the three logins gets in?

## Expected output

<details>
<summary>Check your answer</summary>

```
login_1.json: alice, key SHA256:wxXN6mXnkpp6kRvu3ACizCcOGH7NX5I5HzfJO201orA, session 93 52 3c d3 0b d6 09 51 ... 26 ca 45 2d  (32 bytes)
   ACCEPT: alice is logged in
login_2.json: alice, key SHA256:wxXN6mXnkpp6kRvu3ACizCcOGH7NX5I5HzfJO201orA, session 2c ca a2 4e dd 83 f2 ed ... a0 7f 58 db  (32 bytes)
   REJECT: the signature does not fit this session
login_3.json: alice, key SHA256:6qak3wowxylRGdNCtjgT0J3Zu/nr9efyUITr0tSIHso, session 91 52 d0 fc 84 42 46 3c ... cf b0 d3 3d  (32 bytes)
   REJECT: this key is not in authorized_keys
```

- Login 1: Alice's key, a fresh signature for this session: accepted.
- Login 2: the same key and Alice's real signature, but made in session 1. The session identifier of
  session 2 is different, so the signed bytes are different and the signature does not fit. A recorded
  signature is worth nothing in another session.
- Login 3: somebody logs in as `alice` with another key. It is not in `authorized_keys`, so the server
  refuses it before it looks at the signature (which is correct for that other key).
- If even login 1 is rejected, look at TODO 2: a missing byte `1`, `bytes([50])` written as `50`, or a
  wrong order of the fields.

</details>

## Run

```
python3 check_login.py
```

About 8 minutes. Python 3.8 or newer with `cryptography` 41 or newer (`pip install cryptography`).
Works offline. The logins were recorded on 1 December 2026 with OpenSSH 9.6p1 and AsyncSSH 2.24.2.
