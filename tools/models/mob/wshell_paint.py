# -*- coding: utf-8 -*-
"""白い貝の番のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/wshell_paint.py pal [<出力.png>]     # 配色 3 案の一覧（形 1・形 3）
殻は高さで帯（成長線）が入り、螺旋の稜は一段明るい。殻口の奥は黒、唇は真珠の明るさ。身は珊瑚色、目は光る。
段 2 は殻の帯の一本が光り、段 3 は割れた渦の切り口とはさみの欠け口が光る。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402
from abfl_paint import _lv  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
PICK = 1

PALETTES = {
    1: {'name': '1 真珠の白・珊瑚の身・淡い金の光',
        'sh': [(150, 140, 132), (192, 184, 174), (222, 216, 206), (244, 240, 232)],
        'ro': [(132, 62, 60), (176, 88, 80), (212, 120, 104), (236, 160, 138)],
        'dk': [(16, 10, 14), (32, 22, 26)],
        'gl': [(255, 214, 120), (255, 236, 176), (255, 250, 226)]},
    2: {'name': '2 骨の黄白・紫の身・青白い光',
        'sh': [(140, 128, 100), (180, 168, 136), (212, 202, 170), (236, 228, 200)],
        'ro': [(70, 46, 88), (100, 68, 122), (136, 96, 158), (172, 132, 192)],
        'dk': [(8, 6, 12), (20, 14, 26)],
        'gl': [(150, 220, 255), (200, 240, 255), (240, 252, 255)]},
    3: {'name': '3 灰青の白・橙の身・碧の光',
        'sh': [(116, 128, 140), (156, 170, 182), (194, 206, 214), (226, 234, 240)],
        'ro': [(150, 80, 36), (190, 112, 52), (222, 148, 76), (244, 184, 112)],
        'dk': [(6, 10, 14), (16, 22, 28)],
        'gl': [(90, 240, 200), (170, 250, 226), (230, 255, 248)]},
}


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        import wshell_gen as G
        st = stage or G.STAGE or 1
        k = len(X)
        mat = p.mat if p.mat in pal else 'sh'
        ramp = pal[mat]
        glow = np.zeros(k, bool)
        g = np.array(pal['gl'])
        if mat == 'gl':
            col = g[np.where(d < 0.2, 1, 2)]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        if mat == 'dk':
            col = np.array(ramp)[np.where(d < 0.3, 1, 0)]
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        lv = np.full(k, _lv(n, len(ramp), -0.08 * (st - 1)))
        hot = np.zeros(k, bool)
        nm = p.name
        if mat == 'sh':
            if nm in ('whorl', 'apex'):
                band = (X[:, 1] % 1.8) < 0.3  # 成長線
                lv = np.where(band, lv - 1, lv)
                lv = np.where(d < 0.25, lv + 1, lv)  # 角が光る
                if st >= 2:
                    hot = hot | ((np.abs(X[:, 1] - 9.0) < 0.22))  # 光る帯一本
                if st >= 3:  # 割れ口: 縁だけ光り、中は暗い空洞
                    cut = ((nm == 'whorl') & (n[1] > 0.7) & (X[:, 1] > 10)) | ((nm == 'apex') & (n[1] < -0.7))
                    rim = cut & (d < 0.45)  # 割れ口の縁（鋭い角からの距離）
                    hot = hot | rim
                    lv = np.where(cut & ~rim, -1, lv)
            if nm.startswith(('ridge', 'lip')):
                lv = lv + 1
            if nm.startswith('spike'):
                a, b = p.V[0], p.V[-1]
                ab = b - a
                t = np.clip(((X - a) @ ab) / max(1e-6, ab @ ab), 0, 1)
                lv = np.where(t > 0.6, lv + 1, lv)
            if '_f' in nm or nm.endswith('_hand'):  # はさみ: 先へ明るく、縁は暗く
                lv = np.where(d < 0.2, lv - 1, lv)
                if st >= 3 and nm in ('claw_r_f0', 'claw_r_ff'):
                    hot = hot | (d < 0.15) & (n[1] < -0.5) if nm == 'claw_r_ff' else hot | (d < 0.15) & (n[1] > 0.5)
        if mat == 'ro':
            if nm == 'foot':
                fold = (np.abs(X[:, 0]) % 1.4) < 0.25  # 足の縦の襞
                lv = np.where(fold & (n[1] < 0.5), lv - 1, lv)
            if nm.endswith('_arm'):
                a = p.V[0]
                ring = (np.linalg.norm(X - a, axis=1) % 1.6) < 0.3  # 節
                lv = np.where(ring, lv - 1, lv)
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        col[lv < 0] = np.array(pal['dk'][0])
        col[hot] = g[0]
        glow = glow | hot
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import wshell_gen as G
    tiles = []
    for key, pal in PALETTES.items():
        row = []
        for st in (1, 3):
            F = G.build(None, st)
            atlas, glow, uvs = K.bake(F, painter_for(pal, st), 4.0, (1024, 1024))
            row.append(K.render(F, -30, 20, (360, 400), 7.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)))
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * 3, 430), (20, 22, 30, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        dr.text((i * 730 + 6, 4), nm + '（形 1・形 3）', fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 730 + j * 360, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/abyss_white_shell_keeper_mesh_pal_1204.png'))
