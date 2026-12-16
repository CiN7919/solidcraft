"""Self and inclusive time per function from a samply profile (+ .syms.json sidecar).
usage: python -I top.py profile.json.gz [filter-substring-for-inclusive] [N]"""
import bisect
import collections
import gzip
import json
import sys

path = sys.argv[1]
flt = sys.argv[2] if len(sys.argv) > 2 else ""
N = int(sys.argv[3]) if len(sys.argv) > 3 else 40
prof = json.load(gzip.open(path))
syms = json.load(open(path.replace(".json.gz", ".json.syms.json")))

# symbol tables per debug name: sorted (rva, name)
strs = syms["string_table"]
tables = {}
for d in syms["data"]:
    ent = sorted((s["rva"], s["size"], strs[s["symbol"]]) for s in d["symbol_table"])
    tables[d["debug_name"]] = ent
libs = prof["libs"]
lib_tables = [tables.get(l.get("debugName")) for l in libs]


def name_of(lib, addr):
    t = lib_tables[lib] if lib is not None and lib < len(lib_tables) else None
    if not t:
        return f"{libs[lib]['name'] if lib is not None else '?'}+{addr:#x}"
    i = bisect.bisect_right(t, (addr, 1 << 62, "")) - 1
    if i >= 0 and t[i][0] <= addr < t[i][0] + max(t[i][1], 1):
        return t[i][2]
    return f"{libs[lib]['name']}+{addr:#x}"


selfc = collections.Counter()
incl = collections.Counter()
total = 0
for th in prof["threads"]:
    ft, fr, st, sm = th["funcTable"], th["frameTable"], th["stackTable"], th["samples"]
    res = th["resourceTable"]
    fcache = {}

    def fname(frame):
        if frame in fcache:
            return fcache[frame]
        func = fr["func"][frame]
        addr = fr["address"][frame]
        r = ft["resource"][func]
        lib = res["lib"][r] if r is not None and r >= 0 else None
        n = name_of(lib, addr) if addr is not None and addr >= 0 else th["stringArray"][ft["name"][func]]
        fcache[frame] = n
        return n

    stacks = sm["stack"]
    weights = sm.get("weight") or [1] * len(stacks)
    for s, w in zip(stacks, weights):
        if s is None:
            continue
        w = w or 1
        total += w
        names = []
        x = s
        while x is not None:
            names.append(fname(st["frame"][x]))
            x = st["prefix"][x]
        if flt and not any(flt in n for n in names):
            continue
        selfc[names[0]] += w
        for n in set(names):
            incl[n] += w

print("total samples", total)
print("--- self")
for n, c in selfc.most_common(N):
    print(f"{c:7d} {100*c/total:5.1f}%  {n[:150]}")
print("--- inclusive")
for n, c in incl.most_common(N):
    print(f"{c:7d} {100*c/total:5.1f}%  {n[:150]}")
