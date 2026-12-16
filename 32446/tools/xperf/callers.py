"""Callers ('fu' rows above) and callees ('fd' rows) of functions whose name holds a filter, from
an xperf butterfly report. usage: python -I callers.py butterfly.txt filter [rows]"""
import html, re, sys
t = open(sys.argv[1], encoding="utf-8", errors="replace").read()
flt = sys.argv[2]; R = int(sys.argv[3]) if len(sys.argv) > 3 else 8
a = t.index("id='TblSN'"); b = t.index("id='TblSE'")
blocks = t[a:b].split("<tbody")
for blk in blocks:
    rows = re.findall(r"<tr( class='(\w+)')?>(.*?)</tr>", blk, re.S)
    parsed = []
    for _, cls, r in rows:
        cells = [html.unescape(re.sub(r"<[^>]+>", "", c)).strip() for c in re.findall(r"<td[^>]*>(.*?)</td>", r, re.S)]
        if cells:
            parsed.append((cls, cells))
    heads = [p for p in parsed if p[0] == ""]
    if not heads or flt not in heads[0][1][0]:
        continue
    print("==", heads[0][1][0][:160], heads[0][1][1])
    ups = [p for p in parsed if p[0] == "fu"][:R]
    downs = [p for p in parsed if p[0] == "fd"][:R]
    for cls, c in ups:
        print("  <-", c[1], c[0][:150])
    for cls, c in downs:
        print("  ->", c[1], c[0][:150])
