# checks: how the data of the tasks was made

Scripts that made the files of the tasks of Lecture 11. Students do not need them. Running a script again
changes some values (new keys, new random halves): then run the solutions again and update the READMEs
and the slides.

| Script | Makes | Run |
|---|---|---|
| `record_ssh.py` | `recording.json`: three real SSH logins (the OpenSSH client and an `asyncssh` server with the host key of Task 2), with every value of the key exchange and of the key login | `python3 record_ssh.py` (needs `asyncssh`, `ssh`, `ssh-keygen`) |
| `make_ssh_tasks.py` | from `recording.json`: Task 5 (`exchange*.json`, `known_hosts`) and Task 6 (`login_*.json`, `authorized_keys`); the attacker's values from fixed seeds | `python3 make_ssh_tasks.py` |
| `make_task4.py` | Task 4: `company_known_hosts` and `today/*.pub`, from fixed seeds | `python3 make_task4.py` |
| `make_tls_files.py` | the test CA and the shop's certificate and key, into Task 8 and Task 13 (new keys at every run) | `python3 make_tls_files.py` |
| `parse8448.py`, `make_tls_tasks.py` | `rfc8448.json` for Tasks 10, 11 and 12, from the text of RFC 8448, section 3 | see the top of `make_tls_tasks.py` |

The host keys of Tasks 2, 3 and 4 (`ssh_host_key`, `ssh_host_key_new`) were made once with
`ssh-keygen -t ed25519`; the keys in `recording_keys/` were made by `record_ssh.py`. All of them are
**test keys**, published on GitHub: never use them for anything real.

Recorded on 1 December 2026 with OpenSSH 9.6p1 (Ubuntu 24.04) and AsyncSSH 2.24.2.
