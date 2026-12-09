# -*- coding: utf-8 -*-
"""雷翼の心臓のメッシュの絵（12/06）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/sth_paint.py pal [<出力.png>] [<段>]   # 配色の案の一覧
色は 12 の 5.3: 灰青の翼、白い腕の骨、嵐の灰の肉、白銀と銅の大動脈、稲妻の核。
光は 1 系統: 段 1・2 は稲妻の青白（核・肉の稲妻の筋）、段 3 は稲妻の白金（核・筋・羽の形の稲妻・輪）。
羽は 1 枚ずつ名前で揺らぎを決める（段が変わって動いても同じ羽は同じ絵）。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
L = K._unit([-0.45, 0.8, -0.55])
PICK = 1
STAGE = 1

GL = {st: [(70, 128, 236), (150, 206, 255), (246, 252, 255)] for st in (1, 2)}   # 稲妻の青白（12/06 段 3 の黄はただの塗りに見えた）
GL[3] = [(30, 90, 230), (80, 170, 255), (225, 248, 255)]   # 段 3 は濃い青（12/07 白ばかりは骨と同じ色に見えた）


PALETTES = {
    1: {'name': '1 灰青の羽・白い骨・銅と白銀（12 の 5.3）',
        'fe': [(38, 46, 64), (60, 74, 98), (94, 110, 136), (140, 156, 182), (198, 210, 226)],
        'fl': [(42, 46, 66), (66, 74, 100), (100, 110, 140), (146, 156, 186)],
        'bo': [(132, 128, 120), (186, 182, 170), (232, 228, 216)],
        'cu': [(86, 40, 22), (138, 72, 34), (190, 114, 56), (232, 164, 94)],
        'ag': [(84, 92, 106), (136, 146, 160), (192, 200, 212), (240, 244, 248)],
        'pu': [(12, 12, 22)]},
    2: {'name': '2 暗い鋼の羽・骨・赤銅',
        'fe': [(30, 34, 44), (50, 56, 70), (80, 88, 104), (122, 130, 148), (176, 184, 198)],
        'fl': [(48, 40, 56), (76, 64, 86), (112, 98, 124), (160, 146, 172)],
        'bo': [(132, 128, 120), (186, 182, 170), (232, 228, 216)],
        'cu': [(96, 34, 22), (150, 60, 36), (202, 98, 60), (240, 148, 100)],
        'ag': [(84, 92, 106), (136, 146, 160), (192, 200, 212), (240, 244, 248)],
        'pu': [(12, 12, 22)]},
}


def _lv(n, steps, bias=0.0):
    lum = 0.36 + 0.54 * np.maximum(0.0, n @ L) + 0.10 * n[:, 1] + bias
    return np.clip(np.round(lum * (steps - 1)), 0, steps - 1).astype(int)


def _hash(a):
    x = np.sin(a * 12.9898) * 43758.5453
    return x - np.floor(x)


def _axes(p):
    """部品の主軸（長さ）と 2 番目の軸（幅）。羽の根（細い端）が 0、先が 1。動かしても同じ値。"""
    V = p.V
    c = V.mean(0)
    w, e = np.linalg.eigh(np.cov((V - c).T))
    ax, ax2 = e[:, -1], e[:, -2]
    pv = (V - c) @ ax
    # 羽の先は尖る（頂点 1 つ）: 先の側は頂点が少ない
    if (pv > np.median(pv)).sum() > (pv < np.median(pv)).sum():
        ax, pv = -ax, -pv
    # 先の向きを正に（尖った先 = 最も遠い 1 点の側）
    if abs(pv.max()) < abs(pv.min()):
        ax, pv = -ax, -pv
    wv = (V - c) @ ax2
    return c, ax, ax2, pv.min(), pv.max(), np.abs(wv).max()


def painter_for(pal, stage=None):
    stage = stage or STAGE
    gl = np.array(GL.get(stage, GL[1]))

    def paint(p, X, n, d, fi):
        k = len(X)
        n = np.asarray(n, float).reshape(-1, 3) if np.ndim(n) > 1 else np.tile(np.asarray(n, float), (k, 1))
        d = np.asarray(d, float) * np.ones(k)
        mat = p.mat
        glow = np.zeros(k, bool)
        nm = p.name
        if mat == 'gl':
            # 光の筋: 面の真ん中は白く熱く、縁ほど色が濃い（1 色の塗りに見えないように）
            col = np.tile(gl[1], (k, 1))
            hot = 0.45 if stage == 3 else 0.2   # 段 3 は白い芯を細く（白ばかりで骨と同じ色に見えた）
            col[d > hot] = gl[2]
            col[d < 0.09] = gl[0]
            if nm == 'core':
                # 稲妻の核: 面ごとに明るさを分けた結晶（芯は白、縁は濃い青）
                col = gl[np.where(n @ L > 0.5, 2, np.where(n @ L > 0.0, 1, 0))]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        ramp = np.array(pal[mat if mat in pal else 'fe'])
        top = len(ramp) - 1
        lv = _lv(n, len(ramp))
        if mat == 'fe':
            seed = float(sum(map(ord, nm.replace('_r_', '_l_'))))
            h1, h2 = _hash(seed + 3.0), _hash(seed + 5.0)
            lv = _lv(n, len(ramp), (h1 - 0.5) * 0.16)
            col = ramp[np.clip(lv, 0, top)]
            c, ax, ax2, lo, hi, wm = _axes(p)
            rel = ((X - c) @ ax - lo) / max(hi - lo, 1e-3)
            wd = np.abs((X - c) @ ax2) / max(wm, 1e-3)
            # 羽枝の筋: 軸から先へ斜めに流れる細い線（一段暗い）
            # 面の明るさは 2 段だけ（細かい面ごとの斑が砂に見えた）
            lv = np.where(n @ L > 0.25, 3, 2) + (1 if h1 > 0.7 else 0) - (1 if h1 < 0.25 else 0)
            lv = np.clip(lv, 1, top)
            col = ramp[lv]
            # 羽軸: 真ん中の白い線（根から 0.85 まで）
            shaft = (wd < 0.09) & (rel < 0.8)
            col[shaft] = ramp[np.clip(lv[shaft] + 1, 0, top)]
            # 先: 風切り（p）は銅の帯と暗い先、ほかは暗い先
            prim = '_p' in nm
            if prim:
                band = (rel > 0.66) & (rel < 0.8)
                col[band] = np.array(pal['cu'])[np.clip(lv[band], 1, 3)]
            tipm = rel > (0.8 if prim else 0.84)
            col[tipm] = ramp[np.clip(lv[tipm] - 2, 0, top)]
            # 縁: 上を向く縁は明るい
            rim = (d < 0.3) & (n[:, 1] > 0.1) & ~tipm
            col[rim] = ramp[np.clip(lv[rim] + 1, 0, top)]
            # 光る縁: 羽の外の縁（幅の端）に稲妻の色の細い線。風切りは先まで、ほかは根の側を休ませる
            edge = (wd > 0.86) & (rel > (0.25 if prim else 0.45)) & (rel < 0.95)
            col[edge] = gl[np.where(n[edge] @ L > 0.2, 2, 1)]
            glow[edge] = True
        elif mat == 'fl':
            col = ramp[np.clip(lv, 0, 3)]
            # 嵐の雲の層: 横に波打つ帯（一段暗い）
            y = X[:, 1] + 0.7 * np.sin(X[:, 0] * 0.6 + X[:, 2] * 0.5)
            layer = np.abs((y % 3.0) - 1.5) > 1.28
            col[layer] = ramp[np.clip(lv[layer] - 1, 0, 3)]
            # 2 房の間の溝（前と後ろの真ん中）は暗い
            groove = (np.abs(X[:, 0]) < 0.7) & (np.abs(n[:, 0]) < 0.5)
            col[groove] = ramp[np.clip(lv[groove] - 1, 0, 3)]
        elif mat in ('cu', 'ag'):
            col = ramp[np.clip(lv, 0, 3)]
            ringed = (np.abs(((X[:, 0] + X[:, 1] * 1.3 + X[:, 2]) * 0.9) % 1.6 - 0.8) > 0.68)
            col[ringed] = ramp[np.clip(lv[ringed] - 1, 0, 3)]
            col[(d < 0.25) & (n[:, 1] > 0.3)] = ramp[np.clip(lv[(d < 0.25) & (n[:, 1] > 0.3)] + 1, 0, 3)]
        elif mat == 'bo':
            col = ramp[np.clip(lv, 0, 2)]
            # 骨の節の溝（関節の瘤のまわりは暗い輪）
            if nm.endswith(('elbow', 'wrist', 'shoulder', 'knob')):
                c = p.V.mean(0)
                col[np.abs(X[:, 1] - c[1]) < 0.18] = ramp[0]
        else:
            col = ramp[np.clip(lv, 0, top)]
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(F, out, stage=1):
    tiles = []
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal, stage), 2.0, (512, 512))
        row = [K.render(F, yaw, pit, (380, 380), 6.5, (0, 20, 0), atlas=atlas, uvs=uvs, bg=(40, 44, 56, 255))
               for yaw, pit in ((0, 6), (-35, 12))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (770 * len(tiles), 410), (20, 22, 30, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        dr.text((i * 770 + 6, 4), nm, fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 770 + j * 380, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    import sth_gen as G
    if sys.argv[1] == 'pal':
        st = int(sys.argv[3]) if len(sys.argv) > 3 else 1
        G.STAGE = STAGE = st
        pal_sheet(G.build(None, st), sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] != '-' else str(ROOT / 'docs/review/heart_pet_up/storm_pal_1206.png'), st)
