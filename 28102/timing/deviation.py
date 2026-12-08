"""Largest distance from each vertex of one fine STL to the other mesh's nearest vertex, both ways (pure Python, a
cell grid). usage: python -I deviation.py script.json cliA cliB"""
import json, math, os, struct, subprocess, sys, tempfile
script, ca, cb = sys.argv[1:4]
tmp = tempfile.mkdtemp()
def verts(cli, tag):
    p = os.path.join(tmp, tag + ".stl"); s = os.path.join(tmp, tag + ".json")
    cmds = json.load(open(script))["commands"] + [{"command": "file.export_stl", "params": {"path": p, "quality": "fine"}}]
    json.dump({"commands": cmds}, open(s, "w"))
    r = subprocess.run([cli, "run", s], capture_output=True, text=True)
    if r.returncode: sys.exit(r.stderr[-300:])
    b = open(p, "rb").read(); n = struct.unpack_from("<I", b, 80)[0]; out = set()
    for i in range(n):
        f = struct.unpack_from("<12f", b, 84 + 50 * i)
        for k in (3, 6, 9): out.add(f[k:k + 3])
    return list(out)
def far(P, Q, cell=2.0):
    g = {}
    for q in Q: g.setdefault((math.floor(q[0] / cell), math.floor(q[1] / cell), math.floor(q[2] / cell)), []).append(q)
    worst = 0.0; over = 0
    for p in P:
        c = (math.floor(p[0] / cell), math.floor(p[1] / cell), math.floor(p[2] / cell)); best = math.inf
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for q in g.get((c[0] + dx, c[1] + dy, c[2] + dz), ()):
                        d = (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 + (p[2] - q[2]) ** 2
                        if d < best: best = d
        best = math.sqrt(best) if best < math.inf else cell
        worst = max(worst, best); over += best > 1e-4
        if best > 1e-4: print('far vertex', p, 'nearest', round(best, 6))
    return worst, over
A, B = verts(ca, "a"), verts(cb, "b")
(wa, oa), (wb, ob) = far(A, B), far(B, A)
print(f"vertices {len(A)} / {len(B)}; A->B max {wa:.3e} mm, B->A max {wb:.3e} mm (>= 0.05 means none within a cell); "
      f"vertices farther than 1e-4 mm: {oa} / {ob}")
