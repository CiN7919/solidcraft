"""#36109 examples: four multi-body components sent to a slicer, written for `main` and for the PR
(the PR's adds objects: body). Usage: gen.py <out dir> [--no-send]. Each case also checks its own
bodies with body.list-style expects (the volumes printed by --results are compared by run.py)."""
import json, os, sys

out = sys.argv[1]
send = '--no-send' not in sys.argv
os.makedirs(out, exist_ok=True)


def box(name, l, w, h, at=(0, 0, 0), op='new', targets=None):
    p = {"length": l, "width": w, "height": h, "corner": list(at), "operation": op}
    if name:
        p["body_name"] = name
    if targets:
        p["targets"] = targets
    return {"command": "solid.box", "params": p}


def cyl(name, r, h, base, op='new', targets=None):
    p = {"radius": r, "height": h, "base": list(base), "operation": op}
    if name:
        p["body_name"] = name
    if targets:
        p["targets"] = targets
    return {"command": "solid.cylinder", "params": p}


comp = lambda n: {"command": "component.create", "params": {"name": n}}
root = {"command": "component.activate", "params": {"component": "root"}}

cases = {
    # the reporter's design: a housing with a pocket and a sliding lid 2 mm above it
    'e1_lid': ([comp('Box'),
                box('Housing', 60, 40, 25),
                box(None, 56, 36, 23, (2, 2, 3), 'cut', ['Housing']),
                box('Lid', 60, 40, 2, (0, 0, 27)),
                root], ['Housing', 'Lid']),
    # an organiser: a tray with two pockets, an insert standing in each pocket (inside the tray's
    # box, touching nothing), a round pen cup in a third pocket and a lid floating above
    'e2_organiser': ([comp('Organiser'),
                      box('Tray', 120, 60, 20),
                      box(None, 50, 50, 18, (5, 5, 2), 'cut', ['Tray']),
                      box(None, 30, 50, 18, (60, 5, 2), 'cut', ['Tray']),
                      cyl(None, 10, 18, (105, 30, 2), 'cut', ['Tray']),
                      box('InsertA', 46, 46, 14, (7, 7, 3)),
                      box('InsertB', 26, 46, 10, (62, 7, 3)),
                      cyl('PenCup', 8, 25, (105, 30, 3)),
                      box('TrayLid', 120, 60, 3, (0, 0, 40)),
                      root], ['Tray', 'InsertA', 'InsertB', 'PenCup', 'TrayLid']),
    # two components, the second turned 90 degrees about Z and moved, and a loose pin
    'e3_two_turned': ([comp('Base'),
                       box('Plate', 50, 30, 6),
                       cyl('Peg', 4, 20, (25, 15, 6)),
                       root,
                       comp('Cap'),
                       box('Shell', 30, 30, 12),
                       box(None, 26, 26, 10, (2, 2, 0), 'cut', ['Shell']),
                       cyl('Knob', 5, 8, (15, 15, 14)),
                       root,
                       {"command": "occurrence.move", "params": {"occurrence": "Cap", "axis": [0, 0, 1], "angle": "90 deg", "origin": [0, 0, 0], "translate": [90, 10, 0]}},
                       cyl('Pin', 3, 30, (-30, 0, 0))],
                      ['Plate', 'Peg', 'Shell', 'Knob', 'Pin']),
    # print faces: the housing laid on its +X side, the lid on its top; together the component
    # lies on the housing's face, apart each body on its own
    'e4_print_faces': ([comp('Case'),
                        box('Body', 40, 30, 20),
                        box(None, 36, 26, 18, (2, 2, 2), 'cut', ['Body']),
                        box('Cover', 40, 30, 2, (0, 0, 24)),
                        cyl('Clip', 3, 10, (20, 15, 26)),
                        root,
                        {"command": "body.print_face", "params": {"body": "Body", "point": [40, 15, 10]}},
                        {"command": "body.print_face", "params": {"body": "Cover", "point": [20, 5, 26]}}],
                       ['Body', 'Cover', 'Clip']),
}

for build in ('main', 'pr'):
    for name, (steps, bodies) in cases.items():
        cmds = list(steps)
        if send:
            p = {"slicer": "bambu", "bodies": bodies, "copy_to": f"out/{build}_{name}",
                 "copy_overwrite": True, "wait": "no"}
            if build == 'pr':
                p["objects"] = "body"
            cmds.append({"command": "file.send_to_slicer", "params": p})
        json.dump({"commands": cmds}, open(f'{out}/{build}_{name}.json', 'w'), indent=1)
print('written', len(cases) * 2)
