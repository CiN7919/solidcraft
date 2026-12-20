"""Runs a list of shell cases on a solidcraft-cli build and checks each against what the list wants.

usage (from the kit folder):
    python run_cases.py <list> <solidcraft-cli> [--jobs N] [--out DIR]
    python run_cases.py lists/guards.txt path/to/solidcraft-cli          # must all pass
    python run_cases.py lists/open.txt path/to/solidcraft-cli --jobs 8   # records what builds now

A list has one case per line ('#' starts a comment):
    <name> <case json> build <volume mm3> [cli args]   must build, volume within 1e-4 relative
    <name> <case json> refuse [cli args]                must stay refused
    <name> <case json> any [cli args]                   recorded only
Each case runs as `solidcraft-cli run <case json> [cli args] --results`; its output is kept in
<out>/<name>.log. The summary prints one line per case and ends with BROKEN cases, if any; the
exit status is 1 when a 'build' case is refused or its volume moved, or a 'refuse' case builds."""
import argparse
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


def run(cli, out, fields):
    name, case, want = fields[0], fields[1], fields[2]
    vol = float(fields[3]) if want == "build" else None
    args = fields[4:] if want == "build" else fields[3:]
    t0 = time.monotonic()
    try:
        p = subprocess.run([cli, "run", case, *args, "--results"], capture_output=True, text=True, timeout=900)
        text = p.stdout + p.stderr
    except subprocess.TimeoutExpired:
        text = "error: timed out after 900 s"
    ms = int((time.monotonic() - t0) * 1000)
    (out / f"{name}.log").write_text(text, encoding="utf-8")
    got = re.findall(r'"volume_mm3": ([0-9.]+)', text)
    got = float(got[-1]) if got else None
    err = re.search(r"error: .{0,160}", text)
    ok = True
    if want == "build":
        ok = got is not None and abs(got - vol) <= 1e-4 * vol
    elif want == "refuse":
        ok = got is None
    verdict = "ok" if ok else "BROKEN"
    shown = f"{got:.1f}" if got is not None else "refused"
    return f"{verdict} {name} want={want}{'' if vol is None else f' {vol}'} got={shown} {ms}ms {err.group(0) if err and got is None else ''}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("list")
    ap.add_argument("cli")
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--out", default="out")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    cases = [ln.split() for ln in Path(a.list).read_text(encoding="utf-8").splitlines() if ln.strip() and not ln.lstrip().startswith("#")]
    with ThreadPoolExecutor(a.jobs) as ex:
        lines = list(ex.map(lambda f: run(a.cli, out, f), cases))
    for ln in sorted(lines, key=lambda s: s.split()[1]):
        print(ln)
    broken = [ln for ln in lines if ln.startswith("BROKEN")]
    print(f"{'BROKEN: ' + str(len(broken)) + ' of ' if broken else 'OK: '}{len(lines)} cases")
    sys.exit(1 if broken else 0)


main()
