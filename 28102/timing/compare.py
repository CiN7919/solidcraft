"""Run each script on several solidcraft-cli builds, RUNS alternating runs, and compare.
usage: python compare.py RUNS name=cli ... -- script.json ...
Prints per build the median time of the pattern command, the faces, the volume, the fine STL's
triangle count, whether it is closed, and a hash of its triangles sorted (the face order may differ
between builds, the triangles themselves must not)."""
import json, subprocess, sys, statistics, os, struct, hashlib, collections, tempfile
i = sys.argv.index("--"); runs = int(sys.argv[1]); builds = [a.split("=", 1) for a in sys.argv[2:i]]
tmp = tempfile.mkdtemp()
def stl(path):
    d = open(path, "rb").read(); n = struct.unpack("<I", d[80:84])[0]; tris = []; edges = collections.Counter()
    for k in range(n):
        o = 84 + 50 * k + 12
        v = tuple(sorted(tuple(round(c, 4) for c in struct.unpack("<3f", d[o + 12 * j:o + 12 * j + 12])) for j in range(3)))
        tris.append(v)
        for a, b in ((0, 1), (1, 2), (0, 2)): edges[(v[a], v[b])] += 1
    return n, all(c == 2 for c in edges.values()), hashlib.sha256(repr(sorted(tris)).encode()).hexdigest()[:12]
for sc in sys.argv[i + 1:]:
    cmds = json.load(open(sc))["commands"]
    t = {n: [] for n, _ in builds}; q = {}
    for r in range(runs):
        for n, cli in builds:
            p_stl = os.path.join(tmp, f"{n}.stl"); out = os.path.join(tmp, "r.json"); s = os.path.join(tmp, "s.json")
            json.dump({"commands": cmds + [{"command": "inspect.measure", "params": {}},
                       {"command": "file.export_stl", "params": {"path": p_stl, "quality": "fine"}}]}, open(s, "w"))
            p = subprocess.run([cli, "run", s, "--timings", "--results", "--json-out", out], capture_output=True, text=True)
            if p.returncode: q[n] = "FAILED " + p.stderr[-200:].replace("\n", " "); continue
            d = json.load(open(out))
            t[n].append(sum(x["ms"] for x in d["timings"] if x["command"].startswith("solid.pattern")))
            if r == 0:
                m = [x for x in d["results"] if "bodies" in json.dumps(x)][-1]; m = m.get("result", m)
                q[n] = (m["total"]["faces"], round(m["total"]["volume_mm3"], 4), *stl(p_stl))
    print(f"## {os.path.basename(sc)}")
    for n, _ in builds:
        med = f"{statistics.median(t[n]) / 1000:.2f} s {[round(x / 1000, 2) for x in t[n]]}" if t[n] else "-"
        print(f"  {n:8s} pattern={med} | faces, volume, tris, closed, sorted-tris hash = {q.get(n)}")
    print("  OUTPUT", "IDENTICAL" if len({repr(v) for v in q.values()}) == 1 else "DIFFERENT", flush=True)
