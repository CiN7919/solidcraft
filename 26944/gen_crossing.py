"""The crossing-shells case of #26939 as binary STL: an L-shaped prism (10 x 10 x 10 mm, a
6 x 6 mm notch) looking out, and a cuboid from [1, 1, 4] to [7, 7, 6] given looking in, which
crosses the notch's walls. The cuboid's 12 facets are written starting at facet START, so the
same shape comes in different facet orders.
usage: python -I gen_crossing.py OUT.stl START"""
import struct, sys
out, start = sys.argv[1], int(sys.argv[2])
ring = [(0, 0), (10, 0), (10, 4), (4, 4), (4, 10), (0, 10)]
P = [(x, y, 0.0) for x, y in ring] + [(x, y, 10.0) for x, y in ring]
prism = []
for i in range(1, 5):
    prism += [(0, i + 1, i), (6, 6 + i, 6 + i + 1)]
for i in range(6):
    j = (i + 1) % 6
    prism += [(i, j, 6 + j), (i, 6 + j, 6 + i)]
tris = [tuple(P[k] for k in t) for t in prism]
lo, hi = (1.0, 1.0, 4.0), (7.0, 7.0, 6.0)
C = [(x, y, z) for z in (lo[2], hi[2]) for y in (lo[1], hi[1]) for x in (lo[0], hi[0])]
# outward cuboid faces (corner index = x + 2y + 4z), then flipped to look in
faces = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
box = []
for a, b, c, d in faces:
    box += [(a, b, c), (a, c, d)]
box = [(t[0], t[2], t[1]) for t in box]
box = box[start:] + box[:start]
tris += [tuple(C[k] for k in t) for t in box]
with open(out, 'wb') as f:
    f.write(b'\0' * 80 + struct.pack('<I', len(tris)))
    for t in tris:
        f.write(struct.pack('<3f', 0, 0, 0))
        for p in t:
            f.write(struct.pack('<3f', *p))
        f.write(b'\0\0')
