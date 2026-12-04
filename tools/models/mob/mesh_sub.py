# usage: sub_bb.py <gen module> <out.bbmodel> <names comma> [del comma]
import sys, re
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import importlib, numpy as np
import meshkit as K
G=importlib.import_module(sys.argv[1])
F=G.build()
want=sys.argv[3].split(',')
pick=[p for p in F if any(re.fullmatch(w,p.name) for w in want)]
dels=sys.argv[4].split(',') if len(sys.argv)>4 and sys.argv[4] else []
sk=G.skeleton()
b0=sk[0]['name']
for d in dels:
    pick.append(K.blob('DEL_'+d, b0, 'cl', np.array(sk[0]['pivot'],float), [0.3,0.3,0.3], 4, 2))
K.to_bb(pick, sk, sys.argv[2], name='sub')
print(len(pick), sorted(p.name for p in pick)[:40])
