# -*- coding: utf-8 -*-
"""Re-encode ogg (PyAV libvorbis) at a lower bitrate. Replaces only if smaller and length equal.
usage: ogg_reencode.py <kbps> <min_src_kbps> <dir>..."""
import sys,os,av,numpy as np,soundfile as sf
kb=int(sys.argv[1]); mn=float(sys.argv[2]); b=a=0
for root in sys.argv[3:]:
    for d,_,fs in os.walk(root):
        for f in sorted(fs):
            if not f.endswith('.ogg') or f.endswith('.tmp.ogg'): continue
            p=os.path.abspath(os.path.join(d,f)); sz=os.path.getsize(p); b+=sz; a+=sz
            data,r=sf.read(p,always_2d=True,dtype='float32'); dur=len(data)/r
            if sz*8/dur/1000<mn: continue
            lay='mono' if data.shape[1]==1 else 'stereo'; t=p[:-4]+'.tmp.ogg'
            oc=av.open(t,'w'); st=oc.add_stream('libvorbis',rate=r); st.bit_rate=kb*1000; st.layout=lay
            for i in range(0,len(data),1024):
                fr=av.AudioFrame.from_ndarray(np.ascontiguousarray(data[i:i+1024].T),format='fltp',layout=lay); fr.sample_rate=r; fr.pts=i
                for pk in st.encode(fr): oc.mux(pk)
            for pk in st.encode(None): oc.mux(pk)
            oc.close(); n=os.path.getsize(t); d2,_=sf.read(t,always_2d=True)
            if n<sz and abs(len(d2)-len(data))<r*0.05: os.replace(t,p); a+=n-sz
            else: os.remove(t); print('kept',p)
print('%.1fMB -> %.1fMB'%(b/1e6,a/1e6))
