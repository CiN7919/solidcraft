"""#32448 examples: each case on main's CLI and the PR's (median time of RUNS runs), the steps that
fail (as the app shows them: the feature refused, the rest of the design built), the measure after
the run, and a 3MF export for the images.

A failing step stops a CLI run, so it is recorded and the run is repeated without it, until the
script builds: what remains is the design a user is left with.

usage: python -I run_cases.py MAIN_CLI PR_CLI OUTDIR [RUNS]
"""
import json, pathlib, statistics, subprocess, sys, time

main_cli, pr_cli, out = sys.argv[1], sys.argv[2], pathlib.Path(sys.argv[3])
runs = int(sys.argv[4]) if len(sys.argv) > 4 else 3
here = pathlib.Path(__file__).resolve().parent
out.mkdir(parents=True, exist_ok=True)
cases = json.load(open(here / "cases.json"))
report = {}


def run(cli, steps, script):
    json.dump({"commands": steps}, open(script, "w"))
    t = time.perf_counter()
    r = subprocess.run([cli, "run", str(script), "--results"], capture_output=True, text=True)
    dt = time.perf_counter() - t
    try:
        d = json.loads(r.stdout)
    except ValueError:
        print("NOJSON", r.returncode, r.stdout[-300:], r.stderr[-300:])
        sys.exit(1)
    return d, dt


for name, c in cases.items():
    report[name] = {}
    for side, cli in (("main", main_cli), ("pr", pr_cli)):
        mf = out / f"{name}_{side}.3mf"
        script = out / f"{name}_{side}.json"
        steps = c["steps"] + [
            {"command": "inspect.measure", "params": {}},
            {"command": "file.export_3mf", "params": {"path": str(mf)}},
        ]
        failed = []
        while True:
            d, _ = run(cli, steps, script)
            e = d.get("error") if isinstance(d, dict) else None
            if not e:
                break
            k = e["step"] - 1 if isinstance(e, dict) and "step" in e else None
            if k is None or k >= len(steps) - 2:
                print(f"FAILED_{name}_{side}", e)
                sys.exit(1)
            failed.append((steps[k]["command"], str(e.get("error", e))[:200]))
            steps = steps[:k] + steps[k + 1:]
        times = [dt for _, dt in (run(cli, steps, script) for _ in range(runs))]
        rows = d.get("results", []) if isinstance(d, dict) else d
        meas = rows[-2] if len(rows) >= 2 else {}
        report[name][side] = {"median_s": round(statistics.median(times), 3), "failed": failed, "measure": meas, "has_3mf": mf.exists()}
        print(name, side, f"{statistics.median(times):.3f}s", "failed:", failed, "3mf:", mf.exists())
        print("   measure:", json.dumps(meas)[:500])
json.dump(report, open(out / "report.json", "w"), indent=1)
print("done")
