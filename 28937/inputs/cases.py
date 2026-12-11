# #28937 examples: printed-fit threads, each cut in half so the thread's profile and the gap show.
# On main the same parts without `clearance` (main has no such field); on the PR clearance C.
import json
C = "0.3 mm"  # with its unit: a bare number in the inch design would be 0.3 in (#4087 reads lengths in the design unit)
def thread(face, d, c=True, **kw):
    p = {"face": face, "designation": d, "modeled": True, **kw}
    if c: p["clearance"] = C
    return {"command": "solid.thread", "params": p}
half = lambda x, y, z: {"command": "solid.box", "params": {"corner": [x[0], 0, z[0]], "length": x[1]-x[0], "width": y, "height": z[1]-z[0], "operation": "cut"}}
cases = {}
# 1. An M6 bolt in an M6 nut.
cases["bolt_nut"] = [
  {"command": "solid.box", "params": {"corner": [-8, -8, 0], "length": 16, "width": 16, "height": 6, "body_name": "Nut"}},
  {"command": "solid.cylinder", "params": {"base": [0, 0, 0], "radius": 2.5, "height": 6, "operation": "cut", "targets": ["Nut"]}},
  {"command": "solid.cylinder", "params": {"base": [0, 0, -6], "radius": 3.0, "height": 18, "body_name": "Bolt"}},
  "T:[2.5,0,3]:M6", "T:[3.0,0,9]:M6",
  {"command": "solid.box", "params": {"corner": [-10, 0, -8], "length": 20, "width": 10, "height": 22, "operation": "cut", "targets": ["Nut", "Bolt"]}}]
# 2. A plate with three tapped M8 holes and M8 studs in two of them.
cases["plate"] = [
  {"command": "solid.box", "params": {"corner": [0, -10, 0], "length": 60, "width": 20, "height": 10, "body_name": "Plate"}}] + \
  [{"command": "solid.cylinder", "params": {"base": [x, 0, 0], "radius": 3.3234, "height": 10, "operation": "cut", "targets": ["Plate"]}} for x in (12, 30, 48)] + \
  [f"T:[{x+3.3234},0,5]:M8" for x in (12, 30, 48)] + \
  [{"command": "solid.cylinder", "params": {"base": [x, 0, -4], "radius": 4.0, "height": 18, "body_name": f"Stud{x}"}} for x in (12, 48)] + \
  [f"T:[{x+4},0,12]:M8" for x in (12, 48)] + \
  [{"command": "solid.box", "params": {"corner": [-2, 0, -6], "length": 64, "width": 12, "height": 22, "operation": "cut", "targets": ["Plate", "Stud12", "Stud48"]}}]
# 3. A long M10 shaft with chamfered ends, both ends threaded (the chamfer follows the moved crest).
cases["shaft"] = [
  {"command": "solid.cylinder", "params": {"base": [0, 0, 0], "radius": 5.0, "height": 40, "body_name": "Shaft"}},
  "T:[5,0,20]:M10:both",
  {"command": "solid.box", "params": {"corner": [-6, 0, -1], "length": 12, "width": 6, "height": 42, "operation": "cut", "targets": ["Shaft"]}}]
# 4. A 1/4-20 UNC bolt in a nut, in an inch design.
cases["inch"] = [
  {"command": "document.units", "params": {"units": "in"}},
  {"command": "solid.box", "params": {"corner": ["-0.3 in", "-0.3 in", 0], "length": "0.6 in", "width": "0.6 in", "height": "0.25 in", "body_name": "Nut"}},
  {"command": "solid.cylinder", "params": {"base": [0, 0, 0], "radius": "0.1 in", "height": "0.25 in", "operation": "cut", "targets": ["Nut"]}},
  {"command": "solid.cylinder", "params": {"base": [0, 0, "-0.25 in"], "radius": "0.125 in", "height": "0.75 in", "body_name": "Bolt"}},
  "T:[2.54,0,3]:1/4-20 UNC", "T:[3.175,0,9]:1/4-20 UNC",
  {"command": "solid.box", "params": {"corner": ["-0.4 in", 0, "-0.3 in"], "length": "0.8 in", "width": "0.4 in", "height": "0.9 in", "operation": "cut", "targets": ["Nut", "Bolt"]}}]
def expand(steps, with_c):
    out = []
    for s in steps:
        if isinstance(s, str):
            _, face, d, *tip = s.split(":")
            kw = {"tip": tip[0]} if tip else {}
            out.append(thread(json.loads(face), d, with_c, **kw))
        else: out.append(s)
    return out
json.dump({k: {"main": expand(v, False), "pr": expand(v, True)} for k, v in cases.items()}, open("cases.json", "w"), indent=1)
print(list(cases))
