# -*- coding: utf-8 -*-
"""authored の区画 (.bin) を SKYTILE1 から SKYTILE2 に作り直す。各ファイルは書く前に読み直して、全列が同じか確かめる。
usage: python tools/dev/slim/tile_v2.py"""
import sys,os,gzip,json
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(os.path.join(HERE,'..','..','..'))
sys.path.insert(0,os.path.join(ROOT,'tools','gen','world','authored')); sys.path.insert(0,os.path.join(ROOT,'tools','gen','world'))
import alib
base=os.path.join(ROOT,'src','main','resources','data','skyabyss','continent','authored')
b=a=n=0
for land in sorted(os.listdir(base)):
    d=os.path.join(base,land)
    if not os.path.isdir(d): continue
    for f in sorted(os.listdir(d)):
        if not f.endswith('.bin'): continue
        p=os.path.join(d,f); old=open(p,'rb').read(); b+=len(old); raw=gzip.decompress(old)
        if raw[:8]!=b'SKYTILE1': a+=len(old); continue
        head,cols=alib.decode_tile(raw)
        total=sum(1+2*len(c) for c in cols if c is not None)
        hb=raw[12:12+int.from_bytes(raw[8:12],'big')]
        new=gzip.compress(alib.encode_tile(hb,cols,total),9,mtime=0)
        h2,c2=alib.decode_tile(gzip.decompress(new))
        assert h2==head and c2==cols, p
        if len(new)<len(old):
            open(p+'.new','wb').write(new); os.replace(p+'.new',p); a+=len(new); n+=1
        else: a+=len(old)
    print(land,'%.1fMB -> %.1fMB'%(b/1e6,a/1e6),flush=True)
print('done',n,'files')
