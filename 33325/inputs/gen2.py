"""Stand-in for #33250: many bodies, a long timeline, components, moves, joints and one Capture
Position near the end. usage: python -I gen.py N OUT.json [--no-capture]
N bodies (the issue: 743), about 2N features. The last body (Target) is built by 7 features, so
Remove History on it takes out 7, as in the issue."""
import json, sys

n = int(sys.argv[1]); out = sys.argv[2]; capture = "--no-capture" not in sys.argv
cmds = []
def c(command, **params):
    cmds.append({"command": command, "params": params})

TARGET_FIRST = "--shared" in sys.argv
def target():
    tx, ty = -200.0, -200.0
    c("solid.box", length=40, width=30, height=20, corner=[tx, ty, 0], operation="new", body_name="Target")
    for k in range(4):
        c("solid.cylinder", radius=3, height=20, base=[tx + 8 + 8 * k, ty + 15, 0], operation="cut", targets=["Target"])
    c("solid.move", bodies=["Target"], translate=[0, 0, 2])
    c("solid.move", bodies=["Target"], translate=[0, 0, -2])
if TARGET_FIRST:
    target()
for i in range(n):
    x, y = (i % 30) * 40.0, (i // 30) * 40.0
    if i % 5 == 0:
        c("solid.box", length=20, width=15, height=10, corner=[x, y, 0], operation="new", body_name=f"B{i}")
    else:
        c("solid.cylinder", radius=6, height=20, base=[x + 10, y + 10, 0], operation="new", body_name=f"B{i}")
# Each body to a part of its own (Body Transfer features), as an assembly from a flat import.
for i in range(n):
    c("component.from_bodies", bodies=[f"B{i}"])
# Some bodies moved; with --shared every one of these moves carries Target along, so each reads it.
shared = "--shared" in sys.argv
for i in range(0, n, 6):
    c("solid.move", bodies=[f"B{i}"] + (["Target"] if shared else []), translate=[0, 0, 5])
# The body whose history is removed: 7 features.
if not TARGET_FIRST:
    target()
# Joints between parts, as the issue's 22.
for j in range(min(22, (n - 1) // 2)):
    c("joint.rigid_group", occurrences=[f"B{2*j+1}:1", f"B{2*j+2}:1"])
if capture:
    # One part moved and the position captured, near the end of the timeline.
    c("component.capture_position", moves=[{"occurrence": 11, "translate": [0, 0, 1]}])
json.dump({"commands": cmds}, open(out, "w"), indent=0)
print(len(cmds), "commands")
