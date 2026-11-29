# Task 7: did the log only grow?

![Left: the tree that Bob's monitor saved on 10 November, 4 entries, root 0e166364; entry 2 is the attacker's certificate for bob.example. Right: log A today, 8 entries, root acbf332a; log B today, 8 entries without entry 2, root a16e803c. Question for both: old root + proof hash = new root?](figure.svg)

On 10 November Bob's monitor saved the root of a CT log with 4 entries (`sth-old.txt`); one of them is a certificate for `bob.example` that Bob never asked for. Today the log has 8 entries, and you get two versions of it: log A (4 entries added) and log B (the attacker made it drop that certificate). Find the certificate, then catch the log that removed it.

## Functions in `merkle_ready.py`

```python
entries_a[0]                       # b"0 | 2026-11-02 | Trusty Issuing CA 1 | carol.example | serial ...": one entry, bytes
entries_a[0].decode()              # the same entry as text
"| bob.example |" in line          # True if the text line contains "| bob.example |" (`in` looks for a piece of text inside a longer text)
tree_root(entries_a)               # the root of the Merkle tree over a list of entries (32 bytes)
node_hash(old_root, proof_a)       # the hash of a node from its left and its right child (32 bytes)
```

## Steps

In `check_log.py`, replace the `None`s. Everything is loaded (`entries_a`, `root_a`, `proof_a`, the same for `b`, and `old_root`), and the printing is ready.

1. `not_mine`: be Bob's monitor. The list of every entry of log A, as text, that contains `"| bob.example |"` and not `"| Trusty Issuing CA 1 |"`.
2. `root_ok_a`: is `root_a` the root of the whole tree over `entries_a`?
3. `grew_a`: the old 4 entries are the full left half of the new tree of 8, and `proof_a` is the root of the right half. Does the node over `old_root` and `proof_a` equal `root_a`?
4. `root_ok_b`, `grew_b`: steps 2 and 3 for log B.

<details>
<summary>Check your answer</summary>

```
saved root: 0e166364  log A: acbf332a  log B: a16e803c
1. not mine: 2 | 2026-11-09 | Other CA | bob.example | serial 7a:03:e6:d1:58:bc:22:94
2. root of the 8 entries of log A: True
3. log A only grew: True
4. root of the 8 entries of log B: True
   log B only grew: False
```

- Log B is a correct tree of its own 8 entries: today's root alone shows nothing wrong.
- But it does not grow out of the root Bob's monitor saved, and no hash can repair that (it would need a second preimage of SHA-256).
- A log signs every tree head, so the two signed roots together prove that it cheated.

</details>

## Run

```
python3 check_log.py
```
