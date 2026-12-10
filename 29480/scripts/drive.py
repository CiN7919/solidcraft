"""Drive a SolidCraft app build over its control port: build four turned-component designs,
open Extrude -> Join on each, and save a window screenshot once the preview has settled."""
import json, os, socket, subprocess, sys, time
exe, tag, outdir = sys.argv[1], sys.argv[2], sys.argv[3]
PORT = 7911
TOKEN = "a1" * 20
env = dict(os.environ, SOLIDCRAFT_CONTROL_TOKEN=TOKEN)
app = subprocess.Popen([exe, "--new-instance", "--control", str(PORT)], env=env)
sock = None
for _ in range(120):
    try:
        sock = socket.create_connection(("127.0.0.1", PORT), timeout=5); break
    except OSError:
        time.sleep(1)
f = sock.makefile("rw", encoding="utf-8")
n = 0
def call(method, params=None, check=True):
    global n; n += 1
    req = {"id": n, "method": method, "params": params or {}}
    if n == 1: req["token"] = TOKEN
    f.write(json.dumps(req) + "\n"); f.flush()
    sock.settimeout(600)
    r = json.loads(f.readline())
    if check and not r.get("ok"): raise RuntimeError(f"{method} {params}: {r.get('error')}")
    return r.get("result") if r.get("ok") else r
def ex(cmd, params=None): return call("engine.execute", {"command": cmd, "params": params or {}})
time.sleep(3)
call("ui.home", {"open": False}, check=False)
def dismiss_recover():
    # The recovery prompt of earlier killed runs, and its "Discard N autosaves?" confirmation.
    for _ in range(4):
        hs = call("ui.handles", {}, check=False)
        items = hs if isinstance(hs, list) else (hs or {}).get("handles", [])
        hits = [h for h in items if "Discard all" in h["name"]]
        if not hits: return
        h = hits[-1]
        call("ui.click", {"x": h["x"], "y": h["y"]}); time.sleep(1)
dismiss_recover()
call("ui.prefs", {"language": "en"}, check=False)

def new_doc(): call("ui.documents", {"action": "new"})
def comp(name):
    c = ex("component.create", {"name": name, "grounded": False}); return c["component"], c["occurrence"]
def sketch_on(z_point, circles):
    sk = ex("sketch.create", {"plane": {"face": z_point}, "project_edges": False})["sketch"]
    for (x, y, r) in circles: ex("sketch.circle.center", {"center": [x, y], "radius": r})
    ex("sketch.finish", {}); return sk

cases = []
# 1: #29475's rail, turned 90 deg about Y; three bosses on its end face.
def rail():
    c, o = comp("Rail")
    ex("solid.box", {"length": 20, "width": 18, "height": 200, "corner": [-10, -9, 0], "body_name": "Rail"})
    sk = sketch_on([0, 0, 200], [(-5, 0, 3), (5, 0, 3), (0, 0, 1.5)])
    ex("component.activate", {"component": 0})
    ex("occurrence.move", {"occurrence": o, "axis": [0, 1, 0], "angle": "90 deg", "origin": [0, 0, 0]})
    return c, o, sk, 40
cases.append(("ex1_rail", rail))
# 2: a bracket turned about two axes (35 deg about X, then 50 deg about Z), five bosses on its top.
def bracket():
    c, o = comp("Bracket")
    ex("solid.box", {"length": 120, "width": 60, "height": 15, "corner": [0, 0, 0], "body_name": "Plate"})
    ex("solid.box", {"length": 15, "width": 60, "height": 70, "corner": [0, 0, 15], "body_name": "Web", "operation": "join"}) if False else None
    sk = sketch_on([60, 30, 15], [(25, 15, 6), (25, 45, 6), (70, 15, 6), (70, 45, 6), (100, 30, 9)])
    ex("component.activate", {"component": 0})
    ex("occurrence.move", {"occurrence": o, "axis": [1, 0, 0], "angle": "35 deg", "origin": [0, 0, 0]})
    ex("occurrence.move", {"occurrence": o, "axis": [0, 0, 1], "angle": "50 deg", "origin": [0, 0, 0]})
    return c, o, sk, 25
cases.append(("ex2_bracket", bracket))
# 3: nested: an Arm component inside a Base component; Base turned 90 deg about X, Arm 45 deg about Z inside it.
def nested():
    b, bo = comp("Base")
    ex("solid.box", {"length": 80, "width": 80, "height": 10, "corner": [-40, -40, 0], "body_name": "BasePlate"})
    a, ao = comp("Arm")
    ex("solid.box", {"length": 100, "width": 16, "height": 16, "corner": [0, -8, 10], "body_name": "ArmBar"})
    sk = sketch_on([50, 0, 26], [(20, 0, 5), (50, 0, 5), (80, 0, 5)])
    ex("component.activate", {"component": b, "occurrence": bo})
    ex("occurrence.move", {"occurrence": ao, "axis": [0, 0, 1], "angle": "45 deg", "origin": [0, 0, 0]})
    ex("component.activate", {"component": 0})
    ex("occurrence.move", {"occurrence": bo, "axis": [1, 0, 0], "angle": "90 deg", "origin": [0, 0, 0]})
    return a, ao, sk, 30
cases.append(("ex3_nested", nested))
# 4: a cylinder placed far away and turned 120 deg about a slanted axis; a ring of six bosses on its end.
def far():
    c, o = comp("Drum")
    ex("solid.cylinder", {"radius": 40, "height": 60, "center": [0, 0, 0], "body_name": "Drum"})
    import math
    sk = sketch_on([0, 0, 60], [(25 * math.cos(k * math.pi / 3), 25 * math.sin(k * math.pi / 3), 5) for k in range(6)])
    ex("component.activate", {"component": 0})
    ex("occurrence.move", {"occurrence": o, "axis": [1, 1, 1], "angle": "120 deg", "origin": [0, 0, 0]})
    ex("occurrence.move", {"occurrence": o, "translate": [400, 250, 100]})
    return c, o, sk, 35
cases.append(("ex4_far", far))

def set_join(hs, dist):
    items = hs if isinstance(hs, list) else hs.get("handles", [])
    by = {h["name"]: h for h in items}
    join = next((h for k, h in by.items() if k.lower().endswith("join") and ("operation" in k.lower() or "op" in k.lower())), None)
    if join: call("ui.click", {"x": join["x"], "y": join["y"]})
    field = next((h for k, h in by.items() if "distance" in k.lower()), None)
    if field:
        call("ui.click", {"x": field["x"], "y": field["y"], "double": True})
        call("ui.key", {"key": "A", "ctrl": True}); call("ui.text", {"text": str(dist)}); call("ui.key", {"key": "Tab"})
    log.write(f"set_join: join={join and join['name']} field={field and field['name']}\n"); log.flush()

only = sys.argv[4:] or [c[0] for c in cases]
log = open(os.path.join(outdir, f"drive_{tag}.log"), "a")
for name, build in cases:
    if name not in only: continue
    try:
        dismiss_recover(); new_doc(); time.sleep(1)
        c, o, sk, dist = build()
        call("ui.view", {"view": "iso"}); call("ui.view", {"view": "fit"})
        cam = call("ui.camera", {}, check=False) or {}
        d = (cam.get("distance") if isinstance(cam, dict) else None) or (cam.get("camera", {}).get("distance") if isinstance(cam, dict) else None)
        log.write(f"{name} camera {json.dumps(cam)[:300]}\n")
        cams = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cams.json")))
        c0 = cams[name]
        call("ui.camera", {"target": c0["target"], "distance": c0["distance"], "yaw": -0.7853981633974483, "pitch": 0.6154797086703874, "roll": 0.0})
        ex("component.activate", {"component": c, "occurrence": o})
        call("ui.start", {"command": "solid.extrude", "params": {"sketch": sk}})
        time.sleep(2)
        hs = call("ui.handles", {})
        if os.environ.get("DUMP"):
            log.write(json.dumps(hs)[:20000] + "\n"); log.flush()
        set_join(hs, dist)
        time.sleep(8)
        dismiss_recover(); time.sleep(2)
        call("ui.camera", {"target": c0["target"], "distance": c0["distance"], "yaw": -0.7853981633974483, "pitch": 0.6154797086703874, "roll": 0.0}); time.sleep(2)
        path = os.path.join(outdir, f"{name}.{tag}.png").replace("/", "\\")
        r = call("ui.screenshot", {"path": path}, check=False)
        log.write(f"{name}: {json.dumps(r)[:300]}\n"); log.flush()
        call("ui.key", {"key": "Escape"}, check=False); time.sleep(1)
    except Exception as e:
        log.write(f"{name}: ERROR {e}\n"); log.flush()
call("app.quit", {}, check=False)
time.sleep(2); app.kill()
