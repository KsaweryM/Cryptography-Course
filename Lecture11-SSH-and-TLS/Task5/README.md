# Task 5: check the server's signature

![The key exchange of SSH in five steps. 1: Alice sends her X25519 half Q_C. 2: the server sends its half Q_S and its public host key K_S. 3: both compute the shared secret K. 4: the server computes the exchange hash H of everything sent so far and K, and signs H with its private host key. 5: Alice computes H herself and checks the signature with the host key from known_hosts: does it fit?](figure.svg)

A real SSH connection was recorded: the OpenSSH client (`ssh`) logged in to an SSH server made with
`asyncssh`, with the key exchange `curve25519-sha256`. For this task the server printed every value of
the key exchange, even its own private X25519 half (a real server never shows it). You play Alice's side
of step 5: compute `H` and check the server's signature with the key in `known_hosts`. Then you get two
recordings where the attacker sat in the middle.

## Goal

From a recorded real key exchange, compute the shared secret `K` and the exchange hash `H`, and check the
server's signature over `H` with the host key from `known_hosts`; then catch the attacker in two ways.

## Ready for you

- `exchange.json`: the recorded key exchange (all values in hex, the two version lines as text):

  | Field | What it is |
  |---|---|
  | `V_C`, `V_S` | the version lines of the client and of the server, e.g. `SSH-2.0-OpenSSH_9.6p1 ...` |
  | `I_C`, `I_S` | the lists of algorithms (the KEXINIT messages) of the client and of the server |
  | `K_S` | the server's public host key, as SSH writes it (a "key blob") |
  | `Q_C`, `Q_S` | the X25519 public halves of the client and of the server (32 bytes each) |
  | `server_private` | the server's private X25519 half (printed only for this task) |
  | `signature` | the server's signature over `H` (`ssh-ed25519` and 64 bytes) |
  | `H_server` | the `H` that the server's library computed, to compare with yours |

- `exchange_attacker.json`, `exchange_attacker2.json`: the same exchange with the attacker in the middle
  (read the `about` line in each file).
- `known_hosts`: Alice's memory: the server's host key, accepted with `yes` at an earlier connection.
- `ssh_ready.py`: helpers, you do not need to read it:
  - `ssh_string(data)`: an SSH *string*: the length in 4 bytes (big-endian), then the bytes. Text is
    turned into bytes first.
  - `ssh_mpint(value)`: an SSH *mpint*, a big number: the 32 bytes of `K` read as one number, written
    without leading zero bytes, with one zero byte in front if the first byte is `0x80` or more (else the
    number would look negative), then as a string.
  - `split_signature(blob)`: the algorithm name and the 64 signature bytes; `ed25519_key(blob)`: an
    Ed25519 public key from a key blob; `fingerprint(blob)`; `read_key_lines(file)`; `load_json(file)`;
    `short(data)`: the first and last bytes in hex.
- `check_exchange.py`: the starter file. Loading the file and `known_hosts` is ready.

## Steps

Run `python3 check_exchange.py` after every TODO (on Windows `python` instead of `python3`).

1. **TODO 1: the shared secret `K`** (step 3 of the key exchange), on the server's side: its private half
   `ex["server_private"]` with Alice's public half `ex["Q_C"]`, by X25519. Alice would get the same `K`
   from her private half and `Q_S`.

2. **TODO 2: the exchange hash `H`** (step 4). It is SHA-256 of these eight fields, one after another, in
   exactly this order (RFC 5656, section 4, which RFC 8731, section 3 uses for X25519; `K` as an mpint:
   RFC 8731, section 3.1):

   ```
   string V_C, string V_S, string I_C, string I_S, string K_S, string Q_C, string Q_S, mpint K
   ```

   Put them one after another in a `bytearray`, with `ssh_string` and `ssh_mpint`, then hash. If your `H`
   is not the same as `H_server`, check the order and that `K` goes in as an mpint, not as a string.

3. **TODO 3: is the host key the one in `known_hosts`?** Compare `ex["K_S"]` with `remembered` (both are
   bytes) and print one of the two lines given in the file.

4. **TODO 4: the signature.** Check it with the key that Alice **remembers**, not with the key in the
   message: split the signature blob, make an Ed25519 key from `remembered` and verify `H`. A signature
   that does not fit raises `InvalidSignature`: print `OK` or `BAD SIGNATURE`.

<details><summary>Hint</summary>

```python
K = X25519PrivateKey.from_private_bytes(ex["server_private"]).exchange(X25519PublicKey.from_public_bytes(ex["Q_C"]))

data = bytearray()
data += ssh_string(ex["V_C"])
# ... V_S, I_C, I_S, K_S, Q_C, Q_S the same way ...
data += ssh_mpint(K)
H = hashlib.sha256(data).digest()

alg, sig = split_signature(ex["signature"])
ed25519_key(remembered).verify(sig, H)      # in try / except InvalidSignature
```

</details>

5. **The attacker.** Run the file on the two other recordings:

   ```
   python3 check_exchange.py exchange_attacker.json
   python3 check_exchange.py exchange_attacker2.json
   ```

   Before you run them, read their `about` lines and guess which check (TODO 3 or TODO 4) catches each.

## Expected output

<details>
<summary>Check your answer</summary>

```
exchange.json
1. K = a6 2a 15 b6 c8 c2 59 6f ... ec 37 02 3e  (32 bytes)
2. H = 93 52 3c d3 0b d6 09 51 ... 26 ca 45 2d  (32 bytes)
   the server's H: 93 52 3c d3 0b d6 09 51 ... 26 ca 45 2d  (32 bytes) same
3. host key: the one in known_hosts SHA256:R1vIFDr/Wjs90lUuVQis4j5xVRoSlHuULqWGEf4mMHE
4. signature: OK, made with the key from known_hosts

exchange_attacker.json
1. K = 76 61 1f 97 0e ac 73 74 ... 29 b5 2c 12  (32 bytes)
2. H = 27 d5 f0 5f 9e 39 ea 24 ... b7 d6 4f 49  (32 bytes)
3. host key: the one in known_hosts SHA256:R1vIFDr/Wjs90lUuVQis4j5xVRoSlHuULqWGEf4mMHE
4. signature: BAD SIGNATURE

exchange_attacker2.json
1. K = 76 61 1f 97 0e ac 73 74 ... 29 b5 2c 12  (32 bytes)
2. H = 58 a2 e3 df c5 d4 c6 fc ... ea 1d 6f f3  (32 bytes)
3. host key: NOT the one in known_hosts: SHA256:gVf95fbM9S7haS26/RJnOydCwKB8eidS5pvDyQNPDAI WARNING
4. signature: BAD SIGNATURE
```

- Your `H` is the same, byte for byte, as the one the server's library computed: the order of the fields
  is the whole secret.
- The first attacker put his own half into the exchange, so `H` changed; he has no private host key of
  the server, so he could only send the server's old signature, and it does not fit.
- The second attacker signed with his own host key. His signature is correct for his key, but his key is
  not in `known_hosts`: in the real `ssh` this is the warning `REMOTE HOST IDENTIFICATION HAS CHANGED`.
- If you checked the signature with `ex["K_S"]` instead of the key from `known_hosts`, the second
  attacker would pass step 4: the key in the message is whatever the attacker sends.

</details>

## Run

```
python3 check_exchange.py
python3 check_exchange.py exchange_attacker.json
python3 check_exchange.py exchange_attacker2.json
```

About 10 minutes. Python 3.8 or newer with `cryptography` 41 or newer (`pip install cryptography`).
Works offline. The recording was made on 1 December 2026 with OpenSSH 9.6p1 and AsyncSSH 2.24.2.
