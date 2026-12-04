"""Pictures of each case on main and this PR, same view: suite/pics/<case>_<build>.png (SC_BUILDS as for suite.py)."""
import json, os, subprocess, sys
from suite import CASES, EXE, OUT, script

PICS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pics')
os.makedirs(PICS, exist_ok=True)
for case in sys.argv[1:] or list(CASES):
    for build in EXE:
        path, _, cmds = script(case, build)
        cmds = [c for c in cmds if c['command'] not in ('inspect.measure', 'file.export_stl')]
        snap = os.path.join(OUT, f'{case}_{build}.snap.json')
        json.dump({'commands': cmds}, open(snap, 'w'))
        png = os.path.join(PICS, f'{case}_{build}.png')
        r = subprocess.run([EXE[build], 'snapshot', snap, '--out', png, '--view', 'iso', '--width', '900', '--height', '600',
                            '--quality', 'fine', '--no-grid'], capture_output=True, text=True)
        print(case, build, r.returncode, r.stderr.strip()[-200:], flush=True)
