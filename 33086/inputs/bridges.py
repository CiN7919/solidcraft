"""#33086: count display triangles of the ball screw that bridge its thread: all three corners on
the crest's radius (8 mm, within 0.3 mm) about the screw's axis, spanning more than a pitch
(5 mm) along it. The screw's axis is the y axis through x = z = 0 of the file; each placement of
it in the scene is a rigid move given on the command line (KEY), and a triangle is measured in
the frame of the placement whose axis it lies on.
usage: python -I bridges.py mesh.glb KEY   (KEY: plain | tilted_far | two_copies | mirrored)"""
import json, math, struct, sys
data = open(sys.argv[1], "rb").read()
jlen = struct.unpack_from("<I", data, 12)[0]
g = json.loads(data[20:20 + jlen]); b0 = 20 + jlen + 8
A, V = g["accessors"], g["bufferViews"]
def rd(i, fmt, w):
    a = A[i]; v = V[a["bufferView"]]; off = b0 + v.get("byteOffset", 0) + a.get("byteOffset", 0)
    st = v.get("byteStride", 0) or struct.calcsize("<" + fmt * w)
    return [struct.unpack_from("<" + fmt * w, data, off + k * st) for k in range(a["count"])]
tris = []
for m in g["meshes"]:
    for p in m["primitives"]:
        pos = rd(p["attributes"]["POSITION"], "f", 3); ia = A[p["indices"]]
        idx = [i[0] for i in rd(p["indices"], {5125: "I", 5123: "H", 5121: "B"}[ia["componentType"]], 1)]
        tris += [(pos[idx[k]], pos[idx[k + 1]], pos[idx[k + 2]]) for k in range(0, len(idx) - 2, 3)]
def rot(axis, ang):
    n = math.sqrt(sum(x * x for x in axis)); x, y, z = (a / n for a in axis); c, s = math.cos(ang), math.sin(ang); C = 1 - c
    return [[c + x*x*C, x*y*C - z*s, x*z*C + y*s], [y*x*C + z*s, c + y*y*C, y*z*C - x*s], [z*x*C - y*s, z*y*C + x*s, c + z*z*C]]
def placement(R, t):  # world = R p + t; back to the file's frame: p = R^T (w - t)
    return lambda w: [sum(R[r][k] * (w[r] - t[r]) for r in range(3)) for k in range(3)]
I = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
frames = {"plain": [placement(I, [0, 0, 0])],
          "tilted_far": [placement(rot([1, 0, 1], math.radians(35)), [1500, -900, 600])],
          "two_copies": [placement(I, [0, 0, 0]), placement(rot([0, 0, 1], math.radians(90)), [60, 0, 0])],
          # the original and its mirror image across the plane x = 30: (x, y, z) -> (60 - x, y, z)
          "mirrored": [placement(I, [0, 0, 0]), lambda w: [60 - w[0], w[1], w[2]]]}[sys.argv[2]]
bad = 0; worst = 0.0; crest = 0
for t in tris:
    for back in frames:
        q = [back(p) for p in t]
        rs = [math.hypot(p[0], p[2]) for p in q]
        if all(abs(r - 8.0) < 0.3 for r in rs):
            crest += 1
            span = max(p[1] for p in q) - min(p[1] for p in q)
            if span > 5.0:
                bad += 1; worst = max(worst, span)
            break
print(json.dumps({"triangles": len(tris), "crest_triangles": crest, "bridging": bad, "longest_span_mm": round(worst, 2)}))
