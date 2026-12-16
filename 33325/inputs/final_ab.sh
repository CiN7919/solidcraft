#!/usr/bin/env bash
# #33325 final measurement (rule 52): Remove History on three stand-ins, main vs PR vs 0.65.0,
# 3 alternating rounds, the command's own time from the built-in profiler, outputs kept for quality.
set -u
D=/c/Users/asus/work/c33250
OUT=$D/final_ab; mkdir -p $OUT
declare -A CLI=(
  [main]=/c/Users/asus/src/solidcraft-builds/08570043ef9dbb1bba526ffd895f924acb38adad/solidcraft-cli.exe
  [pr]=/c/Users/asus/src/solidcraft-builds/4595aff7c00f14bd962f5f6e70d2ce4ba0f26577/solidcraft-cli.exe
  [v065]=/c/Users/asus/work/releases/0.65.0/app/solidcraft-0.65.0-windows-x64-portable/solidcraft-cli.exe
)
for k in main pr v065; do [ -x "${CLI[$k]}" ] || { echo "STOP no cli $k"; exit 1; }; done
echo '{"commands":[{"command":"inspect.measure","params":{}},{"command":"body.remove_history","params":{"body":"Target"}},{"command":"inspect.measure","params":{}}]}' > $D/rh_q.json
cd $D
for r in 1 2 3; do
  for f in vB pat s743e; do
    for k in main pr v065; do
      t0=$(date +%s.%N)
      "${CLI[$k]}" run rh_q.json --in $f.sc --profile > $OUT/$f.$k.$r.json 2> $OUT/$f.$k.$r.prof
      rc=$?
      t1=$(date +%s.%N)
      ms=$(grep -m1 'command body.remove_history' $OUT/$f.$k.$r.prof | awk '{print $2}')
      echo "$r $f $k rc=$rc rh_ms=${ms:-NA} wall_s=$(echo "$t1 - $t0" | bc)"
    done
  done
done
echo "final_ab exit 0"
