"""Lofts through fit-point spline sections, compared across SolidCraft builds: topology, mesh, shape, time.

usage: SC_BUILDS="a=...;b=..." python suite.py [case ...]   (see README.md)
"""
import json, os, statistics, struct, subprocess, sys
import numpy as np
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get('SC_OUT', os.path.join(HERE, 'out'))
os.makedirs(OUT, exist_ok=True)
GEN = os.path.join(HERE, 'gen_dome.py')
SCRIPTS = os.path.join(HERE, 'scripts')
# The builds to compare, in order: SC_BUILDS="name=path/to/solidcraft-cli;name=path/...". Deviations are
# measured against the builds named in SC_REFS (default: the first one).
EXE = dict(kv.split('=', 1) for kv in os.environ.get('SC_BUILDS', '').split(';') if '=' in kv)
if not EXE:
    sys.exit('set SC_BUILDS="name=path/to/solidcraft-cli;name=..." (see README.md)')
BUILDS = list(EXE)
REFS = tuple(os.environ.get('SC_REFS', BUILDS[0]).split(','))
RUNS = int(os.environ.get('RUNS', '3'))

DX = [0, 10, 25, 50, 100, 150, 180, 195]
DW = [10, 25, 45, 60, 62, 60, 55, 40]
DH = [3, 8, 14, 18, 18, 17, 14, 8]
DD = [15, 12, 9, 8, 8, 10, 9, 15]


def interp(xs, ys, x):
    for i in range(len(xs) - 1):
        if xs[i] <= x <= xs[i + 1]:
            t = (x - xs[i]) / (xs[i + 1] - xs[i])
            return ys[i] + t * (ys[i + 1] - ys[i])
    return ys[-1]


def dome(k, *extra, n='41'):
    xs = [195 * i / (k - 1) for i in range(k)]
    f = lambda ys: ','.join(f'{interp(DX, ys, x):.4f}' for x in xs)
    return ['--xs', ','.join(f'{x:.4f}' for x in xs), '--w', f(DW), '--h', f(DH), '--d', f(DD), '--n', n, *extra]


def skirt(k):
    xs = [195 * i / (k - 1) for i in range(k)]
    return ';'.join(f'{0.8 * interp(DX, DW, x):.4f}:-2' for x in xs)


CASES = {
    'issue': ('file', 'dome_25995.json'),
    'airfoil_25994': ('file', 'wing_25994.json'),
    'mixed_spans': ('file', 'dome_mixed_spans.json'),
    'even15': ('gen', dome(15)),
    'cos_spacing': ('gen', dome(15, '--space', 'cos')),
    'jitter_spacing': ('gen', dome(15, '--space', 'jitter', '--amp', '0.4')),
    'random_spacing': ('gen', dome(15, '--space', 'rand', '--amp', '0.4')),
    'arc_spacing': ('gen', dome(15, '--space', 'arc')),
    'ends_spacing': ('gen', dome(15, '--space', 'ends')),
    'ripple_crown': ('gen', dome(15, '--ripple', '1.0', '--rm', '6')),
    'bell_crown': ('gen', dome(15, '--bell', '4')),
    'points_per_section': ('gen', dome(15, n='41,21,31,13,41,25,9,41,17,33,41,21,29,15,41')),
    'three_splines': ('gen', dome(15, '--skirt', skirt(15), '--skirtspline', '2')),
    'polyline_control': ('gen', dome(15, '--crown', 'poly')),
    'three_sections': ('gen', dome(3)),
    'eight_sections': ('gen', dome(8, n='21')),
    'twentyfive_sections': ('gen', dome(25, n='31')),
}


def script(case, build):
    kind, src = CASES[case]
    base = os.path.join(OUT, case)
    if kind == 'gen':
        subprocess.run([sys.executable, '-I', GEN, base + '.src.json', *src], check=True, capture_output=True)
        src = base + '.src.json'
    else:
        src = os.path.join(SCRIPTS, src)
    cmds = [c for c in json.load(open(src))['commands'] if c['command'] not in ('inspect.measure', 'file.export_stl')]
    stl = f'{base}_{build}.stl'
    cmds.append({'command': 'inspect.measure', 'params': {}})
    cmds.append({'command': 'file.export_stl', 'params': {'path': stl, 'bodies': ['L'], 'quality': 'fine'}})
    path = f'{base}_{build}.json'
    json.dump({'commands': cmds}, open(path, 'w'))
    return path, stl, cmds


def drawn_points(cmds):
    """World points the sections were drawn through: every spline fit point and line vertex,
    plus line midpoints (lines are exact). YZ sketch at offset x: sketch (u, v) is world (x, u, v)."""
    pts = []
    o, ex, ey = np.zeros(3), np.array([0.0, 1, 0]), np.array([0.0, 0, 1])
    for c in cmds:
        p = c['params']
        if c['command'] == 'sketch.create':
            pl = p['plane']
            if isinstance(pl, dict):
                o, ex, ey = (np.array(pl[k], dtype=float) for k in ('origin', 'x_dir', 'y_dir'))
            else:
                o, ex, ey = np.array([float(p.get('offset', 0)), 0, 0]), np.array([0.0, 1, 0]), np.array([0.0, 0, 1])
        elif c['command'] in ('sketch.spline.fit_point', 'sketch.line'):
            q = p['points']
            w = lambda u, v: o + u * ex + v * ey
            pts += [w(u, v) for u, v in q]
            if c['command'] == 'sketch.line':
                pts += [w((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(q, q[1:])]
    return np.array(pts)


def read_stl(path):
    d = open(path, 'rb').read()
    n = struct.unpack_from('<I', d, 80)[0]
    a = np.frombuffer(d, dtype=np.dtype([('n', '<3f4'), ('v', '<3f4', (3,)), ('x', '<u2')]), count=n, offset=84)
    return a['v'].astype(np.float64)


def mesh_stats(tri):
    flat = tri.reshape(-1, 3)
    _, idx = np.unique(flat, axis=0, return_inverse=True)
    idx = idx.reshape(-1, 3)
    e = np.sort(np.concatenate([idx[:, [0, 1]], idx[:, [1, 2]], idx[:, [2, 0]]]), axis=1)
    _, cnt = np.unique(e, axis=0, return_counts=True)
    area = 0.5 * np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1)
    vol = np.einsum('ij,ij->i', tri[:, 0], np.cross(tri[:, 1], tri[:, 2])).sum() / 6
    return dict(tris=len(tri), open=int((cnt == 1).sum()), nonman=int((cnt > 2).sum()),
                zero=int((area < 1e-9).sum()), stl_vol=vol)


def closest(p, a, b, c):
    """Closest points on triangles (a, b, c) to points p, all (N, 3) (Ericson, Real-Time Collision Detection 5.1.5)."""
    ab, ac, ap = b - a, c - a, p - a
    d1, d2 = (ab * ap).sum(1), (ac * ap).sum(1)
    bp = p - b
    d3, d4 = (ab * bp).sum(1), (ac * bp).sum(1)
    cp = p - c
    d5, d6 = (ab * cp).sum(1), (ac * cp).sum(1)
    va, vb, vc = d3 * d6 - d5 * d4, d5 * d2 - d1 * d6, d1 * d4 - d3 * d2
    den = va + vb + vc
    den = np.where(np.abs(den) < 1e-300, 1e-300, den)
    v, w = vb / den, vc / den
    out = a + ab * v[:, None] + ac * w[:, None]
    def put(mask, val):
        out[mask] = val[mask]
    with np.errstate(divide='ignore', invalid='ignore'):
        e_bc = (va <= 0) & (d4 - d3 >= 0) & (d5 - d6 >= 0)
        put(e_bc, b + (c - b) * ((d4 - d3) / ((d4 - d3) + (d5 - d6)))[:, None])
        e_ac = (vb <= 0) & (d2 >= 0) & (d6 <= 0)
        put(e_ac, a + ac * (d2 / (d2 - d6))[:, None])
        e_ab = (vc <= 0) & (d1 >= 0) & (d3 <= 0)
        put(e_ab, a + ab * (d1 / (d1 - d3))[:, None])
        put((d6 >= 0) & (d5 <= d6), c)
        put((d3 >= 0) & (d4 <= d3), b)
        put((d1 <= 0) & (d2 <= 0), a)
    return out


def dist_to_mesh(pts, tri, k=24):
    cen = tri.mean(1)
    _, nb = cKDTree(cen).query(pts, k=min(k, len(tri)))
    best = np.full(len(pts), np.inf)
    for j in range(nb.shape[1]):
        t = tri[nb[:, j]]
        q = closest(pts, t[:, 0], t[:, 1], t[:, 2])
        best = np.minimum(best, np.linalg.norm(q - pts, axis=1))
    return best


def sample(tri, n=30000, seed=7):
    area = 0.5 * np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1)
    rng = np.random.default_rng(seed)
    i = rng.choice(len(tri), n, p=area / area.sum())
    r1, r2 = rng.random(n), rng.random(n)
    s = np.sqrt(r1)
    t = tri[i]
    return t[:, 0] * (1 - s)[:, None] + t[:, 1] * (s * (1 - r2))[:, None] + t[:, 2] * (s * r2)[:, None]


def run(case, build):
    path, stl, cmds = script(case, build)
    loft, meas, exp, tot = [], [], [], []
    for _ in range(RUNS):
        if os.path.exists(stl):
            os.remove(stl)
        r = subprocess.run([EXE[build], 'run', path, '--results', '--timings'], capture_output=True, text=True, cwd=OUT)
        if r.returncode != 0:
            err = [l for l in (r.stdout + r.stderr).splitlines() if l.startswith('error')]
            return dict(case=case, build=build, failed=(err or ['rc %d' % r.returncode])[-1])
        d = json.loads(r.stdout)
        ms = {t['command']: t['ms'] for t in d['timings']}
        loft.append(ms['solid.loft']); meas.append(ms['inspect.measure']); exp.append(ms['file.export_stl'])
        tot.append(d['total_ms'])
    m = [x for x in d['results'] if isinstance(x, dict) and 'total' in x][0]['total']
    warn = r.stdout.count('smallest angle')
    tri = read_stl(stl)
    s = mesh_stats(tri)
    dp = dist_to_mesh(drawn_points(cmds), tri)
    med = statistics.median
    return dict(case=case, build=build, faces=m['faces'], edges=m['edges'], vol=m['volume_mm3'], area=m['area_mm2'],
                open_bodies=m['open_bodies_skipped'], warn=warn, loft=med(loft), measure=med(meas), export=med(exp),
                total=med(tot), drawn_max=float(dp.max()), drawn_mean=float(dp.mean()), tri=tri, **s)


def main():
    cases = sys.argv[1:] or list(CASES)
    rows = []
    for case in cases:
        r = {b: run(case, b) for b in BUILDS}
        dev = {}
        for c in BUILDS:
            for ref in REFS:
                if c in REFS or ref not in r or 'failed' in r[c] or 'failed' in r[ref]:
                    continue
                ab = dist_to_mesh(sample(r[c]['tri']), r[ref]['tri'])
                ba = dist_to_mesh(sample(r[ref]['tri']), r[c]['tri'])
                dev[f'{c} vs {ref}'] = dict(hausdorff=float(max(ab.max(), ba.max())), p99=float(np.percentile(np.concatenate([ab, ba]), 99)),
                                            mean=float((ab.mean() + ba.mean()) / 2), dvol=(r[c]['vol'] - r[ref]['vol']) / r[ref]['vol'])
        for x in r.values():
            x.pop('tri', None)
        rows.append(dict(case=case, runs=r, dev=dev))
        for x in r.values():
            if 'failed' in x:
                print(f"{case:20s} {x['build']:8s} FAILED {x['failed']}", flush=True)
                continue
            print(f"{case:20s} {x['build']:8s} faces={x['faces']:4d} tris={x['tris']:7d} open={x['open']} nonman={x['nonman']} "
                  f"zero={x['zero']} warn={x['warn']:3d} vol={x['vol']:.3f} drawn_max={x['drawn_max']:.4f} "
                  f"loft={x['loft']:8.0f} meas={x['measure']:6.0f} exp={x['export']:7.0f} total={x['total']:8.0f}", flush=True)
        for b, d in dev.items():
            print(f"{case:20s} {b}: hausdorff={d['hausdorff']:.4f} p99={d['p99']:.4f} mean={d['mean']:.5f} dvol={d['dvol']:.2e}", flush=True)
        json.dump(rows, open(os.path.join(OUT, 'results.json' if len(sys.argv) == 1 else 'results_part.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
