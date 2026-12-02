# -*- coding: utf-8 -*-
"""手順 1 のラフの下見（docs/review/mob_rebuild/phase1/*.png）を、組の順に 2 列で並べた一覧にする（12/02）。
  python -I tools/models/mob/phase1_contact.py <出力の頭（例 docs/review/mob_rebuild/phase1_all）> [--per 30] [--w 1000] [--prefix npc_]
組の順は phase1_groups.txt、そこに無い絵（変種・燃えた姿など）は最後に置く。出力は <頭>_1.png, _2.png ...
"""
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
args = sys.argv[1:]
per, w = 30, 1000
if '--per' in args:
    i = args.index('--per'); per = int(args[i + 1]); del args[i:i + 2]
if '--w' in args:
    i = args.index('--w'); w = int(args[i + 1]); del args[i:i + 2]
pre = ''
if '--prefix' in args:
    i = args.index('--prefix'); pre = args[i + 1]; del args[i:i + 2]
head = args[0]
d = ROOT / 'docs/review/mob_rebuild/phase1'
order = []
for ln in (ROOT / 'docs/review/mob_rebuild/phase1_groups.txt').read_text(encoding='utf-8').splitlines():
    order += ln.split()[1:]
files = {p.stem: p for p in d.glob(pre + '*.png') if not p.stem.endswith('_group')}
names = [n for n in order if n in files]
for n in sorted(files):
    if n not in names:
        names.append(n)
for k in range(0, len(names), per):
    chunk = names[k:k + per]
    ims = []
    for n in chunk:
        im = Image.open(files[n]).convert('RGB')
        ims.append(im.resize((w, max(1, round(im.height * w / im.width))), Image.LANCZOS))
    cols = [ims[0::2], ims[1::2]]
    H = max(sum(i.height + 6 for i in c) for c in cols)
    sheet = Image.new('RGB', (w * 2 + 6, H), (30, 32, 38))
    for ci, c in enumerate(cols):
        y = 0
        for im in c:
            sheet.paste(im, (ci * (w + 6), y)); y += im.height + 6
    out = f'{head}_{k // per + 1}.png'
    sheet.save(out)
    print(out, sheet.size, len(chunk))
