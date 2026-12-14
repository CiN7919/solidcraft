"""#29997 examples: the same dimension clicks on a build, in a separate SolidCraft instance
(--new-instance --control PORT, never the user's own window, never takes the focus).
usage: python -I drive.py APP.exe OUTDIR auto(0|1) [case ...]"""
import json, os, secrets, socket, subprocess, sys, time, pathlib
app, out, auto = sys.argv[1], pathlib.Path(sys.argv[2]), sys.argv[3] == "1"
cases = json.load(open(pathlib.Path(__file__).with_name(os.environ.get("CASES", "cases.json"))))
only = sys.argv[4:] or list(cases)
here = pathlib.Path(__file__).resolve().parent; out.mkdir(parents=True, exist_ok=True)
PORT = [7933]
def _si():
    si = subprocess.STARTUPINFO(); si.dwFlags |= 1; si.wShowWindow = 4; return si
def run_case(name):
    geo, dims = cases[name]
    token = secrets.token_hex(32)
    p = subprocess.Popen([app, '--new-instance', '--control', str(PORT[0])], env=dict(os.environ, SOLIDCRAFT_CONTROL_TOKEN=token), creationflags=0x00000008, startupinfo=_si())
    try:
        for _ in range(120):
            try: s = socket.create_connection(('127.0.0.1', PORT[0]), timeout=2); break
            except OSError: time.sleep(0.5)
        else: raise RuntimeError('no control port')
        s.settimeout(600); f = s.makefile('r', encoding='utf-8'); n = [0]
        def call(method, params):
            n[0] += 1; req = {"id": n[0], "method": method, "params": params}
            if n[0] == 1: req["token"] = token
            s.sendall((json.dumps(req) + "\n").encode()); return json.loads(f.readline())
        def recover():
            for _ in range(20):
                if not call("ui.recover", {}).get("result", {}).get("dialog"): return
                call("ui.recover", {"action": "later"}); time.sleep(0.5)
        time.sleep(2); recover()
        subprocess.run(['powershell', '-NoProfile', '-File', str(here / 'resize.ps1'), '-ProcId', str(p.pid), '-W', os.environ.get('WIN_W', '3840'), '-H', os.environ.get('WIN_H', '2160')], capture_output=True)
        time.sleep(2)
        call("ui.prefs", {"language": "en"})
        for st in [{"command": "sketch.create", "params": {"plane": "XY"}}] + geo:
            r = call("engine.execute", st)
            if not r.get("ok", True) or "error" in r: raise RuntimeError(f"{name} {st}: {json.dumps(r)[:400]}")
        call("ui.view", {"view": "top"}); call("engine.execute", {"command": "view.fit", "params": {}}); time.sleep(1)
        # room for the sketch palette on the right: zoom out a little and move the shape left
        cam = call("ui.camera", {})["result"]
        t = cam["target"]; d = cam["distance"]
        want = {"distance": d * 1.5, "target": [t[0] + 0.07 * d, t[1], t[2]]}
        # One camera for every build: the first run of a case records it, later runs reuse it
        # (view.fit differs between builds).
        cams_path = here / "cams.json"; cams = json.loads(cams_path.read_text()) if cams_path.exists() else {}
        # a window smaller than 4K gets its own camera, zoomed out further so placing clicks keep
        # clear of the status toast at the canvas's foot (it opens Messages when clicked)
        size = f"{os.environ.get('WIN_W', '3840')}x{os.environ.get('WIN_H', '2160')}"
        key = name if size == "3840x2160" else f"{name}@{size}"
        if key != name: want = {"distance": d * 2.0, "target": [t[0] + 0.07 * d, t[1], t[2]]}
        if key in cams: want = cams[key]
        else: cams[key] = want; cams_path.write_text(json.dumps(cams, indent=1))
        call("ui.camera", want); time.sleep(1)
        call("ui.start", {"command": "sketch.dimension"}); time.sleep(0.5)
        if auto:
            # Automatic placement is a checkbox of the Dimension tool (More section), not a pref.
            def handle(n):
                hs = call("ui.handles", {"prefix": n})["result"]
                return hs[0] if hs else None
            fold = handle("sketch_palette:options_fold")
            if fold: call("ui.click", {"x": fold["x"], "y": fold["y"]}); time.sleep(0.8)
            t = handle("sketch_palette:toggle:dimension_auto_place")
            if not t: raise RuntimeError(f"{name}: FAILED_AUTO no Automatic placement checkbox")
            call("ui.click", {"x": t["x"], "y": t["y"]}); time.sleep(0.8)
            if fold: call("ui.click", {"x": fold["x"], "y": fold["y"]}); time.sleep(0.8)
            print(json.dumps({"case": name, "auto_clicked": t}), flush=True)
        if os.environ.get("SHOW_MORE") == "1":
            hs = call("ui.handles", {"prefix": "sketch_palette:options_fold"})["result"]
            if hs: call("ui.click", {"x": hs[0]["x"], "y": hs[0]["y"]}); time.sleep(0.8)
        frames = out / "frames"; frames.mkdir(exist_ok=True); k = [0]
        def frame():
            if os.environ.get("FRAMES") != "1": return
            call("ui.move", {"x": 20, "y": 2100}) if False else None
            subprocess.run(['powershell', '-NoProfile', '-File', str(here / 'cap.ps1'), '-ProcId', str(p.pid), '-W', os.environ.get('WIN_W', '3840'), '-H', os.environ.get('WIN_H', '2160'), '-Out', str(frames / f"{name}_{k[0]:02d}.png")], capture_output=True)
            k[0] += 1
        frame()
        def scr(w): return call("ui.worldToScreen", {"points": [[w[0], w[1], 0]]})["result"][0]
        def count():
            pl = call("engine.execute", {"command": "parameters.list", "params": {}})
            return len([q for q in json.dumps(pl).split('"name": "')[1:] if q.startswith('d') and q.split('"')[0][1:].isdigit()])
        bad = []
        for di, dm in enumerate(dims):
            n0 = count()
            for pk in dm["pick"]:
                x, y = scr(pk); call("ui.move", {"x": x, "y": y}); time.sleep(0.15); call("ui.click", {"x": x, "y": y}); time.sleep(0.6)
            x, y = scr(dm["at"]); call("ui.move", {"x": x, "y": y}); time.sleep(0.15)
            call("ui.click", {"x": x, "y": y}); time.sleep(0.8); frame(); call("ui.key", {"key": "Enter"}); time.sleep(0.8); frame()
            # Each dimension is checked as soon as it is entered: one value more, or report it now.
            t_end = time.time() + 6
            while count() != n0 + 1 and time.time() < t_end: time.sleep(0.3)
            if count() != n0 + 1:
                bad.append(di)
                print(json.dumps({"case": name, "auto": auto, "FAILED_DIM": di, "pick": dm["pick"], "at": dm["at"], "status": call("ui.inspect", {}).get("result", {}).get("status")}), flush=True)
                call("ui.key", {"key": "Escape"}); time.sleep(0.5); call("ui.start", {"command": "sketch.dimension"}); time.sleep(0.5)
        if os.environ.get("KEEP_TOOL") != "1" and os.environ.get("SHOW_MORE") != "1": call("ui.key", {"key": "Escape"})
        call("ui.move", {"x": 20, "y": 2100}); time.sleep(3)
        png = out / f"{name}.png"
        cp = subprocess.run(['powershell', '-NoProfile', '-File', str(here / 'cap.ps1'), '-ProcId', str(p.pid), '-W', os.environ.get('WIN_W', '3840'), '-H', os.environ.get('WIN_H', '2160'), '-Out', str(png)], capture_output=True, text=True)
        ins = call("engine.execute", {"command": "sketch.solve", "params": {}})
        pl = call("engine.execute", {"command": "parameters.list", "params": {}})
        committed = len([q for q in json.dumps(pl).split('"name": "')[1:] if q.startswith('d') and q.split('"')[0][1:].isdigit()])
        print(json.dumps({"case": name, "auto": auto, "shot": cp.stdout.strip(), "asked": len(dims), "committed": committed, "OK": committed == len(dims), "failed": bad, "solve": json.dumps(ins)[:200]}), flush=True)
    finally:
        p.kill(); p.wait(); PORT[0] += 1; time.sleep(2)
for c in only: run_case(c)
