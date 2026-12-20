"""Hard loft bodies for outward / both / inside shells (#35649): built from scratch, no files."""
import json, pathlib
P=lambda z: {"origin":[0,0,z],"x_dir":[1,0,0],"y_dir":[0,1,0]}
def sk(z, cmd, params): return [{"command":"sketch.create","params":{"plane":P(z)}},{"command":cmd,"params":params},{"command":"sketch.finish","params":{}}]
bodies={
 # the issue's own stand-in: rounded rectangle 70 x 50 r 12 to a circle of 40 at 17.5
 "issue": (sk(0,"sketch.rectangle.rounded",{"p0":[-35,-25],"p1":[35,25],"radius":"12"})+sk(17.5,"sketch.circle.center",{"center":[0,0],"radius":"20"}), 17.5, [0,0]),
 # a closed spline, an ellipse and a circle: three sections, all walls B-spline
 "spline3": (sk(0,"sketch.spline.fit_point",{"points":[[30,0],[20,18],[-5,22],[-28,8],[-25,-15],[0,-24],[22,-14],[30,0]]})
             +sk(20,"sketch.ellipse",{"center":[3,2],"major":[22,2],"minor_radius":12})+sk(40,"sketch.circle.center",{"center":[0,0],"radius":"14"}), 40, [0,0]),
 # a hexagon to a circle: six convex edges running into a smooth top
 "hex": (sk(0,"sketch.polygon.inscribed",{"center":[0,0],"radius":25,"sides":6})+sk(30,"sketch.circle.center",{"center":[0,0],"radius":"15"}), 30, [0,0]),
 # an ellipse to a smaller circle off to one side: a leaning loft, walls nearly tangent at one end
 "lean": (sk(0,"sketch.ellipse",{"center":[0,0],"major":[30,0],"minor_radius":18})+sk(35,"sketch.circle.center",{"center":[12,6],"radius":"10"}), 35, [12,6]),
 # a rounded rectangle through a circle to a rounded square: a waist
 "waist": (sk(0,"sketch.rectangle.rounded",{"p0":[-30,-20],"p1":[30,20],"radius":"8"})+sk(20,"sketch.circle.center",{"center":[0,0],"radius":"14"})
           +sk(40,"sketch.rectangle.rounded",{"p0":[-22,-22],"p1":[22,22],"radius":"6"}), 40, [0,0]),
}
out=pathlib.Path("cases_new"); out.mkdir(exist_ok=True)
lines=[]
for name,(cmds,top,tc) in bodies.items():
    n=sum(1 for c in cmds if c["command"]=="sketch.create")
    base=cmds+[{"command":"solid.loft","params":{"sections":[{"sketch":i+1} for i in range(n)],}}]
    for opened,faces in (("bottom",[[0,0,0]]),("top",[[tc[0],tc[1],top]]),("closed",[])):
        for d in ("outside","both","inside"):
            if opened=="closed" and d=="inside": pass
            for t in ("0.5","1","2","3"):
                c=base+[{"command":"solid.shell","params":{"body":"Body1","faces":faces,"thickness":f"{t} mm","direction":d}},{"command":"inspect.measure","params":{}}]
                cn=f"{name}_{opened}_{d}_{t}"
                (out/f"{cn}.json").write_text(json.dumps({"commands":c}))
                lines.append(f"{cn} gen/cases_new/{cn}.json any")
    (out/f"{name}_body.json").write_text(json.dumps({"commands":base+[{"command":"inspect.measure","params":{}}]}))
pathlib.Path("new_open.txt").write_text("\n".join(lines)+"\n")
print(len(lines),"cases")
