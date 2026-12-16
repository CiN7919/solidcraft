#!/usr/bin/env bash
# #32446 final measurement (rule 52): on a quiet machine, main / PR / PR+#28969 / 0.64.0 on the
# hole-plate cases, 3 alternating runs each, medians; the doc's face list of each case compared
# between main and the PR.
# usage: MAIN=<cli> PR=<cli> PRX=<cli> REL=<cli> W=<dir holding cs/>  bash final_32446.sh
set -u
: "${MAIN:?}" "${PR:?}" "${PRX:?}"
REL=${REL:?release CLI of the best known version}
W=${W:-.}; OUT=$W/final; mkdir -p $OUT; L=$OUT/run.log; : > $L
PY=${PY:-python}
for x in "$MAIN" "$PR" "$PRX" "$REL"; do [ -f "$x" ] || { echo "STOP missing $x" >> $L; exit 1; }; done
busy() { powershell -NoProfile -c "(Get-CimInstance Win32_Process | ? { \$_.Name -in 'cargo.exe','rustc.exe','7z.exe' -and \$_.CommandLine -notlike '*Get-CimInstance*' }).Count" | tr -d '\r'; }
until [ "$(busy)" = 0 ]; do sleep 60; done
echo "$(date +%T) quiet, timing" >> $L
cases="n102 n204 n408 n816 a_chamfer b_countersink"
for i in 1 2 3; do
  for b in main pr prx rel; do
    case $b in main) x=$MAIN;; pr) x=$PR;; prx) x=$PRX;; rel) x=$REL;; esac
    for c in $cases; do
      s=$(date +%s%N)
      timeout 1800 "$x" run $W/cs/$c.json > $OUT/${c}_$b.out 2> $OUT/${c}_$b.err
      echo "$c $b run$i rc=$? ms=$(( ($(date +%s%N)-s)/1000000 ))" >> $L
    done
  done
done
$PY -I - "$L" >> $L <<'EOF'
import re, sys, statistics as st
rows = {}
for line in open(sys.argv[1]):
    m = re.match(r"(\S+) (\S+) run\d rc=(\d+) ms=(\d+)", line)
    if m:
        rows.setdefault((m[1], m[2]), []).append((int(m[3]), int(m[4])))
for (c, b), v in sorted(rows.items()):
    print(f"MEDIAN {c} {b} {st.median(t for _, t in v)} ms rcs={[r for r, _ in v]}")
EOF
# face lists, main against the PR
for c in n102 n408; do
  $PY -I -c "
import json
d=json.load(open('$W/cs/$c.json')); d['commands'].append({'command':'model.faces','params':{'body':'Body1'}})
json.dump(d,open('$OUT/f_$c.json','w'))"
  for b in main pr; do
    x=$MAIN; [ $b = pr ] && x=$PR
    "$x" run $OUT/f_$c.json --results > $OUT/f_${c}_$b.json 2> $OUT/f_${c}_$b.err
  done
  $PY -I -c "
import json
def faces(f):
    d=json.load(open(f)); return [x for x in d if isinstance(x,dict) and 'faces' in x][-1]['faces']
a,b=faces('$OUT/f_${c}_main.json'),faces('$OUT/f_${c}_pr.json')
same=sum(json.dumps(x,sort_keys=True)==json.dumps(y,sort_keys=True) for x,y in zip(a,b))
print('FACES $c',len(a),len(b),'bit-identical',same)" >> $L 2>&1
done
echo "exit 0" >> $L
