"""#33389 images: the Thread dialog on a pin of a plate, Custom series, in its own app instance
(--new-instance --control PORT, never the user's window), maximised at 4K, captured with
PrintWindow. On this PR's build the saved sizes are set first and the Saved sizes section is
opened and a size picked. Each step checks its own result and stops with FAILED_<what>.
usage: python -I thread_shot.py APP.exe DESIGN.sc OUTDIR TAG pr|main [PORT]"""
import json, os, secrets, socket, subprocess, sys, time, pathlib

app, design, out, tag, mode = sys.argv[1], sys.argv[2], pathlib.Path(sys.argv[3]), sys.argv[4], sys.argv[5]
PORT = int(sys.argv[6]) if len(sys.argv) > 6 else 7962
tools = pathlib.Path("C:/Users/asus/work/tools/shots")
out.mkdir(parents=True, exist_ok=True)
token = secrets.token_hex(32)
si = subprocess.STARTUPINFO(); si.dwFlags |= 1; si.wShowWindow = 4
p = subprocess.Popen([app, "--new-instance", "--control", str(PORT)], env=dict(os.environ, SOLIDCRAFT_CONTROL_TOKEN=token), creationflags=0x00000008, startupinfo=si)
n = [0]
SAVED = [
    {"name": "Printed M16 loose", "designation": "Custom 16.4x2x60"},
    {"name": "Printed M10 loose", "designation": "Custom 10.3x1.5x60"},
    {"name": "Pipe 3/4 fine", "designation": "Custom 26.4x1x60"},
    {"name": "Knob M12", "designation": "Custom 12x1.75x60"},
    {"name": "Lid 16 coarse", "designation": "Custom 16x2.5x60"},
]


def fail(what, detail=""):
    print(f"FAILED_{what} {detail}"[:800], flush=True)
    p.kill(); sys.exit(1)


try:
    for _ in range(120):
        try:
            s = socket.create_connection(("127.0.0.1", PORT), timeout=2); break
        except OSError:
            time.sleep(0.5)
    else:
        fail("control_port")
    s.settimeout(60); f = s.makefile("r", encoding="utf-8")

    def call(method, params):
        n[0] += 1; req = {"id": n[0], "method": method, "params": params}
        if n[0] == 1:
            req["token"] = token
        s.sendall((json.dumps(req) + "\n").encode()); return json.loads(f.readline())

    def ok(r, what):
        if "error" in r or r.get("ok") is False:
            fail(what, json.dumps(r))
        return r

    def handles(prefix):
        r = call("ui.handles", {"prefix": prefix})
        return {h["name"]: (h["x"], h["y"]) for h in (r.get("result") or [])}

    def click_handle(name, prefix="dialog:"):
        for _ in range(20):
            hs = handles(prefix)
            if name in hs:
                x, y = hs[name]
                ok(call("ui.click", {"x": x, "y": y}), "click_" + name)
                time.sleep(0.7)
                return
            time.sleep(0.3)
        fail("handle_" + name, json.dumps(sorted(handles(prefix)))[:700])

    def choose_listed(row, choice):
        click_handle(f"dialog:{row}")
        target = f"dialog:{row}:{choice}"
        scrolled = False
        last_y = None
        for _ in range(12):
            hs = handles("dialog:")
            if target in hs:
                x, y = hs[target]
                lst = hs.get(f"dialog:list:{row}")
                top = hs[f"dialog:{row}"][1]
                stuck = last_y is not None and abs(last_y - y) < 1
                last_y = y
                if lst is None and not (top + 30 < y < top + 360) and not stuck:
                    # the list's clip has no handle: turn the wheel over the list until the option
                    # lies well inside its visible part (about 340 points below the row), then
                    # wait for the smooth scroll to end before reading its place again
                    print("scroll", round(y), "top", round(top), flush=True)
                    call("ui.scroll", {"x": x, "y": top + 150, "delta": (top + 170) - y}); time.sleep(3)
                    scrolled = True
                    continue
                if lst is None or abs(y - lst[1]) < 120:
                    ok(call("ui.click", {"x": x, "y": y}), "choose_" + choice)
                    time.sleep(0.9)
                    if f"dialog:{row}:{choice}" in handles("dialog:"):
                        fail("choose_still_open_" + choice)
                    return
                call("ui.scroll", {"x": x, "y": lst[1], "delta": lst[1] - y}); time.sleep(0.8)
            else:
                if not any(k.startswith(f"dialog:{row}:") for k in handles("dialog:")):
                    return
                time.sleep(0.3)
        if not any(k.startswith(f"dialog:{row}:") for k in handles("dialog:")):
            return  # the list closed on the click: the caller checks what was chosen
        fail("listed_" + choice, json.dumps(sorted(handles("dialog:")))[:700])

    def shot(name):
        time.sleep(2)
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
    if mode == "pr":
        ok(call("ui.prefs", {"thread_sizes": SAVED, "button": "ok"}), "prefs_thread_sizes")
    ok(call("engine.execute", {"command": "doc.open", "params": {"path": str(pathlib.Path(design).resolve())}}), "open")
    time.sleep(2)
    call("ui.view", {"view": "iso"}); call("engine.execute", {"command": "view.fit", "params": {}}); time.sleep(1.5)
    # the side of the Ø16 pin at (85, 25), facing the iso camera
    w = ok(call("ui.worldToScreen", {"points": [[85 + 5.66, 25 - 5.66, 20]]}), "world_to_screen")
    xy = (w.get("result") or [None])[0]
    if not xy:
        fail("world_to_screen", json.dumps(w))
    ok(call("ui.click", {"x": xy[0], "y": xy[1]}), "pick_face"); time.sleep(1)
    sel = json.dumps(call("ui.selection", {}))
    if "face" not in sel.lower():
        fail("selection", sel[:400])
    ok(call("ui.start", {"command": "solid.thread"}), "start_thread"); time.sleep(1.5)
    if os.environ.get("DEBUG_LIST"):
        click_handle("dialog:thread.series"); time.sleep(1)
        hs = handles("dialog:"); print("C0", hs.get("dialog:thread.series:thread.series.custom"), hs.get("dialog:thread.series"), flush=True); shot("list0")
        x, y = hs["dialog:thread.series:thread.series.custom"]
        call("ui.scroll", {"x": x, "y": hs["dialog:thread.series"][1] + 150, "delta": -600}); time.sleep(3)
        hs = handles("dialog:"); print("C1", hs.get("dialog:thread.series:thread.series.custom"), flush=True); shot("list1")
        p.kill(); sys.exit(0)
    if os.environ.get("LIST_SERIES"):
        click_handle("dialog:thread.series"); time.sleep(1)
        print(json.dumps({k: v for k, v in handles("dialog:").items() if "series" in k or "list" in k}, indent=0)[:4000]); p.kill(); sys.exit(0)
    if os.environ.get("LIST_HANDLES"):
        print(json.dumps(sorted(handles("dialog:")), indent=0)[:4000]); shot("handles"); p.kill(); sys.exit(0)
    choose_listed("thread.series", "thread.series.custom")
    time.sleep(1)
    if "dialog:row:thread.diameter" not in handles("dialog:"):
        fail("series_not_custom", json.dumps(sorted(handles("dialog:")))[:600])
    rows = sorted(k for k in handles("dialog:") if k.startswith("dialog:row:"))
    print("ROWS", rows, flush=True)
    if mode == "pr":
        hs = handles("dialog:")
        print("YS", sorted(((round(v[1]), k) for k, v in hs.items() if k.startswith("dialog:row:") or "section" in k)), flush=True)
        click_handle("dialog:section:thread.saved_sizes.title")
        click_handle("dialog:thread.saved_sizes.size"); time.sleep(1)
        shot("saved_list")
        hs = handles("dialog:")
        t = "dialog:thread.saved_sizes.size:Printed M16 loose"
        if t not in hs:
            fail("saved_option", json.dumps(sorted(k for k in hs if "saved" in k)))
        ok(call("ui.click", {"x": hs[t][0], "y": hs[t][1]}), "pick_saved"); time.sleep(1.5)
        shot("picked")
    else:
        shot("custom")
    print("DONE", tag, flush=True)
finally:
    p.kill()
