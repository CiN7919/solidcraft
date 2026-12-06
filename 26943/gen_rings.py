"""Rings round x for #26943 (the square rings of the repair tests: ring i from 3i+1 to 3i+2 mm
from the axis, 1 mm thick, 32 triangles each), written as binary STL.
rings-all-in:   every ring given looking in. The import turns the whole mesh out (negative volume).
rings-mixed:    the inner `k` rings given looking in, the rest looking out, so the total volume is
                positive and the import keeps the given ways: the repair must place the inner rings."""
import struct, sys, pathlib
def square_ring(inner, outer):
    sq=lambda h:[[-h,-h],[h,-h],[h,h],[-h,h]]
    P=[]
    for h,z in [(outer,0.0),(outer,1.0),(inner,0.0),(inner,1.0)]:
        P+=[[x,y,z] for x,y in sq(h)]
    T=[]
    for k in range(4):
        n=(k+1)%4
        T+=[[k,n,n+4],[k,n+4,k+4],[k+8,n+12,n+8],[k+8,k+12,n+12],[k+4,n+4,n+12],[k+4,n+12,k+12],[k,n+8,n],[k,k+8,n+8]]
    return P,T
def vol(P,T):
    v=0
    for a,b,c in T:
        A,B,C=P[a],P[b],P[c]
        v+=(A[0]*(B[1]*C[2]-B[2]*C[1])-A[1]*(B[0]*C[2]-B[2]*C[0])+A[2]*(B[0]*C[1]-B[1]*C[0]))/6
    return v
def build(n,inward):
    P,T,total=[],[],0
    for i in range(n):
        r=3*i; p,t=square_ring(r+1,r+2)
        b=len(P); P+=[[q[2],q[0],q[1]] for q in p]
        tt=[[c+b for c in x] for x in t]
        if inward(i): tt=[[x[0],x[2],x[1]] for x in tt]
        T+=tt
    return P,T
def write(path,P,T):
    with open(path,'wb') as f:
        f.write(b'axis-26943'.ljust(80,b' ')); f.write(struct.pack('<I',len(T)))
        for t in T:
            f.write(struct.pack('<3f',0,0,0))
            for c in t: f.write(struct.pack('<3f',*P[c]))
            f.write(b'\0\0')
out=pathlib.Path(sys.argv[1]); n=int(sys.argv[2]) if len(sys.argv)>2 else 1000
for name,inward in [('rings-all-in',lambda i:True),('rings-mixed',lambda i:i<n*2//3),('rings-all-out',lambda i:False)]:
    P,T=build(n,inward); write(out/f'{name}.stl',P,T); print(name,len(T),'triangles, signed volume',round(vol(P,T)))
