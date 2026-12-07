# #27932 / #27461: examples

| File | What it is | Why |
|---|---|---|
| `loft_shell.json` | The issue's design as a `solidcraft-cli run` script: a Ø180 mm circle lofted to a 520 × 64 mm slot 250 mm above it, then a 2 mm shell with the top and bottom open. | It is the case to speed up. `main` takes about 7.4 s for the shell, and 142342253b about 2.0 s (profiling build). |
| `compare_builds.py` | Runs a script on two CLI builds and compares the face count, the volume and the STL and STEP bytes. | Every step of the PR was checked with it against a clean `main` build. The result must stay IDENTICAL. |

Typical use: build `solidcraft-cli` for `main` and for the branch (`cargo build --release -p solidcraft-cli`, or `--profile profiling --features solidcore-profile` with `SOLIDCRAFT_KERNEL_PROFILE=<file>` for the kernel profile), then run

    python compare_builds.py loft_shell.json <main-cli> <branch-cli>

Run each build at least 3 times, alternating, and compare the medians of `solid.shell` from `--timings`.

The surface-intersection reproducers are Rust tests in `solidcore-kernel`: `intersect/surface_intersector/p5.rs`, the two `#27461` tests at the end of its tests module. The defect found on the way, #27966, has its own reproducer in that issue.
