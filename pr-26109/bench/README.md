# Loft benchmark: fit-point spline sections (#25995, #25994)

This compares SolidCraft builds on lofts through fit-point spline sections. It records what the
loft makes (faces, volume), what the fine STL export makes (triangles, open and non-manifold
edges, zero-area triangles, mesher warnings), how far the mesh lies from the drawn points, how
far each build's mesh lies from a reference build's, and the time of each step.
It was used for the measurements in #26109 and #26158.

## What you need

- Python 3.10+ with `numpy` and `scipy`: `python -m pip install numpy scipy`.
- One `solidcraft-cli` per build you compare, all built the same way. Release builds are best:
  timings of a dev build are not comparable with release ones.
  - **Releases:** `gh release download v0.53.0 --repo tangency-labs/solidcraft -p 'solidcraft-cli-0.53.0-windows-x64.zip'`.
    Use the asset for your platform, then check it against `SHA256SUMS.txt`.
  - **A branch or PR:** `git checkout <branch>`, then `cargo build --release -p solidcraft-cli`. Copy
    `target/release/solidcraft-cli(.exe)` aside before building the next one.
  - **A change on top of another main:** to compare changes on one and the same main, apply the
    PR's diff to main's files, for example
    `git diff <pr-base> <pr-head> -- <path> > pr.diff; git checkout upstream/main -- <path>; git apply pr.diff`.
    Then build, copy the binary aside, and restore with `git checkout HEAD -- <path>`.
- One quiet machine. Run nothing else while the timings run: a compile in the background
  slows every step by a factor of 1.5 to 2.

## Running

```sh
# name=path pairs, separated by ';', in the order you want them printed
export SC_BUILDS="v0.53.0=/path/0.53.0/solidcraft-cli;v0.54.1=/path/0.54.1/solidcraft-cli;main=/path/main/solidcraft-cli;pr=/path/pr/solidcraft-cli"
export SC_REFS="v0.53.0,main"   # deviations are measured against these builds (default: the first)
python suite.py                # every case; or name cases: python suite.py issue airfoil_25994
python snap.py issue ripple_crown   # pictures, iso view: pics/<case>_<build>.png
```

`RUNS` (default 3) sets how many times each build runs each case. Times are the median. Scripts,
STL files and `out/results.json` go to `out/`, or to `SC_OUT`.

Each line printed is one case and one build:

```text
issue  pr  faces=8 tris=24790 open=0 nonman=0 zero=0 warn=0 vol=512638.887 drawn_max=0.0105 loft=992 meas=220 exp=367 total=1607
issue  pr vs main: hausdorff=0.7193 p99=0.0086 mean=0.00254 dvol=-3.16e-07
```

- `faces`, `vol`: the loft body as `inspect.measure` reports it (the B-rep, not the mesh).
- `tris`, `open`, `nonman`, `zero`: the fine STL (`file.export_stl`, `quality: fine`) after merging
  equal vertices. `open` counts edges used by one triangle, `nonman` edges used by more than two, and
  `zero` triangles of area below 1e-9 mm². A watertight mesh has `open=0 nonman=0`.
- `warn`: the mesher's "smallest angle" warnings for the body.
- `drawn_max`: the largest distance, in mm, from a drawn point (every fit point, every line end
  and line midpoint) to the STL. The fine export's chord tolerance is about 0.01 mm, so a few
  hundredths is the mesh, and more is a shape or mesh defect.
- `loft`, `meas`, `exp`, `total`: median milliseconds of `solid.loft`, `inspect.measure`,
  `file.export_stl` and the whole script (`--timings`).
- `X vs REF`: the two STLs sampled at 30,000 points each (area-weighted, fixed seed), each sample's
  distance to the other mesh. The line gives the largest (`hausdorff`), the 99th percentile
  (`p99`), the mean, and the relative volume difference of the B-reps (`dvol`). A large
  `hausdorff` with a small `p99` means a local defect in one mesh, such as a hole or a fold,
  not a different shape. Compare it with each build's `drawn_max`.
- `FAILED`: the build refused the script. The line gives the CLI's last error.

## Cases

| Case | What it is |
|---|---|
| `issue` | #25995's script: 15 dome sections, each one 41-point fit spline and five lines (`scripts/dome_25995.json`) |
| `mixed_spans` | the same, every second section's spline through half the points (45 and 23 spans in turn) |
| `airfoil_25994` | #25994's script: 13 airfoils, 161-point fit spline and one line each (`scripts/wing_25994.json`) |
| `even15` … `bell_crown` | 15 dome sections from `gen_dome.py` (from #25995), w 10–62 mm: points even, cosine (crowded at the ends), jittered, random per section, even in arc length, short end gaps, a rippled crown, a bell crown (inflections) |
| `points_per_section` | a different number of fit points on every section (9 to 41) |
| `three_splines` | the crown and both skirts drawn as splines (three splines and a polyline per section) |
| `polyline_control` | the crown drawn as a polyline, no spline anywhere: the control |
| `three_sections`, `eight_sections`, `twentyfive_sections` | 3, 8 and 25 sections, so the trend with the section count shows |

The generated cases take the default dome of `gen_dome.py`, interpolated to the section count,
so every build runs the same script. `out/<case>.src.json` is the generated script.
