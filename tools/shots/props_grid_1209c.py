# -*- coding: utf-8 -*-
"""ダンジョンの主 2 組目 14 種の寄りの絵を 1 枚に並べる (台本 tools/shots/dungeon_props_1209c.txt の後に流す)。

  python -I tools/shots/props_grid_1209c.py
出力: docs/review/dungeon_props_1209c.png (14 種、4 列) と docs/review/hermit_orb_1209.png (二枚貝の 4 方向)
"""
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
SHOTS = ROOT / 'run/shots/dungeon_props_1209c/shots/dungeon_props_1209c'
OUT = ROOT / 'docs/review'
CELL = 400
GAP = 6


def cell(name):
    im = Image.open(SHOTS / (name + '.png')).convert('RGB')
    # 1280x720 の中の形のまわりだけを切る (p* はカメラが 7 マス先、orb_* は 4 マス先)
    box = (430, 180, 850, 600) if name[0] == 'p' else (360, 120, 920, 680)
    im = im.crop(box).resize((CELL, CELL), Image.LANCZOS)
    label = name.split('_', 1)[1] if name[0] == 'p' and name[1:3].isdigit() else name
    d = ImageDraw.Draw(im)
    tw = d.textlength(label) if hasattr(d, 'textlength') else 6 * len(label)
    d.rectangle((0, 0, tw + 10, 16), fill=(0, 0, 0))
    d.text((5, 2), label, fill=(255, 255, 255))
    return im


def sheet(names, cols, path):
    rows = (len(names) + cols - 1) // cols
    out = Image.new('RGB', (cols * CELL + (cols - 1) * GAP, rows * CELL + (rows - 1) * GAP), (255, 255, 255))
    for i, n in enumerate(names):
        out.paste(cell(n), ((i % cols) * (CELL + GAP), (i // cols) * (CELL + GAP)))
    out.save(path, optimize=True)
    print(path.name, out.size)


def main():
    kinds = sorted(p.stem for p in SHOTS.glob('p[0-9][0-9]_*.png'))
    sheet(kinds, 4, OUT / 'dungeon_props_1209c.png')
    sheet(['p14_hermit_orb', 'orb_south', 'orb_north', 'orb_west'], 4, OUT / 'hermit_orb_1209.png')


if __name__ == '__main__':
    main()
