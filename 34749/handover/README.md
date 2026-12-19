# #34749: what is left, and everything needed to continue it

Two refusals are still open in this PR. This folder holds the inputs, the case scripts and two
probe patches, so anyone can pick either item up from the PR's head (`2c55d23d5d` or later).

## Build and run

```sh
cargo build --profile profiling -p solidcraft-cli
CLI=target/profiling/solidcraft-cli          # .exe on Windows
```

Run the cases from the repository root, after copying this folder's files there (the issue file
is the attachment of #20595, saved as `testkoerper.step`):

| Case | Command | Result on the PR's head |
|---|---|---|
| #20595's file, 3.5 mm | `$CLI run issue_file_3.5mm.json --quiet` | refused: SMLib tests #59/#82, 5 edges keep tolerances of 0.023–0.033 mm (B-rep 0.01 mm) |
| ruled loft, 5 mm | `$CLI run loft_5mm.json --quiet` | refused the same way, 4 edges at 0.032–0.033 mm (4.5 mm builds) |
| dome, side face open, 1 mm | `$CLI run dome_side_1mm.json --in dome_25995.sc --quiet` | refused by the merge's `certified_vertex_gaps` |
| dome, small end open, 2 mm | `$CLI run dome_end_2mm.json --in dome_25995.sc --quiet` | refused the same way |

`dome_25995.sc` is the dome of #25995 (made by that issue's `gen_dome.py`), saved as a design.

## Probes (local only, never committed)

Run from the repository root, then build and run the cases with `SLIVER_PROBE=1` set:

- `python probe_sliver.py apply|revert`: `SLIVER` lines list the offset body's edges shorter than
  1e-3 mm or wider than 0.01 mm just before the merge; `WIDETOL` lines give the callers of every
  edge tolerance set above 0.01 mm.
- `python probe_split_glue.py apply|revert`: `SPLITSHORT` lines give every edge split that leaves
  a piece under 1e-3 mm, and `GLUE` lines every stitch glue across a gap over 1e-3 mm, each with
  its callers (needs a build with debug symbols, which the `profiling` profile has).

## The two items

See the PR description's Findings for the numbers. In brief:

1. **Wide tolerances (3.5 mm file, 5 mm loft).** The kernel's stitch joins two offset edges that lie
   0.02–0.03 mm apart and widens the edge's tolerance to cover the gap; the offset's
   `raise_kept_trims_by_net_bounds` and the boolean only carry those values on. Planned fix: the two
   offset faces get one shared intersection curve, so no gap is left to stitch.
2. **Dome slivers (side 1–2 mm, end 2 mm).** The offset body holds edges 1.2e-4 to 2.3e-4 mm long on
   the open wall's face before the merge; the merge cannot grow the vertex over one end without
   swallowing the other, so it refuses. Planned fix: where an intersection passes an existing
   vertex within tolerance, use that vertex instead of splitting the edge beside it.
