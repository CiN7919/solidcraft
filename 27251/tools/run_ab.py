"""Alternating A/B runs of the cavity cases with release solidcraft-cli builds.
usage: python -I run_ab.py OUTDIR RUNS label=exe [label=exe ...]
Each run: the case script plus, on the last run, an STL (fine) and STEP export of the result.
Prints a JSON line per run; results.json collects them."""
import json, subprocess, sys, time, pathlib, statistics, os
out = pathlib.Path(sys.argv[1]); runs = int(sys.argv[2])
bins = dict(a.split('=', 1) for a in sys.argv[3:])
here = pathlib.Path(__file__).resolve().parent
only = os.environ.get('CASES', '').split(',') if os.environ.get('CASES') else None
noexport = os.environ.get('NOEXPORT', '')
first = int(os.environ.get('FIRST_RUN', '0'))
cases = sorted(p for p in here.glob('case-*.json') if 'vertex-ring' not in p.name and (only is None or p.stem[5:] in only))
res = []
for i in range(first, runs):
    for case in cases:
        name = case.stem[5:]
        for label, exe in (bins.items() if i % 2 == 0 else reversed(list(bins.items()))):
            d = json.loads(case.read_text())
            if i == runs - 1 and not (noexport and noexport in name):
                od = out / label; od.mkdir(parents=True, exist_ok=True)
                d['commands'] += [{"command": "file.export_stl", "params": {"path": str(od / f"{name}.stl"), "quality": "fine"}},
                                  {"command": "file.export", "params": {"path": str(od / f"{name}.step"), "format": "step"}}]
            tmp = out / f"_{label}_{name}.json"; out.mkdir(parents=True, exist_ok=True); tmp.write_text(json.dumps(d))
            t = time.perf_counter()
            p = subprocess.run([exe, 'run', str(tmp), '--results'], capture_output=True, text=True)
            wall = time.perf_counter() - t
            r = {"case": name, "label": label, "run": i, "wall_s": round(wall, 3), "exit": p.returncode,
                 "stdout": p.stdout, "stderr": p.stderr[-3000:]}
            res.append(r); print(json.dumps({k: r[k] for k in ("case", "label", "run", "wall_s", "exit")}), flush=True)
(out / os.environ.get('RESULTS', 'results.json')).write_text(json.dumps(res, indent=1))
for name in sorted({r['case'] for r in res}):
    print(name, {l: statistics.median(r['wall_s'] for r in res if r['case'] == name and r['label'] == l) for l in bins})
