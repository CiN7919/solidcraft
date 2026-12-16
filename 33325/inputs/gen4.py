"""Stand-in for #33250 with varied parts: brackets, flanged bushes, hollow boxes and knobs, each
moved into its own part, some moved, rigid groups, a Capture Position at the end, and a housing
(Target) built by 9 features: box, fillets, chamfer, shell, a hole and a circular pattern of it,
and two moves. usage: python -I gen4.py COLS ROWS OUT.json"""
import json, sys

cols, rows, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
cmds = []


def c(command, **params):
    cmds.append({"command": command, "params": params})


PITCH_X, PITCH_Y = 40.0, 32.0
names = []
for j in range(rows):
    for i in range(cols):
        x, y = i * PITCH_X, j * PITCH_Y
        kind = (i + j) % 4
        n = f"P{j * cols + i}"
        if kind == 0:  # bracket: base, wall, inner fillet, hole
            c("solid.box", length=30, width=20, height=5, corner=[x, y, 0], operation="new", body_name=n, name=f"{n} base")
            c("solid.box", length=5, width=20, height=25, corner=[x, y, 0], operation="join", targets=[n], name=f"{n} wall")
            c("solid.fillet", edges=[[x + 5, y + 10, 5]], radius=2, name=f"{n} round")
            c("solid.hole", position=[x + 20, y + 10, 5], diameter=5, name=f"{n} hole")
        elif kind == 1:  # flanged bush: flange, sleeve, bore, chamfer
            cx, cy = x + 15, y + 10
            c("solid.cylinder", radius=9, height=4, base=[cx, cy, 0], operation="new", body_name=n, name=f"{n} flange")
            c("solid.cylinder", radius=5, height=16, base=[cx, cy, 4], operation="join", targets=[n], name=f"{n} sleeve")
            c("solid.hole", position=[cx, cy, 20], diameter=4, name=f"{n} bore")
            c("solid.chamfer", edges=[[cx + 5, cy, 20]], distance=0.8, name=f"{n} chamfer")
        elif kind == 2:  # hollow box: box, rounded corners, open top
            c("solid.box", length=28, width=18, height=14, corner=[x + 1, y + 1, 0], operation="new", body_name=n, name=f"{n} box")
            c("solid.fillet", edges=[[x + 1, y + 1, 7], [x + 29, y + 1, 7], [x + 1, y + 19, 7], [x + 29, y + 19, 7]], radius=3, name=f"{n} corners")
            c("solid.shell", faces=[[x + 15, y + 10, 14]], thickness=1.5, name=f"{n} shell")
        else:  # knob: cone, rounded top, blind hole
            cx, cy = x + 15, y + 10
            c("solid.cone", radius=9, top_radius=5, height=10, base=[cx, cy, 0], operation="new", body_name=n, name=f"{n} cone")
            c("solid.fillet", edges=[[cx + 5, cy, 10]], radius=1.5, name=f"{n} top")
            c("solid.hole", position=[cx, cy, 10], diameter=3, depth=6, name=f"{n} socket")
        names.append(n)
for n in names:
    c("component.from_bodies", bodies=[n])
for k in range(0, len(names), 5):
    c("solid.move", bodies=[names[k]], translate=[0, 0, 4])
# The housing whose history is removed.
tx, ty = -130.0, 0.0
c("solid.box", length=80, width=60, height=30, corner=[tx, ty, 0], operation="new", body_name="Target", name="Housing block")
c("solid.fillet", edges=[[tx, ty, 15], [tx + 80, ty, 15], [tx, ty + 60, 15], [tx + 80, ty + 60, 15]], radius=8, name="Housing corners")
c("solid.chamfer", edges=[[tx + 40, ty, 30]], distance=1.5, name="Housing rim")
c("solid.shell", faces=[[tx + 40, ty + 30, 30]], thickness=3, name="Housing shell")
c("solid.hole", position=[tx + 58, ty + 30, 3], diameter=8, name="Floor hole")
c("solid.pattern.circular", features=["Floor hole"], axis={"origin": [tx + 40, ty + 30, 0], "dir": [0, 0, 1]}, count=6, name="Floor holes")
c("solid.hole", position=[tx + 40, ty + 30, 3], diameter=14, name="Centre bore")
c("solid.move", bodies=["Target"], translate=[0, 0, 3], name="Lift")
c("solid.move", bodies=["Target"], translate=[0, 0, -3], name="Lower")
for j in range(min(12, len(names) // 2)):
    c("joint.rigid_group", occurrences=[f"{names[2 * j]}:1", f"{names[2 * j + 1]}:1"])
c("component.capture_position", moves=[{"occurrence": "P2:1", "translate": [0, 0, 1]}])
json.dump({"commands": cmds}, open(out, "w"), indent=0)
print(len(cmds), "commands,", len(names), "parts")
