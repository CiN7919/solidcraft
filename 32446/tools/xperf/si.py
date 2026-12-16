"""Functions by UniInclusive hits (TblSI) of an xperf butterfly report: name, hits, percent.
usage: python -I si.py butterfly.txt [filter] [N]"""
import html, re, sys
t = open(sys.argv[1], encoding="utf-8", errors="replace").read()
flt = sys.argv[2] if len(sys.argv) > 2 else ""
N = int(sys.argv[3]) if len(sys.argv) > 3 else 60
a = t.index("id='TblSI'"); b = t.index("id='TblSN'")
sec = t[a:b]
rows = re.findall(r"<tr[^>]*>(.*?)</tr>", sec, re.S)
out = []
for r in rows:
    cells = [html.unescape(re.sub(r"<[^>]+>", "", c)).strip() for c in re.findall(r"<td[^>]*>(.*?)</td>", r, re.S)]
    if len(cells) < 3:
        continue
    name = cells[0]
    nums = [c for c in cells[1:] if re.fullmatch(r"[\d.]+%?", c)]
    if not nums:
        continue
    out.append((name, nums))
for name, nums in out:
    if flt in name:
        short = re.sub(r"<[^<>]*>", "", name)
        print(" ".join(nums), short[:170])
        N -= 1
        if N <= 0:
            break
