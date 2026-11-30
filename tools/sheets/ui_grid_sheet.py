# -*- coding: utf-8 -*-
# 撮った画面の絵を名前の順に格子へ並べる (UI の確かめ用)。
# python -I tools/sheets/ui_grid_sheet.py <撮った絵のフォルダ> <書き出す png> <列の数> <名前 ...>  (名前を省くとフォルダの png 全部)
import os
import sys

from PIL import Image, ImageDraw, ImageFont

src, out, cols = sys.argv[1], sys.argv[2], int(sys.argv[3])
names = sys.argv[4:] or sorted(f[:-4] for f in os.listdir(src) if f.endswith('.png'))
TW, TH, GAP, LH = 800, 450, 6, 26


def font(n):
    for f in ("C:/Windows/Fonts/meiryo.ttc", "C:/Windows/Fonts/YuGothM.ttc", "C:/Windows/Fonts/msgothic.ttc"):
        if os.path.exists(f):
            return ImageFont.truetype(f, n)
    return ImageFont.load_default()


rows = (len(names) + cols - 1) // cols
sheet = Image.new('RGB', (cols * (TW + GAP), rows * (TH + LH + GAP)), (22, 20, 18))
d = ImageDraw.Draw(sheet)
f = font(18)
for i, n in enumerate(names):
    x, y = (i % cols) * (TW + GAP), (i // cols) * (TH + LH + GAP)
    d.text((x + 6, y + 2), n, fill=(232, 184, 104), font=f)
    p = os.path.join(src, n + '.png')
    if os.path.exists(p):
        sheet.paste(Image.open(p).convert('RGB').resize((TW, TH), Image.LANCZOS), (x, y + LH))
os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
sheet.save(out)
print(out, sheet.size)
