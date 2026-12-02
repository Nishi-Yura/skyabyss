# -*- coding: utf-8 -*-
"""手順 1 の下見の絵（docs/review/mob_rebuild/phase1/<名前>.png）を縦に並べて 1 枚にする（12/02）。
  python -I tools/models/mob/phase1_sheet.py <出力.png> <名前> [名前 ...] [--width 1600]
"""
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
args = sys.argv[1:]
width = 1600
if '--width' in args:
    i = args.index('--width'); width = int(args[i + 1]); del args[i:i + 2]
out, names = args[0], args[1:]
ims = []
for n in names:
    p = ROOT / f'docs/review/mob_rebuild/phase1/{n}.png'
    if not p.exists():
        print('無い:', n); continue
    im = Image.open(p).convert('RGBA')
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    ims.append(im)
H = sum(im.height for im in ims) + 4 * len(ims)
sheet = Image.new('RGBA', (max(im.width for im in ims), H), (30, 32, 38, 255))
y = 0
for im in ims:
    sheet.alpha_composite(im, (0, y)); y += im.height + 4
sheet.convert('RGB').save(out)
print(out, sheet.size)
