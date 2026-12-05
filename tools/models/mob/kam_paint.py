# -*- coding: utf-8 -*-
"""灰の王のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/kam_paint.py pal [<出力.png>]     # 配色 3 案の一覧
光源は左上・前（全部位で同じ）。面ごとに 4〜5 段の陰（影の側は色相を青紫へずらす）。鋭い辺は 1 段暗い線（広い面だけ）。
鋳鉄は板の継ぎ目（横の段と縦の継ぎ目）と、焚き口・通気口の上の煤の垂れ。煤の帯は先だけ燠の色（光らない）。
光る所は目・焚き口の燠・通気口・煙突の火・冠の火・衣の前の合わせ目の筋・煤の帯の先だけ（発光マスク）。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
CLOAK_V4 = True  # 灰の王 v4（12/05）: 外の帯は垂れる外套
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
L = K._unit([-0.45, 0.8, -0.55])

PALETTES = {
    1: {'name': '1 鋳鉄の藍・銅・燠',
        'ir': [(22, 22, 38), (38, 40, 60), (58, 64, 86), (84, 92, 112), (112, 122, 138)],
        'ir2': [(16, 16, 28), (28, 28, 44), (44, 46, 64), (62, 66, 84)],
        'cu': [(70, 30, 20), (118, 56, 28), (166, 92, 40), (206, 134, 62)],
        'cl': [(18, 12, 14), (30, 20, 20), (44, 30, 26), (60, 42, 34), (78, 56, 42)],
        'em': [(150, 50, 20), (214, 96, 30)],
        'sk': [(8, 6, 10), (20, 12, 14)],
        'gl': [(232, 96, 24), (255, 160, 48), (255, 224, 140)]},
    2: {'name': '2 煤の黒鉄・真鍮・白い燠',
        'ir': [(20, 18, 20), (36, 32, 34), (56, 50, 50), (80, 72, 68), (106, 98, 90)],
        'ir2': [(14, 12, 14), (26, 22, 24), (40, 36, 36), (56, 50, 50)],
        'cu': [(74, 54, 22), (120, 92, 36), (166, 134, 58), (204, 176, 92)],
        'cl': [(26, 24, 30), (38, 36, 44), (52, 50, 60), (70, 68, 78), (90, 88, 98)],
        'em': [(170, 70, 30), (230, 130, 60)],
        'sk': [(8, 6, 8), (18, 14, 16)],
        'gl': [(240, 140, 60), (255, 200, 120), (255, 244, 210)]},
    3: {'name': '3 錆びた鉄・緑青・紅の燠',
        'ir': [(34, 20, 22), (58, 36, 34), (88, 56, 46), (118, 80, 60), (148, 108, 80)],
        'ir2': [(24, 14, 18), (40, 24, 28), (60, 38, 38), (82, 54, 48)],
        'cu': [(30, 60, 58), (46, 92, 84), (70, 128, 112), (104, 164, 140)],
        'cl': [(20, 16, 20), (32, 26, 30), (46, 38, 42), (62, 52, 56), (80, 68, 70)],
        'em': [(150, 30, 30), (210, 60, 46)],
        'sk': [(10, 6, 8), (24, 12, 14)],
        'gl': [(220, 50, 40), (255, 110, 70), (255, 190, 150)]},
}
LINING = [(10, 8, 12), (16, 12, 16), (24, 16, 20)]


def _lv(n, steps, bias=0.0):
    lum = 0.40 + 0.52 * max(0.0, float(np.dot(n, L))) + 0.10 * float(n[1]) + bias
    return int(np.clip(round(lum * (steps - 1)), 0, steps - 1))


def painter_for(pal, soot=()):
    """soot: 煤の垂れの起点 [(x, y, z, 幅)]（焚き口・通気口の上。そこから上へ暗い縦の筋）。"""
    ext = {}

    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'ir'
        ramp = pal[mat]
        glow = np.zeros(k, bool)
        if mat == 'gl':
            lv = np.where(d < 0.45, 0, 1)
            if p.name in ('core', 'eyeL', 'eyeR') or p.name.startswith('chimf') or p.name == 'cr_fire':
                lv = np.where(d < 0.45, 1, 2)
            col = np.array(ramp)[lv]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        bias = {'cl': -0.06, 'ir2': -0.04}.get(mat, 0.0)
        if p.bone in ('leg_l', 'leg_r', 'body'):
            bias -= 0.10  # 下半身は 1 段暗く（明るい所は胴と肩と拳に集める）
        base = _lv(n, len(ramp), bias)
        lv = np.full(k, base)
        wide = d.max() > 1.1 if np.isfinite(d).any() else False
        if wide:
            lv = np.where(d < 0.5, lv - 1, lv)
        if mat == 'ir' and p.name == 'kettle':
            # 鋳鉄の板: 横の段 3.2 単位ごと + 縦の継ぎ目 45° ごと（段ごとに半分ずらす）
            yy = X[:, 1]
            row = np.floor(yy / 3.2)
            ang = np.degrees(np.arctan2(X[:, 0], X[:, 2] - 1.0)) + 22.5 * (row % 2)
            seam = ((yy % 3.2) < 0.45) | ((ang % 45.0) < 3.0)
            lv = np.where(seam, lv - 2, lv)  # v2: 継ぎ目は 2 段暗く（遠目でも板が読める）
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat in ('ir', 'ir2', 'cu'):
            for sx, sy, sz, w in soot:
                m = (np.abs(X[:, 0] - sx) < w) & (X[:, 1] > sy) & (X[:, 1] < sy + 8.0) & (np.abs(X[:, 2] - sz) < 3.0)
                m &= ((X[:, 0] * 1.7) % 1.0) < 0.6  # 筋に切る（面ではなく垂れ）
                col[m] = np.array(pal['ir2'])[0] if mat != 'cu' else np.array(pal['cu'])[0]
        if mat == 'cl':
            if p.name not in ext:
                ext[p.name] = (p.V.min(0), p.V.max(0))
            lo, hi = ext[p.name]
            if p.name.startswith('rag'):
                # 帯の先は燠の色（光らない）: 付け根からの距離の上 18%
                piv = p.V[0]
                r = np.linalg.norm(X - piv, axis=1)
                rm = np.linalg.norm(p.V - piv, axis=1).max()
                # v3: 煤 → 燠の段（先 12% は光る燠。夜も外套の輪郭が読める）
                if CLOAK_V4 and p.name not in ('rag5', 'rag6'):
                    # v4 の外套: 裾だけが燻る（扇の羽根に読ませない）。光は裾の縁 8%
                    col[(r > rm * 0.80) & (r <= rm * 0.90)] = np.array(pal['sk'])[1]
                    col[(r > rm * 0.90) & (r <= rm * 0.94)] = pal['em'][0]
                    tipg = r > rm * 0.94
                    col[tipg] = pal['em'][1]
                    glow |= tipg
                    out_cols = True
                else:
                    out_cols = False
                if not out_cols:
                  col[(r > rm * 0.58) & (r <= rm * 0.72)] = np.array(pal['sk'])[1]
                  col[(r > rm * 0.72) & (r <= rm * 0.82)] = pal['em'][0]
                  col[r > rm * 0.82] = pal['em'][1]
                  tipg = r > rm * 0.90
                  col[tipg] = pal['gl'][0]
                  glow |= tipg
            else:
                ph = (X[:, 0] * 0.42 + X[:, 2] * 0.15) % 1.0  # 縦のひだ
                lvc = np.where(ph < 0.14, lv - 1, lv)
                col = np.array(ramp)[np.clip(lvc, 0, len(ramp) - 1)]
                if n[2] > 0.35 and p.bone == 'robe_f' or n[2] < -0.35 and p.bone == 'robe_b':
                    col = np.array(LINING)[np.clip(lv // 2, 0, len(LINING) - 1)]  # 裏地
                hb = X[:, 1] - lo[1]
                col[(hb > 1.6) & (hb < 2.5)] = pal['cu'][1]  # 裾の上の銅の帯
                if p.bone == 'robe_f':
                    # 前の合わせ目に沿う燠の筋（光る）: 中央側の縁から 0.6 以内
                    edge = np.abs(np.abs(X[:, 0]) - np.abs(np.sin(np.radians(168)) * (5.6 + (23.6 - X[:, 1]) * 0.17))) < 0.55
                    edge &= X[:, 1] > lo[1] + 3.0
                    col[edge] = pal['gl'][0]
                    glow |= edge
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def soot_for(F):
    """焚き口と通気口の上（煤の垂れの起点）。"""
    out = []
    for p in F:
        if p.name == 'fb_arch':
            out.append((0.0, p.V[:, 1].max(), p.V[:, 2].min(), 2.4))
        if p.name.startswith('vhood'):
            out.append((float(p.V[:, 0].mean()), p.V[:, 1].max(), float(p.V[:, 2].mean()), 0.8))
    return out


def pal_sheet(F, out):
    tiles = []
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal, soot_for(F)), 2.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (360, 440), 6.0, (0, 30, 0), atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255))
               for yaw, pit in ((-28, 8), (152, 8))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * 3, 470), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        d.text((i * 730 + 6, 4), nm, fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 730 + j * 360, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    import kam_gen as G
    if sys.argv[1] == 'pal':
        pal_sheet(G.build('A'), sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/king_ash_mesh_pal_1204.png'))
