# -*- coding: utf-8 -*-
"""余燼の心臓のメッシュの絵（12/07）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/emh_paint.py pal [<出力.png>] [<段>]   # 配色の案の一覧
光は 1 系統（段ごとに色だけ: 段 1 熾の橙 / 段 2 熔けた黄白 / 段 3 くすんだ赤。13 の 8.2 のボスバーと同じ）。
光る所: 板の割れ目の底（内の半径の近くの側面）・熔けた内・核・垂れる熔岩・火の粉。板の広い面は光らない。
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
HC = np.array([0.0, 16.0, 0.0])   # emh_gen.HC と同じ
RI = 9.2                          # emh_gen.RI と同じ（割れ目の底）

GL = {1: [(150, 40, 10), (236, 108, 24), (255, 186, 72)],
      2: [(232, 126, 22), (255, 204, 70), (255, 248, 196)],
      3: [(104, 22, 16), (166, 46, 24), (220, 98, 48)]}

PALETTES = {
    1: {'name': '1 黒い玄武岩・赤黒い肉・銅・灰白',
        'ba': [(20, 15, 19), (34, 26, 30), (52, 38, 40), (76, 56, 52), (108, 82, 70)],
        'fl': [(52, 16, 18), (84, 28, 26), (120, 44, 36), (156, 70, 52)],
        'cu': [(80, 38, 20), (132, 70, 34), (184, 112, 54), (228, 162, 92)],
        'as': [(92, 88, 86), (134, 128, 122), (178, 172, 164), (218, 214, 206)],
        'ch': [(22, 16, 16), (40, 30, 28), (60, 46, 42)]},
    2: {'name': '2 紫がかった玄武岩・暗い銅',
        'ba': [(22, 16, 28), (36, 28, 44), (56, 44, 64), (82, 66, 88), (116, 98, 118)],
        'fl': [(52, 16, 18), (84, 28, 26), (120, 44, 36), (156, 70, 52)],
        'cu': [(70, 40, 26), (114, 70, 42), (160, 108, 66), (204, 154, 104)],
        'as': [(92, 88, 86), (134, 128, 122), (178, 172, 164), (218, 214, 206)],
        'ch': [(22, 16, 16), (40, 30, 28), (60, 46, 42)]},
}


def _lv(n, steps, bias=0.0):
    lum = 0.36 + 0.54 * np.maximum(0.0, n @ L) + 0.10 * n[:, 1] + bias
    return np.clip(np.round(lum * (steps - 1)), 0, steps - 1).astype(int)


def _hash(a):
    x = np.sin(a * 12.9898) * 43758.5453
    return x - np.floor(x)


def painter_for(pal, stage=None):
    stage = stage or STAGE
    gl = np.array(GL[stage])

    def paint(p, X, n, d, fi):
        k = len(X)
        n = np.asarray(n, float).reshape(-1, 3) if np.ndim(n) > 1 else np.tile(np.asarray(n, float), (k, 1))
        d = np.asarray(d, float) * np.ones(k)
        mat, nm = p.mat, p.name
        glow = np.zeros(k, bool)
        r = np.linalg.norm((X - HC) / np.array([1.08, 1.1, 1.0]), axis=1)
        if mat in ('gl', 'hot', 'em'):
            col = np.tile(gl[1], (k, 1))
            if nm == 'molten':
                # 割れ目の底: 熱の筋（ゆるい網目）。明るい芯は少なく
                vein = np.abs(np.sin(X[:, 0] * 0.9) + np.sin(X[:, 1] * 0.8 + 1.0) + np.sin(X[:, 2] * 0.85 + 2.0)) < 0.5
                col[:] = gl[0]
                col[vein] = gl[1]
            elif mat == 'hot':
                # 白熱した心臓: 上と正面は白く、下と横は黄、陰は橙。面ごとに分ける
                lv = np.where(n @ L > 0.45, 2, np.where(n @ L > -0.1, 1, 0))
                col = gl[lv]
            elif nm == 'core_eye' or mat == 'em':
                col = gl[np.where(n @ L > 0.4, 2, np.where(n @ L > -0.2, 1, 0))]
                if mat == 'em':   # 段 3 の残り火: 暗い赤の中に 1 点だけ明るい
                    col = np.where((n @ L > 0.55)[:, None], gl[2], gl[0])
            else:
                col[d > 0.25] = gl[2]
                col[d < 0.08] = gl[0]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        ramp = np.array(pal[mat if mat in pal else 'ba'])
        top = len(ramp) - 1
        lv = _lv(n, len(ramp))
        if mat == 'ba':
            seed = float(sum(map(ord, nm)))
            h1 = _hash(seed + 3.0)
            lv = np.clip(np.where(n @ L > 0.35, 3, np.where(n @ L > -0.05, 2, 1)) + (1 if h1 > 0.75 else 0) - (1 if h1 < 0.2 else 0), 0, top)
            col = ramp[lv]
            # 岩の層の筋（板ごとに向きが違う、一段暗い）
            ax = np.array([np.cos(seed), 0.6, np.sin(seed)])
            band = np.abs(((X @ ax) * 0.7 + h1 * 3) % 2.2 - 1.1) > 0.92
            col[band] = ramp[np.clip(lv[band] - 1, 0, top)]
            # 上を向く縁は明るい
            rim = (d < 0.22) & (n[:, 1] > 0.2)
            col[rim] = ramp[np.clip(lv[rim] + 1, 0, top)]
            # 割れ目の熱: 内の半径の近く（板の側面の根）は光る。段 2 の垂れる板は外まで熱い
            hot = r < RI + (0.9 if stage == 1 else 1.6)
            if nm.startswith(('frame', 'fnode')):   # 落ちた板の焦げた枠: 光る芯の上の暗い格子。面取りの縁だけ明るい
                hot = np.zeros(k, bool)
                lv = np.clip(lv - (n[:, 1] < -0.2), 0, top)
                col = ramp[lv]
                col[(d < 0.2) & (n @ L > 0.1)] = ramp[top]
            col[hot] = gl[np.where(r[hot] < RI + 0.2, 1, 0)]
            glow[hot] = True
        elif mat == 'as':
            lv = np.clip(np.where(n @ L > 0.3, 3, np.where(n @ L > -0.1, 2, 1)), 0, top)
            col = ramp[lv]
            # 灰の層: 板ごとの向きの太い帯が一段暗い（細かいひびは砂の斑に見えた）
            seed = float(sum(map(ord, nm)))
            ax = np.array([np.cos(seed), 0.5, np.sin(seed)])
            band = np.abs(((X @ ax) * 0.6 + _hash(seed) * 3) % 2.6 - 1.3) > 1.05
            col[band] = ramp[np.clip(lv[band] - 1, 0, top)]
            col[(d < 0.2) & (n[:, 1] < -0.2)] = ramp[0]
            # 穴の縁・板の根は焦げて黒い（光らない）
            col[r < RI - 0.2] = np.array(pal['ch'])[1]
        elif mat == 'fl':
            col = ramp[np.clip(lv, 0, 3)]
            if stage == 3:
                col = np.array(pal['ch'])[np.clip(lv - 1, 0, 2)]
        elif mat == 'ch':
            col = ramp[np.clip(lv - 1, 0, 2)]
        elif mat == 'cu':
            col = ramp[np.clip(lv, 0, 3)]
            ringed = np.abs((X[:, 1] * 1.1) % 1.8 - 0.9) > 0.75
            col[ringed] = ramp[np.clip(lv[ringed] - 1, 0, 3)]
        else:
            col = ramp[np.clip(lv, 0, top)]
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(F, out, stage=1):
    tiles = []
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal, stage), 2.0, (512, 512))
        row = [K.render(F, yaw, pit, (380, 380), 7.0, (0, 17, 0), atlas=atlas, uvs=uvs, bg=(40, 44, 56, 255))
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
    import emh_gen as G
    if sys.argv[1] == 'pal':
        st = int(sys.argv[3]) if len(sys.argv) > 3 else 1
        G.STAGE = STAGE = st
        pal_sheet(G.build(None, st), sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] != '-' else str(ROOT / 'docs/review/heart_pet_up/emh_pal_1207.png'), st)
