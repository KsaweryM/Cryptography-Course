# Task 5: is Bob's certificate in the log?

![A Merkle tree of 8 entries of a CT log, certificates for www.nhs.uk, www.python.org, alice.example, carol.example, dave.example, bob.example, www.apple.com and www.coventry.ac.uk. Step 2: the leaves H(entry). Step 3: up to the root; is it the signed root? Step 4: the proof for bob.example is 3 hashes (teal): the leaf of dave.example, the right node of level 1 and the left node of level 2; the path from bob.example up to the root is orange.](figure.svg)

A small CT log holds 8 certificates and has signed the root of its Merkle tree. Build the tree yourself and
check the root, then check the log's short proof that Bob's certificate is in it, and see what the same proof
says about a certificate that the attacker made.

## Steps

Open `merkle.py` next to this README. You fill in the `None`s; everything else is ready. Run the file after
every step: it prints what it has and `not done yet` for the rest.

**Step 1. Read what is ready.** `H(data)` is SHA-256 (Lecture 6): bytes in, 32 bytes out. `ENTRIES` are the 8
entries of the log (a real log keeps whole certificates; here, only their names), and `SIGNED_ROOT` is the root
that the log signed, in hex. `+` glues two byte strings together.

**Step 2. The leaves: `leaves`.** A leaf is the hash of one entry. Make a list with `H(ENTRIES[i])` for every
entry, in the same order:

```python
leaves = []
for i in range(len(ENTRIES)):
    leaves.append(H(ENTRIES[i]))
```

Run the file: 8 leaves.

**Step 3. Up to the root: `parents`.** Each level is made from the one below: the parent of a pair is the hash
of the two glued together, left first. The loop that goes up level by level is ready; you make one level,
`parents`, from the level below, `level`:

```python
parents = []
for i in range(0, len(level), 2):          # i = 0, 2, 4, ...: the left one of each pair
    parents.append(H(level[i] + level[i + 1]))
```

Run the file: levels of 4, 2 and 1 hashes, then your root next to the signed root. Are they the same?

**Step 4. Check the proof: `root_from_proof`.** Alice does not want to download the whole log. The log sends
her only `PROOF`: one hash per level, from the bottom up, and on which side it stands. Alice starts with the
hash of Bob's certificate and goes up; on every level she glues her hash to the hash from the proof, on the
side the proof says:

```python
h = H(entry)
for k in range(len(proof)):
    side = proof[k][0]
    other = bytes.fromhex(proof[k][1])
    if side == "left":
        h = H(other + h)            # the proof's hash is on the left
    else:
        h = H(h + other)            # the proof's hash is on the right
return h
```

Run the file: does the root from the proof equal the signed root? The file then tries the same proof with a
certificate for `bob.example` that the attacker made.

**Step 5. Think.**
- Which nodes of the figure are the three hashes of the proof?
- Why does the attacker's certificate not reach the signed root? What would the attacker need to find?
- How many hashes would a proof have for a log of a million entries? And of a billion?

<details>
<summary>Check your answer</summary>

```
leaf 0 : 7999b765b91ab240 ...
leaf 1 : c280fa4460d29f1c ...
leaf 2 : 0e6083c413cab949 ...
leaf 3 : b71fd1c1200812f6 ...
leaf 4 : b5b9a5bab05fcf76 ...
leaf 5 : 0e51ddb2ce3b84cf ...
leaf 6 : 9f00889fde23355a ...
leaf 7 : e224ec6e78de903e ...
level of 4 : 904c5a4f1fbc3d3f ...
level of 2 : 3ad658bc9a54fe26 ...
level of 1 : 6391e96aeceb9da1 ...
root       : 6391e96aeceb9da1c7a55f3c2133a178424c95810ee4963c35813817a46bb756
signed root: 6391e96aeceb9da1c7a55f3c2133a178424c95810ee4963c35813817a46bb756
the same   : True
Bob's certificate, root from the proof: 6391e96aeceb9da1 ... in the log: True
the attacker's certificate, root from the proof: 8af1b0e123c9b40f ... in the log: False
```

- The proof: the leaf of `dave.example` (on the left of Bob's leaf), the parent of `www.apple.com` and
  `www.coventry.ac.uk` (on the right), and the left half of the tree (on the left). With them, Alice computes the
  orange path herself.
- The attacker's certificate has another hash, so every hash above it changes, up to the root. To reach the
  signed root, the attacker would need another input with the same SHA-256 hash as Bob's certificate, which
  nobody can find.
- One hash per level: a million entries need 20 hashes (2^20 is about a million), a billion need 30. Alice
  downloads about 1 KB instead of the whole log.
- Simplified: a real log (RFC 6962) puts one byte in front, `00` before an entry and `01` before two hashes, so
  that a leaf can never look like an inner node.

</details>

## Run

In a terminal opened in this folder (only Python 3, nothing to install):

```
python3 merkle.py
```
