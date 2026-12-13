"""#30363 final measurements: main against the PR, default export and `curved_faces: chord`.

Cases (all within the PR's topic, curved faces that are narrow or far from their axis):
  strip  - the reporter's strip of #25950: 120 x 3 mm revolved 45 deg at R 5880 mm
  arch   - 12 sheets 0.75 x 900 mm at R 6000 mm swept 60 deg, and 6 rafters (18 bodies)
  sheet  - one sheet 0.75 x 900 mm at R 6000 mm swept 60 deg
  short  - one sheet 3 x 120 mm at R 6000 mm swept 45 deg

Per case and build: triangles, 3MF size, time (median of 3 runs, the builds alternating),
whether the mesh is closed, and for the single sheets the worst centroid sag off the cylinders.
Every run checks its own output and stops with FAILED_<what> on the first bad one (rule 34).

python measure.py <main cli> <pr cli>
"""
import json, math, os, re, statistics, subprocess, sys, time, zipfile

MAIN, PR = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)


def sheet(t, length, deg, r=6000.0):
    return [
        {"command": "sketch.create", "params": {"plane": {"origin": [0, 0, 0], "x_dir": [-1, 0, 0], "y_dir": [0, -1, 0]}, "name": "S"}},
        {"command": "sketch.line", "params": {"points": [[0, r], [length, r], [length, r + t], [0, r + t]], "closed": True}},
        {"command": "sketch.finish", "params": {}},
        {"command": "solid.revolve", "params": {"sketch": "S", "axis": "x", "angle": f"{deg} deg", "name": "R", "body_name": "R"}},
    ]


def from_file(path):
    cmds = json.load(open(path))["commands"]
    return [c for c in cmds if c.get("command") not in ("file.export", "file.save_mesh", "file.save")]


CASES = {
    "strip": (from_file(os.path.join(SRC, "strip_revolve.json")), (5880.0, 5883.0)),
    "arch": (from_file(os.path.join(SRC, "arch", "arch.json")), None),
    "sheet": (sheet(0.75, 900, 60), (6000.0, 6000.75)),
    "short": (sheet(3, 120, 45), (6000.0, 6003.0)),
}
VARIANTS = [
    ("main", MAIN, {}),
    ("pr", PR, {}),
    ("pr-chord", PR, {"curved_faces": "chord"}),
    ("main-compact", MAIN, {"flat_faces": "compact"}),
    ("pr-compact", PR, {"flat_faces": "compact"}),
    ("pr-compact-chord", PR, {"flat_faces": "compact", "curved_faces": "chord"}),
]


def run(case, name, exe, extra):
    cmds, radii = CASES[case]
    out = os.path.join(HERE, f"{case}_{name}.3mf")
    js = os.path.join(HERE, f"{case}_{name}.json")
    exp = {"command": "file.export", "params": {"path": out, **extra}}
    json.dump({"commands": cmds + [exp]}, open(js, "w"))
    if os.path.exists(out):
        os.remove(out)
    t0 = time.perf_counter()
    r = subprocess.run([exe, "run", js, "--quiet"], capture_output=True, text=True)
    dt = time.perf_counter() - t0
    if r.returncode != 0 or not os.path.exists(out):
        print(f"FAILED_run {case} {name} rc={r.returncode} {r.stderr[-600:]}", flush=True)
        sys.exit(1)
    z = zipfile.ZipFile(out)
    x = "".join(z.read(n).decode() for n in z.namelist() if n.endswith(".model"))
    tris, closed, sag = 0, True, 0.0
    # each <mesh> is one object: its vertices are indexed from 0
    for mesh in re.findall(r"<mesh>(.*?)</mesh>", x, re.S):
        vs = [tuple(map(float, v)) for v in re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', mesh)]
        ts = [tuple(map(int, v)) for v in re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', mesh)]
        tris += len(ts)
        e = {}
        for a, b, c in ts:
            for u, v in ((a, b), (b, c), (c, a)):
                k = (min(u, v), max(u, v))
                e[k] = e.get(k, 0) + 1
        closed &= all(n == 2 for n in e.values())
        if radii:
            for a, b, c in ts:
                p = [vs[a], vs[b], vs[c]]
                for cyl in radii:
                    if all(abs(math.hypot(q[1], q[2]) - cyl) < 1e-3 for q in p):
                        cy = sum(q[1] for q in p) / 3
                        cz = sum(q[2] for q in p) / 3
                        sag = max(sag, cyl - math.hypot(cy, cz))
    if not closed:
        print(f"FAILED_closed {case} {name}", flush=True)
        sys.exit(1)
    if tris == 0:
        print(f"FAILED_empty {case} {name}", flush=True)
        sys.exit(1)
    return tris, os.path.getsize(out), dt, sag


results = {}
for case in CASES:
    for i in range(3):
        for name, exe, extra in VARIANTS:
            tris, size, dt, sag = run(case, name, exe, extra)
            prev = results.setdefault((case, name), {"tris": tris, "size": size, "sag": sag, "t": []})
            if prev["tris"] != tris:
                print(f"FAILED_unstable {case} {name}: {prev['tris']} then {tris}", flush=True)
                sys.exit(1)
            prev["t"].append(dt)
            print(f"{case} {name} run{i + 1}: {tris} tris, {size} B, {dt:.2f} s, sag {sag:.3f}", flush=True)
    for old, new in (("main", "pr"), ("main-compact", "pr-compact")):
        m, p = results[(case, old)], results[(case, new)]
        if m["tris"] == p["tris"] and m["size"] == p["size"]:
            continue
        print(f"FAILED_default_moved {case} {new}: {m['tris']} then {p['tris']}", flush=True)
        sys.exit(1)

print("\ncase | variant | triangles | 3MF bytes | median s (3 runs) | worst sag mm")
for (case, name), r in results.items():
    print(f"{case} | {name} | {r['tris']} | {r['size']} | {statistics.median(r['t']):.2f} | {r['sag']:.3f}")
print("ALL_OK")
