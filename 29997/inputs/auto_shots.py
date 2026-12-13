"""#29997 images: Automatic placement with a typed value, and a double-click edit with
Automatic placement on. A separate instance (--new-instance --control PORT), PrintWindow
captures, each step checked before the next.
usage: python -I auto_shots.py APP.exe OUTDIR"""
import json, os, secrets, socket, subprocess, sys, time, pathlib

app, out = sys.argv[1], pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
tools = pathlib.Path("C:/Users/asus/work/tools/shots")
PORT = 7961
token = secrets.token_hex(32)
si = subprocess.STARTUPINFO(); si.dwFlags |= 1; si.wShowWindow = 4
p = subprocess.Popen([app, "--new-instance", "--control", str(PORT)], env=dict(os.environ, SOLIDCRAFT_CONTROL_TOKEN=token), creationflags=0x00000008, startupinfo=si)
try:
    for _ in range(120):
        try:
            s = socket.create_connection(("127.0.0.1", PORT), timeout=2); break
        except OSError:
            time.sleep(0.5)
    else:
        raise RuntimeError("no control port")
    s.settimeout(120); f = s.makefile("r", encoding="utf-8"); n = [0]

    def call(method, params):
        n[0] += 1; req = {"id": n[0], "method": method, "params": params}
        if n[0] == 1: req["token"] = token
        s.sendall((json.dumps(req) + "\n").encode()); return json.loads(f.readline())

    def shot(name):
        time.sleep(0.8)
        subprocess.run(["powershell", "-NoProfile", "-File", str(tools / "cap.ps1"), "-ProcId", str(p.pid), "-Out", str(out / f"{name}.png")], capture_output=True)
        print("shot", name, flush=True)

    def dims():
        pl = call("engine.execute", {"command": "parameters.list", "params": {}})
        out = {}
        def walk(o):
            if isinstance(o, dict):
                nm = o.get("name")
                if isinstance(nm, str) and nm[:1] == "d" and nm[1:].isdigit() and "value" in o:
                    out[nm] = o["value"]
                for v in o.values(): walk(v)
            elif isinstance(o, list):
                for v in o: walk(v)
        walk(pl)
        return out

    def scr(w):
        return call("ui.worldToScreen", {"points": [[w[0], w[1], 0]]})["result"][0]

    time.sleep(2)
    for _ in range(20):
        if not call("ui.recover", {}).get("result", {}).get("dialog"): break
        call("ui.recover", {"action": "later"}); time.sleep(0.5)
    subprocess.run(["powershell", "-NoProfile", "-File", str(tools / "resize.ps1"), "-ProcId", str(p.pid), "-W", "3840", "-H", "2160"], capture_output=True)
    call("ui.prefs", {"language": "en"})
    # a plate with a slot and a hole, away from the origin square
    for st in [
        {"command": "sketch.create", "params": {"plane": "XY"}},
        {"command": "sketch.line", "params": {"points": [[20, 10], [80, 10], [80, 45], [20, 45], [20, 10]]}},
        {"command": "sketch.circle.center", "params": {"center": [65, 28], "radius": 6}},
    ]:
        r = call("engine.execute", st)
        if "error" in r or not r.get("ok", True): raise RuntimeError(f"{st}: {json.dumps(r)[:300]}")
    call("ui.view", {"view": "top"}); call("engine.execute", {"command": "view.fit", "params": {}}); time.sleep(1)
    cam = call("ui.camera", {})["result"]; t = cam["target"]
    call("ui.camera", {"distance": cam["distance"] * 1.6, "target": [t[0] + 0.1 * cam["distance"], t[1], t[2]]}); time.sleep(1)
    call("ui.start", {"command": "sketch.dimension"}); time.sleep(0.8)
    # Automatic placement on: the checkbox under More in the tool's panel
    fold = call("ui.handles", {"prefix": "sketch_palette:options_fold"})["result"]
    if fold: call("ui.click", {"x": fold[0]["x"], "y": fold[0]["y"]}); time.sleep(0.8)
    tg = call("ui.handles", {"prefix": "sketch_palette:toggle:dimension_auto_place"})["result"]
    if not tg: raise RuntimeError("FAILED_no_auto_place_toggle")
    call("ui.click", {"x": tg[0]["x"], "y": tg[0]["y"]}); time.sleep(0.8)
    print("toggle", json.dumps(call("ui.handles", {"prefix": "sketch_palette:toggle:dimension_auto_place"})["result"])[:200], flush=True)

    # 1. a new dimension with a typed value: pick the top edge, the value box opens with 60
    before = dims()
    x, y = scr([40, 45]); call("ui.move", {"x": x, "y": y}); time.sleep(0.3); call("ui.click", {"x": x, "y": y}); time.sleep(1)
    x, y = scr([50, 70]); call("ui.move", {"x": x, "y": y}); time.sleep(0.6)
    shot("typed_1_picked")
    call("ui.text", {"text": "90"}); time.sleep(0.6)
    shot("typed_2_typed")
    call("ui.key", {"key": "Enter"})
    for _ in range(30):
        after = dims()
        if len(after) > len(before): break
        time.sleep(0.3)
    else:
        raise RuntimeError("FAILED_typed_dimension_not_added")
    new = [k for k in after if k not in before]
    print("added", new, after[new[0]], flush=True)
    shot("typed_3_done")

    # 2. the hole: a diameter, Enter alone keeps the measured 12
    before = dims()
    x, y = scr([65 + 6 * 0.7071, 28 + 6 * 0.7071]); call("ui.move", {"x": x, "y": y}); time.sleep(0.3); call("ui.click", {"x": x, "y": y}); time.sleep(1)
    call("ui.key", {"key": "Enter"})
    for _ in range(30):
        after = dims()
        if len(after) > len(before): break
        time.sleep(0.3)
    else:
        raise RuntimeError("FAILED_measured_dimension_not_added")
    new = [k for k in after if k not in before]
    print("added", new, after[new[0]], flush=True)
    shot("edit_1_before")
    # 3. a double-click on the Ø12 value opens it; type 20; Enter
    vx, vy = 735 * 3 / 1.5, 304 * 3 / 1.5
    call("ui.move", {"x": vx, "y": vy}); time.sleep(0.4)
    call("ui.click", {"x": vx, "y": vy, "double": True}); time.sleep(1)
    shot("edit_2_open")
    call("ui.key", {"key": "A", "mods": ["ctrl"]}); call("ui.text", {"text": "20"}); time.sleep(0.6)
    shot("edit_3_typed")
    call("ui.key", {"key": "Enter"})
    for _ in range(30):
        if dims().get("d2") == 20.0: break
        time.sleep(0.3)
    else:
        raise RuntimeError("FAILED_edit_not_applied " + json.dumps(dims())[:300])
    print("edited d2 -> 20", flush=True)
    shot("edit_4_done")
    print("tool", json.dumps(call("ui.inspect", {})["result"].get("tool")), flush=True)
finally:
    p.kill()
