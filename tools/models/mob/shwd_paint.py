# -*- coding: utf-8 -*-
"""潮の番人のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/shwd_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
巻貝の兜は生成りに橙の帯（螺旋に沿う段）。兜の前に暗い覗きの横の切れ目と、中に小さな淡い目が 2 つ。
帆立の板と二枚貝は放射の筋（暗い溝）。藤壺は灰白で頂に暗い穴。肌は水死の灰青、腰布は暗い青緑で裾に明るい線。
珊瑚は紅で先が淡い。光る所は潮の輪の真珠だけ。
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402
from abfl_paint import _lv  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
PICK = 1
ATLAS = (1024, 1024)

PALETTES = {
    1: dict(name='1 藤壺の灰白・生成りの貝・灰青の肌・紅の珊瑚',
            ar=[(108, 112, 112), (140, 144, 142), (170, 172, 168), (200, 200, 194)],
            cn=[(176, 160, 132), (204, 190, 160), (226, 214, 188), (242, 234, 214)],
            bc=[(120, 122, 118), (156, 158, 150), (186, 186, 178), (214, 212, 204)],
            sk=[(70, 86, 96), (92, 110, 120), (116, 134, 142), (142, 158, 164)],
            cl=[(18, 48, 52), (26, 64, 68), (36, 82, 86), (60, 118, 116)],
            co=[(120, 26, 36), (160, 38, 46), (196, 58, 60), (232, 110, 100)],
            # 銛（12/22）: 流木・縄・錆びた鉄
            wd=[(58, 42, 32), (82, 60, 44), (108, 82, 60), (138, 110, 82)],
            rp=[(112, 98, 76), (146, 130, 102), (176, 160, 130), (204, 190, 160)],
            fe=[(50, 46, 46), (74, 66, 62), (104, 90, 80), (140, 118, 98)],
            band=(204, 112, 56), dark=(22, 26, 30), eye=(210, 236, 230), gl=(220, 250, 255)),
    2: dict(name='2 黒い岩の鎧・砂の貝・緑の肌・橙の珊瑚',
            ar=[(44, 46, 50), (62, 64, 70), (84, 86, 92), (110, 112, 118)],
            cn=[(170, 146, 104), (196, 172, 128), (218, 196, 152), (236, 220, 184)],
            bc=[(96, 98, 92), (128, 130, 122), (158, 158, 150), (190, 188, 180)],
            sk=[(56, 84, 64), (74, 106, 82), (96, 128, 102), (124, 154, 126)],
            cl=[(40, 34, 60), (54, 46, 80), (70, 60, 102), (104, 92, 140)],
            co=[(170, 70, 24), (206, 98, 34), (232, 132, 52), (250, 176, 96)],
            band=(150, 60, 40), dark=(14, 14, 18), eye=(250, 220, 140), gl=(255, 236, 170)),
    3: dict(name='3 白い鎧・桃の貝・紫の肌・青い珊瑚',
            ar=[(170, 172, 178), (196, 198, 204), (218, 220, 226), (238, 240, 244)],
            cn=[(196, 150, 150), (220, 176, 172), (236, 200, 194), (248, 224, 218)],
            bc=[(140, 140, 150), (170, 170, 180), (196, 196, 206), (222, 222, 230)],
            sk=[(84, 70, 104), (106, 90, 128), (130, 112, 152), (156, 138, 176)],
            cl=[(30, 36, 70), (42, 50, 94), (56, 66, 120), (90, 104, 160)],
            co=[(30, 80, 150), (44, 108, 186), (70, 140, 214), (130, 190, 240)],
            band=(150, 90, 130), dark=(20, 18, 30), eye=(240, 220, 255), gl=(240, 230, 255)),
}


def painter_for(pal, stage=None):
    import shwd_gen as G

    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'sk'
        nm = p.name
        glow = np.zeros(k, bool)
        if mat == 'gl':
            return np.concatenate([np.tile(np.array(pal['gl']), (k, 1)), np.full((k, 1), 255)], 1).astype(np.uint8), np.ones(k, bool)
        ramp = pal[mat]
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat in ('ar', 'bc', 'cn'):
            col[d < 0.08] = np.array(ramp[3])
        if nm in ('helm', 'whorl'):     # 螺旋の橙の帯
            a = np.degrees(np.arctan2(X[:, 0], X[:, 2]))
            w = (X[:, 1] * 0.62 + a / 90.0) % 2.0
            col[w < 0.42] = np.array(pal['band'])
        if nm == 'helm' and n[2] > 0.25:   # 前の暗い覗きと小さな目
            slit = (np.abs(X[:, 1] - 37.0) < 0.75) & (np.abs(X[:, 0]) < 3.2)
            col[slit] = np.array(pal['dark'])
            for s in (1, -1):
                col[np.hypot(X[:, 0] - s * 1.3, (X[:, 1] - 37.0) * 1.4) < 0.42] = np.array(pal['eye'])
        if nm == 'scallop' and abs(n[2]) > 0.4:   # 放射の溝
            a = np.degrees(np.arctan2(X[:, 0], X[:, 1] - (27.0 - 4.2 * 1.15)))
            col[np.abs((a + 200.0) % 15.5 - 7.75) < 1.1] = np.array(ramp[0])
        if nm.startswith('clam_l') and n[1] > 0.3:
            a = np.degrees(np.arctan2(X[:, 2], X[:, 0] - 6.0))
            col[np.abs((a + 200.0) % 18.0 - 9.0) < 1.4] = np.array(ramp[0])
        if nm.startswith('rshell') and abs(n[2]) > 0.4:
            c = np.array(G.RING_C)
            a = np.degrees(np.arctan2(X[:, 0] - X[:, 0].mean(), X[:, 1] - X[:, 1].mean()))
            col[np.abs((a + 200.0) % 40.0 - 20.0) < 3.0] = np.array(ramp[0])
        if mat == 'bc' and (nm.startswith('barn') or nm == 'shoulder_r') and d.max() > 0:
            pass
        if nm.startswith('barn') and n[1] > 0.6:     # 藤壺の頂の穴
            col[:] = np.array(pal['dark'])
        if mat == 'co':      # 珊瑚の先は淡い
            col[X[:, 1] > X[:, 1].min() + 0.75 * (X[:, 1].max() - X[:, 1].min())] = np.array(ramp[3])
            if nm.startswith('finger'):
                col[X[:, 1] < X[:, 1].min() + 0.35 * (X[:, 1].max() - X[:, 1].min())] = np.array(ramp[3])
        if nm.startswith('hp_'):     # 銛: 長い軸に沿う位置 v と、横 u で段をつける
            import shwd_harpoon_1222 as H
            L = H.local(X)
            u, v, w = L[:, 0], L[:, 1], L[:, 2]
            if mat == 'wd':          # 木目の筋と節
                col[(np.abs((v + 1.6 * u) % 4.6 - 2.3) < 0.24)] = np.array(ramp[0])
            if mat == 'rp' and nm != 'hp_cord':   # 斜めに巻いた縄
                col[((v + 0.5 * u) % 0.9) < 0.3] = np.array(ramp[0])
            if mat == 'fe':          # 錆の縁
                col[d < 0.14] = np.array(ramp[3])
            if nm == 'hp_butt':      # 巻貝の橙の帯（兜と同じ）
                col[((v * 0.62 + np.degrees(np.arctan2(u, w)) / 90.0) % 2.0) < 0.5] = np.array(pal['band'])
            if nm == 'hp_blade':     # 刃の縁は明るく、峰の溝は暗い
                col[np.abs(u) > 0.62 * np.abs(u).max() * np.clip((36.4 - v) / 12.8, 0.2, 1.0)] = np.array(ramp[3])
                col[(np.abs(u) < 0.32) & (v < 30.5)] = np.array(ramp[0])
        if mat == 'cl' and nm.startswith('cloth'):
            yb = X[:, 1].min()
            col[X[:, 1] < yb + 0.7] = np.array(ramp[3])
        if nm == 'belt':
            col[np.abs(X[:, 1] - 20.2) < 0.3] = np.array(pal['bc'][0])
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import shwd_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (300, 400), 6.4, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((150, 8), (-30, 10))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 430), (20, 22, 30, 255))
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
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/shore_warden_mesh_pal_1204.png'))
