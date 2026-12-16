# Files of #32446: chamfer of many hole rims in one face

Everything measured for tangency-labs/solidcraft#32446 (part of #6478), so that later work on the
kernel's face splits does not have to measure it again. The PR body explains the results; this
folder holds the inputs, the prototypes that were tried, the raw profiles and the tools.

| Folder | What it holds | Why |
|---|---|---|
| `cases/` | `make_case.py` and the six cases: plates of 102, 204, 408 and 816 Ø10 holes on a 20 mm pitch with a 1 mm chamfer of every top rim, the 408 holes on a 360 × 500 mm plate, and the same as countersinks | the cases every number was taken on; `make_case.py nx ny` makes any size (`make_case.py 68 24` gives 1,632 holes, the #6478 pegboard's count) |
| `prototypes/` | every prototype that was built and measured, as a patch, with its result below | so that none is built again, and the useful parts (the loop index, the write logs) can be reused |
| `runs/` | the kernel stage profiler's output of every run the PR cites (`p<holes>.jsonl.gz`, one span record per line), with `table.txt` (own time per stage and the 408 → 816 exponent) and, for the index runs, `index_stats.txt` | new questions can be asked of the same runs without running them again |
| `profiles/xperf-816-0c3b21cbb6/` | CPU sampling (xperf, 1 ms) of the 816-hole case on a profiling build of `0c3b21cbb6`: inclusive samples per function (`top.txt`), the full call tree (`butterfly.txt.gz`) | where the time goes below the stage level |
| `results/` | the final release timing log (`main`, the PR, the PR with #28969, 0.64.0; 3 alternating runs) and the face-list comparison | the numbers in the PR's Results |
| `tools/` | `kprof_table.py` (stage table from a run folder), `scale_spans.py`, `calls_by_stage.py`, `run_stage_profile.sh`, `xperf_run.ps1` with the parsers in `xperf/`, `instr_insert.py` (adds profiler scopes at 13 steps of the face split), `final_timing.sh` | how each number was made |

## How to run

```
python cases/make_case.py 34 24 > n816.json
# stage profile (any checkout; SC_LOOPIDX only with an index prototype applied)
bash tools/run_stage_profile.sh <checkout> <cases dir> out 204 408 816
python tools/kprof_table.py out
# release timing: cargo build --release -p solidcraft-cli, then solidcraft-cli run n816.json, 3 runs alternating builds
```

A prototype patch applies with `git apply` to the commits listed; checked with `git apply --check` on a scratch index.

## Prototypes

All were measured with the stage profiler (profiling builds, one run per size beside other builds, so a direction, not a precise result) unless the row says otherwise.

| Folder | What it does | Applies to | Result | Verdict |
|---|---|---|---|---|
| `01-short-ray` | the band check's ray fired only a few section sizes far | `d35582c6ba` … `1b90afda02` | `refuse_blends_cutting_the_part` 4.1 → 5.9 s at 816 holes (run `n`) | dropped; led to change 3 |
| `02-plane-crossing-filter` | the band check's plane crossings filtered by the section's reach (the PR's first plan) | `dacebfd338` … | the band tests were 0.35–2.4 s of a 3.4–20.8 s chamfer and almost linear (timers in `instrumentation/zz_band_applied.diff`) | dropped: not the quadratic cost |
| `03-seam-test-narrowing` | the 2D-curve branch's seam tests narrowed to the loops the trim tree visits | `dacebfd338` … | 816-hole chamfer 21.2 s, unchanged; counters showed the branch never runs here | dropped |
| `04-vertex-box-index` | a box search over the plate's vertices kept with the ray fire's face cache | `0c3b21cbb6` … | chamfer alone at 256 holes 2,391 / 2,406 ms against 2,409 / 2,394 ms | dropped |
| `05-face-scan-per-split` | vertices, loop hulls and coordinate check of the face computed once per split | `fbe9ea299c`, `134b40bf4f` | 2,658 / 2,643 ms against 2,499 / 2,472 ms (slower) | dropped |
| `06-loop-memo` | each loop's walk kept across splits, keyed on per-slot write clocks | `d35582c6ba` … | on `ba939b50eb` at 816 holes: `insert_intersection_topology` 5,189 against 4,885 ms; `refuse_blends_larger_than_faces` 910 against 1,075; `classify_rails` 809 against 983; all still about n² (run `memo`) | dropped |
| `07-coordinate-guard-memo` | the HANG-29 coordinate guard skipped when the B-rep's write stamps did not move (with the 13-scope instrumentation) | `dacebfd338` … | on `ba939b50eb`: guard 1,219 → 909 ms, exponent 1.99; classifications write caches, so stamps move (runs `instr`, `coord`) | dropped |
| `08-nearest-exit-ray` | the band check's ray fired along the axis nearest the point's exit | `dacebfd338` … | `refuse_blends_cutting_the_part` 2,196 → 9,778 ms at 816 holes (run `exit`) | dropped: a Z ray meets the hole walls edge-on |
| `09-loop-index-v1` | per-thread table of loop boxes keyed by the B-rep's address; `SC_LOOPIDX` 0/1/2 | measured on `0f85871b38` | shadow at 102 holes: 98 of 660 answers wrong; `insert_intersection_topology` 5,139 → 8,458 ms (runs `li0`, `li1`, `li2`) | dropped: stale boxes, rebuilt on every copy |
| `10-loop-index-v2` | the index inside the B-rep, kept by write logs per arena (module only; its hooks are v2b's without the copy carry-over and the coordinate guard) | `0f85871b38` | 0 differences; 1.39 million loop boxes and 9,410 face builds at 816 holes; 4,989 against 5,139 ms (runs `v2li1`, `v2li2`) | dropped |
| `11-loop-index-v2b` | v2 plus unread writes carried over `Brep::copy`, and the coordinate guard from the index | `0f85871b38` | 0 differences in 4,472 classifications and 2,642 guard checks; 816 holes: insert 4,691, larger 698, rails 595 ms; loops re-boxed 2.04 million, n² (runs `v3li1`, `v3li2`) | not pushed |
| `12-loop-index-v2c` | v2b plus `sync_face_cache` (`topology/brep/p9.rs`) writing a loop record only when it changes, and topology-only writes re-boxing a loop only when its edges or vertices changed | `0f85871b38` | 0 differences; loops re-boxed 1,506 / 3,124 / 6,375 (linear); kernel own time at 816 holes 24.5 → 20.7 s; insert 4,149 ms (exponent 1.67), larger 695 (1.91), rails 590 (2.18) (runs `v5li1`, `v5li2`) | not pushed: −15 % for a write log in every accessor, and the order stays n² |
| `instrumentation/` | `zz_band_applied.diff` (timers of the band checks), `work_counters_by_holes_test.diff` (a local test printing every work counter at 16, 64 and 256 holes on an 8 mm pitch) | `dacebfd338` …; `6f5abe054d` … `c18cd39c1f` | the counters that grew 16× per 4× holes named changes 4 and 6 | local only |

What the index versions leave, and the file-by-file plan for removing the rest, are in the PR body, "Why the quadratic cost is not removed".

## Runs

| Folder | Build | Sizes |
|---|---|---|
| `c2` | `c18cd39c1f` = this PR with changes 1–2 (`fbe9ea299c`) merged with #28969 (`a5760f6c0e`); the PR's "before" | 204, 408, 816 |
| `head` | `0c3b21cbb6` (changes 1–4); the PR's "after" | 102–816 |
| `memo`, `instr`, `coord` | `ba939b50eb` with prototype 06, the 13-scope instrumentation, and the instrumentation with prototype 07 | 204, 408, 816 |
| `exit` | a head of 2026-12-16 between `ba939b50eb` and `0f85871b38`, with prototype 08 | 102–816 |
| `n` | `c18cd39c1f` with prototype 01 | 204, 408, 816 |
| `li0`, `li1`, `li2` | `0f85871b38` with prototype 09; `SC_LOOPIDX` 0 (off: the baseline of every index run), 1, 2 (shadow) | 204–816; shadow 102, 204 |
| `v2li*`, `v3li*`, `v5li*` | `0f85871b38` with prototypes 10, 11, 12; `1` = used, `2` = shadow | as above |

Runs taken beside other builds: compare stages within a run, and between runs only for large changes.
