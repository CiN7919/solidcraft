"""#29997: frame time while a dimension follows the pointer, main against the PR (Automatic
placement on). Same sketch (the bracket with its 7 dimensions placed), Dimension tool on, the
first edge picked, then 60 pointer moves across the canvas; after each, the app's own last frame
time (`ui.inspect` frame_ms). Builds alternate, 3 runs each. usage: perf.py MAIN.exe PR.exe"""
import json, os, secrets, socket, subprocess, sys, time, pathlib, statistics
here = pathlib.Path(__file__).resolve().parent
cases = json.load(open(here / "cases.json"))
PORT = [7990]
def _si():
    si = subprocess.STARTUPINFO(); si.dwFlags |= 1; si.wShowWindow = 4; return si
def run(app, auto):
    token = secrets.token_hex(32)
    p = subprocess.Popen([app, '--new-instance', '--control', str(PORT[0])], env=dict(os.environ, SOLIDCRAFT_CONTROL_TOKEN=token), creationflags=0x00000008, startupinfo=_si())
    try:
        for _ in range(120):
            try: s = socket.create_connection(('127.0.0.1', PORT[0]), timeout=2); break
            except OSError: time.sleep(0.5)
        s.settimeout(600); f = s.makefile('r', encoding='utf-8'); n = [0]
        def call(m, prm):
            n[0] += 1; req = {"id": n[0], "method": m, "params": prm}
            if n[0] == 1: req["token"] = token
            s.sendall((json.dumps(req) + "\n").encode()); return json.loads(f.readline())
        time.sleep(2)
        for _ in range(20):
            if not call("ui.recover", {}).get("result", {}).get("dialog"): break
            call("ui.recover", {"action": "later"}); time.sleep(0.5)
        subprocess.run(['powershell', '-NoProfile', '-File', str(here / 'resize.ps1'), '-ProcId', str(p.pid)], capture_output=True)
        time.sleep(2); call("ui.prefs", {"dimension_auto_place": auto})
        geo, dims = cases["bracket"]
        for st in [{"command": "sketch.create", "params": {"plane": "XY"}}] + geo: call("engine.execute", st)
        call("ui.view", {"view": "top"}); call("engine.execute", {"command": "view.fit", "params": {}}); time.sleep(1)
        scr = lambda w: call("ui.worldToScreen", {"points": [[w[0], w[1], 0]]})["result"][0]
        call("ui.start", {"command": "sketch.dimension"}); time.sleep(0.5)
        for dm in dims:  # the 7 dimensions, so the scene has values and lines to avoid
            for pk in dm["pick"]:
                x, y = scr(pk); call("ui.click", {"x": x, "y": y}); time.sleep(0.4)
            x, y = scr(dm["at"]); call("ui.click", {"x": x, "y": y}); time.sleep(0.5); call("ui.key", {"key": "Enter"}); time.sleep(0.5)
        x, y = scr([60, 0]); call("ui.click", {"x": x, "y": y}); time.sleep(0.5)  # a new draft on the bottom edge
        ms = []
        for k in range(60):
            w = [10 + k * 1.8, -25 + (k % 10) * 5]
            x, y = scr(w); call("ui.move", {"x": x, "y": y}); time.sleep(0.12)
            ms.append(call("ui.inspect", {})["result"]["frame_ms"])
        call("ui.key", {"key": "Escape"})
        return statistics.median(ms), max(ms)
    finally:
        p.kill(); p.wait(); PORT[0] += 1; time.sleep(2)
res = {"main": [], "pr": []}
for i in range(3):
    res["main"].append(run(sys.argv[1], False)); print("main", res["main"][-1], flush=True)
    res["pr"].append(run(sys.argv[2], True)); print("pr", res["pr"][-1], flush=True)
for b, r in res.items():
    print(b, "median of medians %.1f ms, worst %.1f ms" % (statistics.median(x[0] for x in r), max(x[1] for x in r)))
