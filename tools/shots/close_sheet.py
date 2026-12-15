# -*- coding: utf-8 -*-
"""Close-up sheet of one heart: python -I tools/shots/close_sheet.py <shotsName> <out.png>  (3 stages x front/quarter/back)."""
import glob
import os
import sys
from PIL import Image
S = 400
names = ['p%d_%s' % (s, v) for s in (1, 2, 3) for v in ('front', 'quarter', 'back')]
# several scripts can share one shotsName: take the newest folder that holds this sheet's shots
ok = [p for p in glob.glob('run/shots/%s/shots/*/' % sys.argv[1]) if all(os.path.exists(p + nm + '.png') for nm in names)]
if not ok:
    sys.exit('no folder with all 9 close shots under run/shots/%s/shots/' % sys.argv[1])
d = max(ok, key=lambda p: max(os.path.getmtime(p + nm + '.png') for nm in names))
sh = Image.new('RGB', (S * 3, S * 3))
for i, nm in enumerate(names):
    im = Image.open(d + nm + '.png').convert('RGB')
    w, h = im.size
    sh.paste(im.crop(((w - h) // 2, 0, (w + h) // 2, h)).resize((S, S), Image.LANCZOS), ((i % 3) * S, (i // 3) * S))
sh.save(sys.argv[2])
