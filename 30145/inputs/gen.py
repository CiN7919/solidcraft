"""#30145 examples: designs whose threads are cosmetic, exported to STL. On main the export
has no `model_threads` (the key is refused there), so the file holds smooth cylinders; on the PR
`model_threads: "all"` writes the threads modelled into the file only. Four hard cases:
bolt and nut, a jar and its lid (internal + external M36), a plate of 12 tapped holes, and a
tilted assembly of three bodies (stud, tapped block, threaded rod through a bore)."""
import json, sys, pathlib

out = pathlib.Path(sys.argv[1])

def case(name, cmds):
    for mode in ("plain", "threads"):
        exp = {"path": str(out / f"{name}_{mode}.stl").replace("\\", "/")}
        if mode == "threads":
            exp["model_threads"] = "all"
        doc = {"commands": cmds + [{"command": "file.export", "params": exp}]}
        (out / f"{name}_{mode}.json").write_text(json.dumps(doc, indent=1))

c = lambda command, **p: {"command": command, "params": p}

# 1. An M12 bolt (shank 40 mm, threaded 30) beside an M12 nut (a 19 mm block, tapped through).
case("bolt_nut", [
    c("solid.cylinder", radius=6, height=50, body_name="Bolt"),
    c("solid.thread", face=[6, 0, 30], designation="M12", length=30, **{"from": [6, 0, 50]}, name="BoltThread"),
    c("solid.box", length=19, width=19, height=10, corner=[20, -9.5, 0], body_name="Nut"),
    c("solid.hole", position=[29.5, 0, 10], direction=[0, 0, -1], diameter=10.2, depth=10, thread="M12", thread_depth=10, name="NutTap"),
])

# 2. A jar (outer M36 thread on its neck) and a lid with the matching internal thread.
case("jar_lid", [
    c("solid.cylinder", radius=25, height=40, body_name="Jar"),
    c("solid.cylinder", radius=18, height=15, body_name="Neck"),
    c("solid.move", bodies=["Neck"], translate=[0, 0, 40]),
    c("solid.combine", target="Jar", tools=["Neck"], op="join"),
    c("solid.thread", face=[18, 0, 48], designation="M36", length=12, **{"from": [18, 0, 55]}, name="NeckThread"),
    c("solid.cylinder", radius=25, height=16, body_name="Lid"),
    c("solid.move", bodies=["Lid"], translate=[70, 0, 0]),
    c("solid.hole", position=[70, 0, 16], direction=[0, 0, -1], diameter=31.7, depth=13, thread="M36", thread_depth=12, name="LidTap"),
])

# 3. A 140 x 100 x 12 plate with 12 tapped M6 holes in a 4 x 3 grid.
plate = [c("solid.box", length=140, width=100, height=12, corner=[0, 0, 0], body_name="Plate")]
for i in range(4):
    for j in range(3):
        plate.append(c("solid.hole", position=[20 + 33 * i, 20 + 30 * j, 12], direction=[0, 0, -1], diameter=5, depth=12,
                       thread="M6", thread_depth=10, name=f"Tap{i}{j}"))
case("plate12", plate)

# 4. Three bodies, the block tilted: an M8 stud, a tapped block turned 30 degrees, and an M10 rod.
case("assembly", [
    c("solid.box", length=40, width=30, height=20, corner=[0, 0, 0], body_name="Block"),
    c("solid.hole", position=[12, 15, 20], direction=[0, 0, -1], diameter=6.8, depth=16, thread="M8", thread_depth=14, name="BlockTap1"),
    c("solid.hole", position=[28, 15, 20], direction=[0, 0, -1], diameter=6.8, depth=16, thread="M8", thread_depth=14, name="BlockTap2"),
    c("solid.move", bodies=["Block"], axis=[1, 0, 0], angle=30, origin=[0, 0, 0]),
    c("solid.cylinder", radius=4, height=30, body_name="Stud"),
    c("solid.move", bodies=["Stud"], translate=[-20, 0, 0]),
    c("solid.thread", face=[-16, 0, 15], designation="M8", length=30, **{"from": [-16, 0, 0]}, name="StudThread"),
    c("solid.cylinder", radius=5, height=60, body_name="Rod"),
    c("solid.move", bodies=["Rod"], translate=[60, 0, 0]),
    c("solid.thread", face=[65, 0, 10], designation="M10", length=20, **{"from": [65, 0, 0]}, name="RodLow"),
    c("solid.thread", face=[65, 0, 50], designation="M10", length=20, **{"from": [65, 0, 60]}, name="RodHigh"),
])
print("written", sorted(p.name for p in out.glob("*.json")))
