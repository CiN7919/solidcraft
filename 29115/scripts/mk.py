import json, sys
# Four parts for #29115: flat faces dominate, with curved faces and holes beside them.
parts = {
 "plate": [  # a mounting plate: 12 through holes, 2 pockets, fillets on the outline
  {"command":"solid.box","params":{"name":"Plate","length":160,"width":100,"height":8,"center":[0,0,4]}},
  {"command":"solid.fillet","params":{"edges":[[80,50,4],[-80,50,4],[80,-50,4],[-80,-50,4]],"radius":6}},
 ] + [{"command":"solid.hole","params":{"position":[x,y,8],"diameter":6,"depth":8}} for x in (-70,-35,0,35,70) for y in (-40,40)] + [
  {"command":"solid.hole","params":{"position":[-70,0,8],"diameter":10,"depth":8}},
  {"command":"solid.hole","params":{"position":[70,0,8],"diameter":10,"depth":8}},
 ],
 "bracket": [  # an L bracket: two plates, a rib, slots by holes, fillet on the inner corner
  {"command":"solid.box","params":{"name":"Base","length":120,"width":60,"height":10,"center":[0,0,5]}},
  {"command":"solid.box","params":{"name":"Wall","length":120,"width":10,"height":80,"center":[0,-25,45],"operation":"join"}},
 ] + [{"command":"solid.hole","params":{"position":[x,10,10],"diameter":8,"depth":10}} for x in (-45,-15,15,45)],
 "tray": [  # a shelled tray with many flat walls
  {"command":"solid.box","params":{"name":"Tray","length":200,"width":140,"height":40,"center":[0,0,20]}},
  {"command":"solid.shell","params":{"faces":[[0,0,40]],"thickness":3}},
 ],
 "stairs": [  # many small flat faces: a stair block of 12 steps
 ] + [{"command":"solid.box","params":{"name":f"S{i}","length":20,"width":60,"height":10*(i+1),"center":[20*i,0,5*(i+1)],"operation":"join" if i else "new"}} for i in range(12)],
}
for name, cmds in parts.items():
    for mode in ("shaped", "compact"):
        c = cmds + [{"command":"file.export","params":{"path":f"{name}_{mode}.stl","flat_faces":mode}}]
        json.dump({"commands": c}, open(f"{name}_{mode}.json","w"))
print("ok")
