"""Median solid.shell time (ms) of each example script, RUNS alternating runs per build.
usage: python time_examples.py RUNS name=cli ... -- script.json ..."""
import json, subprocess, sys, statistics, os, tempfile
i = sys.argv.index("--"); runs = int(sys.argv[1]); builds = [a.split("=", 1) for a in sys.argv[2:i]]; scripts = sys.argv[i+1:]
tmp = tempfile.mkdtemp()
for sc in scripts:
    t = {n: [] for n, _ in builds}
    for r in range(runs):
        for n, cli in builds:
            out = os.path.join(tmp, "r.json")
            p = subprocess.run([cli, "run", sc, "--timings", "--json-out", out], capture_output=True, text=True)
            if p.returncode: print(sc, n, "FAILED", p.stderr[-300:]); continue
            d = json.load(open(out)); t[n].append(sum(x["ms"] for x in d["timings"] if x["command"] == "solid.shell"))
    print(os.path.basename(sc), " ".join(f"{n}={statistics.median(v):.0f}ms {[round(x) for x in v]}" for n, v in t.items() if v))
