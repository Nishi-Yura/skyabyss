import json,sys,os
geo,out=sys.argv[1],sys.argv[2]
d=json.load(open(geo,encoding='utf-8'))
g=d['minecraft:geometry'][0]
bones=[]
for b in g['bones']:
    e={'name':b['name'],'parent':b.get('parent'),'pivot':b.get('pivot',[0,0,0])}
    if b.get('rotation'): e['rotation']=b['rotation']
    bones.append(e)
os.makedirs(os.path.dirname(out),exist_ok=True)
json.dump({'c0':{'bones':bones}},open(out,'w',encoding='utf-8'),indent=1)
for b in bones: print(b['name'],b['parent'],b['pivot'],b.get('rotation',''))
