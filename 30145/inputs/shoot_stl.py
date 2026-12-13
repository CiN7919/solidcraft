"""#30145 images: each exported STL opened in SolidCraft (the same app for both files, so only the
file differs), same view and fit, captured by PrintWindow.
usage: python -I shoot_stl.py APP.exe OUTDIR PORT file.stl..."""
import json, os, secrets, socket, subprocess, sys, time, pathlib

app, out, PORT = sys.argv[1], pathlib.Path(sys.argv[2]), int(sys.argv[3])
files = [pathlib.Path(a) for a in sys.argv[4:]]
out.mkdir(parents=True, exist_ok=True)
tools = pathlib.Path(__file__).resolve().parent  # cap.ps1 and resize.ps1 beside this script
for stl in files:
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
        s.settimeout(300); f = s.makefile("r", encoding="utf-8"); n = [0]

        def call(method, params):
            n[0] += 1; req = {"id": n[0], "method": method, "params": params}
            if n[0] == 1: req["token"] = token
            s.sendall((json.dumps(req) + "\n").encode()); return json.loads(f.readline())

        time.sleep(2)
        for _ in range(20):
            if not call("ui.recover", {}).get("result", {}).get("dialog"): break
            call("ui.recover", {"action": "later"}); time.sleep(0.5)
        subprocess.run(["powershell", "-NoProfile", "-File", str(tools / "resize.ps1"), "-ProcId", str(p.pid), "-W", "3840", "-H", "2160"], capture_output=True)
        time.sleep(1)
        r = call("engine.execute", {"command": "file.insert_mesh", "params": {"path": str(stl.resolve())}})
        if "error" in r:
            raise RuntimeError(f"FAILED_import {stl.name}: {json.dumps(r)[:300]}")
        call("ui.view", {"view": "iso"}); time.sleep(0.5)
        call("engine.execute", {"command": "view.fit", "params": {}}); time.sleep(2.5)
        subprocess.run(["powershell", "-NoProfile", "-File", str(tools / "cap.ps1"), "-ProcId", str(p.pid), "-Out", str(out / (stl.stem + ".png"))], capture_output=True)
        print(f"{stl.name}: imported", flush=True)
    finally:
        try: s.close()
        except Exception: pass
        p.kill(); p.wait(); time.sleep(1.5)
