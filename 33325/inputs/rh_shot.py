"""#33325 images: a design opened in its own app instance (--new-instance --control PORT, never the
user's window), maximised at 4K, iso view with the timeline (History bar) shown, captured with
PrintWindow before and after Remove History on Target. Each step checks its own result and stops
with FAILED_<what> on a mismatch (rule 34).
usage: python -I rh_shot.py APP.exe DESIGN.sc OUTDIR TAG [PORT]"""
import json, os, secrets, socket, subprocess, sys, time, pathlib

app, design, out, tag = sys.argv[1], sys.argv[2], pathlib.Path(sys.argv[3]), sys.argv[4]
PORT = int(sys.argv[5]) if len(sys.argv) > 5 else 7961
tools = pathlib.Path("C:/Users/asus/work/tools/shots")
out.mkdir(parents=True, exist_ok=True)
token = secrets.token_hex(32)
si = subprocess.STARTUPINFO(); si.dwFlags |= 1; si.wShowWindow = 4
p = subprocess.Popen([app, "--new-instance", "--control", str(PORT)], env=dict(os.environ, SOLIDCRAFT_CONTROL_TOKEN=token), creationflags=0x00000008, startupinfo=si)
n = [0]


def fail(what, detail=""):
    print(f"FAILED_{what} {detail}"[:600], flush=True)
    p.kill(); sys.exit(1)


try:
    for _ in range(120):
        try:
            s = socket.create_connection(("127.0.0.1", PORT), timeout=2); break
        except OSError:
            time.sleep(0.5)
    else:
        fail("control_port")
    s.settimeout(600); f = s.makefile("r", encoding="utf-8")

    def call(method, params):
        n[0] += 1; req = {"id": n[0], "method": method, "params": params}
        if n[0] == 1:
            req["token"] = token
        s.sendall((json.dumps(req) + "\n").encode()); return json.loads(f.readline())

    def run(cmd, params):
        r = call("engine.execute", {"command": cmd, "params": params})
        if r.get("running"):
            for _ in range(600):
                time.sleep(5)
                q = call("control.pending", {})
                text = json.dumps(q)
                if '"running": true' not in text and '"busy": true' not in text:
                    print("pending done:", text[:200], flush=True)
                    r = q.get("result", q) if isinstance(q.get("result", q), dict) else q
                    if "error" in r and "running" not in json.dumps(r):
                        fail(cmd + "_pending", text)
                    r = {"ok": True}
                    break
            else:
                fail(cmd + "_timeout")
        if "error" in r or r.get("ok") is False:
            fail(cmd, json.dumps(r))
        return r

    def shot(name):
        call("ui.view", {"view": "iso"}); run("view.fit", {}); time.sleep(3)
        png = out / f"{tag}.{name}.png"
        subprocess.run(["powershell", "-NoProfile", "-File", str(tools / "cap.ps1"), "-ProcId", str(p.pid), "-Out", str(png)], capture_output=True)
        if not png.exists():
            fail("capture", str(png))
        print(json.dumps({"png": str(png)}), flush=True)

    time.sleep(2)
    for _ in range(20):
        if not call("ui.recover", {}).get("result", {}).get("dialog"):
            break
        call("ui.recover", {"action": "later"}); time.sleep(0.5)
    subprocess.run(["powershell", "-NoProfile", "-File", str(tools / "resize.ps1"), "-ProcId", str(p.pid), "-W", "3840", "-H", "2160"], capture_output=True)
    call("ui.prefs", {"language": "en"})
    t = time.time(); run("doc.open", {"path": str(pathlib.Path(design).resolve())})
    m = run("inspect.measure", {})
    bodies = json.dumps(m).count('"volume_mm3"') - 1
    print("open", round(time.time() - t, 1), "s, bodies", bodies, flush=True)
    if bodies < 2:
        fail("open_bodies", json.dumps(m)[:300])
    shot("before")
    t = time.time(); run("body.remove_history", {"body": "Target"})
    print("remove_history", round(time.time() - t, 2), "s", flush=True)
    m2 = run("inspect.measure", {})
    if json.dumps(m2).count('"volume_mm3"') - 1 != bodies:
        fail("body_count_changed", json.dumps(m2)[:300])
    shot("after")
    print("DONE", tag, flush=True)
finally:
    p.kill(); time.sleep(1)
