"""#34749 hard shell examples: recipes, then each run on main and on the fix, with times.

python shells.py <cli_main> <cli_fix> > results.txt
Every case is a shell through a loft of tangent spline faces (the PR's topic).
"""
import json
import math
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
DOME = "dome_25995.sc"  # the #25995 dome (gen_dome.py of that issue), saved as a design
STEP = "testkoerper.step"  # the file attached to #20595


def unit(v):
    n = math.sqrt(sum(c * c for c in v))
    return [c / n for c in v]


def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def frame(origin, axis):
    """A sketch plane through `origin` square to `axis`."""
    axis = unit(axis)
    helper = [0, 0, 1] if abs(axis[2]) < 0.9 else [1, 0, 0]
    x = unit(cross(helper, axis))
    y = cross(axis, x)
    return {"origin": origin, "x_dir": x, "y_dir": y}


def loft(sections, base, axis, step):
    """Sections along `axis` from `base`, `step` apart; returns commands and section centres."""
    cmds, centres = [], []
    for i, (kind, params) in enumerate(sections):
        o = [base[j] + unit(axis)[j] * step * i for j in range(3)]
        centres.append(o)
        cmds += [
            {"command": "sketch.create", "params": {"plane": frame(o, axis), "name": f"S{i}"}},
            {"command": kind, "params": params},
            {"command": "sketch.finish", "params": {}},
        ]
    cmds.append({"command": "solid.loft", "params": {"sections": [{"sketch": f"S{i}"} for i in range(len(sections))]}})
    return cmds, centres


def shell(faces, t, body=None, chain=True):
    p = {"faces": faces, "thickness": f"{t} mm", "direction": "inside", "tangent_chain": chain}
    if body:
        p["body"] = body
    return {"command": "solid.shell", "params": p}


CASES = []

# 1. The dome of ticket #5804, three different open faces, three walls.
for name, pt in [("dome end", [182, 0, -7.87]), ("dome start", [0, 0, -8.3]), ("dome side", [168.27, 8.17, -20])]:
    for t in (2, 1, 0.5):
        CASES.append((f"{name} {t} mm", DOME, [shell([pt], t, "L")]))

# 2. The file of issue #20595: the circle end open, walls up to 4 mm.
imp = {"command": "file.insert_step", "params": {"path": STEP}}
for t in (2, 2.5, 3, 4):
    CASES.append((f"issue circle {t} mm", None, [imp, shell([[0, 0, 30]], t, "testkörper")]))

# 3. Four sections (circle, rounded rectangle, ellipse, circle) along a tilted axis far from the
#    origin, both ends open.
sections = [
    ("sketch.circle.center", {"center": [0, 0], "radius": 30}),
    ("sketch.rectangle.rounded", {"p0": [-45, -20], "p1": [45, 20], "radius": 8}),
    ("sketch.ellipse", {"center": [0, 0], "major": [35, 0], "minor_radius": 18}),
    ("sketch.circle.center", {"center": [0, 0], "radius": 20}),
]
base, axis = [500, 300, 200], [0.3, 0.2, 1.0]
cmds, centres = loft(sections, base, axis, 40)
for t in (2, 1):
    CASES.append((f"tilted 4-section both ends {t} mm", None, cmds + [shell([centres[0], centres[-1]], t)]))

# 4. Circle to rounded rectangle, one end open, then a second shell-like cut: the loft's rim
#    filleted first.
cmds2, c2 = loft(
    [("sketch.circle.center", {"center": [0, 0], "radius": 25}),
     ("sketch.rectangle.rounded", {"p0": [-45, -15], "p1": [45, 15], "radius": 7.2})],
    [-200, 150, -80], [0, 1, 0.15], 80,
)
CASES.append(("loft, rectangle end open 2 mm", None, cmds2 + [shell([c2[-1]], 2)]))
CASES.append(("loft, both ends open 3 mm", None, cmds2 + [shell([c2[0], c2[-1]], 3)]))


def run(cli, recipe, design, tag):
    path = os.path.join(HERE, f"case_{tag}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(recipe, f)
    args = [cli, "run", path, "--quiet"]
    if design:
        args += ["--in", design]
    t0 = time.perf_counter()
    r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace")
    ms = (time.perf_counter() - t0) * 1000
    err = next((l for l in (r.stdout + r.stderr).splitlines() if l.startswith("error")), "")
    return ms, (err[:150] if err else "built")


if __name__ == "__main__":
    clis = sys.argv[1:]
    for i, (name, design, recipe) in enumerate(CASES):
        row = [name]
        for j, cli in enumerate(clis):
            ms, out = run(cli, recipe, design, f"{i}_{j}")
            row.append(f"{os.path.basename(cli)} {ms:.0f} ms {out}")
        print(" | ".join(row), flush=True)
