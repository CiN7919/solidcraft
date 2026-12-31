# Cases for the shells #34749 still refuses

Everything needed to work on the shells that #34749 does not build yet: the outward and both-sides shells of #21312, and the 11 inward walls its wide check still refuses. Run from this folder; every path in it is relative to it.

| Folder or file | What it holds | Why it is here |
|---|---|---|
| `inputs/` | `testkoerper.step` (the file attached to #20595), `shell_ruled_loft_circle_to_slot.step` (the engine test's loft of the same shape, added by #34749) and `dome_25995.sc` (the #25995 dome, a loft through 15 spline sections) | the three bodies every case shells |
| `cases/` | 337 `solidcraft-cli` scripts: one shell each (body, open faces, wall, inside or outside), then a measure | each case runs alone, in about 2 to 20 s |
| `lists/guards.txt` | 222 shells that build, 170 of them since #34749, each with its volume in mm³, and the 30 mm wall that must stay refused | a change here must keep every one building with the same volume; run it before every push |
| `lists/open.txt` | 167 shells still refused with #34749 (and on `main`): 156 outward, 11 inward | the work of this PR: a case that starts to build moves to `guards.txt` with its volume |
| `lists/wide_results.tsv` | the outcome of all 312 wide-check shells on `main` (fb44228194) and on #34749 (786205773a), with the refusal message of each | where each open case stops, without running it again |
| `TRIED.md` | what #34749 tried, measured and dropped, its findings and the causes it found | so that no attempt is repeated |
| `run_cases.py` | runs a list on a CLI build, in parallel, and checks each case | the one command for both lists |

## How to run

```
python run_cases.py lists/guards.txt <path to solidcraft-cli> --jobs 8 --out out_guards
python run_cases.py lists/open.txt <path to solidcraft-cli> --jobs 8 --out out_open
```

A `guards.txt` run ends with `OK: 222 cases` or lists each BROKEN case (refused, or its volume moved by more than 1e-4 of itself); it exits with 1 then. An `open.txt` run records what builds; each case's full output is in `<out>/<name>.log`.

## The cases

The names read `<body>_<faces open>_<inside|outside>_<wall in mm>`:

- `tk`: the #20595 file, `loft`: the engine test's loft; faces `round` (the circular end, picked at (0, 0, 30)), `rect` (the rounded-rectangle end, at (0, 80, 30)) or `both`;
- `dome`: the #25995 dome; faces `end` (the large end, x = 182), `start` (the small end, x = 0) or `side`, each with `tangent_chain` on;
- walls from 0.25 to 5 mm in steps of 0.25 mm (to 3 mm for the dome).

The cases of the first table of #34749 keep their own names in `guards.txt` (`tk_3`, `loft_4`, `dome_start_1` and so on).
