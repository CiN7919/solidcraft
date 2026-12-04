"""L54 L2/L3: a synthetic dome loft (generic numbers, no user geometry). Each section is a closed YZ sketch at its own x:
a crown drawn as ONE fit-point spline of n points from (w, 0) over the top to (-w, 0), z = h cos(pi/2 y/w), then
straight walls down to z -d, short feet inward by `foot`, and a floor line. So: one spline and five lines, sharp
corners where the crown meets the walls.

usage: gen_dome.py out.json [--xs ..] [--w ..] [--h ..] [--d ..] [--foot 3] [--n 21 | --n 21,13,...]
                     [--space even|cos|jitter] [--crown spline|poly] [--export PATH] [--chord MM | --quality fine]
                     [--cut "x0,x1,z0"] (box cut, all y) [--name L]
--crown poly draws the same crown points as a polyline (no spline anywhere: the control).
"""
import argparse
import json
import math
import random

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--xs", default="0,10,25,50,100,150,180,195")
ap.add_argument("--w", default="10,25,45,60,62,60,55,40")
ap.add_argument("--h", default="3,8,14,18,18,17,14,8")
ap.add_argument("--d", default="15,12,9,8,8,10,9,15")
ap.add_argument("--foot", type=float, default=3.0)
ap.add_argument("--skirt", default=None, help="f,ze per section as f1:ze1;f2:ze2..: crown ends at (+-w, ze), a leaning line to (+-f, -d+3), a 3 mm leg down to -d, the floor")
ap.add_argument("--n", default="21")
ap.add_argument("--space", default="even", choices=["even", "cos", "jitter", "rand", "arc", "ends"])
ap.add_argument("--amp", type=float, default=0.3)
ap.add_argument("--endf", default="0.7", help="--space ends: the first two gaps at each end are this share of the others; one value or one per section")
ap.add_argument("--ripple", default="0", help="crown ripple amplitude per section (mm), one value or a list: z += a sin(m pi (y/w+1)/2)")
ap.add_argument("--rm", type=int, default=6, help="ripple half-waves across the crown")
ap.add_argument("--bell", type=float, default=0, help="0: cos dome; >0: a bell exp(-bell u^2) scaled to the same ends and top (inflections)")
ap.add_argument("--seed", type=int, default=1)
ap.add_argument("--skirtspline", type=float, default=0, help="draw each skirt as a 3-point fit-point spline bowed outward by this many mm (0: a line)")
ap.add_argument("--h0", type=float, default=None, help="override the first section's crown top")
ap.add_argument("--crown", default="spline", choices=["spline", "poly"])
ap.add_argument("--walls", default="lines", choices=["lines", "none"])
ap.add_argument("--export", default=None)
ap.add_argument("--chord", type=float, default=None)
ap.add_argument("--quality", default="fine")
ap.add_argument("--measure", action="store_true")
a = ap.parse_args()

fl = lambda s: [float(v) for v in s.split(",")]
xs, W, H, D = fl(a.xs), fl(a.w), fl(a.h), fl(a.d)
k = len(xs)
ns = [int(v) for v in a.n.split(",")]
ns = (ns * k)[:k] if len(ns) == 1 else ns
r = lambda v: round(v, 4)
cmds = []
for i, x in enumerate(xs):
    w, h, d, n = W[i], H[i], D[i], ns[i]
    if i == 0 and a.h0 is not None:
        h = a.h0
    if a.space in ("even", "arc"):
        t = [j / (n - 1) for j in range(n)]
    elif a.space == "cos":
        t = [(1 - math.cos(math.pi * j / (n - 1))) / 2 for j in range(n)]
    else:   # jitter: a fixed irregularity (gaps 1 +- amp of the mean), the same pattern on every section;
            # rand: gaps 1 +- amp drawn per section (seeded), so each section is spaced differently
        if a.space == "ends":
            EF = fl(a.endf); ef = (EF * k)[i] if len(EF) == 1 else EF[i]
            g = [1.0] * (n - 1); g[0] = g[1] = g[-1] = g[-2] = ef
        elif a.space == "jitter":
            g = [1 + a.amp * math.sin(2.3 * j + 0.7) for j in range(n - 1)]
        else:
            rng = random.Random(a.seed * 1000 + i)
            g = [1 + a.amp * (2 * rng.random() - 1) for j in range(n - 1)]
        s = sum(g); t = [0.0]
        for v in g:
            t.append(t[-1] + v / s)
        t[-1] = 1.0
    ze0 = float(a.skirt.split(';')[i].split(':')[1]) if a.skirt else 0.0
    RP = fl(a.ripple); rp = (RP * k)[i] if len(RP) == 1 else RP[i]
    def zf(y):
        u = y / w
        if a.bell > 0:
            sh = (math.exp(-a.bell * u * u) - math.exp(-a.bell)) / (1 - math.exp(-a.bell))
        else:
            sh = math.cos(math.pi / 2 * u)
        return ze0 + (h - ze0) * sh + rp * math.sin(a.rm * math.pi * (u + 1) / 2)
    if a.space == "arc":   # even in arc length along the crown
        Y = [w - 2 * w * j / 4000 for j in range(4001)]; Z = [zf(y) for y in Y]
        S = [0.0]
        for j in range(4000):
            S.append(S[-1] + math.hypot(Y[j + 1] - Y[j], Z[j + 1] - Z[j]))
        t, jj = [], 0
        for q in range(n):
            s_ = S[-1] * q / (n - 1)
            while jj < 3999 and S[jj + 1] < s_:
                jj += 1
            t.append((1 - (Y[jj] + (Y[jj + 1] - Y[jj]) * (s_ - S[jj]) / max(S[jj + 1] - S[jj], 1e-12)) / w) / 2)
    crown = [[r(w - 2 * w * tj), r(zf(w - 2 * w * tj))] for tj in t]
    crown[0] = [r(w), 0.0]; crown[-1] = [r(-w), 0.0]
    nm = "S%d" % i
    cmds.append({"command": "sketch.create", "params": {"plane": "YZ", "offset": str(x), "name": nm}})
    if a.crown == "spline":
        cmds.append({"command": "sketch.spline.fit_point", "params": {"points": crown}})
    else:
        cmds.append({"command": "sketch.line", "params": {"points": crown}})
    f = a.foot
    if a.skirt:
        fi, ze = [float(v) for v in a.skirt.split(";")[i].split(":")]
        crown[0] = [r(w), r(ze)]; crown[-1] = [r(-w), r(ze)]
        pl = [[r(-w), r(ze)], [r(-fi), r(-d + 3)], [r(-fi), r(-d)], [r(fi), r(-d)], [r(fi), r(-d + 3)], [r(w), r(ze)]]
    elif f > 0:   # feet: the floor steps up by f/2 at |y| = w - f
        pl = [[r(-w), 0.0], [r(-w), r(-d)], [r(-w + f), r(-d)], [r(-w + f), r(-d + f / 2)], [r(w - f), r(-d + f / 2)],
              [r(w - f), r(-d)], [r(w), r(-d)], [r(w), 0.0]]
    else:
        pl = [[r(-w), 0.0], [r(-w), r(-d)], [r(w), r(-d)], [r(w), 0.0]]
    if a.skirt and a.skirtspline:
        b = a.skirtspline
        for p0, p1 in ((pl[0], pl[1]), (pl[4], pl[5])):
            mx, mz = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
            sgn = 1 if mx > 0 else -1
            cmds.append({"command": "sketch.spline.fit_point", "params": {"points": [p0, [r(mx + sgn * b), r(mz)], p1]}})
        cmds.append({"command": "sketch.line", "params": {"points": pl[1:5]}})
    else:
        cmds.append({"command": "sketch.line", "params": {"points": pl}})
    cmds.append({"command": "sketch.finish", "params": {}})
cmds.append({"command": "solid.loft", "params": {"sections": [{"sketch": "S%d" % i} for i in range(k)], "operation": "new",
                                                 "name": "Loft", "body_name": "L"}})
if a.measure:
    cmds.append({"command": "inspect.measure", "params": {}})
if a.export:
    q = {"chord": a.chord} if a.chord else {"quality": a.quality}
    cmds.append({"command": "file.export_stl", "params": dict(path=a.export, bodies=["L"], **q)})
with open(a.out, "w") as fh:
    fh.write("{\"commands\":[\n " + ",\n ".join(json.dumps(c) for c in cmds) + "\n]}\n")
print(a.out, len(cmds), "commands")
