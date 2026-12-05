"""Closed meshes with many sealed cavities for #26758 (Convert Mesh speed).
Every shell is closed and consistently wound: the outer skin outward, each cavity
inward, each island outward. Writes binary STL files and expected.json (mesh volume)."""
import struct, math, json, random, sys, os
out = sys.argv[1] if len(sys.argv) > 1 else "."

def write(path, tris):
    with open(path, "wb") as f:
        f.write(b"cavities 26758".ljust(80, b" ")); f.write(struct.pack("<I", len(tris)))
        for a, b, c in tris:
            f.write(struct.pack("<12fH", 0, 0, 0, *a, *b, *c, 0))

def vol(tris):
    s = 0.0
    for a, b, c in tris:
        s += (a[0]*(b[1]*c[2]-b[2]*c[1]) - a[1]*(b[0]*c[2]-b[2]*c[0]) + a[2]*(b[0]*c[1]-b[1]*c[0])) / 6
    return s

def flip(tris):
    return [(a, c, b) for a, b, c in tris]

def grid(P, nu, nv, wrap_u=False, wrap_v=False):
    tris = []
    for i in range(nu):
        for j in range(nv):
            a, b, c, d = P(i, j), P(i+1, j), P(i+1, j+1), P(i, j+1)
            tris += [(a, b, c), (a, c, d)]
    return [t for t in tris if len({t[0], t[1], t[2]}) == 3]

def box(c, size, n=1):
    tris = []
    for ax in range(3):
        for sgn in (-1, 1):
            u, v = (ax+1) % 3, (ax+2) % 3
            def P(i, j, ax=ax, sgn=sgn, u=u, v=v):
                p = [0.0]*3
                p[ax] = c[ax] + sgn*size[ax]/2
                p[u] = c[u] - size[u]/2 + size[u]*i/n
                p[v] = c[v] - size[v]/2 + size[v]*j/n
                return tuple(p)
            t = grid(P, n, n)
            tris += t if sgn > 0 else flip(t)
    return tris

def sphere(c, r, nu, nv):
    def P(i, j):
        th = math.pi*j/nv; ph = 2*math.pi*(i % nu)/nu
        if j == 0: return (c[0], c[1], c[2]+r)
        if j == nv: return (c[0], c[1], c[2]-r)
        return (round(c[0]+r*math.sin(th)*math.cos(ph), 9), round(c[1]+r*math.sin(th)*math.sin(ph), 9), round(c[2]+r*math.cos(th), 9))
    return flip(grid(P, nu, nv))

def torus(c, R, r, nu, nv):
    def P(i, j):
        u = 2*math.pi*(i % nu)/nu; v = 2*math.pi*(j % nv)/nv
        return (round(c[0]+(R+r*math.cos(v))*math.cos(u), 9), round(c[1]+(R+r*math.cos(v))*math.sin(u), 9), round(c[2]+r*math.sin(v), 9))
    return grid(P, nu, nv)

def cylinder(c, r, h, n, axis=2):
    """closed cylinder along `axis`, centred at c"""
    def rot(p):
        x, y, z = p
        q = {2: (x, y, z), 0: (z, x, y), 1: (y, z, x)}[axis]
        return (round(c[0]+q[0], 9), round(c[1]+q[1], 9), round(c[2]+q[2], 9))
    ring = lambda z: [(r*math.cos(2*math.pi*k/n), r*math.sin(2*math.pi*k/n), z) for k in range(n)]
    lo, hi = ring(-h/2), ring(h/2)
    tris = []
    for k in range(n):
        a, b, cc, d = lo[k], lo[(k+1) % n], hi[(k+1) % n], hi[k]
        tris += [(a, b, cc), (a, cc, d)]
    for k in range(1, n-1):
        tris.append((hi[0], hi[k], hi[k+1]))
        tris.append((lo[0], lo[k+1], lo[k]))
    return [tuple(rot(p) for p in t) for t in tris]

def rotate(tris, c, ax, ay, az):
    def R(p):
        x, y, z = p[0]-c[0], p[1]-c[1], p[2]-c[2]
        y, z = y*math.cos(ax)-z*math.sin(ax), y*math.sin(ax)+z*math.cos(ax)
        x, z = x*math.cos(ay)+z*math.sin(ay), -x*math.sin(ay)+z*math.cos(ay)
        x, y = x*math.cos(az)-y*math.sin(az), x*math.sin(az)+y*math.cos(az)
        return (round(c[0]+x, 9), round(c[1]+y, 9), round(c[2]+z, 9))
    return [tuple(R(p) for p in t) for t in tris]

cases = {}
# A: a 60 mm cube with a 4 x 4 x 4 lattice of sealed spherical cavities
t = box((30, 30, 30), (60, 60, 60), 4)
for i in range(4):
    for j in range(4):
        for k in range(4):
            t += flip(sphere((7.5+15*i, 7.5+15*j, 7.5+15*k), 4.0, 16, 8))
cases["lattice-64-spheres"] = t
# B: a block with a sealed torus channel and two closed cylindrical bores
t = box((0, 0, 0), (100, 60, 40), 3)
t += flip(torus((0, 0, 0), 20, 4, 48, 16))
t += flip(cylinder((-38, 0, 0), 5, 30, 32, axis=2))
t += flip(cylinder((38, 0, 0), 5, 30, 32, axis=2))
t += flip(cylinder((0, 22, 0), 3, 80, 24, axis=0))
cases["block-torus-channel-bores"] = t
# C: a sphere with 20 mixed cavities at oblique angles (seeded)
rnd = random.Random(26758)
t = sphere((0, 0, 0), 40, 64, 32)
centres = []
while len(centres) < 20:
    p = tuple(rnd.uniform(-26, 26) for _ in range(3))
    if math.dist(p, (0, 0, 0)) < 28 and all(math.dist(p, q) > 12 for q in centres):
        centres.append(p)
for n, p in enumerate(centres):
    kind = n % 3
    if kind == 0:
        cav = rotate(box(p, (6, 4, 5), 2), p, rnd.uniform(0, 3), rnd.uniform(0, 3), rnd.uniform(0, 3))
    elif kind == 1:
        cav = sphere(p, 3.5, 20, 10)
    else:
        cav = rotate(torus(p, 3.2, 1.2, 24, 10), p, rnd.uniform(0, 3), rnd.uniform(0, 3), 0)
    t += flip(cav)
cases["sphere-20-mixed-cavities"] = t
# D: four levels of nesting: solid, cavity, island, cavity in the island; 8 small
# spherical cavities in the island
t = box((0, 0, 0), (80, 80, 80), 4)
t += flip(box((0, 0, 0), (60, 60, 60), 3))
t += box((0, 0, 0), (40, 40, 40), 3)
t += flip(rotate(box((0, 0, 0), (12, 12, 12), 2), (0, 0, 0), 0.4, 0.3, 0.2))
for sx in (-1, 1):
    for sy in (-1, 1):
        for sz in (-1, 1):
            t += flip(sphere((13*sx, 13*sy, 13*sz), 3, 16, 8))
cases["nested-four-levels"] = t

expected = {}
for name, tris in cases.items():
    path = os.path.join(out, name + ".stl")
    write(path, tris)
    expected[name] = {"triangles": len(tris), "volume_mm3": round(vol(tris), 4)}
    print(f"{name}: {len(tris)} triangles, mesh volume {vol(tris):.4f} mm3")
json.dump(expected, open(os.path.join(out, "expected.json"), "w"), indent=1)
