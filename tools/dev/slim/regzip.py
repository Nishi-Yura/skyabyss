# -*- coding: utf-8 -*-
"""Lossless: re-gzip .bin files (magic 1f8b) at level 9, mtime 0. Contents identical. usage: regzip.py <dir>..."""
import sys,os,gzip,io
b=a=ch=0
for root in sys.argv[1:]:
    for d,_,fs in os.walk(root):
        for f in fs:
            if not f.endswith('.bin'): continue
            p=os.path.join(d,f); raw=open(p,'rb').read(); b+=len(raw); a+=len(raw)
            if raw[:2]!=b'\x1f\x8b': continue
            plain=gzip.decompress(raw); o=io.BytesIO()
            with gzip.GzipFile(fileobj=o,mode='wb',compresslevel=9,mtime=0) as g: g.write(plain)
            n=o.getvalue()
            if len(n)<len(raw) and gzip.decompress(n)==plain: open(p,'wb').write(n); a+=len(n)-len(raw); ch+=1
print('%.1fMB -> %.1fMB (%d files)'%(b/1e6,a/1e6,ch))
