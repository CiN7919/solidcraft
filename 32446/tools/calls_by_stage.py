"""Calls of a scope per enclosing blend stage, from a stage-profiler jsonl. usage: calls_by_stage.py <jsonl> <scope>"""
import json, sys
from collections import defaultdict
path, want = sys.argv[1], sys.argv[2]
out = defaultdict(int)
ms = defaultdict(float)
nodes = {}
for line in open(path, encoding="utf-8"):
    r = json.loads(line)
    if r.get("type") == "ops_call":
        nodes = {}
        continue
    if r.get("type") != "scope":
        continue
    nodes[r["id"]] = r
    if r["name"] != want:
        continue
    p, stage = r["parent"], "?"
    while p is not None and p in nodes:
        n = nodes[p]["name"]
        if stage == "?" and n.startswith(("blend::executive::", "blend::session::")) and n != "blend::session::filleting":
            stage = n
        p = nodes[p]["parent"]
    out[stage] += r["calls"]
    ms[stage] += r["self_ns"] / 1e6
for s, c in sorted(out.items(), key=lambda x: -x[1]):
    print(f"{c:9d} calls {ms[s]:9.0f} ms self  {s}")
