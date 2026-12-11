"""#29725 examples: the same plain clicks on a build, Add mode on or off, in a separate SolidCraft
instance (--new-instance --control PORT; never the user's window, never takes the focus).
Each click's selection count is checked at once (rule 34): FAILED_<case> on the first mismatch.
usage: python -I drive.py APP.exe OUTDIR adds(0|1) [case ...]"""
import json, os, secrets, socket, subprocess, sys, time, pathlib
app, out, adds = sys.argv[1], pathlib.Path(sys.argv[2]), sys.argv[3] == "1"
here = pathlib.Path(__file__).resolve().parent
cases = json.load(open(here / "cases.json"))
only = sys.argv[4:] or list(cases)
out.mkdir(parents=True, exist_ok=True)
PORT = [7960 + (10 if adds else 0)]
def _si():
    si = subprocess.STARTUPINFO(); si.dwFlags |= 1; si.wShowWindow = 4; return si
def expected(picks, adds):
    """The selection after each click: Add mode toggles what a click picks and keeps it on empty
    space; Replace (main) keeps only the last pick, and empty space clears."""
    sel, want = [], []
    for i, pk in enumerate(picks):
        empty = isinstance(pk, dict)
        key = json.dumps(pk)
        if adds:
            if not empty: sel = [k for k in sel if k != key] if key in sel else sel + [key]
        else:
            sel = [] if empty else [key]
        want.append(len(sel))
    return want
def run_case(name):
    c = cases[name]; token = secrets.token_hex(32)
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
        time.sleep(2)
        for _ in range(20):
            if not call("ui.recover", {}).get("result", {}).get("dialog"): break
            call("ui.recover", {"action": "later"}); time.sleep(0.5)
        subprocess.run(['powershell', '-NoProfile', '-File', str(here / 'resize.ps1'), '-ProcId', str(p.pid)], capture_output=True); time.sleep(2)
        call("ui.prefs", {"language": "en"})
        if adds:
            r = call("ui.prefs", {"selection_click_adds": True})
            if "error" in r: raise RuntimeError(f"FAILED_PREF {json.dumps(r)[:300]}")
        for st in c["geo"]:
            r = call("engine.execute", st)
            if "error" in r or r.get("ok") is False: raise RuntimeError(f"FAILED_GEO_{name} {st}: {json.dumps(r)[:400]}")
        call("ui.view", {"view": "iso"}); call("engine.execute", {"command": "view.fit", "params": {}}); time.sleep(1.5)
        call("engine.execute", {"command": "select.clear", "params": {}}); time.sleep(0.3)
        want = expected(c["picks"], adds); got = []
        for i, pk in enumerate(c["picks"]):
            x, y = pk["screen"] if isinstance(pk, dict) else call("ui.worldToScreen", {"points": [pk]})["result"][0]
            call("ui.move", {"x": x, "y": y}); time.sleep(0.2); call("ui.click", {"x": x, "y": y}); time.sleep(0.6)
            sel = call("ui.selection", {})["result"]["selection"]
            got.append(len(sel))
            print(json.dumps({"case": name, "click": i, "at": [round(x), round(y)], "n": len(sel)}), flush=True)
            if len(sel) != want[i]:
                print(json.dumps({"case": name, "adds": adds, f"FAILED_{name}": i, "pick": pk, "want": want[i], "got": len(sel), "sel": sel}), flush=True)
                break
        call("ui.move", {"x": 20, "y": 2100}); time.sleep(2)
        png = out / f"{name}.png"
        cp = subprocess.run(['powershell', '-NoProfile', '-File', str(here / 'cap.ps1'), '-ProcId', str(p.pid), '-Out', str(png)], capture_output=True, text=True)
        print(json.dumps({"case": name, "adds": adds, "want": want, "got": got, "OK": got == want, "shot": cp.stdout.strip()}), flush=True)
    finally:
        p.kill(); p.wait(); PORT[0] += 1; time.sleep(2)
for c in only:
    try: run_case(c)
    except Exception as e: print(json.dumps({"case": c, "adds": adds, "ERROR": str(e)[:400]}), flush=True)
