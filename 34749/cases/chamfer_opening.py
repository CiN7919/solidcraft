"""Shell with a chamfer's face picked as the opening, against volumes worked out by hand.
usage: pick.py <cli> <tag>"""
import json,subprocess,sys,os,time,math
from concurrent.futures import ThreadPoolExecutor
cli,tag=sys.argv[1:3]; only=sys.argv[3] if len(sys.argv)>3 else ""
here=os.path.dirname(os.path.abspath(__file__)); out=os.path.join(here,"out_"+tag); os.makedirs(out,exist_ok=True)
env=dict(os.environ,SOLIDCRAFT_SETTINGS_DIR=os.path.join(here,"settings"))
C=lambda c,**p:{"command":c,"params":p}
def run(name,cmds):
    j=os.path.join(out,name+".json"); o=os.path.join(out,name+".out.json")
    if os.path.exists(o): os.remove(o)
    json.dump({"commands":cmds},open(j,"w"),indent=1); t=time.time()
    r=subprocess.run([cli,"run",j,"--results","--json-out",o],capture_output=True,text=True,encoding="utf-8",errors="replace",env=env)
    try: d=json.load(open(o,encoding="utf-8")); d=d["results"] if isinstance(d,dict) else d
    except Exception: d=[]
    return d,(r.stderr or "").replace("\n"," "),time.time()-t
# --- volumes by hand: a convex body is the set n.x <= d of its faces; the shell's cavity is n.x <= d - t for a kept face and n.x <= d for an opened one
def clip(polys,n,d):
    """a convex polyhedron as a list of faces (lists of points), cut by n.x <= d"""
    res=[];cap=[]
    for P in polys:
        Q=[]
        for i,a in enumerate(P):
            b=P[(i+1)%len(P)]; sa=sum(x*y for x,y in zip(n,a))-d; sb=sum(x*y for x,y in zip(n,b))-d
            if sa<=1e-12: Q.append(a)
            if (sa<-1e-12 and sb>1e-12) or (sa>1e-12 and sb<-1e-12):
                s=sa/(sa-sb); p=tuple(x+(y-x)*s for x,y in zip(a,b)); Q.append(p); cap.append(p)
            elif abs(sa)<=1e-12: cap.append(a)
        if len(Q)>=3: res.append(Q)
    pts=[]
    for p in cap:
        if all(max(abs(x-y) for x,y in zip(p,q))>1e-9 for q in pts): pts.append(p)
    if len(pts)>=3:
        c=[sum(p[i] for p in pts)/len(pts) for i in range(3)]; ln=math.sqrt(sum(x*x for x in n)); m=[x/ln for x in n]
        u=[pts[0][i]-c[i] for i in range(3)]; lu=math.sqrt(sum(x*x for x in u)); u=[x/lu for x in u]
        v=[m[1]*u[2]-m[2]*u[1],m[2]*u[0]-m[0]*u[2],m[0]*u[1]-m[1]*u[0]]
        pts.sort(key=lambda p:math.atan2(sum((p[i]-c[i])*v[i] for i in range(3)),sum((p[i]-c[i])*u[i] for i in range(3))))
        res.append(pts)
    return res
def vol(polys):
    if not polys: return 0.0
    allp=[p for P in polys for p in P]; c=[sum(p[i] for p in allp)/len(allp) for i in range(3)]; V=0.0
    for P in polys:
        for i in range(1,len(P)-1):
            a,b,d=[[P[k][j]-c[j] for j in range(3)] for k in (0,i,i+1)]
            V+=abs(a[0]*(b[1]*d[2]-b[2]*d[1])-a[1]*(b[0]*d[2]-b[2]*d[0])+a[2]*(b[0]*d[1]-b[1]*d[0]))/6
    return V
def solid(planes):
    B=1000.0; q=[(-B,-B,-B),(B,-B,-B),(B,B,-B),(-B,B,-B),(-B,-B,B),(B,-B,B),(B,B,B),(-B,B,B)]
    P=[[q[i] for i in f] for f in ((0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))]
    for n,d in planes: P=clip(P,n,d)
    return vol(P)
R2=math.sqrt(2)
X,Y,Z=60.0,40.0,30.0
box={"x0":((-1,0,0),0),"x1":((1,0,0),X),"y0":((0,-1,0),0),"y1":((0,1,0),Y),"z0":((0,0,-1),0),"z1":((0,0,1),Z)}
def ch(a,b,c): # the plane of a chamfer of c between the box faces a and b
    n=tuple((p+q)/R2 for p,q in zip(box[a][0],box[b][0])); return n,(box[a][1]+box[b][1]-c)/R2
def shellvol(planes,opened,t): return solid(planes.values())-solid([(n,d-(0 if k in opened else t)) for k,(n,d) in planes.items()])
base=[C("solid.box",width=X,depth=Y,height=Z,origin=[0,0,0])] if False else None
J=[]
def boxcmd(): return [C("solid.box",length=X,width=Y,height=Z,corner=[0,0,0],body_name="Body1")]
mid={("x1","z1"):[X,Y/2,Z],("x0","z1"):[0,Y/2,Z],("y0","z1"):[X/2,0,Z],("y1","z1"):[X/2,Y,Z],("x1","y1"):[X,Y,Z/2],("x1","y0"):[X,0,Z/2],("x0","y0"):[0,0,Z/2],("x0","y1"):[0,Y,Z/2],("x1","z0"):[X,Y/2,0],("y0","z0"):[X/2,0,0]}
def facept(k,planes,c):
    if k in ("x0",): return [0,Y/2,Z/2]
    if k=="x1": return [X,Y/2,Z/2]
    if k=="y0": return [X/2,0,Z/2]
    if k=="y1": return [X/2,Y,Z/2]
    if k=="z0": return [X/2,Y/2,0]
    if k=="z1": return [X/2,Y/2,Z]
    a,b=k.split("+"); m=list(mid[(a,b)]); 
    for f in (a,b):
        n=box[f][0]
        for i in range(3): m[i]-=n[i]*c/2
    return m
def add(name,edges,c,opened,t,extra=None):
    planes=dict(box)
    for a,b in edges: planes[a+"+"+b]=ch(a,b,c)
    cm=boxcmd()+[C("solid.chamfer",body="Body1",edges=[mid[e] for e in edges],distance=c),C("inspect.measure"),
        C("solid.shell",body="Body1",faces=[facept(k,planes,c) for k in opened],thickness=f"{t} mm",direction="inside"),C("inspect.measure")]
    J.append((name,cm,solid(planes.values()),shellvol(planes,opened,t)))
top4=[("x1","z1"),("x0","z1"),("y0","z1"),("y1","z1")]
for c in (3,8):
    for t in (1,2,3):
        one=[("x1","z1")]; k="x1+z1"
        add(f"one_c{c}_t{t}_cham",one,c,[k],t)
        add(f"one_c{c}_t{t}_cham_top",one,c,[k,"z1"],t)
        add(f"one_c{c}_t{t}_cham_side",one,c,[k,"x1"],t)
        add(f"one_c{c}_t{t}_cham_top_side",one,c,[k,"z1","x1"],t)
        add(f"one_c{c}_t{t}_top",one,c,["z1"],t)
        add(f"four_c{c}_t{t}_top",top4,c,["z1"],t)
        add(f"four_c{c}_t{t}_top_4cham",top4,c,["z1"]+[a+"+"+b for a,b in top4],t)
        add(f"four_c{c}_t{t}_1cham",top4,c,["x1+z1"],t)
        add(f"four_c{c}_t{t}_2cham_opposite",top4,c,["x1+z1","x0+z1"],t)
        add(f"four_c{c}_t{t}_2cham_corner",top4,c,["x1+z1","y0+z1"],t)
        add(f"four_c{c}_t{t}_4cham",top4,c,[a+"+"+b for a,b in top4],t)
        three=[("x1","z1"),("y0","z1"),("x1","y0")]
        add(f"corner_c{c}_t{t}_1cham",three,c,["x1+z1"],t)
        add(f"corner_c{c}_t{t}_3cham",three,c,[a+"+"+b for a,b in three],t)
        add(f"corner_c{c}_t{t}_top_3cham",three,c,["z1"]+[a+"+"+b for a,b in three],t)
# a cylinder r 20, h 30, its top edge chamfered by c
R,H=20.0,30.0
def disc(a,b,s): # integral of pi (s - z)^2 from a to b
    return math.pi*((s-a)**3-(s-b)**3)/3
def cyl(name,c,opened,t):
    outer=math.pi*R*R*(H-c)+disc(H-c,H,R+H-c)
    s=R+H-c-(0 if "cone" in opened else t*R2); ztop=H-(0 if "top" in opened else t); zs=s-(R-t)
    cav=math.pi*(R-t)**2*(min(zs,ztop)-t)+(disc(zs,ztop,s) if zs<ztop else 0.0)
    pt={"cone":[R-c/2,0,H-c/2],"top":[0,0,H],"wall":[R,0,H/2]}
    cm=[C("solid.cylinder",radius=R,height=H,base=[0,0,0],axis="Z",body_name="Body1"),C("solid.chamfer",body="Body1",edges=[[R,0,H]],distance=c),C("inspect.measure"),
        C("solid.shell",body="Body1",faces=[pt[o] for o in opened],thickness=f"{t} mm",direction="inside"),C("inspect.measure")]
    J.append((name,cm,outer,outer-cav))
for c in (3,8):
    for t in (1,2,3):
        cyl(f"cyl_c{c}_t{t}_cone",c,["cone"],t); cyl(f"cyl_c{c}_t{t}_cone_top",c,["cone","top"],t); cyl(f"cyl_c{c}_t{t}_top",c,["top"],t)
def vols(d):
    r=[]
    for y in d:
        y=y.get("result",y) if isinstance(y,dict) else {}
        b=y.get("bodies") if isinstance(y,dict) else None
        if b and all(isinstance(q,dict) and "volume_mm3" in q for q in b): r.append([q["volume_mm3"] for q in b])
    return r
def one(a):
    n,cm,vo,vs=a; d,e,s=run(n,cm); m=vols(d)
    if not m: return n,"NO-SOLID",e[-260:]
    if abs(sum(m[0])-vo)>1e-3: return n,"SCRIPT","solid %.6f, by hand %.6f"%(sum(m[0]),vo)
    if len(m)<2: return n,"REFUSED",(e.split("error")[-1] if "error" in e else e)[-420:]
    g=sum(m[1]); return n,("ok" if abs(g-vs)<=1e-3 else "WRONG"),"volume %.6f, by hand %.6f, off %.6f, bodies %d"%(g,vs,g-vs,len(m[1]))
J=[j for j in J if only in j[0]]
from collections import Counter
cnt=Counter()
with ThreadPoolExecutor(6) as p:
    for r in p.map(one,J): cnt[r[1]]+=1; print("%-30s %-8s %s"%r,flush=True)
print(tag,dict(cnt),flush=True)
