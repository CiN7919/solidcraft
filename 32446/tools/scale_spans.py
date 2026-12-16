"""#32446: which profile spans grow faster than linearly with the rim count (cs/p<n>.jsonl summaries)."""
import json
from collections import defaultdict

D = sys.argv[1] if len(sys.argv) > 1 else "."
NS = [102, 204, 408, 816]
self_ms = {n: defaultdict(float) for n in NS}
count = {n: defaultdict(int) for n in NS}
for n in NS:
    for line in open(f"{D}/p{n}.jsonl", encoding="utf-8"):
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if r.get("type") == "summary":
            self_ms[n][r["name"]] += r["self_ns"] / 1e6
            count[n][r["name"]] += r["count"]
tot = {n: sum(self_ms[n].values()) for n in NS}
print("total self ms:", {n: round(tot[n]) for n in NS})
names = sorted(self_ms[816], key=lambda k: -self_ms[816][k])[:25]
print(f"{'span':45} " + " ".join(f"{n:>9}" for n in NS) + "  ratio816/408  calls816/408")
for k in names:
    a, b = self_ms[408][k], self_ms[816][k]
    ca, cb = count[408][k], count[816][k]
    print(f"{k[:45]:45} " + " ".join(f"{self_ms[n][k]:9.0f}" for n in NS)
          + f"  {b / a if a else float('nan'):6.2f}  {cb / ca if ca else float('nan'):6.2f}")
