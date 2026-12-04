# -*- coding: utf-8 -*-
"""名のない形のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/nlsh_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
殻は古い骨の灰白で、黒い割れ線（縦に走って枝分かれ）と明るい縁。膜は深みの青黒で、下ほど暗い。
光る所は殻の中の核だけ（冷たい藤色、真ん中が白）。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402
import skinkit as S  # noqa: E402
SK = None


def prepare(parts):
    global SK
    SK = S.Skin(parts)


ROOT = Path(__file__).resolve().parents[3]
PICK = 1
TEX_STAGES = ('_s1', '_s2')  # 月の段の絵（描き手が段 2・3 で <名前>_s1/_s2.png を読む。今は段で肌を変えない）

PALETTES = {
    1: dict(name='1 骨の灰白・青黒の膜・藤色の核（12/05 skinkit）',
            sh=[(112, 108, 100), (150, 146, 136), (178, 174, 164), (204, 200, 190), (232, 230, 222)], crk=(30, 28, 32), stain=(126, 116, 104), inside=(46, 40, 54),
            cl=[(8, 10, 18), (12, 14, 26), (20, 24, 40), (30, 36, 58), (46, 54, 84)],
            co=[(190, 160, 255), (246, 238, 255)]),
}


def _rgba(col):
    return np.concatenate([col, np.full((len(col), 1), 255)], 1).astype(np.uint8)


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'sh'
        nm = p.name
        glow = np.zeros(k, bool)
        if mat == 'co':
            c = p.V.mean(0)
            r = np.linalg.norm(X - c, axis=1) / max(np.ptp(p.V[:, 1]) / 2, 1e-3)
            col = np.array(pal['co'])[np.where(r < 0.45, 1, 0)]
            return _rgba(col), np.ones(k, bool)
        ramp = pal[mat]
        lv = SK.level(p, X, fi, len(ramp), 0.1 if mat == 'sh' else 0.0, 1.0)
        lv = np.where(S.rim(d, 0.3), lv + 0.7, lv)
        col = np.array(ramp)[S.q(lv, len(ramp))]
        if mat == 'sh':
            col[d < 0.08] = np.array(ramp[4])
            if nm in ('cup', 'lid'):
                # 殻の内側（中を向く面）は暗い紫、外は古い骨の染み
                c = p.V.mean(0)
                ang = np.arctan2(X[:, 0], -X[:, 2])
                rr = np.hypot(X[:, 0], X[:, 2])
                for a0, y0 in ((-0.4, 7.0), (1.3, 8.6), (2.6, 6.8), (-2.2, 9.2)):  # 縦に走る割れ線（ジグザグ）
                    da = np.angle(np.exp(1j * (ang - a0 - 0.18 * np.sign(np.sin(X[:, 1] * 1.6)))))
                    col[(np.abs(da) * rr < 0.2) & (X[:, 1] > y0) & (X[:, 1] < 14.0)] = np.array(pal['crk'])
                h = np.floor(X * 1.6).astype(int)
                hh = (h[:, 0] * 73856093 ^ h[:, 1] * 19349663 ^ h[:, 2] * 83492791) % 14
                col[(hh == 0) & (d > 0.3)] = np.array(pal['stain'])
                radial = (X[:, [0, 2]] - c[[0, 2]])
                nr = n[0] * radial[:, 0] + n[2] * radial[:, 1]
                col[(nr < -0.3 * np.linalg.norm(radial, axis=1)) & (n[1] < 0.6)] = np.array(pal['inside'])
            if nm.startswith('crack'):
                col[:] = np.array(ramp[1])
                col[d < 0.15] = np.array(pal['crk'])
            if nm.startswith('tooth'):
                col[X[:, 1] < 12.2] = np.array(ramp[1])
        if mat == 'cl':
            col = np.array(ramp)[np.clip(S.q(lv, len(ramp)) - (X[:, 1] < 2.0).astype(int), 0, len(ramp) - 1)]
            col[(np.abs(((X[:, 0] - X[:, 2]) * 1.5) % 1.6 - 0.8) < 0.08)] = np.array(ramp[0])
        return _rgba(col), glow
    return paint


def pal_sheet(out):
    import nlsh_gen as G
    tiles = []
    F = G.build()
    prepare(F)
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (512, 512))
        row = [K.render(F, yaw, pit, (300, 280), 8.5, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-25, 12), (150, 15))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 310), (20, 22, 30, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        dr.text((i * 610 + 6, 4), nm, fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 610 + j * 300, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/nameless_shape_mesh_pal_1204.png'))
