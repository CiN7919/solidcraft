# Cases and tools for #27251 (crease-turn pre-scan, #27245)

Everything here is meant for rerunning the measurements of #27251, and for checking any later change to `crease_turns` (`solidcore/crates/solidcore-kernel/src/query/tangent_edge.rs`) the same way.

## Folders

| Path | What it holds | Why it is useful |
|---|---|---|
| `cases/` | seven `solidcraft-cli run` scripts. Each one builds a shape and does the boolean whose new edges go through `crease_turns`, then measures the volume and faces. | They cover the edge kind of #27245 (a cylinder against an extruded spline: `cyl-across-spline`, `cyl-skew-spline`) and ordinary cylinder joins and cuts that must stay as they were. |
| `tools/run_ab.py` | alternating A/B runs of the cases with several release CLIs. The last run also exports STL (fine) and STEP. | Drift on the machine hits every build equally, and the exports allow a byte-for-byte comparison. |
| `tools/shadow-check.patch` | a local, never-committed patch. The pre-scan still runs, but the interval sampler runs on every edge too, and one `SHADOW` line per edge is printed to stderr with both stages' times. | It proves the pre-scan never skips an edge the sampler would split: a `MISS` in the output is such an edge. It also shows where the time goes on each edge. |
| `results/ab-timings.json` | every run of #27251's comparison: case, build, run number, wall time, exit code, volume, faces | the raw data behind the medians in the PR |
| `results/<build>/` | the STL and STEP each build exported (`pre27115` = 76d0676a8f, `main` = ade394193d, `pr` = 5c41a130a3) | to check that the results are byte-identical |

## How to rerun

Release CLIs of the builds to compare (`cargo build --release -p solidcraft-cli` at each commit), then:

```
python -I tools/run_ab.py OUTDIR 5 main=path/to/main/solidcraft-cli pr=path/to/pr/solidcraft-cli
```

`run_ab.py` reads the cases next to it, so copy `cases/*.json` beside it first. It prints one line per run and the medians per case, and writes `OUTDIR/results.json`. The env var `CASES=a,b` limits the run to some cases.

The shadow check, on the PR branch:

```
git apply tools/shadow-check.patch
cargo test --profile ci -p solidcraft-kernel --lib -- --nocapture 2>&1 | grep SHADOW | sort | uniq -c
grep -c MISS <that output>     # must be 0
git checkout -- solidcore/crates/solidcore-kernel/src/query/tangent_edge.rs
```

On #27251 it saw 567 edges over the app kernel's tests: 418 settled by the pre-scan, 7 with turns found by the sampler, 142 with none. There were 0 MISS lines.
