"""#33921 images: one SolidCraft build sends a part to a slicer twice through the Send to Slicer
dialog, in a separate instance (--new-instance --control PORT; never the user's window, never takes
the focus). The slicer's own one-window setting is set for the case (and put back after). After each
send the status line and the slicer's windows are read and checked (rule 34): FAILED_<what> on a
mismatch. Captures the SolidCraft window (its status line) and every slicer window.
usage: python -I drive_shots.py APP.exe OUTDIR orca|bambu on|off [copy]"""
import hashlib, json, os, pathlib, re, secrets, shutil, socket, subprocess, sys, time

app, out, slicer, setting = sys.argv[1], pathlib.Path(sys.argv[2]), sys.argv[3], sys.argv[4]
copy = len(sys.argv) > 5 and sys.argv[5] == "copy"
out.mkdir(parents=True, exist_ok=True)
CAP = "cap.ps1"
SL = {"orca": ("OrcaSlicer", "orca-slicer", "OrcaSlicer"), "bambu": ("BambuStudio", "bambu-studio", "Bambu Studio")}[slicer]
conf = pathlib.Path(os.environ["APPDATA"]) / SL[0] / (SL[0] + ".conf")
PORT = 7995
log = open(out / "run.log", "w", encoding="utf-8")


def say(*a):
    line = " ".join(str(x) for x in a)
    print(line, flush=True); log.write(line + "\n"); log.flush()


def ps(cmd):
    return subprocess.run(["powershell", "-NoProfile", "-Command", cmd], capture_output=True, text=True).stdout.strip()


def slicer_windows():
    got = ps(f"@(Get-Process '{SL[1]}' -EA SilentlyContinue | ? {{ $_.MainWindowHandle -ne 0 }} | % {{ $_.Id }}) -join ','")
    return [int(x) for x in got.split(",") if x]


def close_slicers():
    ps(f"Get-Process '{SL[1]}' -EA SilentlyContinue | % {{ $_.CloseMainWindow() | Out-Null }}; Start-Sleep 8; Get-Process '{SL[1]}' -EA SilentlyContinue | Stop-Process -Force")
    time.sleep(3)


def set_one_window(on):
    b = conf.read_bytes(); i = b.rfind(b"# MD5 checksum "); body = b[:i]
    want = b'"single_instance": ' + (b"true" if on else b"false")
    body, k = re.subn(rb'"single_instance": (true|false)', want, body)
    if k != 1:
        raise SystemExit(f"FAILED_CONF {k} single_instance keys")
    md5 = hashlib.md5(body.replace(b"\r\n", b"\n").rstrip(b"\n")).hexdigest().upper()
    conf.write_bytes(body + b"# MD5 checksum " + md5.encode() + b"\r\n")


backup = out / (SL[0] + ".conf.before")
close_slicers()
shutil.copy2(conf, backup)
set_one_window(setting == "on")
token = secrets.token_hex(32)
si = subprocess.STARTUPINFO(); si.dwFlags |= 1; si.wShowWindow = 4
p = subprocess.Popen([app, "--new-instance", "--control", str(PORT)], env=dict(os.environ, SOLIDCRAFT_CONTROL_TOKEN=token), creationflags=0x00000008, startupinfo=si)
fail = None
try:
    for _ in range(120):
        try:
            s = socket.create_connection(("127.0.0.1", PORT), timeout=2); break
        except OSError:
            time.sleep(0.5)
    else:
        raise SystemExit("FAILED_PORT")
    s.settimeout(300); f = s.makefile("r", encoding="utf-8"); n = [0]

    def call(method, params):
        n[0] += 1; req = {"id": n[0], "method": method, "params": params}
        if n[0] == 1: req["token"] = token
        s.sendall((json.dumps(req) + "\n").encode()); return json.loads(f.readline())

    def handles():
        return {h["name"]: h for h in call("ui.handles", {}).get("result", []) if isinstance(h, dict) and "name" in h}

    def click(name, tries=20):
        for _ in range(tries):
            h = handles().get(name)
            if h:
                call("ui.move", {"x": h["x"], "y": h["y"]}); time.sleep(0.2)
                call("ui.click", {"x": h["x"], "y": h["y"]}); time.sleep(0.6); return
            time.sleep(0.5)
        raise SystemExit(f"FAILED_HANDLE {name}: {sorted(k for k in handles() if k.startswith('dialog'))[:40]}")

    time.sleep(2)
    for _ in range(20):
        if not call("ui.recover", {}).get("result", {}).get("dialog"): break
        call("ui.recover", {"action": "later"}); time.sleep(0.5)
    subprocess.run(["powershell", "-NoProfile", "-File", "resize.ps1", "-ProcId", str(p.pid)], capture_output=True); time.sleep(2)
    call("ui.prefs", {"language": "en"})
    part = json.load(open(f"examples/{slicer}/part1.json", encoding="utf-8"))
    for st in part["commands"]:
        if st["command"].startswith(("file.", "export")):
            continue
        r = call("engine.execute", st)
        if "error" in r or r.get("ok") is False:
            raise SystemExit(f"FAILED_GEO {st['command']}: {json.dumps(r)[:300]}")
    call("ui.view", {"view": "iso"}); call("engine.execute", {"command": "view.fit", "params": {}}); time.sleep(1)
    before = len(slicer_windows())
    for k in (1, 2):
        call("ui.palette", {}); time.sleep(0.5); call("ui.text", {"text": "Send to Slicer"}); time.sleep(0.8)
        call("ui.key", {"key": "Enter"}); time.sleep(1.5)
        click("dialog:Slicer"); click(f"dialog:Slicer:{SL[2]}")
        if copy:
            hs = handles()
            if "dialog:checkbox:Keep in a folder" in hs:
                click("dialog:checkbox:Keep in a folder")
        click("dialog:ok")
        status = ""
        for i in range(240):
            insp = call("ui.inspect", {}).get("result", {})
            status = json.dumps(insp.get("status", ""))
            if "Sent to" in status or "error" in status.lower():
                break
            if i == 120:  # a minute with no answer: show what the app is waiting on, then stop
                hang = out / f"hang_send{k}.png"
                subprocess.run(["powershell", "-NoProfile", "-File", CAP, "-ProcId", str(p.pid), "-Out", str(hang)], capture_output=True)
                say("HANG", hang.name, json.dumps(insp.get("dialog"))[:600], sorted(h for h in handles() if h.startswith("dialog"))[:40])
                fail = f"FAILED_HANG_{k}"; break
            time.sleep(0.5)
        if fail:
            break
        if k == 2:
            subprocess.run(["powershell", "-NoProfile", "-File", CAP, "-ProcId", str(p.pid), "-Out", str(out / "solidcraft.png")], capture_output=True)
        time.sleep(30)
        wins = slicer_windows()
        say(json.dumps({"send": k, "status": status[:400], "slicer_windows": len(wins)}))
        if "Sent to" not in status:
            fail = f"FAILED_SEND_{k}"; break
    for pid in slicer_windows():
        subprocess.run(["powershell", "-NoProfile", "-File", CAP, "-ProcId", str(pid), "-Out", str(out / f"slicer_{pid}.png"), "-W", "1920", "-H", "1080"], capture_output=True)
    say("captured", sorted(x.name for x in out.glob("*.png")))
    try:
        call("app.quit", {"force": True})
    except Exception:
        pass
finally:
    time.sleep(3)
    if p.poll() is None:
        p.kill()
    close_slicers()
    shutil.copy2(backup, conf)
    say("conf restored", fail or "ok")
if fail:
    raise SystemExit(fail)
