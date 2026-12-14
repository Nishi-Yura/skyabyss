# -*- coding: utf-8 -*-
"""岩鯨の心臓のメッシュの絵（12/06）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/swh_paint.py pal [<出力.png>]     # 配色の案の一覧（段 1）
石の板: 青みの灰の岩鯨の石。横の地層の筋と、上を向く縁の擦れ（明るい縁の線）。上ほど苔が少し付く。
肉: 暗い赤、上が明るく、縦に巻く筋。脈は紫がかった暗い管（光らない）。骨: 古い象牙。
光は琥珀の 1 系統: 継ぎ目・割れ目の筋と、目の虹彩だけ。瞳は縦の黒い裂け目。
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
L = K._unit([-0.45, 0.8, -0.55])
PICK = 1

PALETTES = {
    1: {'name': '1 青灰の石・暗い赤の肉・琥珀の光（今の色）',
        'st': [(28, 30, 40), (44, 48, 60), (64, 70, 84), (90, 98, 112), (122, 130, 142)],
        'mo': [(38, 58, 34), (60, 88, 44), (94, 122, 58)],
        'bo': [(132, 116, 92), (180, 164, 134), (222, 210, 180)],
        'fl': [(64, 14, 22), (104, 26, 32), (146, 44, 44), (184, 72, 62)],
        'vn': [(40, 12, 30), (72, 26, 54)],
        'ir': [(34, 34, 40), (58, 58, 66), (88, 88, 96)],
        'pu': [(12, 6, 8)],
        'gl': [(236, 128, 34), (255, 184, 76), (255, 232, 160)]},
    2: {'name': '2 黒い玄武岩・深紅・白金の光',
        'st': [(20, 20, 24), (34, 34, 40), (52, 52, 60), (74, 74, 82), (100, 100, 108)],
        'mo': [(38, 58, 34), (60, 88, 44), (94, 122, 58)],
        'bo': [(132, 116, 92), (180, 164, 134), (222, 210, 180)],
        'fl': [(80, 8, 20), (124, 18, 34), (168, 36, 52), (204, 66, 74)],
        'vn': [(40, 12, 30), (72, 26, 54)],
        'ir': [(34, 34, 40), (58, 58, 66), (88, 88, 96)],
        'pu': [(12, 6, 8)],
        'gl': [(240, 200, 120), (255, 228, 170), (255, 248, 226)]},
}
HC = {1: np.array([0, 12.4, 0.0]), 2: np.array([0, 12.4, 0.0]), 3: np.array([0, 15.0, -0.5])}
STAGE = 1


def _lv(n, steps, bias=0.0):
    lum = 0.36 + 0.54 * np.maximum(0.0, n @ L) + 0.10 * n[:, 1] + bias
    return np.clip(np.round(lum * (steps - 1)), 0, steps - 1).astype(int)


def _hash(a):
    x = np.sin(a * 12.9898) * 43758.5453
    return x - np.floor(x)


def painter_for(pal):
    def paint(p, X, n, d, fi):
        k = len(X)
        n = np.asarray(n, float).reshape(-1, 3) if np.ndim(n) > 1 else np.tile(np.asarray(n, float), (k, 1))
        d = np.asarray(d, float) * np.ones(k)
        mat = p.mat if (p.mat in pal or p.mat == 'ey') else 'st'
        glow = np.zeros(k, bool)
        if mat == 'gl':
            t = np.linalg.norm(X - p.V.mean(0), axis=1)
            col = np.array(pal['gl'])[np.where(n[:, 1] > 0.3, 2, 1)]
            col[(d < 0.25)] = pal['gl'][0]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        ramp = np.array(pal[mat if mat != 'ey' else 'fl'])
        lv = _lv(n, len(ramp))
        if mat == 'st':
            seed = float(sum(map(ord, p.name)))
            y = X[:, 1] + 0.9 * _hash(seed) + 0.5 * np.sin(X[:, 0] * 0.7 + X[:, 2] * 0.5)
            band = np.floor(y / 4.6)
            cell = np.floor((np.arctan2(X[:, 2], X[:, 0]) * 5.0) + band * 1.7)
            strata = (np.abs((y % 4.6) - 2.3) > 2.02) & (np.abs(n[:, 1]) < 0.7) & (_hash(cell * 3.1 + band + seed) > 0.4)  # 途切れる地層の筋
            # 12/15 板ごとの肌の差: 明るさの寄り・濡れた下半分（波打つ潮の線より下は一段暗い）・明るい石の脈
            lv = _lv(n, len(ramp), (_hash(seed + 3.0) - 0.5) * 0.22)
            cc = p.V.mean(0)
            span = max(float(np.ptp(p.V[:, 1])), 1.0)
            ang = np.arctan2(X[:, 2], X[:, 0])
            wet_y = cc[1] + span * (-0.34 + 0.5 * _hash(seed + 5.0)) + 0.8 * np.sin(ang * 9.0 + seed)
            wet = (X[:, 1] < wet_y) & (span > 6.0)
            lv = np.where(wet, lv - 1, lv)
            col = ramp[np.clip(lv, 0, len(ramp) - 1)]
            col[strata] = ramp[np.clip(lv[strata] - 2, 0, 4)]
            tide = (np.abs(X[:, 1] - wet_y) < 0.2) & (span > 6.0) & (np.abs(n[:, 1]) < 0.7)   # 潮の線: 乾いた塩の明るい細い線
            col[tide] = ramp[np.clip(lv[tide] + 2, 0, 4)]
            if _hash(seed + 9.0) > 0.4:   # 明るい石の脈（割れとは逆の向きに斜めに走る細い線、板の 6 割ほど）
                hq = _hash(seed + 11.0)
                lat2 = (X[:, 0] - cc[0]) * math.cos(hq * 6 + 2.2) + (X[:, 2] - cc[2]) * math.sin(hq * 6 + 2.2)
                quartz = (np.abs(lat2 + (X[:, 1] - cc[1]) * (0.5 + hq * 0.6) - (hq - 0.5) * 4) < 0.2) & (np.abs(n[:, 1]) < 0.8)
                col[quartz] = ramp[np.clip(lv[quartz] + 1, 0, 4)]
            # 割れ（板ごとに 1〜2 本の斜めの筋）
            for j in range(2):
                hx = _hash(seed + j * 7.1)
                if hx < 0.35:
                    continue
                c = p.V.mean(0)
                lat = (X[:, 0] - c[0]) * math.cos(hx * 6) + (X[:, 2] - c[2]) * math.sin(hx * 6)
                crack = np.abs(lat - (X[:, 1] - c[1]) * (0.35 - hx * 0.5)) < 0.32
                crack &= np.abs(X[:, 1] - c[1] - (hx - 0.5) * 6) < 3.5
                col[crack] = ramp[0]
            # 上を向く縁は擦れて明るい（縁の線）
            rim = (d < 0.45) & (n[:, 1] > -0.1)
            col[rim] = ramp[np.clip(lv[rim] + 1, 0, 4)]
            # 上ほど苔が少し（上を向く面だけ、斑ではなく縁に沿う房）
            moss = (X[:, 1] > 17.5) & (n[:, 1] > 0.35) & (d < 1.2)
            col[moss] = np.array(pal['mo'])[np.clip(lv[moss] - 2, 0, 2)]
        elif mat == 'mo':
            col = ramp[np.clip(lv, 0, 2)]
            tip = (n[:, 1] < -0.3)
            col[tip] = ramp[0]
        elif mat == 'bo':
            col = ramp[np.clip(lv, 0, 2)]
            ring = (np.abs((np.linalg.norm(X - p.V.mean(0), axis=1) % 1.8) - 0.9) > 0.78) & (n[:, 1] > 0.2)  # 骨の年輪
            col[ring] = ramp[np.clip(lv[ring] - 1, 0, 2)]
            col[d < 0.3] = ramp[0]
        elif mat == 'fl':
            c = HC.get(STAGE, HC[1])
            ang = np.arctan2(X[:, 2] - c[2], X[:, 0] - c[0])
            fib = np.abs(np.sin(ang * 5 + X[:, 1] * 0.32)) < 0.24  # 縦に巻く肉の筋
            col = ramp[np.clip(lv, 0, 3)]
            col[fib] = ramp[np.clip(lv[fib] - 1, 0, 3)]
            if p.name.endswith('_lid'):
                col = ramp[np.clip(lv + 1, 0, 3)]
                col[n[:, 1] < -0.2] = ramp[0]
        elif mat == 'ey':
            c = p.V.mean(0)
            hc = HC.get(STAGE, HC[1])
            f = c - hc
            if np.linalg.norm(f) < 1e-3 or abs(f[2]) > 0.6 * np.linalg.norm(f) and f[2] < 0:
                f = f
            f = K._unit(f)
            u = K._unit(np.cross(f, [0, 1, 0])) if abs(f[1]) < 0.9 else np.array([1.0, 0, 0])
            q = K._unit_rows(X - c) if hasattr(K, '_unit_rows') else (X - c) / np.maximum(np.linalg.norm(X - c, axis=1, keepdims=True), 1e-6)
            cs = q @ f
            lat = np.abs(q @ u)
            col = np.array(pal['fl'])[np.clip(lv - 1, 0, 3)]  # 白目の代わりに暗い赤の球
            iris = cs > 0.62
            col[iris] = pal['gl'][1]
            col[iris & (cs > 0.9)] = pal['gl'][2]
            col[(cs > 0.55) & ~iris] = pal['gl'][0]
            pupil = iris & (lat < 0.16)
            col[pupil] = pal['pu'][0]
            glow = (cs > 0.55) & ~pupil
        else:
            col = ramp[np.clip(lv, 0, len(ramp) - 1)]
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(F, out):
    tiles = []
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (512, 512))
        row = [K.render(F, yaw, pit, (360, 360), 6.0, (0, 14, 0), atlas=atlas, uvs=uvs, bg=(40, 44, 56, 255))
               for yaw, pit in ((0, 8), (-140, 14))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * len(tiles), 390), (20, 22, 30, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        dr.text((i * 730 + 6, 4), nm, fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 730 + j * 360, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    import swh_gen as G
    if sys.argv[1] == 'pal':
        st = int(sys.argv[3]) if len(sys.argv) > 3 else 1
        G.STAGE = STAGE = st
        pal_sheet(G.build(None, st), sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] != '-' else str(ROOT / 'docs/review/heart_pet_up/swh_pal_1206.png'))
