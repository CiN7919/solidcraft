"""#34753 before/after stills: a plate with a boss, the Fillet dialog open with Step values on,
captured by PrintWindow (window not brought forward), then the dialog's handles printed.
usage: python -I shoot.py APP.exe OUT.png PORT"""
import json, os, secrets, socket, subprocess, sys, time

app, shot, PORT = sys.argv[1], sys.argv[2], int(sys.argv[3])
token = secrets.token_hex(32)
p = subprocess.Popen([app, "--new-instance", "--control", str(PORT)], env=dict(os.environ, SOLIDCRAFT_CONTROL_TOKEN=token))
for _ in range(240):
    try:
        s = socket.create_connection(("127.0.0.1", PORT), timeout=2); break
    except OSError:
        time.sleep(0.5)
else:
    p.kill(); raise SystemExit("FAILED_PORT")
s.settimeout(120); f = s.makefile("r", encoding="utf-8"); n = [0]


def call(method, params):
    n[0] += 1; req = {"id": n[0], "method": method, "params": params}
    if n[0] == 1:
        req["token"] = token
    s.sendall((json.dumps(req) + "\n").encode()); return json.loads(f.readline())


def palette(text):
    call("ui.palette", {}); time.sleep(0.6); call("ui.text", {"text": text}); time.sleep(0.9)
    call("ui.key", {"key": "Enter"}); time.sleep(1.5)


try:
    time.sleep(2)
    for _ in range(20):
        if not call("ui.recover", {}).get("result", {}).get("dialog"):
            break
        call("ui.recover", {"action": "later"}); time.sleep(0.5)
    print("prefs", json.dumps(call("ui.prefs", {"language": "en", "look_at_anim": False, "step_values": True}))[:200])
    r = call("engine.execute", {"command": "solid.box", "params": {"corner": [0, 0, 0], "length": 80, "width": 50, "height": 12, "name": "Plate"}})
    print("box", json.dumps(r)[:160])
    if r.get("error"):
        raise SystemExit("FAILED_BOX")
    call("ui.view", {"view": "iso"}); call("engine.execute", {"command": "view.fit", "params": {}}); time.sleep(1)
    palette("Shell")
    d = call("ui.inspect", {}).get("result", {}).get("dialog")
    print("dialog", json.dumps(d)[:600])
    if not d:
        raise SystemExit("FAILED_DIALOG")
    time.sleep(1)
    hs = call("ui.handles", {"prefix": "dialog:"})["result"]
    hs = hs.get("handles", hs) if isinstance(hs, dict) else hs
    print("names", [h.get("name") for h in hs][:40])
    field = next((h for h in hs if h.get("name") == "dialog:Thickness"), None)
    if not field:
        raise SystemExit("FAILED_FIELD")
    call("ui.move", {"x": field["x"], "y": field["y"]}); time.sleep(0.8)
    call("ui.move", {"x": field["x"] + 1, "y": field["y"]}); time.sleep(0.8)
    hs = call("ui.handles", {"prefix": "dialog:"})["result"]
    hs = hs.get("handles", hs) if isinstance(hs, dict) else hs
    up = next((h for h in hs if h.get("name") == "dialog:Thickness up"), None)
    print("arrow up", up)
    if os.environ.get("NEED_ARROWS") and not up:
        raise SystemExit("FAILED_ARROWS")
    if up:
        call("ui.click", {"x": up["x"], "y": up["y"]}); time.sleep(0.8)
        call("ui.move", {"x": field["x"], "y": field["y"]}); time.sleep(0.8)
        d = call("ui.inspect", {}).get("result", {}).get("dialog")
        print("after click", json.dumps(d)[:400])
    subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "C:/Users/asus/work/tools/shots/cap.ps1",
                    "-ProcId", str(p.pid), "-Out", shot], check=True)
    time.sleep(1)
    insp = call("ui.inspect", {}).get("result", {})
    hs = {k: v for k, v in (insp.get("handles") or {}).items() if k.startswith("dialog:")} if isinstance(insp.get("handles"), dict) else insp.get("handles")
    print("handles", json.dumps(hs)[:1500])
    print("shot", shot)
finally:
    p.kill()
