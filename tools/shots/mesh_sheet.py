# -*- coding: utf-8 -*-
"""実機の撮影を 1 枚の一覧にまとめる（敵のメッシュ作り直しの報告用、12/04）。

  python -I tools/shots/mesh_sheet.py <出力.png> <撮影フォルダ> <名前の頭> [--ref <参照.png>] [--cols 5]
撮影フォルダの <名前の頭>*.png を撮った順（shots.log の順、無ければ名前順）に 300×? の縮小で並べ、最後の行に参照の絵を置く。
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image


def main(argv):
    out, folder, prefix = Path(argv[0]), Path(argv[1]), argv[2]
    ref = argv[argv.index('--ref') + 1] if '--ref' in argv else None
    cols = int(argv[argv.index('--cols') + 1]) if '--cols' in argv else 5
    files = sorted(folder.glob(prefix + '*.png'), key=lambda p: p.stat().st_mtime)
    if not files:
        raise SystemExit('no shots: %s/%s*.png' % (folder, prefix))
    tw = 300
    ims = []
    for f in files:
        im = Image.open(f).convert('RGB')
        th = round(im.height * tw / im.width)
        ims.append(im.resize((tw, th), Image.LANCZOS))
    th = ims[0].height
    rows = (len(ims) + cols - 1) // cols
    refim = None
    if ref:
        refim = Image.open(ref).convert('RGB')
        refim = refim.resize((cols * tw, round(refim.height * cols * tw / refim.width)), Image.LANCZOS)
        if refim.height > 2 * th:
            refim = refim.resize((round(refim.width * 2 * th / refim.height), 2 * th), Image.LANCZOS)
    H = rows * th + (refim.height if refim else 0)
    sheet = Image.new('RGB', (cols * tw, H), (20, 22, 30))
    for i, im in enumerate(ims):
        sheet.paste(im, ((i % cols) * tw, (i // cols) * th))
    if refim:
        sheet.paste(refim, (0, rows * th))
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    print(out, len(ims), 'shots')


if __name__ == '__main__':
    main(sys.argv[1:])
