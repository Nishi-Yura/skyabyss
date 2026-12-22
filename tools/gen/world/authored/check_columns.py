# -*- coding: utf-8 -*-
"""浮いた草花 (float) と、岩の下の 1〜2 段のすき間 (gap) を全土で数え、polish.py の前の版と比べる (約 60 秒)。

    python -X utf8 tools/gen/world/authored/check_columns.py <polish.py の作業フォルダ>

自己テストの build audit / continent overhangs は決まった窓しか見ないので、polish.py を直したらこれで全体を見る。
added = 前の版の同じ列に無かった数。0〜数十なら地下の洞の端などで、何千も出たら書き込みの不具合。
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import alib  # noqa: E402
import polish as P  # noqa: E402
from multiprocessing import Pool
NEW = alib.OUT_DIR
def scan(b,l,tx,tz):
    alib.OUT_DIR=pathlib.Path(b); alib._TILE_CACHE.clear(); y0,pal,cols=alib.read_tile(l,tx,tz); alib._TILE_CACHE.clear()
    nm=[s.split('[')[0].replace('minecraft:','') for s in pal]
    pl=[(any(k in s for k in P.PLANTS) and not any(k in s for k in P.TRUNKS)) or s=='snow' for s in nm]
    rk=[any(k in s for k in P.ROCK_WORDS+('ice','snow_block','dirt','grass_block','sand','bone_block')) and not any(k in s for k in ('stairs','slab','wall','brick','button','plate')) for s in nm]
    air=[s=='air' for s in nm]; F={};G={}
    for c,r in enumerate(cols):
        if not r: continue
        y=y0; pa=False; pn=0; under=False
        for k,p in r:
            if pl[p] and pa: F[c]=(y,nm[p])
            if rk[p] and pa and pn<=2 and under: G[c]=(y,nm[p])
            if air[p]: under=prev_rock if not pa else under
            prev_rock=rk[p]; pa=air[p]; pn=k; y+=k
    return F,G
def job(a):
    w,l,tx,tz=a; o=scan(pathlib.Path(w)/'base',l,tx,tz); n=scan(NEW,l,tx,tz); R=[]
    for i in (0,1): R.append([len(o[i]),len(n[i]),[(tx*256+c%256,n[i][c][0],tz*256+c//256,n[i][c][1]) for c in n[i] if c not in o[i]]])
    return l,R
if __name__=='__main__':
    d=alib.OUT_DIR; J=[(sys.argv[1],l,*t) for l in('meadow','outskirts','whale','tide','storm','ember') for t in json.loads((d/l/'index.json').read_text(encoding='utf8'))['tiles']]; T={}
    with Pool(3) as p:
        for l,R in p.imap_unordered(job,J):
            for i,nm in enumerate(('float','gap')):
                e=T.setdefault((nm,l),[0,0,[]]); e[0]+=R[i][0]; e[1]+=R[i][1]; e[2]+=R[i][2]
    for k,(o,n,x) in sorted(T.items()): print(k,'old',o,'new',n,'added',len(x),x[:4])
