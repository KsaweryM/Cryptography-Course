# Task 2: what the attacker sees in SSH

![The same three windows as in Task 1, but now the server is an SSH server (ssh_server.py, port 2222) and the client is the real ssh program. The attacker (attacker_relay.py) waits on port 9022 and passes everything on to port 2222. The same user alice, the same made-up password cat123. What will the attacker's window show this time?](figure.svg)

Alice logs in again from the cafe, with the same password, and the attacker on the path records again.
This time Alice uses
**SSH**, the secure version of remote login, and then copies files with **scp**.

## Goal

Log in with the real `ssh` through the attacker, with the same password; then copy a file both ways with
`scp`, and see what the attacker gets.

## Ready for you

- `ssh_server.py`: a small SSH server made with the Python library `asyncssh`, on port 2222. User `alice`,
  made-up password `cat123`. It has the same **fake** shell as Task 1 (`help`, `ls`, `cat`, `whoami`,
  `restart`, `exit`): it never runs a real command. `scp` works only inside the folder `server_files`.
- `ssh_host_key`, `ssh_host_key.pub`: the server's own key pair (we come back to it in Task 4).
  **These are test keys, published on GitHub: never use them for a real server.**
- `attacker_relay.py`: the attacker on the path, the same program as in Task 1.
- `fix.txt`: a small file to upload.

You need the SSH client (`ssh`, `scp`): Windows 10 and 11 usually have it already, and so do macOS and Linux. Nothing in
your own `~/.ssh` folder is changed: every command below keeps the list of known servers in the file
`./known_hosts` in this folder.

> Use the made-up password **`cat123`**. Never type a real password here.

## Steps

Install the library once: `pip install asyncssh` (on Windows: `py -m pip install asyncssh`). Then open
**three terminals** in this folder. On Windows, type `python` instead of `python3`.

1. **The server.**

   ```
   python3 ssh_server.py
   ```

2. **The attacker.** Wait on port 9022, pass everything to the SSH server on 2222:

   ```
   python3 attacker_relay.py 9022 2222
   ```

3. **Alice logs in with ssh**, through the attacker's port (the same command in PowerShell and in bash):

   ```
   ssh -p 9022 -o UserKnownHostsFile=./known_hosts alice@localhost
   ```

   `ssh` asks `Are you sure you want to continue connecting (yes/no/[fingerprint])?`: type `yes` (Task 4
   explains this question). Then the password `cat123`. Try `ls`, `cat notes.txt`, `exit`.

4. **Copy a file to the server and one back** with `scp` (`-P` with a capital P is the port):

   ```
   scp -P 9022 -o UserKnownHostsFile=./known_hosts fix.txt alice@localhost:
   scp -P 9022 -o UserKnownHostsFile=./known_hosts alice@localhost:error.log ./copy_of_error.log
   ```

   The first command uploads `fix.txt` into `server_files`; the second downloads `error.log` from
   there. (A new `scp`, OpenSSH 9.0 or newer, copies with the SFTP protocol; an older one, like the
   OpenSSH 8.1 of Windows 10, with the old SCP protocol. This server understands both; `scp -O` forces
   the old one.) Check with `ls` in a new ssh session, and open `copy_of_error.log`.

5. **Look at the attacker's window.** Can you find the password? The name of a command? The text of `fix.txt`?
   What can the attacker still read?

The server also prints which keys `ssh` offered: if you have your own keys in `~/.ssh`, `ssh` tries them
first and the server refuses them (`not in authorized_keys`). That is normal; then it asks for the
password. Stop the programs with Ctrl+C when you are done.

## Expected output

<details>
<summary>Check your answer</summary>

The start of the attacker's window (shortened). The version lines and the lists of names depend on your `ssh`:
an older client, like the OpenSSH 8.1 of Windows 10, does not offer `sntrup761x25519-sha512@openssh.com`
(a newer key exchange, not part of this course) or `kex-strict-c-v00@openssh.com`; the rest looks the same.

```
[attacker] a new connection: client <-> attacker <-> server (port 2222)
[attacker] client -> server, 43 bytes:
      SSH-2.0-OpenSSH_9.6p1 Ubuntu-3ubuntu13.20..
[attacker] server -> client, 25 bytes:
      SSH-2.0-AsyncSSH_2.24.2..
[attacker] server -> client, 1056 bytes:
      .......p6.......1........Vcurve25519-sha256,curve25519-sha256@li
      bssh.org,ext-info-s,kex-strict-s-v00@openssh.com....ssh-ed25519.
      ..lchacha20-poly1305@openssh.com,aes256-gcm@openssh.com,aes128-g
      ...
[attacker] client -> server, 1536 bytes:
      ......<7..-..9...td"90...1sntrup761x25519-sha512@openssh.com,cur
      ...
[attacker] client -> server, 68 bytes:
      v...d].....}.....E>n..w..0.{,8r....x...IW.K......+...5.M.=;rh...
      U.[+
[attacker] server -> client, 36 bytes:
      ..~..K....OC$...........i...F.Jt....
```

- In clear text: the names and versions of the two programs and the lists of algorithms each side can
  use (key exchange `curve25519-sha256`, key type `ssh-ed25519`, ciphers `chacha20-poly1305`, AES-GCM...).
- After that only noise: the password, the commands, the answers and the copied files are somewhere in
  it, but the attacker cannot read them.
- The attacker still sees *that* Alice talks to this server, when, and roughly how much.

</details>

## Run

```
pip install asyncssh
python3 ssh_server.py
python3 attacker_relay.py 9022 2222
ssh -p 9022 -o UserKnownHostsFile=./known_hosts alice@localhost
```

If Ctrl+C does not stop a program on Windows, close its terminal window.

About 8 minutes. Python 3.8 or newer with `asyncssh` (it installs `cryptography` too); the OpenSSH client.
Offline after the install; the server and the attacker listen on 127.0.0.1 only.
