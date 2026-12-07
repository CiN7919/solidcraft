"""Runs a SolidCraft CLI script on two builds and compares the result.

usage: python compare_builds.py script.json path/to/cli-a.exe path/to/cli-b.exe

For each build it appends a measure and an STL (fine) and STEP export to the
script, runs it with --timings, and prints the shell's time, the face count,
the volume and the hashes of the STL and of the STEP (without its FILE_NAME
line, which holds the path). Both builds export to o.stl / o.step in their own
folder, so the bytes are comparable. Prints IDENTICAL or DIFFERENT.
"""
import hashlib, json, os, subprocess, sys

script, clis = sys.argv[1], sys.argv[2:]
base = json.load(open(script))["commands"]
out = {}
for i, exe in enumerate(clis):
    name = f"build{i}"
    os.makedirs(name, exist_ok=True)
    cmds = base + [
        {"command": "inspect.measure", "params": {}},
        {"command": "file.export_stl", "params": {"path": os.path.abspath(f"{name}/o.stl"), "quality": "fine"}},
        {"command": "file.export_step", "params": {"path": os.path.abspath(f"{name}/o.step")}},
    ]
    json.dump({"commands": cmds}, open(f"{name}/script.json", "w"))
    p = subprocess.run([exe, "run", f"{name}/script.json", "--results", "--timings", "--json-out", f"{name}/r.json"],
                       capture_output=True, text=True)
    if p.returncode:
        sys.exit(f"{exe} failed: {p.stderr[-400:]}")
    d = json.load(open(f"{name}/r.json"))
    res = d if isinstance(d, list) else d.get("results", d)
    m = [x for x in res if isinstance(x, dict) and "bodies" in x][-1]
    step = "".join(l for l in open(f"{name}/o.step") if "FILE_NAME" not in l)
    out[exe] = (m["total"]["faces"], [b["volume_mm3"] for b in m["bodies"]],
                hashlib.sha256(open(f"{name}/o.stl", "rb").read()).hexdigest()[:12],
                hashlib.sha256(step.encode()).hexdigest()[:12])
    print(exe, out[exe])
print("IDENTICAL" if len(set(map(repr, out.values()))) == 1 else "DIFFERENT")
