"""#33325 stand-in with copies made from the collapsed body: Target (7 features) first, then a
pattern of it (screws in a printer), each copy and every other body sent to a part of its own,
moves, joints. usage: python -I gen3.py N COPIES OUT.json"""
import json, sys
n, copies, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
cmds = []
def c(command, **params):
    cmds.append({"command": command, "params": params})
tx, ty = -200.0, -200.0
c("solid.box", length=40, width=30, height=20, corner=[tx, ty, 0], operation="new", body_name="Target")
for k in range(4):
    c("solid.cylinder", radius=3, height=20, base=[tx + 8 + 8 * k, ty + 15, 0], operation="cut", targets=["Target"])
c("solid.move", bodies=["Target"], translate=[0, 0, 2])
c("solid.move", bodies=["Target"], translate=[0, 0, -2])
c("solid.pattern.rectangular", bodies=["Target"], dir1=[0, -1, 0], count1=copies, spacing1=50)
for i in range(n):
    x, y = (i % 30) * 40.0, (i // 30) * 40.0
    if i % 5 == 0:
        c("solid.box", length=20, width=15, height=10, corner=[x, y, 0], operation="new", body_name=f"B{i}")
    else:
        c("solid.cylinder", radius=6, height=20, base=[x + 10, y + 10, 0], operation="new", body_name=f"B{i}")
names = [f"Target ({k})" for k in range(2, copies + 1)] + [f"B{i}" for i in range(n)]
for nm in names:
    c("component.from_bodies", bodies=[nm])
for k in range(2, copies + 1, 2):
    c("solid.move", bodies=[f"Target ({k})"], translate=[0, 0, 5])
for i in range(0, n, 6):
    c("solid.move", bodies=[f"B{i}"], translate=[0, 0, 5])
for j in range(min(22, (n - 1) // 2)):
    c("joint.rigid_group", occurrences=[f"B{2*j+1}:1", f"B{2*j+2}:1"])
json.dump({"commands": cmds}, open(out, "w"), indent=0)
print(len(cmds), "commands")
