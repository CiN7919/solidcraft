"""The least distance between the two parts of each example on both builds. usage: check_ex.py main.exe pr.exe -> gaps.json"""
import json,subprocess,sys
O='C:/Users/asus/work/c36512/ex/'; W={"dovetail":("Carriage","Base",0.3),"gear":("Axle","Gear",0.25),"box":("Lid","Box",0.0),"sign":("Letters","Plate",0.15)}
out={}
for k,(a,b,want) in W.items():
    for t,cli in zip(('main','pr'),sys.argv[1:3]):
        s=json.load(open(O+f'{k}_{t}.json'))
        q=[{"command":"inspect.clearance","params":{"bodies":[a],"against":[b],"nearest":1}},{"command":"inspect.interference","params":{}}]
        r=subprocess.run([cli,'run','-','--results'],input=json.dumps(s+q),capture_output=True,text=True,encoding='utf-8')
        if r.returncode: sys.exit(f'FAILED_{k}_{t}: {r.stderr[-400:]}')
        R=json.loads(r.stdout); bad=[x for x in R if isinstance(x,dict) and x.get('warning')]
        near=R[-2]['nearest'].get(a) or [{}]; out[f'{k}_{t}']=d=near[0].get('distance_mm'); n=R[-1]['count']
        print(k,t,'gap',d,'overlaps',n,[x['warning'] for x in bad])
        if n: sys.exit(f'FAILED_{k}_{t}_overlap')
    if len(sys.argv)>2 and abs((out[f'{k}_pr'] or 0)-want)>2e-3: sys.exit(f'FAILED_{k}_gap {out}')
json.dump(out,open(O+'gaps.json','w'))
