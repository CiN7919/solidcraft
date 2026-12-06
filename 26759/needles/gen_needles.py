"""Visible-scale forms of the three needle review cases on #26759 (binary STL, mm).
A shell "given looking in" is written with its facets reversed (normals into it).
  void.stl      box 0-30 out, cavity 10-20 in, cube 12-18 given in  -> in the void: a solid
  material.stl  box 0-30 out, cavity 10-20 in, cube 2-8 given in    -> in material: a cavity
  two-solids.stl box 0-30 out, box 5-25 out, cube 12-18 given in    -> in material twice: a cavity
"""
import struct, sys, pathlib
def cube(lo, hi, inward=False):
    x0,y0,z0=lo; x1,y1,z1=hi
    v=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
    f=[(0,2,1),(0,3,2),(4,5,6),(4,6,7),(0,1,5),(0,5,4),(1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4),(3,4,7)]
    return [tuple(v[i] for i in ((a,c,b) if inward else (a,b,c))) for a,b,c in f]
def write(name, tris):
    with open(name,'wb') as o:
        o.write(b'needle case'.ljust(80,b' ')); o.write(struct.pack('<I',len(tris)))
        for t in tris:
            o.write(struct.pack('<3f',0,0,0))
            for p in t: o.write(struct.pack('<3f',*p))
            o.write(b'\0\0')
out=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else '.')
B=cube((0,0,0),(30,30,30)); C=cube((10,)*3,(20,)*3,True)
write(out/'void.stl', B+C+cube((12,)*3,(18,)*3,True))
write(out/'material.stl', B+C+cube((2,)*3,(8,)*3,True))
write(out/'two-solids.stl', B+cube((5,)*3,(25,)*3)+cube((12,)*3,(18,)*3,True))
print('expected: void 26216, material 25784, two-solids: union 27000 with a 216 cavity -> 26784')
