"""VectorCraft steps for the needle schematic of #26759 (house style of solidcore/docs/agent-style.md).
Two sections: a cube given looking in (the subject) inside a void, and inside two solids, one in
the other. Each shell's way is shown by its normals; the text gives the parity and the winding."""
import json, sys
S = []
def cmd(c, **p): S.append({"command": c, "params": p}); return f"${len(S)-1}.id"
def style(ref, fill=None, stroke="#000000", weight=1.5, dash=None, arrow=None):
    cmd("select.set", ids=[ref])
    cmd("paint.setFill", **({"color": fill} if fill else {"none": True}))
    cmd("paint.setStroke", **({"color": stroke} if stroke else {"none": True}))
    st = {"weight": weight, "dash": dash}
    if arrow: st["endArrow"] = arrow
    cmd("stroke.set", **st)
def rect(x, y, w, h, **k): style(cmd("shape.rectangle", x=x, y=y, width=w, height=h), **k)
def line(x1, y1, x2, y2, **k): style(cmd("shape.line", x1=x1, y1=y1, x2=x2, y2=y2), **k)
def text(x, y, t, size=12, color="#000000"): cmd("text.create", x=x, y=y, text=t, size=size, color=color)
def normals(x, y, w, out, n=2):
    # short arrows across the middle of each side: outward (out=True) or inward
    L = 14
    c = [(x + w/2, y, 0, -1), (x + w/2, y + w, 0, 1), (x, y + w/2, -1, 0), (x + w, y + w/2, 1, 0)]
    for cx, cy, dx, dy in c:
        s = 1 if out else -1
        line(cx, cy, cx + s*dx*L, cy + s*dy*L, stroke="#999999", weight=1.5, dash=[4, 3], arrow="Arrow")
W, H = 960, 470
cmd("file.new", width=W, height=H, units="Points", name="needle-winding")
k = 220/30  # 30 mm box drawn 220 pt wide
def mm(v): return v*k
# panel A: void
ax, ay = 60, 90
text(ax, 40, "A. Cube given looking in, inside a box's cavity (the void case)", 14)
rect(ax, ay, mm(30), mm(30), fill="#f0f0f0")                       # box, looks out: material inside
normals(ax, ay, mm(30), True)
rect(ax+mm(10), ay+mm(10), mm(10), mm(10), fill="#ffffff")         # cavity, looks in: space inside
normals(ax+mm(10), ay+mm(10), mm(10), False)
rect(ax+mm(12), ay+mm(12), mm(6), mm(6), fill=None, stroke="#1f6fb2", weight=3)   # the cube
text(ax+mm(30)+20, ay+20, "box: looks out, +1")
text(ax+mm(30)+20, ay+40, "cavity: looks in, -1")
text(ax+mm(30)+20, ay+60, "cube: given looking in", color="#1f6fb2")
text(ax+mm(30)+20, ay+100, "winding at the cube: +1 - 1 = 0")
text(ax+mm(30)+20, ay+118, "→ space: the cube is a solid")
text(ax+mm(30)+20, ay+150, "parity: inside 2 shells, even")
text(ax+mm(30)+20, ay+168, "→ space: a solid (the same)")
text(ax+mm(30)+20, ay+200, "volume: 27,000 - 1,000 + 216", 11, "#555555")
text(ax+mm(30)+20, ay+216, "= 26,216 mm³", 11, "#555555")
# panel B: two solids
bx, by = 530, 90
text(bx, 40, "B. Cube given looking in, inside two solids, one in the other", 14)
rect(bx, by, mm(30), mm(30), fill="#f0f0f0")                       # outer box, looks out
normals(bx, by, mm(30), True)
rect(bx+mm(5), by+mm(5), mm(20), mm(20), fill="#dcdcdc")           # inner box, looks out: material twice
normals(bx+mm(5), by+mm(5), mm(20), True)
rect(bx+mm(12), by+mm(12), mm(6), mm(6), fill=None, stroke="#1f6fb2", weight=3)
text(bx+mm(5)+8, by+mm(5)+18, "material of both solids", 11)
text(bx+8, by+18, "material of the outer solid", 11)
text(bx, by+mm(30)+30, "outer box: looks out, +1    inner box: looks out, +1")
text(bx, by+mm(30)+48, "winding at the cube: +1 + 1 = 2 → material: the cube is a cavity")
text(bx, by+mm(30)+66, "parity (7c1998cb42): inside 2 shells, even → space: a solid")
text(bx, by+mm(30)+84, "so it was turned out and its volume added: 35,216 mm³ instead of 34,784 mm³", 11, "#555555")
text(60, H-30, "Dashed arrows: the way each shell looks (its normals). Shaded: material, darker where the two solids overlap. Thick outline: the cube given looking in.", 11, "#555555")
out = sys.argv[1]
cmd("file.saveAs", path=out + ".vectorcraft")
json.dump(S, open("steps.json", "w"), indent=0)
print(len(S), "steps")
