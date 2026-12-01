# Task 4: fingerprints and known_hosts

![Left: ssh-keygen -lf turns the server's public host key (ssh_host_key.pub) into its fingerprint, SHA256:R1vI..., the same text that ssh shows at the first connection. Right: Alice's company remembers three servers in company_known_hosts (git, mail, web); today each server shows a key in today/. Which one changed?](figure.svg)

At the first connection `ssh` showed a **fingerprint** of the server's **host key** (a short hash of the
key) and asked yes or no; after `yes` it remembered the key in `known_hosts`. Alice also has a job from
her company: three servers, and a report that one of them now shows a different key.

## Goal

Compare the fingerprint that `ssh` shows with the one from `ssh-keygen`; find which company server changed
its key; see the warning of the real `ssh` when a key changes.

## Ready for you

- `ssh_server.py`: the SSH server of Tasks 2 and 3, here on port 2224 (user `alice`, made-up password `cat123`).
  With `--new-host-key` it starts with another host key.
- `ssh_host_key.pub` (and `ssh_host_key_new.pub`): the server's public host keys.
  The private files next to them are **test keys, published on GitHub: never use them for a real server.**
- `company_known_hosts`: the three servers Alice's company remembers, one line each:
  name, key type, key.
- `today/`: the keys that the three servers show today, one `.pub` file each.
- `fingerprint.py`: the starter file. It already computes the fingerprints (the same text as
  `ssh-keygen -l`); you only compare them.

## Steps

Install the library once if you have not done Task 2: `pip install asyncssh`. On Windows, type `python`
instead of `python3`.

**Step 1. The fingerprint, as ssh shows it.** Start the server (`python3 ssh_server.py`) in one terminal.
In another terminal, in this folder:

```
ssh-keygen -lf ssh_host_key.pub
ssh -p 2224 -o UserKnownHostsFile=./known_hosts alice@localhost
```

`ssh-keygen -l` prints the fingerprint of a key file. Is it the same as what `ssh` shows at the first
connection? Type `yes`, log in with `cat123`, and `exit`. Look into `./known_hosts`: what did `ssh`
write there? (On Ubuntu and Debian the server's name is hashed, `|1|...`, because their
`/etc/ssh/ssh_config` sets `HashKnownHosts yes`; elsewhere, also on Windows, it is in clear text.)

**Step 2. Which company server changed its key? TODO 1 in `fingerprint.py`.** By hand it would be:

```
ssh-keygen -lf company_known_hosts
ssh-keygen -lf today/git.company.example.pub
```

and so on for every server. `fingerprint.py` does it for you: for each server it has the fingerprint
that the company remembers (`remembered`) and the one the server shows today (`shown`). Compare the two
texts and print one line per server: the name, `remembered`, the remembered fingerprint, `today`,
today's fingerprint, and `same` or `CHANGED`. Run `python3 fingerprint.py`.

<details><summary>Hint</summary>

```python
if remembered == shown:
    print(name, "remembered", remembered, "today", shown, "same")
else:
    print(name, "remembered", remembered, "today", shown, "CHANGED")
done = True
```

</details>

**Step 3. The warning in the real ssh.** Stop the server (Ctrl+C) and start it with another host key:

```
python3 ssh_server.py --new-host-key
```

Connect again with the same `ssh` command as in step 1. What does `ssh` say, and does it let you log in?
Then think: a server shows a new key. When is that harmless, and when is it an attack?

## Expected output

<details>
<summary>Check your answer</summary>

Step 1, `ssh-keygen -lf ssh_host_key.pub` (the same fingerprint as `ssh` showed):

```
256 SHA256:R1vIFDr/Wjs90lUuVQis4j5xVRoSlHuULqWGEf4mMHE TEST host key of Lecture 11, do not use (ED25519)
```

Step 2, `python3 fingerprint.py`:

```
git.company.example remembered SHA256:aWRee8p5VxAwGOxJvIapy5yL8ju1F4mO7Cd2SOUasJg today SHA256:aWRee8p5VxAwGOxJvIapy5yL8ju1F4mO7Cd2SOUasJg same
mail.company.example remembered SHA256:Mv7w/sTKAaTtgAJgrWKU73jnwXhNGoAYJbFxEpu/pAM today SHA256:jLX2495WqInYrBq5pN8F/wB8fP4yrRZAeO/DKA1cWIU CHANGED
web.company.example remembered SHA256:PDC3q+0eXi0+RoEm4M5H2V55HZsEMaLTIcTEF67M4HQ today SHA256:PDC3q+0eXi0+RoEm4M5H2V55HZsEMaLTIcTEF67M4HQ same
```

Step 3, `ssh` with the server's new key:

```
@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
@    WARNING: REMOTE HOST IDENTIFICATION HAS CHANGED!     @
@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
IT IS POSSIBLE THAT SOMEONE IS DOING SOMETHING NASTY!
Someone could be eavesdropping on you right now (man-in-the-middle attack)!
It is also possible that a host key has just been changed.
The fingerprint for the ED25519 key sent by the remote host is
SHA256:cGGd2AqD5DTCCwIuxZEasUtXUWvCvjaIIAhnbk/7i0g.
...
Host key verification failed.
```

- `ssh` and `ssh-keygen` show the same fingerprint: the administrator can publish it, and you compare it.
- `mail.company.example` changed its key. Before anybody accepts the new key, they should ask the
  administrator whether the server was reinstalled.
- With a changed key `ssh` refuses to connect: it cannot tell a reinstalled server from an attacker in
  the middle. To accept the new key after checking it, remove the old line:
  `ssh-keygen -f ./known_hosts -R "[localhost]:2224"`.

</details>

## Run

```
python3 ssh_server.py
ssh-keygen -lf ssh_host_key.pub
ssh -p 2224 -o UserKnownHostsFile=./known_hosts alice@localhost
python3 fingerprint.py
python3 ssh_server.py --new-host-key
```

If Ctrl+C does not stop a program on Windows, close its terminal window.

About 8 minutes. Python 3.8 or newer: `fingerprint.py` needs only the standard library;
`ssh_server.py` needs `asyncssh`. Offline after the install.
