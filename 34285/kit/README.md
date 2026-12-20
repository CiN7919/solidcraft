# #34285 kit: turned display triangles on the ball screw (#33085)

Everything used while working on #34285, so that nobody has to redo it. Local paths are replaced by `<home>` and `<work>`.

## The case

The reporter's screw, `teste-SCR1605-Z_800mm.step`, attached to #7961. Point the measurement test at it with the environment variable `DIAG_STEP`.

## Measure a change the same way

1. Apply `probes/diag/plan_time.py` and `probes/diag/plan_hash.py` to a checkout (each is an exact-match edit script: `python -I <script> apply <worktree>`). They add the ignored test `fill::tests::diag_34285_plan_time` to `crates/kernel-solidcore`, which plans the screw's display mesh 3 times and prints `PLAN run k: <ms>, <triangles>` and `HASH run k: <hash of the whole plan>`.
2. Build it once without and once with your change: `cargo test --release -p solidcraft-kernel-solidcore --lib --no-run`, and keep both test binaries.
3. Run them in turn, at least 5 times each: `<exe> --ignored --exact fill::tests::diag_34285_plan_time --nocapture`. Compare the medians of runs 2 and 3, and the hash: the same hash means the same mesh, bit for bit.

`probes/ahead_chain.sh` and `probes/par_chain.sh` are complete chains that do this (fmt, clippy, the tess tests, the builds, 5 alternating runs, the hash comparison).

## What is where

All folders below are inside `kit.zip`.


- `TRIED.md`: every form tried, its result, and its files.
- `probes/`: the edit scripts (`*_edit.py`), patches (`*.patch`, `*.diff`) and chain scripts (`*.sh`).
- `probes/diag/`: the diagnosis tests and probes (per-face times, stages, turned-triangle dumps).
- `results/`, `results/bench/`: the logs of every run.
- `examples/`: the example scripts and outputs.
