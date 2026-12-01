# -*- coding: utf-8 -*-
"""Round long floats in resource JSON (text-level, keeps structure/order). usage: round_json.py <dp> <dir>..."""
import re,sys,os
dp=int(sys.argv[1]); pat=re.compile(r'(?<![\w.])(-?\d+\.\d{%d,}(?:[eE][-+]?\d+)?)'%(dp+1))
def fix(m):
    v=round(float(m.group(1)),dp)
    s=('%.*f'%(dp,v)).rstrip('0').rstrip('.')
    return '0' if s in('-0','') else s
before=after=0
for root in sys.argv[2:]:
    for d,_,fs in os.walk(root):
        for f in fs:
            if not f.endswith('.json'): continue
            p=os.path.join(d,f); b=open(p,'rb').read(); t=b.decode('utf8')
            r=pat.sub(fix,t)
            if r!=t: open(p,'wb').write(r.encode('utf8'))
            before+=len(b); after+=len(r.encode('utf8'))
print('%.1fMB -> %.1fMB'%(before/1e6,after/1e6))
