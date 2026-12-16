"""Write a hole-plate case for `solidcraft-cli run <case>.json` (#32446 / #6478).

A 5.25 mm plate with nx x ny holes of 10 mm on a 20 mm pitch, all drilled from one sketch of
points, then one chamfer of 1 mm on every hole's top rim (or a countersink hole instead).
Every hole rim lies in the plate's single top face, which is the case the PR is about:
the cost of the chamfer per rim should not grow with the number of holes in that face.

    python make_case.py 34 24 > n816.json                       # the n816 case
    python make_case.py 17 24 --size 360 500 --measure > a_chamfer.json
    python make_case.py 17 24 --size 360 500 --countersink --measure > b_countersink.json

The six cases of the PR (n102, n204, n408, n816, a_chamfer, b_countersink) are this
script's output for (6, 17), (12, 17), (17, 24), (34, 24) and the two lines above.
"""
import argparse
import json


def case(nx, ny, size=None, countersink=False, measure=False):
    length, width = size or (20 * nx + 10, 20 * ny + 10)
    points = [[15 + 20 * i, 15 + 20 * j] for i in range(nx) for j in range(ny)]
    commands = [
        {"command": "solid.box", "params": {"length": length, "width": width, "height": 5.25, "name": "Plate"}},
        {"command": "sketch.create", "params": {"plane": "XY", "offset": 5.25, "name": "HolePts"}},
    ]
    commands += [{"command": "sketch.point", "params": {"point": p}} for p in points]
    commands.append({"command": "sketch.finish", "params": {}})
    hole = {"sketch": "HolePts", "diameter": 10}
    if countersink:
        hole.update({"type": "countersink", "cs_diameter": 12, "cs_angle": 90})
    hole["name"] = "Holes"
    commands.append({"command": "solid.hole", "params": hole})
    if not countersink:
        # a pick on each rim: the point of the rim at +x from the hole's centre
        rims = [[x + 5, y, 5.25] for x, y in points]
        commands.append({"command": "solid.chamfer", "params": {"edges": rims, "distance": 1, "name": "Ch"}})
    if measure:
        commands.append({"command": "inspect.measure", "params": {}})
    return {"commands": commands}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("nx", type=int)
    ap.add_argument("ny", type=int)
    ap.add_argument("--size", type=float, nargs=2, metavar=("LENGTH", "WIDTH"))
    ap.add_argument("--countersink", action="store_true")
    ap.add_argument("--measure", action="store_true")
    a = ap.parse_args()
    size = tuple(int(v) if v == int(v) else v for v in a.size) if a.size else None
    print(json.dumps(case(a.nx, a.ny, size, a.countersink, a.measure)))
