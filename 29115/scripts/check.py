import struct, sys, collections, glob
def load(p):
    d=open(p,'rb').read(); n=struct.unpack('<I',d[80:84])[0]; T=[]
    for i in range(n):
        o=84+50*i; v=struct.unpack('<12f',d[o:o+48]); T.append((v[3:6],v[6:9],v[9:12]))
    return T
def stats(T):
    vol=0; E=collections.Counter()
    for a,b,c in T:
        vol+=(a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0]))/6
        for u,v in ((a,b),(b,c),(c,a)): E[(u,v)]+=1
    bad=sum(1 for (u,v),k in E.items() if E.get((v,u),0)!=k)
    return len(T),vol,bad
for name in ('plate','bracket','tray','stairs'):
    r=[stats(load(f'{name}_{m}.stl')) for m in ('shaped','compact')]
    print(f"{name:8} shaped tris={r[0][0]:6} vol={r[0][1]:12.2f} open_edges={r[0][2]} | compact tris={r[1][0]:6} vol={r[1][1]:12.2f} open_edges={r[1][2]}")
