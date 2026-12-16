"""Inclusive weight per function head of an xperf butterfly report, sorted. usage: incl.py butterfly.txt [filter] [N]"""
import html, re, sys
t = open(sys.argv[1], encoding="utf-8", errors="replace").read()
flt = sys.argv[2] if len(sys.argv) > 2 else ""; N = int(sys.argv[3]) if len(sys.argv) > 3 else 60
a = t.index("id='TblSN'"); b = t.index("id='TblSE'")
out = []
for blk in t[a:b].split("<tbody"):
    m = re.search(r"<tr>(.*?)</tr>", blk, re.S)
    if not m: continue
    cells = [html.unescape(re.sub(r"<[^>]+>", "", c)).strip() for c in re.findall(r"<td[^>]*>(.*?)</td>", m.group(1), re.S)]
    if len(cells) < 2 or flt not in cells[0]: continue
    try: w = float(cells[1].replace(",", ""))
    except ValueError: continue
    out.append((w, cells[0]))
out.sort(reverse=True)
top = out[0][0] if out else 1
for w, n in out[:N]: print(f"{w:12.0f} {100*w/top:5.1f}%  {n[:170]}")
