# -*- coding: utf-8 -*-
"""砂這いのメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/dcrl_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め・後ろ）、段 0・2
甲羅は黒に近い玄武岩。縁（面の向きが変わる所）は月の砂の明るい線、上を向く面に砂の吹きだまりの斜めの帯。
甲羅の背に前後 2 本・横 3 本の継ぎ目の溝が淡い青白に光る（光る所はここだけ）。刃と牙は骨の白、複眼と腹は暗い。
形の段（G.STAGE）: 歪み = 暗く・光る割れ目が増える。崩れ = さらに暗く・割れ目が全面に（meshstage）。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402
import meshstage  # noqa: E402
from abfl_paint import _lv  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
PICK = 1

_C = {'dk': [(5, 6, 10), (14, 16, 22)], 'mo': [(40, 18, 30), (60, 30, 44)],
      'bn': [(156, 152, 144), (190, 187, 179), (218, 216, 208), (242, 240, 234)]}

PALETTES = {
    1: dict(_C, name='1 黒い玄武岩・月の砂・青白い継ぎ目',
            sh=[(18, 20, 26), (28, 32, 40), (42, 48, 60), (58, 66, 82)],
            sd=[(126, 122, 112), (162, 158, 146), (198, 194, 182)], gl=(169, 196, 255)),
    2: dict(_C, name='2 赤茶の甲羅・白い砂・金の継ぎ目',
            sh=[(40, 20, 16), (60, 30, 22), (82, 44, 32), (106, 60, 44)],
            sd=[(170, 162, 146), (204, 196, 180), (232, 226, 212)], gl=(255, 210, 110)),
    3: dict(_C, name='3 灰青の甲羅・灰の砂・紫の継ぎ目',
            sh=[(44, 52, 62), (60, 70, 84), (78, 90, 108), (98, 112, 132)],
            sd=[(110, 110, 112), (144, 144, 146), (178, 178, 180)], gl=(196, 150, 255)),
}


def _base(pal):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'sh'
        nm = p.name
        glow = np.zeros(k, bool)
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat == 'bn':
            col[d < 0.15] = np.array(ramp[3])
        if mat == 'sh':
            col[d < 0.13] = np.array(pal['sd'][0])  # 縁の砂の線
            if n[1] > 0.55:  # 上を向く面の砂の吹きだまり
                band = np.abs(((X[:, 0] * 0.6 + X[:, 2] * 0.4) % 6.0) - 3.0) < 0.9
                col[band] = np.array(pal['sd'][1 if n[1] < 0.85 else 2])
            if nm in ('cara', 'keel') or nm.startswith('plate'):
                seam = (np.abs(np.abs(X[:, 0]) - 1.6) < 0.22) | ((np.abs(((X[:, 2] + 4.0) % 2.8) - 1.4) < 0.18) & (np.abs(X[:, 0]) < 4.2))
                seam &= (X[:, 1] > 3.6)
                col[seam] = np.array(pal['gl'])
                glow |= seam
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


_staged = meshstage.staged(_base, 'gl', skip=('dk', 'mo'))


def painter_for(pal, stage=None):
    import dcrl_gen as G
    st = G.STAGE if stage is None else stage
    return _staged(pal, st)


def pal_sheet(out):
    import dcrl_gen as G
    sheet = Image.new('RGBA', (660 * 3, 30 + 280 * 2), (20, 22, 30, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for r, st in enumerate((0, 2)):
        F = G.build(None, st)
        for i, (key, pal) in enumerate(PALETTES.items()):
            atlas, glow, uvs = K.bake(F, painter_for(pal, st), 2.0, (512, 512))
            for j, (yaw, pit) in enumerate(((-35, -30), (150, -30))):
                sheet.paste(K.render(F, yaw, pit, (330, 280), 8.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)), (i * 660 + j * 330, 30 + r * 280))
            if r == 0:
                dr.text((i * 660 + 6, 4), pal['name'], fill=(230, 230, 230), font=font)
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/dust_crawler_mesh_pal_1204.png'))
