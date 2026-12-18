# -*- coding: utf-8 -*-
"""Lossless: RGBA/RGB PNGs with <=256 distinct RGBA colours -> palette PNG (pixels identical). usage: png_palette.py <dir>..."""
import sys,os,io
from PIL import Image
b=a=ch=0
for root in sys.argv[1:]:
    for d,_,fs in os.walk(root):
        for f in fs:
            if not f.endswith('.png'): continue
            p=os.path.join(d,f); raw=open(p,'rb').read(); b+=len(raw); a+=len(raw)
            try:
                im=Image.open(io.BytesIO(raw)); im.load()
                if im.mode not in('RGBA','RGB'): continue
                cols=im.getcolors(256)
                if cols is None: continue
                rgba=im.convert('RGBA'); pal=[c for _,c in cols]
                idx={c:i for i,c in enumerate(pal)}
                q=Image.new('P',im.size); q.putdata([idx[c] for c in rgba.getdata()])
                flat=[];tr=[]
                for c in pal: flat+=list(c[:3]); tr.append(c[3])
                q.putpalette(flat)
                kw={'optimize':True}
                if any(t!=255 for t in tr): kw['transparency']=bytes(tr)
                o=io.BytesIO(); q.save(o,'PNG',bits=None,**kw) if False else q.save(o,'PNG',**kw); n=o.getvalue()
                if len(n)<len(raw) and Image.open(io.BytesIO(n)).convert('RGBA').tobytes()==rgba.tobytes():
                    open(p,'wb').write(n); a+=len(n)-len(raw); ch+=1
            except Exception as e: print('skip',p,e)
print('%.1fMB -> %.1fMB (%d files rewritten)'%(b/1e6,a/1e6,ch))
