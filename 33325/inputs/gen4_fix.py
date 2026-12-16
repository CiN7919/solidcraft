"""Puts the real occurrence id of P2:1 into gen4's Capture Position: runs the script up to it with
component.list, reads the id, writes the final script. usage: python -I gen4_fix.py CLI IN.json OUT.json"""
import json, subprocess, sys

cli, src, out = sys.argv[1:4]
d = json.load(open(src))
cap = d["commands"][-1]
assert cap["command"] == "component.capture_position", cap
probe = {"commands": d["commands"][:-1] + [{"command": "component.list", "params": {}}]}
json.dump(probe, open(out + ".probe.json", "w"))
r = subprocess.run([cli, "run", out + ".probe.json", "--results"], capture_output=True, text=True)
if r.returncode:
    sys.exit("STOP probe failed: " + r.stderr[-400:])
listed = json.loads(r.stdout)[-1]
ids = {o["name"]: o["id"] for comp in listed["components"] for o in comp.get("children", [])}
cap["params"]["moves"][0]["occurrence"] = ids["P2:1"]
json.dump(d, open(out, "w"), indent=0)
print("P2:1 ->", ids["P2:1"], len(ids), "occurrences")
