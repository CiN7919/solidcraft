"""A bearing block whose every size is a parameter: plate, two ears on a lifted plane, a web, gussets, a bore through both ears from
between them, a ring of screws round it, a grid of counterbored holes, a slot and a window cut both ways, a blind pocket, a tapered
hole, and beside it a grooved shaft and a clamp ring. gen.py <out.json> <out.scad>"""
import json, sys
C=[]; n=[0]
def do(c,**p): C.append({"command":c,"params":p})
def par(**k):
    for a,b in k.items(): do("parameters.add",name=a,expression=b)
def sketch(plane,offset=None):
    n[0]+=1; do("sketch.create",plane=plane,**({"offset":offset} if offset else {})); return f"Sketch{n[0]}"
def dim(e,v,t=None): do("sketch.dimension",entities=e,value=v,**({"type":t} if t else {}))
def at(p,x,y): dim([p,"origin"],x,"horizontal"); dim([p,"origin"],y,"vertical")
def done(): do("sketch.solve"); do("sketch.finish")
V=dict(width=140,depth=90,thickness=14,wall=12,gap=52,tall=60,bore=26,bolts=6,pocket=5,edge=10)
par(**{k:f"{v} mm" for k,v in V.items() if k!="bolts"}); do("parameters.add",name="bolts",expression="6",unit="none"); par(left="(width - gap) / 2 - wall",axle="thickness + tall - 25 mm",middle="depth / 2")
left=(140-52)/2-12; axle=14+60-25; mid=45
# the plate
s=sketch("XY"); do("sketch.rectangle.two_point",p0=[0,0],p1=[140,90]); do("sketch.constraint.coincident",a="p1",b="origin"); dim(["l1"],"width"); dim(["l2"],"depth"); done()
do("solid.extrude",sketch=s,distance="thickness",body_name="Block",name="Plate")
# two ears on the plate
s=sketch("XY","thickness")
for i,x in enumerate((left,left+12+52)):
    do("sketch.rectangle.two_point",p0=[x,20],p1=[x+12,70]); a=4*i
    dim([f"l{a+1}"],"wall"); dim([f"l{a+2}"],"depth - 40 mm")
    at(f"p{a+1}","left" if i==0 else "left + wall + gap",20)
done(); do("solid.extrude",sketch=s,distance="tall",operation="join",name="Ears")
# the web between them
s=sketch("XY","thickness"); do("sketch.rectangle.two_point",p0=[left+12,mid-5],p1=[left+64,mid+5]); dim(["l1"],"gap"); dim(["l2"],10); at("p1","left + wall","middle - 5 mm"); done()
do("solid.extrude",sketch=s,distance="tall / 2",operation="join",name="Web")
# gussets outside, on the plane through the middle
s=sketch("XZ","middle")
for x0,x1,k in ((left,left-14,0),(left+76,left+90,3)):
    do("sketch.line",points=[[x0,-14],[x1,-14],[x0,-50]],closed=True)
    do("sketch.constraint.horizontal",line=f"l{k+1}"); do("sketch.constraint.vertical",line=f"l{k+3}")
    dim([f"l{k+1}"],14); dim([f"l{k+3}"],"tall * 0.6"); at(f"l{k+1}.start","left" if k==0 else "left + 2 * wall + gap","thickness")
done(); do("solid.extrude",sketch=s,distance=8,direction="symmetric",operation="join",name="Gussets")
# the bore, from the plane between the ears both ways
s=sketch("YZ","width / 2"); do("sketch.circle.center",center=[mid,axle],diameter=26); dim(["c1"],"bore"); at("c1.center","middle","axle"); done()
do("solid.extrude",sketch=s,through_all=True,direction="symmetric",operation="cut",name="Bore")
# screws round it
s=sketch("YZ","width / 2"); do("sketch.circle.center",center=[mid+18,axle],diameter=4); dim(["c1"],4); at("c1.center","middle + bore / 2 + 5 mm","axle"); done()
do("solid.extrude",sketch=s,through_all=True,direction="symmetric",operation="cut",name="Screw")
do("solid.pattern.circular",features=["Screw"],axis={"origin":[0,"middle","axle"],"dir":[1,0,0]},count="bolts",name="Screws")
# corner holes
do("solid.hole",position=["edge","edge","thickness"],direction=[0,0,-1],diameter=6,type="counterbore",cb_diameter=11,cb_depth="thickness / 2",name="Corner")
do("solid.pattern.rectangular",features=["Corner"],dir1=[1,0,0],count1=2,spacing1="width - 2 * edge",dir2=[0,1,0],count2=2,spacing2="depth - 2 * edge",name="Corners")
# a slot through the plate from its own middle plane, one side in front, one behind
s=sketch("XY","thickness / 2"); do("sketch.rectangle.two_point",p0=[50,5],p1=[90,13]); dim(["l1"],"gap - 12 mm"); dim(["l2"],8); at("p1","left + wall + 6 mm",5); done()
do("solid.extrude",sketch=s,through_all=True,direction="symmetric",operation="cut",name="Slot")
s=sketch("XY","thickness / 2"); do("sketch.circle.center",center=[70,79],diameter=12); dim(["c1"],12); at("c1.center","width / 2","depth - 11 mm"); done()
do("solid.extrude",sketch=s,through_all=True,through_all2=True,operation="cut",name="Window")
# a pocket from below
s=sketch("XY"); do("sketch.rectangle.two_point",p0=[52,30],p1=[88,60]); dim(["l1"],"gap - 16 mm"); dim(["l2"],"depth / 3"); at("p1","left + wall + 8 mm","depth / 3"); done()
do("solid.extrude",sketch=s,distance="pocket",operation="cut",name="Pocket")
# a tapered hole from above the plate
s=sketch("XY","thickness"); do("sketch.circle.center",center=[7,45],diameter=8); dim(["c1"],8); at("c1.center",7,"middle"); done()
do("solid.extrude",sketch=s,distance="thickness",direction="negative",taper="-8 deg",operation="cut",name="Cone")
# the shaft with its flat, and a clamp ring
s=sketch("YZ","-10 mm"); do("sketch.circle.center",center=[mid,axle],diameter=24); dim(["c1"],"bore - 2 mm"); at("c1.center","middle","axle"); done()
do("solid.extrude",sketch=s,distance="width + 20 mm",operation="new_body",body_name="Shaft",name="Shaft")
s=sketch("XY","axle"); do("sketch.rectangle.two_point",p0=[-12,30],p1=[14,60]); dim(["l1"],26); dim(["l2"],30); at("p1",12,"middle - 15 mm"); done()
do("solid.extrude",sketch=s,through_all=True,operation="cut",targets=["Shaft"],name="Flat")
s=sketch("YZ","left + 2 * wall + gap + 15 mm"); do("sketch.circle.center",center=[mid,axle],diameter=40); do("sketch.circle.center",center=[mid,axle],diameter=25)
dim(["c1"],"bore + 14 mm"); dim(["c2"],"bore - 1 mm"); at("c1.center","middle","axle"); done()
do("solid.extrude",sketch=s,distance="wall - 4 mm",operation="new_body",body_name="Ring",name="Ring")
s=sketch("XY","axle"); do("sketch.rectangle.two_point",p0=[118,43.5],p1=[138,46.5]); dim(["l1"],20); dim(["l2"],3); at("p1","left + 2 * wall + gap + 10 mm","middle - 1.5 mm"); done()
do("solid.extrude",sketch=s,through_all=True,operation="cut",targets=["Ring"],name="Gap")
do("file.export",path=sys.argv[2]); do("inspect.measure"); json.dump({"commands":C},open(sys.argv[1],"w"),indent=1)
