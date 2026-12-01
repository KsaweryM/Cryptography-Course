# Task 1: the attacker reads your password

![Three windows on one computer. The server (login_server.py) waits on port 2323. The attacker (attacker_relay.py) waits on port 9023 and passes everything on to port 2323, as a router on the path would. The client (login_client.py) connects to port 9023, so every byte goes through the attacker. What will the attacker's window show when Alice logs in?](figure.svg)

Alice, the IT administrator of a small company, logs in to the company's server from a cafe to restart
the website. The login works like the old telnet: everything goes over the network as it is. The cafe's
Wi-Fi is encrypted, but only from the laptop to the cafe's router; after it, every router on the path (the
cafe owner's, the internet provider's, any other) passes the data on in clear text. The attacker runs one
of them. Here all three run on your computer: the server, the attacker on the path, and the client.

## Goal

Log in to the server through the attacker and see what he sees.

## Ready for you

- `login_server.py`: the server, on port 2323. Its shell is **fake**: it knows `help`, `ls`, `cat <file>`,
  `whoami`, `restart` and `exit`, and answers them with ready text. It never runs a real command.
- `login_client.py`: the client. It shows what the server sends and sends what you type.
- `attacker_relay.py`: the attacker on the path. He waits for the client on one port, connects to the
  server on another, passes every byte on unchanged and prints it. A byte that is a letter, a digit or a sign is printed as it is,
  any other byte as a dot.

There is no code to write in this task. All three programs listen on 127.0.0.1 only: nobody else on
your network can connect to them.

> Use the made-up password **`cat123`**. Never type a real password into these programs.

## Steps

Open **three terminals** in this folder (on Windows: PowerShell, then `cd` into the folder). On Windows,
type `python` instead of `python3` in all commands below.

1. **The server.** In the first terminal:

   ```
   python3 login_server.py
   ```

2. **The attacker.** In the second terminal: wait for the client on port 9023, pass everything to port 2323.

   ```
   python3 attacker_relay.py 9023 2323
   ```

3. **Alice.** In the third terminal: connect to the attacker's port, not to the server's.

   ```
   python3 login_client.py 9023
   ```

   Log in as `alice` with the password `cat123`. The password is not shown while you type it. Then try
   `ls`, `cat error.log`, `restart` and `exit`.

4. **Look at the attacker's window.** Before you look, guess: will he see the password, even though your own
   screen did not show it? Will he see the commands? The answers of the server?

Stop all three programs with Ctrl+C when you are done.

## Expected output

<details>
<summary>Check your answer</summary>

Part of the attacker's window (a dot is a byte that is not a letter, here the end of a line):

```
[attacker] a new connection: client <-> attacker <-> server (port 2323)
[attacker] server -> client, 47 bytes:
      server.company.example (no encryption)..login: 
[attacker] client -> server, 6 bytes:
      alice.
[attacker] server -> client, 10 bytes:
      password: 
[attacker] client -> server, 7 bytes:
      cat123.
[attacker] server -> client, 28 bytes:
      Welcome, alice. Type help...
[attacker] server -> client, 16 bytes:
      alice@server:~$ 
[attacker] client -> server, 14 bytes:
      cat error.log.
[attacker] server -> client, 85 bytes:
      21:02:13 website: out of memory, stopped..21:02:14 website: 503 
      Service Unavailable..
```

- The attacker sees the user name, the password and every command, letter by letter, and every answer of the
  server.
- Hiding the password on Alice's screen protects it only from somebody looking over her shoulder, not
  from the network.

</details>

## Run

```
python3 login_server.py
python3 attacker_relay.py 9023 2323
python3 login_client.py 9023
```

If Ctrl+C does not stop a program on Windows, close its terminal window.

About 8 minutes. Python 3.8 or newer, only the standard library; works offline.
