# Round 50: outward shells through the kernel's shell turned outward

A first version of the outward work, built on #34749's head 24e40140db, never pushed to a PR branch. Apply it with `git am round50.patch` on a branch that holds #34749.

| File | What it holds |
|---|---|
| `round50.patch` | the commit: where the face offset refuses an outside wall, the shell asks the kernel's shell with the walls offset outward (SMLib's shell with a positive distance); a bridge met at a small angle counts as a crossing; a near trim proves the tube along the whole edge clear; the kernel and engine tests; the pending result-number files |
| `outward_results.tsv` | the 156 outward shells of the wide check on this commit: 138 build, 18 are still refused, each with its refusal |
| `guards_outward.txt` | the same 156 cases as a list for `../run_cases.py` (run from the kit folder), with each built volume |

Checked before the commit: the 170 shells of `../lists/guards.txt` all still build with the same volumes, the engine's `shell_regressions` tests pass (23), and each new test fails on the old code. The 18 still refused all stop at the face offset's check ("how far its neighbours extend to meet it has no certified bound"), at walls where the kernel's outward shell is refused too.
