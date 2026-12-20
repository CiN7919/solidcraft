# What was tried, and where its files are

The numbers are in #34285's description ("What was tried to bring the time back"). The row number below is the row there. Files are named by the prefix of their scripts and logs.

| Row | Form | Files |
|---:|---|---|
| — | The fix itself (outline rule, halving turned sides, randomized order) | `fix_*`, `narrow_edit.py`, `fix_narrow*.py`, `fix_split.*`, `brio_edit.py`, `hilbert_*`, `r2_edit.py` … `r5_edit.py`, `r*.diff` |
| 1–4 | Inner nodes on a side; no refinement points near a side; no shape refinement on big faces | `near_probe*`, `proto_*`, `timing_*`, `bench_ng*`, `bench_nogiant*`, `ng2*` |
| 5 | No shape refinement on faces with no room (BP1) | `bp1_chain.*`, `diag/bp1.py` |
| 6–7 | Coarser outline only / halving only (DEC) | `dec_chain.*`, `diag/dec.py` |
| 8–10 | Put the new node into the first plan: split, cavity, cavity with split | `vis_*`, `vis*_chain.*`, `halve.*.rs`, `cav_*`, `cavity_edit.py`, `osb*_chain.*`, `keep_*` |
| 11–12 | Predict the sides before the first round (BP2, BP3, PRED1) | `bp2_chain.*`, `bp3_chain.*`, `diag/bp2.py`, `diag/bp3.py`, `diag/cmp_bp2.py`, `pred1_chain.*`, `early_split*.py` |
| 13 | Surface evaluations on the worker threads | `par_sag_edit.py`, `par_sag.patch`, `par_chain.*`, `results/bench/par_*` |
| 14 | Plan ahead on a node copy | `ahead_edit.py`, `ahead.patch`, `ahead_chain.*`, `results/bench/ah_*` |
| 15 | Every split round allowed | `split_rounds*`, `split_r*.log`, `one_round*` |
| 16 | Larger refinement budget | `proto_budget.*`, `timing_budget.log` |
| 17–18 | Give coarser edges their nodes back (all asked / only asked sides) | `proto_edges.*`, `proto_relax.*`, `proto_split.*`, `step_a_*` |
| 19 | spade bulk load; plain Hilbert order; twin-sliver weld | `bulk_*`, `diag/bulk_*.py`, `hilbert_*`, `twin_*`, `cres*` |
| — | Where the time goes (per face, per stage, per round) | `bench_facetime.*`, `bench_stages*`, `diag/face_stages.py`, `diag/layout.py`, `stage_count.*`, `round_count.*`, `prof*`, `xperf` notes |

Untried, and the likeliest next step: a planner without the barrier between rounds (a face's second plan starts as soon as it asks). Estimated at about 390 ms at best on this screw.
