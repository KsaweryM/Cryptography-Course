# Task 5: a tunnel to the database

![Alice's laptop and the company's server. On the server, the orders database (db_service.py) listens only on the server's own address, port 5433, so nobody from outside can reach it. Alice runs ssh -L 15433:localhost:5433: her laptop's port 15433 becomes the near end of a tunnel; the SSH server (ssh_server.py, port 2225) opens the connection to the database for her. The attacker (attacker_relay.py, port 9025) sits on the path of the SSH connection. What does the attacker see of the database query?](figure.svg)

The company keeps its orders in a database on the server. The database speaks plain text, and it
listens only on the server's own address (localhost), so that nobody from the internet can reach it. Alice
needs the list of orders at home. She does not open the database to the internet: she lets `ssh` carry
her connection through the SSH connection she already has. This is a **tunnel** (port forwarding), a part
of OpenSSH: `ssh -L <port here>:<host as the server sees it>:<port there>`.

Here everything runs on your computer: the database, the SSH server, the attacker on the path and the
tunnel. (On your computer you could reach the database directly, because the server is your own
computer; on a real server you could not.)

## Goal

Open an SSH tunnel to the database, read the orders through it, and see what the attacker on the path
sees, with and without the tunnel.

## Ready for you

- `db_service.py`: the orders database, on 127.0.0.1:5433 only, plain text.
- `db_client.py`: sends the query `SELECT * FROM orders` to a port and prints the answer.
- `ssh_server.py`: the SSH server of the earlier tasks, here on port 2225 (user `alice`, made-up password
  `cat123`). It allows tunnels, but only to this computer. `ssh_host_key` is a **test key**, published on
  GitHub: never use it for a real server.
- `attacker_relay.py`: the attacker on the path: passes every byte on and prints it.

There is no code to write in this task. Everything listens on 127.0.0.1 only.

## Steps

Install the library once if you have not done it before: `pip install asyncssh` (on Windows:
`py -m pip install asyncssh`). Open terminals in this folder; on Windows type `python` instead of `python3`.

1. **The database and the server.** In two terminals:

   ```
   python3 db_service.py
   python3 ssh_server.py
   ```

2. **The attacker on the path of the SSH connection.** In a third terminal:

   ```
   python3 attacker_relay.py 9025 2225
   ```

3. **The tunnel.** In a fourth terminal (the same command in PowerShell and in bash):

   ```
   ssh -N -L 15433:localhost:5433 -p 9025 -o UserKnownHostsFile=./known_hosts alice@localhost
   ```

   Type `yes` if asked about the key, then the password `cat123`. `-N` means: no shell, only the tunnel;
   the command stays open while the tunnel is up. `-L 15433:localhost:5433` means: port 15433 on this
   computer leads to `localhost:5433` as the server sees it.

4. **Use the tunnel.** In a fifth terminal: `python3 db_client.py 15433`. Look at the windows of the server
   and of the database: who connected to the database?

5. **The attacker's window.** Can you find the query `SELECT * FROM orders` or a line of the answer?

6. **Without the tunnel.** Stop the attacker (Ctrl+C) and put him in front of the database itself:
   `python3 attacker_relay.py 9433 5433`, then `python3 db_client.py 9433`. What does he see now?

Stop everything with Ctrl+C. If Ctrl+C does not stop a program on Windows, close its terminal window.

## Expected output

<details>
<summary>Check your answer</summary>

`python3 db_client.py 15433` (through the tunnel):

```
id    user    item               price
1001  alice   1 cat bed            39.90
1002  bob     2 cans of tuna        5.80
1003  carol   1 scratching post    24.50
```

The server's window: `[server] tunnel: a connection to localhost:5433 through SSH`; the database's window:
`[db] query: SELECT * FROM orders`.

- Through the tunnel the attacker sees only SSH: the version lines, the names of the algorithms, then
  noise. The query and the orders are not readable.
- Without the tunnel (step 6) his window shows the query and every order in clear text:

```
[attacker] client -> server, 21 bytes:
      SELECT * FROM orders.
```

- The database did not have to be opened to the internet, and it did not have to learn any encryption:
  SSH protected the connection on the way.

</details>

## Run

```
python3 db_service.py
python3 ssh_server.py
python3 attacker_relay.py 9025 2225
ssh -N -L 15433:localhost:5433 -p 9025 -o UserKnownHostsFile=./known_hosts alice@localhost
python3 db_client.py 15433
```

About 8 minutes. Python 3.8 or newer with `asyncssh`; the OpenSSH client. Offline after the install.
