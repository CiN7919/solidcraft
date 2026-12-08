import subprocess, time, json, statistics, struct
import sys
d = sys.argv[1].rstrip('/') + '/'  # folder with cli_pr.txt, cli_main.txt (paths of the two CLIs), media/<case>.json and fin/
PR = open(d + 'cli_pr.txt').read().strip(); MAIN = open(d + 'cli_main.txt').read().strip()
cases = ['plate96_floor_round', 'plate96_rim_round', 'plate96_rim_chamfer', 'plate100_close_rims', 'plate25_touching_holes']
out = {}
for c in cases:
    res = {'main': [], 'pr': []}; q = {}
    for i in range(1, 4):
        for side, cli in (('main', MAIN), ('pr', PR)):
            stl = f'{d}fin/{c}_{side}{i}.stl'; js = f'{d}fin/{c}_{side}{i}.json'
            t = time.perf_counter()
            r = subprocess.run([cli, 'run', d + 'media/' + c + '.json', '--out', stl, '--results', '--json-out', js], capture_output=True, text=True)
            e = time.perf_counter() - t
            res[side].append(e)
            b = open(stl, 'rb').read() if r.returncode == 0 else b''
            q[side] = (r.returncode, struct.unpack('<I', b[80:84])[0] if b else None)
            print(c, side, i, r.returncode, round(e, 2), q[side], flush=True)
    out[c] = {'median': {k: round(statistics.median(v), 2) for k, v in res.items()}, 'runs': res, 'quality': q}
    print(c, out[c]['median'], flush=True)
json.dump(out, open(d + 'time_all.json', 'w'), indent=1)
