# -*- coding: utf-8 -*-
"""峰の雛のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/pkfl_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
背と翼は峰の灰青で、羽の縁は暗い線、翼の板は付け根が濃く先が明るい 2 段。胸は白青に灰青の山形（雷のジグザグ）の横縞。
尾は灰青に白い帯 1 本。冠羽と棒は銅（先が明るい）。嘴と爪は骨の白で、嘴の先は暗い。目は暗い点に白い照り、眉の下。綿毛は白。
光るのは棒の先の玉だけ。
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

PALETTES = {
    1: dict(name='1 峰の灰青・白青の胸・銅の稲妻の冠・卵の殻・黄の玉',
            bk=[(40, 50, 66), (58, 70, 88), (78, 92, 112), (100, 116, 138), (126, 142, 164)],
            fe=[(52, 64, 82), (72, 86, 106), (96, 112, 134), (124, 140, 162), (156, 170, 190)],
            tl=[(40, 50, 66), (58, 70, 88), (78, 92, 112), (100, 116, 138), (126, 142, 164)],
            br=[(150, 164, 184), (176, 188, 204), (198, 208, 222), (218, 226, 236), (238, 242, 248)],
            cu=[(98, 48, 22), (136, 72, 34), (172, 100, 50), (206, 132, 70), (236, 172, 104)],
            bn=[(150, 140, 116), (190, 180, 154), (218, 210, 188), (236, 230, 212), (250, 246, 234)],
            dn=[(176, 184, 196), (204, 210, 220), (226, 230, 236), (242, 244, 248), (254, 254, 255)],
            eg=[(170, 160, 136), (200, 192, 168), (224, 218, 198), (240, 236, 220), (252, 250, 242)],
            lg=[(120, 92, 36), (150, 120, 50), (180, 146, 64), (204, 170, 82), (226, 194, 104)],
            ey=(18, 16, 20), shine=(240, 246, 255), tip=(46, 42, 40), band=(220, 226, 234), zig=(78, 92, 112),
            edge=(30, 38, 52), speck=(132, 104, 72), crack=(96, 80, 60),
            gl=[(255, 220, 90), (255, 250, 210)]),
}


def _rgba(col):
    return np.concatenate([col, np.full((len(col), 1), 255)], 1).astype(np.uint8)


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'bk'
        nm = p.name
        glow = np.zeros(k, bool)
        if mat == 'gl':
            c = p.V.mean(0)
            col = np.array(pal['gl'])[np.where(X[:, 1] > c[1] + 0.05, 1, 0)]
            return _rgba(col), np.ones(k, bool)
        ramp = pal[mat]
        bias = {'dn': 0.35, 'eg': 0.3, 'br': 0.25}.get(mat, 0.1)
        lv = SK.level(p, X, fi, len(ramp), bias, 1.0)
        lv = np.where(S.rim(d, 0.3), lv + 0.7, lv)
        col = np.array(ramp)[S.q(lv, len(ramp))]
        if mat in ('bk', 'fe', 'tl'):
            col[d < 0.09] = np.array(pal['edge'])  # 羽の縁は暗い線
        if mat == 'fe':
            # 風切羽: 付け根が濃く、先は明るい帯、芯に 1 本の軸
            c0 = p.V[np.argmin(p.V[:, 2])]
            far = np.linalg.norm(X - c0, axis=1)
            fl = far / max(far.max(), 1e-6)
            col[(fl < 0.3) & (d >= 0.09)] = np.array(ramp[1])
            col[(fl > 0.78) & (d >= 0.09)] = np.array(ramp[4])
            col[(d > 0.32) & (fl > 0.15) & (fl < 0.85)] = np.array(ramp[0])
        if mat == 'bk' and nm.startswith('covert'):
            col[(d > 0.3)] = np.array(ramp[1])
        if mat == 'tl':
            r = np.linalg.norm(X - p.V[0], axis=1)
            col[(np.abs(r - 2.2) < 0.24) & (d >= 0.09)] = np.array(pal['band'])
        if mat == 'br':
            # 胸の山形の横縞（雷のジグザグ）。縞は陰の側で 1 段濃い
            zz = X[:, 1] - np.abs(((X[:, 0] + 8) % 1.2) - 0.6) * 0.9
            for y0 in (5.0, 6.2, 7.4):
                m = np.abs(zz - y0) < 0.17
                col[m] = np.array(pal['zig'])
        if mat == 'dn':
            # 綿毛: ふわっとした明るい色、房の先はさらに白く、縁だけ灰
            col[d < 0.06] = np.array(ramp[1])
            if nm.startswith('tuft'):
                tipp = p.V[np.argmax(np.linalg.norm(p.V - p.V.mean(0), axis=1))]
                col[np.linalg.norm(X - tipp, axis=1) < 0.6] = np.array(ramp[4])
        if mat == 'eg':
            # 卵の殻: 茶の小さな斑点、ふちは割れ目の暗い線、殻の内側（下向き）は灰
            h = np.floor(X * 2.6).astype(int)
            hh = (h[:, 0] * 73856093 ^ h[:, 1] * 19349663 ^ h[:, 2] * 83492791) % 7
            col[(hh == 0) & (d > 0.15)] = np.array(pal['speck'])
            col[d < 0.1] = np.array(pal['crack'])
            if n[1] < -0.5:
                col[:] = np.array(ramp[0])
        if mat == 'cu':
            # 銅: 稜は明るく、谷は暗い。先は一番明るい
            col[d < 0.08] = np.array(ramp[0])
            col[(X[:, 2] > p.V[:, 2].max() - 0.6) | (X[:, 1] > p.V[:, 1].max() - 0.4)] = np.array(ramp[4])
        if nm == 'beak':
            tipz = p.V[:, 2].min()
            col[X[:, 2] < tipz + 0.5] = np.array(pal['tip'])
            col[d < 0.08] = np.array(ramp[0])
            col[(np.abs(X[:, 1] - (p.V[:, 1].max() - 0.15)) < 0.12) & (X[:, 2] > tipz + 0.6)] = np.array(ramp[4])  # 嘴の背の照り
        if nm.startswith('talon'):
            col[d < 0.08] = np.array(ramp[0])
        if nm == 'skull':
            c = p.V.mean(0)
            for s in (-1, 1):
                side = (X[:, 0] * s) > 0.5
                e = side & (np.hypot(X[:, 1] - (c[1] + 0.15), X[:, 2] - (c[2] - 0.85)) < 0.42)
                col[e] = np.array(pal['ey'])
                col[side & (np.hypot(X[:, 1] - (c[1] + 0.28), X[:, 2] - (c[2] - 0.98)) < 0.13)] = np.array(pal['shine'])
                col[side & (np.abs(X[:, 1] - (c[1] + 0.62)) < 0.1) & (X[:, 2] < c[2] - 0.2)] = np.array(pal['edge'])  # 眉の下の影
        return _rgba(col), glow
    return paint


def pal_sheet(out):
    import pkfl_gen as G
    tiles = []
    F = G.build()
    prepare(F)
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 3.0, (512, 512))
        row = [K.render(F, yaw, pit, (300, 260), 16.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-35, 15), (140, 20))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 290), (20, 22, 30, 255))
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/peak_fledgling_mesh_pal_1204.png'))
