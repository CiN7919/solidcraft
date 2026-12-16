"""Descend the heaviest callees from a function in an xperf butterfly report.
usage: python -I tree.py butterfly.txt filter [depth] [width]"""
import html, re, sys

t = open(sys.argv[1], encoding="utf-8", errors="replace").read()
flt = sys.argv[2]
D = int(sys.argv[3]) if len(sys.argv) > 3 else 6
W = int(sys.argv[4]) if len(sys.argv) > 4 else 3
a = t.index("id='TblSN'")
b = t.index("id='TblSE'")
blocks = {}
for blk in t[a:b].split("<tbody")[1:]:
    rows = []
    for m in re.findall(r"<tr(?: class='\w+')?>(.*?)</tr>", blk, re.S):
        cells = [html.unescape(re.sub(r"<[^>]+>", "", c)).strip() for c in re.findall(r"<td[^>]*>(.*?)</td>", m, re.S)]
        if len(cells) >= 2:
            rows.append(cells)
    if not rows:
        continue
    head = rows[0][0]
    callees = []
    for c in rows[1:]:
        name = c[0].replace("\xa0", " ").strip()
        if name.startswith("-->"):
            try:
                callees.append((int(c[1]), name[3:].strip()))
            except ValueError:
                pass
    blocks[head] = (int(rows[0][1]) if rows[0][1].isdigit() else 0, sorted(callees, reverse=True))


def short(n):
    n = n.split("!", 1)[-1]
    return n[:140]


seen = set()


def walk(name, depth, hits):
    print("  " * depth + f"{hits:6} {short(name)}")
    if depth >= D or name in seen:
        return
    seen.add(name)
    blk = blocks.get(name)
    if not blk:
        return
    for h, c in blk[1][:W]:
        if h * 20 < hits:
            break
        walk(c, depth + 1, h)


roots = [n for n in blocks if flt in n and "-->" not in n]
for r in roots[:2]:
    walk(r, 0, blocks[r][0])
