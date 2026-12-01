import re, json, sys
txt = open(sys.argv[1]).read()
sec = txt[txt.index("3.  Simple 1-RTT Handshake\n\n   In this"):txt.index("4.  Resumed 0-RTT Handshake\n\n")]
lines = [l for l in sec.split("\n") if not l.startswith("RFC 8448") and not l.startswith("Thomson") and l.strip() != "\x0c"]
out = []
step = None; field = None; hexs = []
def flush():
    global field, hexs
    if field is not None:
        out.append([step, field, "".join(hexs)])
    field = None; hexs = []
for l in lines:
    m = re.match(r"^   \{(client|server)\}\s+(.*)$", l)
    if m:
        flush(); step = m.group(1) + ": " + m.group(2).rstrip(":"); continue
    m = re.match(r"^      ([A-Za-z][A-Za-z ]*?) \((\d+) octets\):\s*(.*)$", l)
    if m:
        flush(); field = m.group(1); hexs = [m.group(3).replace(" ", "")]; continue
    if field is not None and re.match(r"^\s+([0-9a-f]{2}( |$))+", l):
        hexs.append(l.strip().replace(" ", "")); continue
    if field is not None and l.strip() == "":
        continue
    flush()
flush()
json.dump(out, open("rfc8448_s3.json", "w"), indent=0)
for s, f, h in out:
    print(s[:60], "|", f, len(h)//2)
