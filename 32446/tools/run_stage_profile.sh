#!/usr/bin/env bash
# Build a stage-profiler CLI of the current SolidCraft checkout and write one span profile per case.
# usage: run_stage_profile.sh <checkout> <cases dir> <out dir> [sizes...]   (default sizes: 204 408 816)
# Then: python kprof_table.py <out dir>   -> own time per kernel stage and the 408->816 exponent.
# For the loop index prototypes, set SC_LOOPIDX=0 (off), 1 (used) or 2 (shadow: both ways, prints
# LOOPIDX MISMATCH lines to stderr when they differ) in the environment.
set -eu
REPO=$1; CASES=$2; OUT=$3; shift 3
SIZES=${*:-204 408 816}
mkdir -p "$OUT"
( cd "$REPO" && cargo build --profile profiling -p solidcraft-cli --features solidcore-profile )
EXE=${CARGO_TARGET_DIR:-$REPO/target}/profiling/solidcraft-cli
[ -f "$EXE" ] || EXE=$EXE.exe
for n in $SIZES; do
  SOLIDCRAFT_KERNEL_PROFILE="$OUT/p$n.jsonl" "$EXE" run "$CASES/n$n.json" --timings > "$OUT/n$n.out" 2> "$OUT/n$n.err"
  echo "n$n rc=$?"
done
