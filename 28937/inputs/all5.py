"""#28937 bolt_nut check: 5 alternating runs of main CLI on main's script, PR CLI on main's script
(the option unused: must cost nothing) and PR CLI on the PR's script (clearance 0.3 mm); wall time
and per-command ms from --timings, medians."""
import json, statistics, subprocess, sys, time, pathlib
M, P, case = sys.argv[1], sys.argv[2], sys.argv[3]
w = pathlib.Path(__file__).resolve().parent / "timing"
variants = [("main", M, w / f"main_{case}.json"), ("pr_unused", P, w / f"main_{case}.json"), ("pr", P, w / f"pr_{case}.json")]
res = {v[0]: {"wall": [], "cmds": []} for v in variants}
for run in range(5):
    for name, cli, script in variants:
        t = time.perf_counter()
        r = subprocess.run([cli, "run", str(script), "--timings"], capture_output=True, text=True)
        dt = time.perf_counter() - t
        if r.returncode != 0:
            print("FAILED", name, r.stderr[-300:]); sys.exit(1)
        tm = json.loads(r.stdout[r.stdout.index("{"):])
        res[name]["wall"].append(dt); res[name]["cmds"].append([c["ms"] for c in tm["timings"]])
        print(name, run + 1, f"{dt:.2f} s", [round(c["ms"]) for c in tm["timings"]], flush=True)
for name, r in res.items():
    per = [round(statistics.median(x)) for x in zip(*r["cmds"])]
    print(f"{case} {name}: wall median {statistics.median(r['wall']):.2f} s, per-command medians {per}")
