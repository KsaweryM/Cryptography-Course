# Task 3: log in without a password

![Alice's laptop holds a new key pair made by ssh-keygen: task_key (the private key, stays here) and task_key.pub (the public key). One line from task_key.pub goes into the file authorized_keys of the server (ssh_server.py, port 2223). Then ssh -i task_key logs in. Does the server ask for a password?](figure.svg)

Passwords can be guessed, people reuse them, and the server sees them in clear text at every login.
Alice wants to log in with a **key pair** instead: her public key goes to the server, her private key
never leaves her laptop.

## Goal

Make a key pair with `ssh-keygen`, put the public key into `authorized_keys` of the server, and log in
with the key.

## Ready for you

- `ssh_server.py`: the SSH server of Task 2, here on port 2223 (user `alice`, a fake shell). At every login it
  reads the file `authorized_keys` in **this folder** and prints which key the client offers and
  whether it is on the list.
- `authorized_keys`: empty for now.
- `ssh_host_key`, `ssh_host_key.pub`: the server's own keys. **Test keys, published on GitHub: never use
  them for a real server.**

Your own `~/.ssh` folder is not used: the new key is made in this folder, and the list of known servers
is `./known_hosts` here.

## Steps

Install the library once if you have not done Task 2: `pip install asyncssh` (on Windows:
`py -m pip install asyncssh`). On Windows, type `python` instead of `python3`.

1. **Start the server** in one terminal, in this folder:

   ```
   python3 ssh_server.py
   ```

2. **Make a key pair** in a second terminal, in this folder:

   ```
   ssh-keygen -t ed25519 -f ./task_key -C alice@laptop
   ```

   When it asks for a passphrase, press Enter twice (no passphrase, only for this task). You get two
   files: `task_key`, the private key (never send it anywhere), and `task_key.pub`, the public key: one
   line that starts with `ssh-ed25519 AAAA`.

3. **Put the public key into `authorized_keys`.** Add the line from `task_key.pub` to the end of
   `authorized_keys`:

   - bash: `cat task_key.pub >> authorized_keys`
   - PowerShell: `Get-Content task_key.pub | Add-Content authorized_keys` (not `>>`: in PowerShell 5 it
     writes UTF-16, which a real SSH server does not read; this task's server reads it anyway)
   - or open both files in a text editor and copy the line by hand.

4. **Log in with the key** (the same command in PowerShell and in bash):

   ```
   ssh -i ./task_key -p 2223 -o UserKnownHostsFile=./known_hosts alice@localhost
   ```

   Type `yes` if `ssh` asks about the server's key. Does `ssh` ask for a password? Look at the server's
   window: what does it print about your key? Compare the `SHA256:...` there with the one that
   `ssh-keygen` printed in step 2.

5. **Take the key away.** Delete the line from `authorized_keys` and log in again with the same command.
   What happens now?

Stop the server with Ctrl+C.

On Windows, `ssh` refuses a private key file that other users of the computer can read
(`UNPROTECTED PRIVATE KEY FILE`). A key made by `ssh-keygen` in your own folder is fine; if you see this
message, make the key in a folder inside your user folder (for example on the Desktop). If Ctrl+C does
not stop the server on Windows, close its terminal window.

## Expected output

<details>
<summary>Check your answer</summary>

`ssh` logs in at once, without a password. The server's window (your `SHA256:...` is different: every
student makes a new key):

```
[server] a new connection
[server] the client offers the key SHA256:7u25MNFAawN6Gjvw5WCPaIUWNElLlaHXocb/n4CYhbs: it is in authorized_keys
[server] alice is logged in, with the key SHA256:7u25MNFAawN6Gjvw5WCPaIUWNElLlaHXocb/n4CYhbs (signature checked)
```

- The `SHA256:...` code of your key is the same as the one `ssh-keygen` printed in step 2 (Task 4 explains it).
- If you have other keys in `~/.ssh`, `ssh` offers them first and the server refuses them
  (`not in authorized_keys, refused`).
- Without the line in `authorized_keys` (step 5) the server refuses the key, and `ssh` falls back to
  asking for the password.
- The server writes `signature checked`: the client signed something with the private key. What, and why
  a recorded signature is useless to an attacker, is in the lecture, right after the inside of SSH.

</details>

## Run

```
python3 ssh_server.py
ssh-keygen -t ed25519 -f ./task_key -C alice@laptop
ssh -i ./task_key -p 2223 -o UserKnownHostsFile=./known_hosts alice@localhost
```

About 8 minutes. Python 3.8 or newer with `asyncssh`; the OpenSSH client (`ssh`, `ssh-keygen`).
Offline after the install; the server listens on 127.0.0.1 only.
