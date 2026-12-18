# -*- coding: utf-8 -*-
"""Lossless PNG re-encode (PIL optimize). Pixels identical; skips if not smaller. usage: png_lossless.py <dir>..."""
import sys,os,io
from PIL import Image
b=a=0;ch=0
for root in sys.argv[1:]:
    for d,_,fs in os.walk(root):
        for f in fs:
            if not f.endswith('.png'): continue
            p=os.path.join(d,f); raw=open(p,'rb').read(); b+=len(raw)
            try:
                im=Image.open(io.BytesIO(raw)); im.load()
                o=io.BytesIO(); kw={'optimize':True}
                if im.mode=='P' and 'transparency' in im.info: kw['transparency']=im.info['transparency']
                im.save(o,'PNG',**kw); n=o.getvalue()
                im2=Image.open(io.BytesIO(n)); 
                if len(n)<len(raw) and im2.convert('RGBA').tobytes()==im.convert('RGBA').tobytes():
                    open(p,'wb').write(n); a+=len(n); ch+=1
                else: a+=len(raw)
            except Exception as e: a+=len(raw); print('skip',p,e)
print('%.1fMB -> %.1fMB (%d files rewritten)'%(b/1e6,a/1e6,ch))
