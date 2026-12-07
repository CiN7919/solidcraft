# #27932 media: shelling lofted bodies

Everything used to measure and check PR #27932 (issue #27461), so anyone can rerun it.

| File | What it is | Why it is here |
|---|---|---|
| `loft_shell.json` | The issue's loft (circle to slot), shelled 2 mm with both ends open | the reported case |
| `three_sections.json` | Ellipse, circle and circle, shelled 3 mm, top open | more sections: more surface-intersection work |
| `shell_then_cut.json` | The issue's loft shelled, then a box cut through both walls | a boolean on the shelled result |
| `rounded_rect_open_ends.json` | A rounded rectangle lofted to a circle, shelled 4 mm, both ends open | flat and curved faces mixed |
| `compare_builds.py` | Runs a script on two CLI builds, exports STL (fine) and STEP, compares the hashes | proves the output is byte-identical |
| `time_examples.py` | Median `solid.shell` time of each script, alternating builds | the timing table of the PR |
| `bench_final.txt`, `times_final.txt`, `compare_final.txt` | The raw outputs behind the PR's tables | the numbers as measured |
| `results/*.stl`, `results/*.step` | Each example's export from the PR build | identical byte for byte to main's (see `compare_final.txt`) |
| `shots/*.png` | Screenshots of SolidCraft itself (PR build, Y section) | what each example looks like |

Builds: main cf3ec74a0f and the PR c99ff7236e (release `solidcraft-cli`), and the official 0.56.0 release. Same machine, 3 alternating runs each, nothing else running.
