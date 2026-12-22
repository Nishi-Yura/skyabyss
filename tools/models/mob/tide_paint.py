# -*- coding: utf-8 -*-
"""潮殻の心臓のメッシュの絵（12/06 夜に作り直し）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/tide_paint.py pal [<出力.png>] [<段>]   # 配色の案の一覧
色は docs/design/08 の 5.4 のまま: 殻は薄紫の真珠、珊瑚の赤の帯、紫の脈、フジツボは古い骨。
光は 1 系統: 段 1・2 は青緑（目の虹彩・目のまわりの筋・割れ口の部屋・三日月の縁）、段 3 は白銀（三日月・目・水の滴。12/15: 昼でも読めるよう、芯は白・縁は青、三日月の体は青みの薄紫にした）。
三日月は広い面を光らせない（暗い青緑の体に、光る縁と芯の線）。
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
STAGE = 1
HC = np.array([0.0, 14.5, -0.6])   # tide_gen.HC と同じ（目の向きはここから外）
SC = np.array([0.6, 14.2, 0.6])    # tide_gen.SC と同じ（殻の節の角度）

GL = {1: [(30, 148, 158), (78, 212, 212), (194, 255, 250)],
      2: [(30, 148, 158), (78, 212, 212), (194, 255, 250)],
      3: [(96, 126, 204), (204, 220, 250), (250, 252, 255)]}   # [0] = blue edge of the light, [2] = white core
CR = {1: [(34, 104, 116), (52, 140, 148), (82, 178, 182)],   # 体は明るめ（光らない）。暗いと実機で鉄に見えた
      2: [(34, 104, 116), (52, 140, 148), (82, 178, 182)],
      3: [(92, 108, 164), (130, 150, 204), (170, 188, 232)]}

PALETTES = {
    1: {'name': '1 薄紫の真珠・珊瑚の赤・紫の脈（今の色）',
        'sh': [(60, 50, 76), (96, 86, 114), (144, 134, 162), (192, 182, 208), (232, 222, 242)],
        'co': [(84, 22, 36), (136, 40, 50), (184, 70, 64), (222, 110, 84)],
        'fl': [(104, 52, 70), (152, 88, 104), (198, 134, 144), (232, 186, 188)],
        'vn': [(52, 18, 50), (86, 34, 82), (118, 58, 110)],
        'bo': [(106, 98, 92), (160, 150, 138), (210, 202, 188)],
        'ey': [(40, 16, 48), (70, 30, 78)],
        'pu': [(14, 8, 20)]},
    2: {'name': '2 白い真珠・橙の珊瑚・青い影',
        'sh': [(52, 58, 76), (88, 98, 118), (138, 148, 166), (190, 198, 212), (236, 238, 244)],
        'co': [(92, 34, 24), (148, 60, 36), (198, 98, 52), (236, 146, 80)],
        'fl': [(98, 58, 66), (148, 96, 102), (196, 144, 144), (234, 198, 192)],
        'vn': [(52, 18, 50), (86, 34, 82), (118, 58, 110)],
        'bo': [(106, 98, 92), (160, 150, 138), (210, 202, 188)],
        'ey': [(40, 16, 48), (70, 30, 78)],
        'pu': [(14, 8, 20)]},
}


def _lv(n, steps, bias=0.0):
    lum = 0.36 + 0.54 * np.maximum(0.0, n @ L) + 0.10 * n[:, 1] + bias
    return np.clip(np.round(lum * (steps - 1)), 0, steps - 1).astype(int)


def _hash(a):
    x = np.sin(a * 12.9898) * 43758.5453
    return x - np.floor(x)


def _ang(X):
    """殻の螺旋の中心から見た角度（度、0〜360）。"""
    return np.degrees(np.arctan2(X[:, 1] - SC[1], X[:, 0] - SC[0])) % 360.0


def _span(p):
    """部品の頂点の角度の範囲（0 度をまたぐ部品もそのまま）。"""
    a = _ang(p.V)
    ref = a[0]
    rel = (a - ref + 180.0) % 360.0 - 180.0
    return ref + rel.min(), ref + rel.max()


def _rel(p, X):
    """節の長さの向きの 0〜1（部品の頂点の主軸。太い端が 1）。動かしても回しても同じ値になる。"""
    V = p.V
    c = V.mean(0)
    w, e = np.linalg.eigh(np.cov((V - c).T))
    ax = e[:, -1]
    pv = (V - c) @ ax
    rad = np.linalg.norm((V - c) - np.outer(pv, ax), axis=1)
    if rad[pv > np.median(pv)].mean() < rad[pv <= np.median(pv)].mean():
        ax, pv = -ax, -pv
    return ((X - c) @ ax - pv.min()) / max(pv.max() - pv.min(), 1e-3)


def painter_for(pal, stage=None):
    stage = stage or STAGE
    gl = np.array(GL.get(stage, GL[1]))
    cr = np.array(CR.get(stage, CR[1]))

    def paint(p, X, n, d, fi):
        k = len(X)
        n = np.asarray(n, float).reshape(-1, 3) if np.ndim(n) > 1 else np.tile(np.asarray(n, float), (k, 1))
        d = np.asarray(d, float) * np.ones(k)
        mat = p.mat
        glow = np.zeros(k, bool)
        nm = p.name
        if mat == 'gl' and (nm.startswith('crescent') or nm.startswith('moon')):
            # 三日月: 暗い体（光らない）に、光る縁（外と内の鋭い縁）と芯の線
            lv = _lv(n, 3)
            col = cr[lv]
            c = p.V.mean(0)
            rim = d < 0.28
            if stage == 3:
                # stage 3: the whole bevel (the faces between the flat sides and the sharp edges) is the white light,
                # so the lit edge reads at noon by colour alone (the emissive layer adds nothing in daylight)
                rim = np.abs(n[:, 2]) < 0.85
                col[rim] = gl[np.where(n[rim, 1] > -0.2, 2, 1)]
            else:
                col[rim] = gl[np.where(n[rim, 1] > 0.2, 2, 1)]
            glow[rim] = True
            # 芯の線: 前の面だけ、縁から一定の深さの細い線（広い面は光らせない）
            core = (d > 1.2) & (d < 1.45) & (n[:, 2] < -0.6)
            col[core] = gl[1 if stage == 3 else 0]
            glow[core] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        if mat == 'gl':
            col = gl[np.where(n @ L > 0.35, 2, 1)]
            col[d < (0.1 if stage == 3 and nm.startswith('glow') else 0.22)] = gl[0]   # stage 3: thin veins stay pale
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        if mat == 'ey':
            c = p.V.mean(0)
            f = K._unit(c - HC)
            q = (X - c) / np.maximum(np.linalg.norm(X - c, axis=1, keepdims=True), 1e-6)
            cs = q @ f
            ramp = np.array(pal['ey'])
            col = ramp[np.where(n @ L > 0.2, 1, 0)]
            iris = cs > 0.6
            col[iris] = gl[1]
            col[(cs > 0.52) & ~iris] = gl[0]
            col[iris & (cs > 0.78) & (cs < 0.86)] = gl[2]
            pupil = cs > 0.9
            col[pupil] = pal['pu'][0]
            glow = (cs > 0.52) & ~pupil
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        ramp = np.array(pal[mat if mat in pal else 'sh'])
        lv = _lv(n, len(ramp))
        top = len(ramp) - 1
        if mat == 'sh' and nm.startswith('pearl'):
            # 真珠 = 段 2 の欠片が砕けた殻の粒: 殻と同じ色で、ぎざぎざの割れ目が白銀に光る
            c = p.V.mean(0)
            col = ramp[np.clip(lv, 1, top)]
            col[d < 0.3] = ramp[np.clip(lv[d < 0.3] + 1, 1, top)]
            ang = np.arctan2(X[:, 2] - c[2], X[:, 0] - c[0])
            off = np.abs(X[:, 1] - c[1] - 0.35 * np.sign(np.sin(ang * 3.0)))
            crack = off < 0.22
            col[crack] = gl[np.where(n[crack] @ L > 0.2, 2, 1)]
            if stage == 3:
                # stage 3: white crack with a blue edge on both sides (a white crack alone vanishes on the pale shell)
                crack = off < 0.36
                col[crack] = gl[0]
                col[off < 0.17] = gl[2]
            glow[crack] = True
        elif mat == 'sh' and nm.startswith('calyx'):
            # 芯を抱く殻の萼: 下を向く面なので一段明るく取り、付け根は珊瑚の赤へ沈む。成長の筋は高さの線
            lv = _lv(n, len(ramp), 0.3)
            col = ramp[np.clip(lv, 1, top)]
            y0, y1 = p.V[:, 1].min(), p.V[:, 1].max()
            t = (X[:, 1] - y0) / (y1 - y0)
            line = np.abs((t * 5.0) % 1.0 - 0.5) > 0.42
            col[line] = ramp[np.clip(lv[line] - 1, 0, top)]
            col[d < 0.25] = ramp[top]
            root = t < 0.16
            col[root] = np.array(pal['co'])[np.clip(lv[root] - 1, 0, 3)]
        elif mat == 'sh':
            rel = _rel(p, X)   # 節の中の 0〜1（割れて外れた欠片でも段 1 の同じ節と同じ絵）
            seed = float(sum(map(ord, nm)))
            h1, h2, h3 = _hash(seed + 3.0), _hash(seed + 5.0), _hash(seed + 7.0)
            # 節ごとの明るさの揺らぎ（同じ灰が並ばないように）
            lv = _lv(n, len(ramp), (h1 - 0.5) * 0.18)
            col = ramp[np.clip(lv, 0, top)]
            # 成長の筋: 節を横切る細い線（本数は節ごとに 2〜4 本）
            ng = 2.0 + np.floor(h3 * 3.0)
            seg = (np.abs((rel * ng) % 1.0 - 0.5) > 0.44) & (rel > 0.08) & (rel < 0.92)
            col[seg] = ramp[np.clip(lv[seg] - 1, 0, top)]
            # 真珠の照り: 半分ほどの節は、光の当たる面の筋の間が薄桃に光る（色数は肉の色を流用）
            if h2 > 0.45:
                sheen = (n @ L > 0.5) & (d > 0.45) & (((rel * ng) % 1.0) < 0.3)
                col[sheen] = pal['fl'][3]
            # 珊瑚の赤の帯: 外の節は太め、内の節はときどき細い 1 本。太さと位置は節ごと
            big = (nm.startswith('plate') and nm[5:].isdigit() and int(nm[5:]) >= 5) or nm.startswith('lip')
            side = np.ones(k, bool)   # 帯は節を一周する（欠片が回っても同じ帯に見える）
            co = np.array(pal['co'])
            if (big and _hash(seed) > 0.2) or (not big and _hash(seed) > 0.6):
                c0 = 0.55 + 0.25 * _hash(seed + 1.0)
                wd = (0.06 + 0.1 * h2) if big else 0.045
                band = (np.abs(rel - c0) < wd) & side
                col[band] = co[np.clip(lv[band] - 1, 0, 3)]
                if big and h3 > 0.55:
                    band2 = (np.abs(rel - (c0 - 0.24)) < 0.035) & side
                    col[band2] = co[np.clip(lv[band2] - 1, 0, 3)]
            # 縁: 上を向く縁は擦れて明るい、節の端の面は暗い
            rim = (d < 0.4) & (n[:, 1] > -0.15)
            col[rim] = ramp[np.clip(lv[rim] + 1, 0, top)]
            if nm.startswith('liprim'):
                col[(n[:, 2] < -0.4) & (d > 0.4)] = ramp[np.clip(lv[(n[:, 2] < -0.4) & (d > 0.4)] + 1, 0, top)]
        elif mat == 'co':
            col = ramp[np.clip(lv, 0, 3)]
            if nm == 'mouth':
                col = ramp[np.clip(lv - 1, 0, 2)]
                # のど: 真ん中ほど暗い（縁の明るい珊瑚 → 奥の暗い赤 → 黒い穴）
                c = p.V.mean(0)
                rr = np.linalg.norm(X - c, axis=1) / max(np.linalg.norm(p.V - c, axis=1).max(), 1e-3)
                col[rr < 0.62] = ramp[0]
                col[rr < 0.34] = pal['pu'][0]
                col[rr > 0.86] = ramp[np.clip(lv[rr > 0.86] + 1, 0, 3)]
            else:
                ringed = (np.abs(((X[:, 0] + X[:, 1] * 1.3 + X[:, 2]) * 0.9) % 1.6 - 0.8) > 0.66)
                col[ringed] = ramp[np.clip(lv[ringed] - 1, 0, 3)]
        elif mat == 'fl':
            col = ramp[np.clip(lv, 0, 3)]
            if nm.endswith('_lid'):
                col = ramp[np.clip(lv + 1, 0, 3)]
                col[n[:, 1] < -0.25] = ramp[1]
            else:
                # 真珠の肉の層: 横に波打つ細い帯（一段暗い）
                # 12/15: the level lines crossed the facets and read as bricks. Muscle fibres instead: they run from the crown
                # down to the apex with a slow twist, broken into strokes, a lit crest beside each
                ang = np.arctan2(X[:, 2] - HC[2], X[:, 0] - HC[0])
                wave = np.sin(ang * 6.0 + X[:, 1] * 0.34 + 1.2 * np.sin(ang * 2.0 + X[:, 1] * 0.21))
                stroke = np.sin(np.floor(X[:, 1] / 3.4) * 12.9898 + np.floor(ang * 1.9) * 78.233) * 43758.5453
                stroke = (stroke - np.floor(stroke)) > 0.3
                layer = (np.abs(wave) < 0.2) & stroke
                crest = (wave > 0.2) & (wave < 0.42) & stroke & (n[:, 1] > -0.4)
                col[crest] = ramp[np.clip(lv[crest] + 1, 0, 3)]
                col[layer] = ramp[np.clip(lv[layer] - 1, 0, 3)]
                # 上の方の珊瑚の赤の斑（冠の根元に集める）
                rel = X - HC
                up = (rel[:, 1] > 3.6) & (np.sin(rel[:, 0] * 0.9 + rel[:, 2] * 0.7) + np.sin(rel[:, 1] * 1.3) > 0.5)
                co = np.array(pal['co'])
                col[up] = co[np.clip(lv[up], 1, 3)]
        elif mat == 'vn':
            col = ramp[np.clip(lv, 0, 2)]
        elif mat == 'bo':
            col = ramp[np.clip(lv, 0, 2)]
            c = p.V.mean(0)
            ang = np.arctan2(X[:, 1] - c[1], X[:, 0] - c[0])
            ridge = np.sin(ang * 6.0) > 0.55
            col[ridge] = ramp[np.clip(lv[ridge] - 1, 0, 2)]
            col[(n[:, 2] > 0.2)] = ramp[0]   # 口の中（後ろを向く窪みの面）
        else:
            col = ramp[np.clip(lv, 0, top)]
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(F, out, stage=1):
    tiles = []
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal, stage), 2.0, (512, 512))
        row = [K.render(F, yaw, pit, (380, 380), 5.0, (0, 14, 0), atlas=atlas, uvs=uvs, bg=(40, 44, 56, 255))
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
    import tide_gen as G
    if sys.argv[1] == 'pal':
        st = int(sys.argv[3]) if len(sys.argv) > 3 else 1
        G.STAGE = STAGE = st
        pal_sheet(G.build(None, st), sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] != '-' else str(ROOT / 'docs/review/heart_pet_up/tide_pal_1206.png'), st)
