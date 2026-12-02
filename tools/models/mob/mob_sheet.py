# -*- coding: utf-8 -*-
"""箱の模型をゲームで撮った絵を 1 枚の一覧にする（12/02）。
  python -I tools/models/mob/mob_sheet.py <台本の名前> <出力.png> --prefix <名前>_ [--title 題] [--crop 0.5] [--cols 4]
run/shots/<台本>/shots/<台本>/<名前>_*.png を撮った順に並べ、真ん中を --crop の割合で切り抜き、上に日本語の札を付ける。
台本は mob_shots.py が書く（向きの名前 day_front・day_side・day_side2・day_back・day_head・night_front、技は <技>_<tick>）。
"""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[3]
FONT = 'C:/Windows/Fonts/meiryo.ttc'
LABEL = {'day_front': '昼', 'day_side': '横', 'day_side2': '横（反対）', 'day_back': '背', 'day_head': '頭', 'night_front': '夜'}

ap = argparse.ArgumentParser()
ap.add_argument('script')
ap.add_argument('out')
ap.add_argument('--crop', type=float, default=0.5)
ap.add_argument('--cols', type=int, default=4)
ap.add_argument('--w', type=int, default=350)
ap.add_argument('--prefix', default='')
ap.add_argument('--title', default='')
a = ap.parse_args()
d = ROOT / 'run/shots' / a.script / 'shots' / a.script
files = sorted(d.glob(a.prefix + '*.png'), key=lambda p: p.stat().st_mtime)
try:
    font = ImageFont.truetype(FONT, 15)
    tfont = ImageFont.truetype(FONT, 20)
except OSError:
    font = tfont = ImageFont.load_default()
tiles = []
for f in files:
    im = Image.open(f).convert('RGB')
    W, H = im.size
    cw, ch = int(W * a.crop), int(H * a.crop)
    im = im.crop(((W - cw) // 2, (H - ch) // 2, (W + cw) // 2, (H + ch) // 2))
    im = im.resize((a.w, int(a.w * ch / cw)), Image.LANCZOS)
    key = f.stem[len(a.prefix):]
    if key in LABEL:
        lab = LABEL[key]
    else:
        anim, _, t = key.rpartition('_')
        side = {'front': '前', 'side': '横'}
        if t.isdigit():
            lab = f'{anim} の途中（{int(t)} tick）'
        elif anim.startswith('form'):
            lab = f'形 {anim[4:]}（{side.get(t, t)}）'   # mob_shots.py の forms: の絵
        elif anim == 'statue':
            lab = f'像（{side.get(t, t)}）'
        else:
            lab = key
    tiles.append((lab, im))
LH, TH = 24, 36 if a.title else 0
th = tiles[0][1].height + LH
rows = (len(tiles) + a.cols - 1) // a.cols
sheet = Image.new('RGB', (a.cols * a.w, TH + rows * th), (30, 32, 38))
dr = ImageDraw.Draw(sheet)
if a.title:
    dr.text((10, 6), a.title, fill=(235, 235, 235), font=tfont)
for i, (n, im) in enumerate(tiles):
    x, y = (i % a.cols) * a.w, TH + (i // a.cols) * th
    dr.text((x + 6, y + 2), n, fill=(235, 196, 110), font=font)
    sheet.paste(im, (x, y + LH))
Path(a.out).parent.mkdir(parents=True, exist_ok=True)
sheet.save(a.out)
print(a.out, len(tiles))
