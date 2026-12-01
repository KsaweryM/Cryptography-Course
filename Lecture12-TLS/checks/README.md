# checks: how the data of the tasks was made

Scripts that made the files of the tasks of Lecture 12. Students do not need them. Running a script again
changes some values: then run the solutions again and update the READMEs and the slides.

| Script | Makes | Run |
|---|---|---|
| `make_tls_files.py` | the test CA (*Lecture 12 Test CA*) and the shop's certificate and key, into Task 2 and Task 5; `ca.pem` and the four certificates of the test servers into `Task4/servers/` (new keys at every run) | `python3 make_tls_files.py` |

The keys in `tls/`, the shop's `shop_key.pem` and the keys in `Task4/servers/` are **test keys**, published on GitHub: never use them
for anything real. The certificates are valid until 31 December 2028.
