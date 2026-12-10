"""Screenshots of SolidCraft itself through its control channel, in a separate instance
(--new-instance --control PORT) so the user's own SolidCraft is never touched.
usage: python -I drive_after.py APP.exe OUTDIR shots.json [name ...]"""
import json, os, secrets, socket, subprocess, sys, time, pathlib
app, out, shots = sys.argv[1], pathlib.Path(sys.argv[2]), json.load(open(sys.argv[3]))
only = set(sys.argv[4:])
here = pathlib.Path(__file__).resolve().parent
PORT = 7931
def _si():
    si = subprocess.STARTUPINFO(); si.dwFlags |= 1; si.wShowWindow = 4  # SW_SHOWNOACTIVATE: never takes the focus
    return si
def run_case(name, steps):
    token = secrets.token_hex(32)
    env = dict(os.environ, SOLIDCRAFT_CONTROL_TOKEN=token)
    p = subprocess.Popen([app, '--new-instance', '--control', str(PORT)], env=env,
                         creationflags=0x00000008, startupinfo=_si())
    try:
        for _ in range(120):
            try:
                s = socket.create_connection(('127.0.0.1', PORT), timeout=2); break
            except OSError: time.sleep(0.5)
        else: raise RuntimeError('no control port')
        s.settimeout(3700); f = s.makefile('r', encoding='utf-8')
        n = [0]
        def call(method, params):
            n[0] += 1
            req = {"id": n[0], "method": method, "params": params}
            if n[0] == 1: req["token"] = token
            s.sendall((json.dumps(req) + chr(10)).encode())
            return json.loads(f.readline())
        def close_recover():
            # the "Recover unsaved design?" prompt is answered "later": it closes and keeps every
            # autosave (the recovery folder may hold the user's own unsaved designs: never discard)
            for _ in range(20):
                d = call("ui.recover", {}).get("result", {}).get("dialog")
                if not d: return
                call("ui.recover", {"action": "later"}); time.sleep(0.5)
            raise RuntimeError("recover prompt does not close")
        time.sleep(2); close_recover()
        # the window takes its capture size before the view is fitted, so every shot has one camera
        subprocess.run(['powershell', '-NoProfile', '-File', str(here / 'resize.ps1'), '-ProcId', str(p.pid)], capture_output=True, text=True)
        time.sleep(2)
        res = []
        for i, st in enumerate(steps):
            t = time.perf_counter()
            r = call("engine.execute", {"command": st["command"], "params": st.get("params", {})})
            dt = time.perf_counter() - t
            if not r.get('ok', True) or 'error' in r:
                raise RuntimeError(f"{name} step {i} {st['command']}: {json.dumps(r)[:600]}")
            res.append((st['command'], round(dt, 2), r))
        close_recover()
        time.sleep(4)
        ui = call("ui.inspect", {}).get("result", {})
        if ui.get("dialog") or ui.get("windows"):
            raise RuntimeError(f"{name}: something is open over the model: dialog={ui.get('dialog')} windows={ui.get('windows')}")
        png = out / f"{name}.png"
        cp = subprocess.run(['powershell', '-NoProfile', '-File', str(here / 'cap.ps1'), '-ProcId', str(p.pid), '-Out', str(png)], capture_output=True, text=True)
        meas = [r for c, _, r in res if c == 'inspect.measure']
        tot = meas[-1].get('result', meas[-1]).get('total', {}) if meas else {}
        print(json.dumps({"case": name, "shot": cp.stdout.strip(), "volume": tot.get('volume_mm3'), "faces": tot.get('faces'), "steps": [(c, d) for c, d, _ in res]}), flush=True)
        try: call("app.quit", {"ask": False, "force": True})
        except Exception: pass
        s.close()
    finally:
        try: p.wait(timeout=30)
        except subprocess.TimeoutExpired: p.kill(); p.wait()
        time.sleep(1)
for name, steps in shots.items():
    if only and name not in only: continue
    try: run_case(name, steps)
    except Exception as e: print(json.dumps({"case": name, "error": str(e)[:800]}), flush=True)
