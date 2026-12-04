# -*- coding: utf-8 -*-
"""始祖のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。
  python -I tools/models/mob/fndr_paint.py pal [<出力.png>]     # 配色 3 案の一覧
雲は灰白で、下を向く面は青灰の影、雲の塊の縁は明るい白。衣と頭巾に横に流れる霧の筋（薄い灰）。
黒いレースは黒地に網目（細かい菱の格子の明るい灰）と縁の波。面は黒に白く描いた目（細い横長の目と下へ垂れる涙の線。光らない）。
真鍮は縁が暗い。竿は黒に節の明るい線。光るのは竿の鐘の舌と口の内だけ。
段の絵 _s1・_s2（TEX_STAGES）は暗くして青へ寄せた写し（光る画素はそのまま。founder_final.py の式と同じ）。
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
TEX_STAGES = ('_s1', '_s2')
STAGE_TINT = {1: (0.82, (0.94, 0.96, 1.04)), 2: (0.62, (0.9, 0.9, 1.08))}

PALETTES = {
    1: dict(name='1 灰白の雲・黒いレース・真鍮の鐘・白金の光',
            cl=[(150, 156, 170), (186, 190, 200), (214, 216, 222), (236, 238, 242)], mist=(198, 202, 212),
            lc=[(10, 10, 14), (18, 18, 24), (28, 28, 34), (40, 40, 48)], net=(92, 92, 104),
            br=[(110, 80, 34), (160, 120, 54), (200, 162, 82), (232, 204, 124)],
            pl=[(14, 12, 14), (24, 22, 24), (36, 32, 34), (50, 46, 48)], dk=[(4, 4, 6), (10, 10, 14)], eye=(240, 240, 244),
            gl=(255, 236, 180), gl2=(255, 252, 236)),
    2: dict(name='2 白い雲・紺のレース・銀の鐘・青白い光',
            cl=[(170, 176, 190), (204, 208, 218), (228, 230, 236), (248, 248, 252)], mist=(214, 218, 228),
            lc=[(10, 14, 30), (16, 22, 44), (24, 32, 60), (34, 44, 78)], net=(90, 104, 150),
            br=[(96, 100, 110), (140, 146, 156), (184, 188, 198), (220, 224, 232)],
            pl=[(14, 14, 20), (24, 24, 32), (36, 36, 46), (50, 50, 62)], dk=[(4, 4, 10), (10, 10, 20)], eye=(240, 244, 255),
            gl=(190, 220, 255), gl2=(240, 248, 255)),
    3: dict(name='3 夕暮れの雲・黒いレース・赤金の鐘・桃の光',
            cl=[(150, 128, 140), (186, 162, 170), (214, 194, 198), (236, 222, 222)], mist=(204, 186, 192),
            lc=[(12, 8, 12), (22, 14, 20), (34, 22, 30), (48, 32, 42)], net=(110, 80, 96),
            br=[(120, 60, 34), (170, 96, 54), (210, 136, 82), (238, 180, 124)],
            pl=[(14, 12, 14), (24, 22, 24), (36, 32, 34), (50, 46, 48)], dk=[(4, 4, 6), (10, 10, 14)], eye=(250, 240, 240),
            gl=(255, 190, 200), gl2=(255, 236, 240)),
}


def _base(pal):
    def paint(p, X, n, d, fi):
        k = len(X)
        nm = p.name
        mat = p.mat if p.mat in pal else 'cl'
        ramp = pal[mat]
        if mat == 'gl':
            col = np.tile(np.array(pal['gl']), (k, 1))
            col[d > 0.25] = np.array(pal['gl2'])
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), np.ones(k, bool)
        if mat == 'dk':
            col = np.tile(np.array(ramp[0]), (k, 1))
            if nm == 'mask' and n[2] < -0.3:
                for s in (-1, 1):  # 細い横長の白い目と涙の線
                    ex, ey = X[:, 0] - s * 0.95, X[:, 1] - 33.0
                    eye = (np.abs(ey + 0.12 * ex * ex) < 0.2) & (np.abs(ex) < 0.75)
                    tear = (np.abs(X[:, 0] - s * 1.2) < 0.12) & (X[:, 1] < 32.8) & (X[:, 1] > 31.0)
                    col[eye | tear] = np.array(pal['eye'])
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), np.zeros(k, bool)
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat == 'cl':
            col[(np.abs(((X[:, 1] + 0.3 * np.sin(X[:, 0] * 0.9 + X[:, 2] * 0.7)) % 2.6) - 1.3) < 0.16) & (n[1] > -0.4)] = np.array(pal['mist'])  # 霧の筋
            if nm.startswith(('hem', 'cloud', 'cuff')):
                col[d < 0.2] = np.array(ramp[3])
        if mat == 'lc':
            u = (X[:, 0] + X[:, 1]) * 0.8
            w = (X[:, 1] - X[:, 0] - X[:, 2] * 0.5) * 0.8
            net = (np.abs(u % 1.0 - 0.5) < 0.06) | (np.abs(w % 1.0 - 0.5) < 0.06)
            col[net & (d > 0.15)] = np.array(pal['net'])
            col[d < 0.1] = np.array(pal['net'])
        if mat == 'br':
            col[d < 0.1] = np.array(ramp[0])
        if mat == 'pl':
            col[(X[:, 1] % 4.0) < 0.35] = np.array(ramp[3])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), np.zeros(k, bool)
    return paint


def painter_for(pal, stage=None):
    inner = _base(pal)
    st = 0 if stage is None else int(stage)
    if st == 0:
        return inner
    mul, tint = STAGE_TINT[st]

    def paint(p, X, n, d, fi):
        rgba, glow = inner(p, X, n, d, fi)
        rgba = rgba.copy()
        dark = np.clip(rgba[:, :3].astype(float) * mul * np.array(tint), 0, 255).astype(np.uint8)
        rgba[~glow, :3] = dark[~glow]
        return rgba, glow
    return paint


def pal_sheet(out):
    import fndr_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (300, 420), 6.2, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((35, 8), (215, 10))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 450), (20, 22, 30, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for i, (nm, row) in enumerate(tiles):
        dr.text((i * 610 + 6, 4), nm, fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 610 + j * 300, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/founder_mesh_pal_1204.png'))
