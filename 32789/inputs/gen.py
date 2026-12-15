"""#32789 examples: tapered face extrudes of faces with holes and sharp arc-line corners."""
import json
def taper(face, dist, deg, corner=None, direction="positive"):
    p = {"face": face, "taper": f"{deg} deg", "targets": ["Body1"], "distance": f"{dist} mm", "direction": direction, "face_body": "Body1", "operation": "join", "participants": []}
    if corner: p["corner"] = corner
    return {"command": "solid.extrude", "params": p}
def hole(pos, d, depth, direction=(0, 0, -1)):
    return {"command": "solid.hole", "params": {"position": list(pos), "direction": list(direction), "diameter": d, "depth": depth}}
def cyl(r, h, base):
    return {"command": "solid.cylinder", "params": {"radius": r, "height": h, "base": list(base), "axis": "Z", "operation": "join"}}
def box(corner, l, w, h, op="join"):
    return {"command": "solid.box", "params": {"corner": list(corner), "length": l, "width": w, "height": h, "operation": op}}
cases = {
 "flange_rib_hole": {"about": "The issue's case: a disc of radius 90 with a rib across and a 30 mm hole, its bottom face extruded 50 mm with a -6 deg taper, then a 10 mm hole across through the tapered part.",
   "steps": [{"command": "solid.cylinder", "params": {"radius": 90, "height": 100, "base": [0, 0, 0], "axis": "Z"}},
             box([-10, 20, 0], 20, 80, 100), hole([0, 0, 100], 30, 100), taper([40, -30, 0], 50, -6),
             hole([-150, 0, -25], 10, 300, (1, 0, 0))]},
 "two_ribs_three_holes_round": {"about": "A disc of radius 60 with a rib right across it (four arc-line corners) and three holes, its top face extruded 30 mm with a -5 deg taper and Round corners.",
   "steps": [{"command": "solid.cylinder", "params": {"radius": 60, "height": 20, "base": [0, 0, 0], "axis": "Z"}},
             box([-8, -85, 0], 16, 170, 20), hole([0, 0, 20], 10, 20), hole([35, 0, 20], 12, 20), hole([-35, 0, 20], 12, 20),
             taper([35, 30, 20], 30, -5, "round")]},
 "keyhole_tangent": {"about": "A 100 x 60 plate with a boss of radius 25 standing half out of its end (two arc-line corners), four holes, its top face extruded 25 mm with a -8 deg taper and Tangent corners, then a 6 mm hole drilled through everything.",
   "steps": [{"command": "solid.box", "params": {"corner": [-50, -30, 0], "length": 100, "width": 60, "height": 15}},
             cyl(25, 15, (50, 0, 0)), hole([50, 0, 15], 12, 15), hole([-30, 0, 15], 12, 15), hole([0, 15, 15], 8, 15), hole([0, -15, 15], 8, 15),
             taper([-30, 20, 15], 25, -8, "tangent"), hole([-10, 0, 60], 6, 100)]},
 "d_bracket_preserve": {"about": "A bracket whose disc of radius 50 overhangs an 80 mm wide block (four arc-line corners, at (+-40, +-30)) with three holes, its bottom face extruded 40 mm with a -7 deg taper and Preserve curvature corners, then a 10 mm round cut right across the tapered part, through two of those corners.",
   "steps": [{"command": "solid.cylinder", "params": {"radius": 50, "height": 12, "base": [0, 0, 0], "axis": "Z"}},
             box([-40, -70, 0], 80, 70, 12), hole([0, 20, 12], 14, 12), hole([25, -45, 12], 10, 12), hole([-25, -45, 12], 10, 12),
             taper([0, -60, 0], 40, -7, "preserve_curvature"), {"command": "solid.cylinder", "params": {"radius": 5, "height": 200, "base": [-100, -30, -20], "axis": "X", "operation": "cut"}}]},
}
json.dump(cases, open("cases.json", "w"), indent=1)
print(len(cases))
