"""Meshes for #26945: a solid box (5-25 mm) inside a box (0-30 mm), both looking out, whose
inner top is a fan about a corner pushed out past its right edge (a fold that unfold lays flat).
`turned` facets of the inner box's other ten are written the other way round, as the tests do.
folded-tie: five turned (the folded top decides: a solid, 35,000 mm3).
folded-against: six turned (a tie with the top's own way: a cavity, 19,000 mm3).
folded-plain: none turned (the sides decide alone: a solid, 35,000 mm3, unchanged by the fix)."""
import struct, sys, pathlib
def cuboid(lo, hi):
    x0,y0,z0=lo; x1,y1,z1=hi
    p=[[x0,y0,z0],[x1,y0,z0],[x1,y1,z0],[x0,y1,z0],[x0,y0,z1],[x1,y0,z1],[x1,y1,z1],[x0,y1,z1]]
    t=[[0,2,1],[0,3,2],[4,5,6],[4,6,7],[0,1,5],[0,5,4],[1,2,6],[1,6,5],[2,3,7],[2,7,6],[3,0,4],[3,4,7]]
    return p,t
def mesh(turned):
    P,T=cuboid([0,0,0],[30,30,30])
    ip,it=cuboid([5,5,5],[25,25,25]); ip.append([30,15,25])
    sides=[t[:] for t in it if t not in ([4,5,6],[4,6,7])]
    for i in turned: sides[i]=[sides[i][0],sides[i][2],sides[i][1]]
    b=len(P); P+=ip
    T+=[[c+b for c in t] for t in sides+[[4,5,8],[5,6,8],[6,7,8],[7,4,8]]]
    return P,T
def write(path,P,T):
    with open(path,'wb') as f:
        f.write(b'unfold-26945'.ljust(80,b' ')); f.write(struct.pack('<I',len(T)))
        for t in T:
            f.write(struct.pack('<3f',0,0,0))
            for c in t: f.write(struct.pack('<3f',*P[c]))
            f.write(b'\0\0')
out=pathlib.Path(sys.argv[1])
for name,turned in [('folded-tie',[0,2,4,6,8]),('folded-against',[0,1,2,3,4,5]),('folded-plain',[])]:
    write(out/f'{name}.stl',*mesh(turned))
