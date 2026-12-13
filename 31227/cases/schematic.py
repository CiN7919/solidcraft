"""#31227 schematic: the section of a 50 degree wedge with setbacks 2 / 1 mm. Face 1 on the x axis,
face 2 at 50 degrees. The normals at the two rails meet at C = (2, (1 - 2 cos w) / sin w) = (2, -0.373),
past face 1. main took the direction R1 -> C (out of the wedge), giving the weight cos(w/2); this PR
turns it inside, giving sin(w/2). Both conics drawn: P0 = R1, P1 = O (the tangents' corner), P2 = R2."""
import math, sys
from PIL import Image, ImageDraw, ImageFont

W = math.radians(50)
d1, d2 = 2.0, 1.0
R1 = (d1, 0.0)
R2 = (d2 * math.cos(W), d2 * math.sin(W))
C = (d1, (d2 - d1 * math.cos(W)) / math.sin(W))
assert abs(C[1] - (-0.373)) < 1e-3, C

S, OX, OY = 330, 170, 560  # px per mm, screen origin
img = Image.new("RGB", (1400, 900), (255, 255, 255))
g = ImageDraw.Draw(img)
f = ImageFont.truetype("arial.ttf", 26)
fs = ImageFont.truetype("arial.ttf", 22)


def p(x, y):
    return (OX + S * x, OY - S * y)


def conic(w, n=200):
    pts = []
    for i in range(n + 1):
        t = i / n
        b0, b1, b2 = (1 - t) ** 2, 2 * t * (1 - t) * w, t * t
        den = b0 + b1 + b2
        pts.append(p((b0 * R1[0] + b2 * R2[0]) / den, (b0 * R1[1] + b2 * R2[1]) / den))
    return pts


def arrow(a, b, col, width=5):
    g.line([a, b], fill=col, width=width)
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    for s in (2.6, -2.6):
        g.line([b, (b[0] + 22 * math.cos(ang + s), b[1] + 22 * math.sin(ang + s))], fill=col, width=width)


# the wedge: inside shaded
far = 3.4
g.polygon([p(0, 0), p(far, 0), p(far * math.cos(W) * 1.0, far * math.sin(W))], fill=(235, 238, 245))
g.line([p(0, 0), p(far, 0)], fill=(40, 40, 40), width=4)
g.line([p(0, 0), p(far * math.cos(W), far * math.sin(W))], fill=(40, 40, 40), width=4)
g.text(p(2.75, 0.06), "face 1", fill=(40, 40, 40), font=f, anchor="ls")
g.text(p(1.2, 1.75), "face 2", fill=(40, 40, 40), font=f, anchor="ls")
g.text(p(-0.05, -0.08), "O: the tangents' corner (middle control point)", fill=(40, 40, 40), font=fs, anchor="lt")
g.text(p(1.05, 0.55), "inside the wedge (50°)", fill=(110, 110, 130), font=fs)

# the normals at the rails, through C
g.line([p(*R1), p(*C)], fill=(150, 150, 150), width=2)
g.line([p(*R2), p(*C)], fill=(150, 150, 150), width=2)

# the two conics
g.line(conic(math.cos(W / 2)), fill=(200, 40, 40), width=4)
g.line(conic(math.sin(W / 2)), fill=(30, 140, 60), width=6)

# the direction at R1: main's (towards C, out of the wedge) and this PR's (turned inside)
arrow(p(*R1), p(R1[0], -0.33), (200, 40, 40))
arrow(p(*R1), p(R1[0], 0.33), (30, 140, 60))

for q, name, off in ((R1, "rail R1 (2 mm)", (0.07, 0.03)), (R2, "rail R2 (1 mm)", (-0.62, 0.05))):
    x, y = p(*q)
    g.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(20, 20, 20))
    g.text(p(q[0] + off[0], q[1] + off[1]), name, fill=(20, 20, 20), font=f, anchor="ls")
x, y = p(*C)
g.ellipse([x - 10, y - 10, x + 10, y + 10], fill=(200, 40, 40))
g.text(p(C[0] + 0.07, C[1] - 0.02), "C: the offsets' meeting point,", fill=(200, 40, 40), font=fs, anchor="lt")
g.text(p(C[0] + 0.07, C[1] - 0.1), "offset -0.373 mm: past face 1, outside the wedge", fill=(200, 40, 40), font=fs, anchor="lt")

ly = 790
for col, txt in (((200, 40, 40), "refusal lifted only: direction R1 -> C, out of the wedge; weight cos 25° = 0.906, pulled toward the corner (main refuses)"),
                 ((30, 140, 60), "this PR: the direction turned inside; weight sin 25° = 0.423, the conic tangent to both faces")):
    g.line([(40, ly + 14), (100, ly + 14)], fill=col, width=6)
    g.text((115, ly), txt, fill=(20, 20, 20), font=fs)
    ly += 40
img.save(sys.argv[1])
print("ok", C)
