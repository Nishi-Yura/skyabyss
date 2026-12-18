import json,sys
src,dst=sys.argv[1],sys.argv[2]
g=json.load(open(src,encoding='utf-8'))
for a in sys.argv[3:]:
    n,v=a.split('=');r=[float(t) for t in v.split(',')]
    for b in g['minecraft:geometry'][0]['bones']:
        if b['name']==n:
            o=b.get('rotation',[0,0,0]); b['rotation']=[o[i]+r[i] for i in range(3)]
json.dump(g,open(dst,'w',encoding='utf-8'))
