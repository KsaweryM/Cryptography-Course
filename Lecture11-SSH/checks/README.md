# checks: how the data of the tasks was made

Scripts that made the files of the tasks of Lecture 11. Students do not need them. Running a script again
changes some values: then run the solutions again and update the READMEs and the slides.

| Script | Makes | Run |
|---|---|---|
| `make_task4.py` | Task 4: `company_known_hosts` and `today/*.pub`, from fixed seeds | `python3 make_task4.py` |

The host keys of Tasks 2 to 5 (`ssh_host_key`, `ssh_host_key_new`) were made once with
`ssh-keygen -t ed25519`. All of them are **test keys**, published on GitHub: never use them for anything
real.

Checked on 1 December 2026 with OpenSSH 9.6p1 (Ubuntu 24.04) and AsyncSSH 2.24.2.
