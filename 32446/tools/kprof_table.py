"""Stage table (self ms) of the kernel profiler over p102..p816.jsonl, with the 408->816 exponent.
usage: kprof_table.py <dir> [N rows]"""
import collections, json, math, os, sys

d = sys.argv[1]
rows = int(sys.argv[2]) if len(sys.argv) > 2 else 25
sizes = [n for n in (102, 204, 408, 816) if os.path.exists(os.path.join(d, f"p{n}.jsonl"))]
tab = {}
for n in sizes:
    c = collections.Counter()
    for line in open(os.path.join(d, f"p{n}.jsonl"), encoding="utf-8"):
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if r.get("type") == "summary":
            c[r["name"]] += r.get("self_ns", 0)
    tab[n] = c
last = sizes[-1]
names = [k for k, _ in tab[last].most_common(rows)]
print("stage".ljust(60) + "".join(f"{n:>9}" for n in sizes) + "   exp")
for k in names:
    vals = [tab[n][k] / 1e6 for n in sizes]
    e = ""
    if len(sizes) >= 2 and vals[-2] > 0 and vals[-1] > 0:
        e = f"{math.log(vals[-1] / vals[-2]) / math.log(sizes[-1] / sizes[-2]):5.2f}"
    print(k[:60].ljust(60) + "".join(f"{v:9.0f}" for v in vals) + "   " + e)
tot = [sum(tab[n].values()) / 1e6 for n in sizes]
print("TOTAL self".ljust(60) + "".join(f"{v:9.0f}" for v in tot))
