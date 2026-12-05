# -*- coding: utf-8 -*-
"""雷角の大羊 storm_ram のメッシュの出発点（12/04 夜、docs/STYLE.md。道具は lordmesh.py）。

  python -I tools/models/mob/sram_gen.py sil [<出力.png>]        # シルエット 3 案（毛と角の作りが違う 3 つ）
  python -I tools/models/mob/sram_gen.py bb <案> <出力.bbmodel>
モチーフ（doc 44 §5）: 嵐の土地の名のある強敵。雷を呼ぶ角の大羊。角の突進・後ろ脚で立って雷の蹄・頭突き。
羊の形: 毛の塊の胴に細い黒い脚、頭の横で巻く大きな角。骨の名前と支点は今の geo と同じ（前 = -Z、右 = -X）。
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
SKEL = json.loads((ROOT / 'tools/sources/storm_ram_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 18, 0)
PICK_V = 'G'


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def spiral(base, s, turns, r0, r1, side, k=14):
    """頭の横で巻く角: 横（side）へ進みながら、上 → 後ろ → 下 → 前へ回る。半径は r0 から r1 へ広がる。"""
    pts = []
    for i in range(k + 1):
        t = i / k
        th = t * turns * 2 * math.pi
        R = r0 + (r1 - r0) * t
        pts.append(base + P(s * side * t, math.cos(th) * R - r0, math.sin(th) * R))
    return pts


# ---- 胴 ------------------------------------------------------------------
def torso(k):
    v = k['v']
    out = []
    if v in 'DEFG':
        return torso2(v)
    out.append(K.tube('trunk', 'body', 'wl', [P(0, 21.0, -9.0), P(0, 22.0, -3.0), P(0, 21.6, 4.0), P(0, 20.6, 10.0)], [7.6, 9.0, 8.8, 7.0], 12, flat=0.92, up=(1, 0, 0)))
    if v == 'A':  # 雷雲の毛: 胴の上に大小の毛の房（雲の塊）が 9 つ、下は平ら
        rng = np.random.RandomState(4)
        for i in range(9):
            z = -8.0 + i * 2.2
            x = (rng.rand() - 0.5) * 9.0
            r = 4.2 + rng.rand() * 2.0
            out.append(K.blob('puff%d' % i, 'body', 'wl', P(x, 25.4 + rng.rand() * 2.4 - abs(x) * 0.2, z), [r * 1.1, r * 0.82, r * 1.05], 12, 6))  # rounder puffs
        out.append(K.blob('bib', 'body', 'wl', P(0, 18.0, -10.6), [6.4, 5.6, 4.4], 8, 4))  # 胸の毛
    elif v == 'B':  # 刈った毛: 体は細く、首と肩に毛の襟だけ残る
        out.append(K.tube('ruff', 'body', 'wl', [P(0, 23.0, -10.0), P(0, 24.0, -6.0)], [9.6, 9.0], 12))
    else:  # C 長い毛の幕: 胴から地面近くまで毛が垂れる
        out.append(K.blob('curtain', 'body', 'wl', P(0, 16.0, 0.4), [10.0, 9.6, 12.6], 10, 5))
    return out


def torso2(v):
    """12/05 の作り直し（v3 は胴が箱で平凡）。どの案も胴は前が太く後ろへ細る楔（突進の獣）。"""
    out = [K.tube('trunk', 'body', 'wl', [P(0, 20.0, -10.0), P(0, 21.4, -4.0), P(0, 21.0, 3.0), P(0, 20.2, 10.4)], [8.2, 9.2, 7.6, 5.4], 12, flat=0.9, up=(1, 0, 0))]
    out.append(K.blob('bib', 'body', 'wl', P(0, 16.6, -11.4), [5.6, 6.4, 4.2], 7, 4))  # 胸の毛（下へ垂れる）
    if v == 'D':  # 積乱雲のこぶ: 肩の上へ高く湧き、頂が平たく後ろへ流れる金床
        out.append(K.blob('hump', 'body', 'wl', P(0, 28.6, -5.0), [8.6, 7.6, 8.0], 12, 6))
        out.append(K.blob('tower', 'body', 'wl', P(0.6, 33.4, -4.2), [6.4, 4.6, 6.0], 10, 5))
        out.append(K.blob('anvil', 'body', 'wl', P(0, 37.0, -2.2), [9.8, 2.2, 8.6], 12, 4))  # 平たい金床の頂
        out.append(K.blob('anvil_tail', 'body', 'wl', P(0, 36.4, 5.0), [6.6, 1.8, 6.2], 10, 4))  # 後ろへ流れる
        for i, (x, z, r) in enumerate([(-6.4, -9.0, 4.0), (6.6, -8.4, 3.8), (-5.8, 0.8, 3.6), (6.0, 1.6, 3.4)]):
            out.append(K.blob('bulge%d' % i, 'body', 'wl', P(x, 26.0, z), [r, r * 0.9, r], 8, 4))  # 湧き上がる縁の瘤
        out.append(K.blob('rump', 'body', 'wl', P(0, 23.6, 8.6), [5.6, 3.6, 4.6], 8, 4))
    elif v == 'E':  # 雲の段: 平たい雲が 3 段に重なって上ほど小さく、段ごとに少しずれる
        for i, (y, rx, rz, dz) in enumerate([(25.2, 10.4, 12.6, 0.0), (29.0, 8.0, 9.6, -1.6), (32.2, 5.6, 6.6, -3.0)]):
            out.append(K.blob('tier%d' % i, 'body', 'wl', P(0, y, dz), [rx, 2.6, rz], 14, 4))
    elif v == 'G':  # G（F と D の角を合わせる）: 首と肩に湧く雲のたてがみ（縁が瘤に割れる）、腰は刈ったように細い
        out[0] = K.tube('trunk', 'body', 'wl', [P(0, 20.0, -10.0), P(0, 21.4, -4.0), P(0, 21.0, 3.0), P(0, 20.2, 10.4)], [8.2, 9.0, 7.0, 5.0], 10, flat=0.9, up=(1, 0, 0))
        out.append(K.blob('mane', 'body', 'wl', P(0, 25.6, -7.6), [9.6, 8.8, 7.2], 10, 6))
        out.append(K.blob('mane_top', 'body', 'wl', P(0, 31.6, -5.6), [6.2, 4.6, 5.8], 9, 5))
        for i, (x, y, z, r) in enumerate([(-8.4, 28.6, -4.2, 3.4), (8.6, 28.0, -4.8, 3.2), (-3.6, 34.6, -3.0, 2.8), (4.0, 34.0, -7.6, 2.6), (0.0, 30.4, -0.6, 3.6),
                                              # 12/05: 湧きの塊を 8 つ足して輪郭を瘤だらけに（箱の塊に見せない）
                                              (-9.8, 23.2, -7.2, 3.0), (10.0, 23.8, -8.4, 3.2), (-6.6, 32.4, -9.6, 3.0), (7.0, 31.6, -2.2, 3.0),
                                              (0.6, 36.2, -6.2, 3.2), (-7.4, 26.2, 0.6, 2.8), (7.8, 25.2, 0.2, 2.6), (-2.2, 29.4, 2.6, 2.6)]):
            out.append(K.blob('billow%d' % i, 'body', 'wl', P(x, y, z), [r, r * 0.86, r], 10, 4))  # 12/05: 面を増やして岩の角を消す
    else:  # F 雲のたてがみ: 首と肩だけに大きな毛の襟、胴の後ろは刈ったように細い
        out.append(K.blob('mane', 'body', 'wl', P(0, 25.4, -8.0), [9.8, 9.0, 7.0], 12, 6))
        out.append(K.blob('mane_top', 'body', 'wl', P(0, 31.0, -6.4), [6.6, 4.6, 5.6], 10, 5))
    return out


def head2(v):
    out = []
    h = PIV['head']
    out.append(K.tube('hsock', 'head', 'wl', [h + P(0, -2.6, 4.4), h + P(0, -0.6, 0.0)], [6.2, 5.4], 10))
    out.append(K.tube('skull', 'head', 'fc', [h + P(0, 1.8, 0.0), h + P(0, 1.2, -3.8), h + P(0, -1.8, -8.0), h + P(0, -4.0, -9.4)], [4.2, 4.0, 2.8, 2.2], 9, flat=0.8, up=(1, 0, 0)))
    out.append(K.tube('beard', 'head', 'wl', [h + P(0, -3.4, -6.0), h + P(0, -6.4, -6.6), h + P(0, -9.0, -6.0)], [1.8, 1.4, 0.0], 6, tip1=True))
    for s in (-1, 1):
        e = h + P(s * 3.0, 1.4, -3.6)
        out.append(K.blob('eye%d' % (s > 0), 'head', 'gl', e, [0.9, 0.5, 0.8], 6, 3))
        out.append(K.tube('ear%d' % (s > 0), 'head', 'fc', [h + P(s * 3.2, 0.4, 0.6), h + P(s * 6.4, -1.4, 1.2)], [1.1, 0.0], 5, flat=0.4, up=(0, 1, 0), tip1=True))
        base = h + P(s * 3.0, 3.8, 0.4)
        if v in 'DG':  # 大きく巻いて顔の横から前へ突き出す角（突進の槌）。1 回半
            pts = []
            n = 18 if v == 'D' else 12
            for i in range(n + 1):
                t = i / n
                th = t * 1.45 * 2 * math.pi
                R = 4.0 + 6.6 * t
                pts.append(base + P(s * 8.4 * t, math.cos(th) * R - 4.0, math.sin(th) * R - 3.0 * t))
            rr = list(np.linspace(3.8, 1.0, len(pts)))
            rr[-1] = 0.0
            out.append(K.tube('horn%d' % (s > 0), 'head', 'hn', pts, rr, 8 if v == 'D' else 6, tip1=True))
        elif v == 'E':  # 背へ流れる稲妻の角: 後ろへ 3 度折れて伸びる
            pts = [base, base + P(s * 2.0, 4.0, 3.0), base + P(s * 4.6, 3.0, 7.0), base + P(s * 5.6, 7.4, 10.4), base + P(s * 7.6, 6.6, 15.0)]
            out.append(K.tube('horn%d' % (s > 0), 'head', 'hn', pts, [2.6, 2.0, 1.6, 1.0, 0.0], 7, tip1=True))
        else:  # F 横へ張る太い巻き角（3/4 回り）
            pts = spiral(base, s, 0.8, 3.0, 6.4, 9.0)
            rr = list(np.linspace(3.2, 0.8, len(pts)))
            rr[-1] = 0.0
            out.append(K.tube('horn%d' % (s > 0), 'head', 'hn', pts, rr, 7, tip1=True))
    return out


# ---- 頭 ------------------------------------------------------------------
def head(k):
    v = k['v']
    if v in 'DEFG':
        return head2(v)
    out = []
    h = PIV['head']
    out.append(K.tube('hsock', 'head', 'wl', [h + P(0, -2.6, 4.4), h + P(0, -0.6, 0.0)], [6.4, 5.6], 10))
    out.append(K.tube('skull', 'head', 'fc', [h + P(0, 1.6, 0.0), h + P(0, 1.0, -3.6), h + P(0, -1.6, -7.6), h + P(0, -3.2, -9.0)], [4.4, 4.2, 3.0, 2.4], 9, flat=0.82, up=(1, 0, 0)))
    out.append(K.blob('topknot', 'head', 'wl', h + P(0, 3.6, -1.0), [3.6, 2.4, 3.6], 8, 3))
    for s in (-1, 1):
        e = h + P(s * 3.2, 1.6, -3.4)
        out.append(K.blob('eye%d' % (s > 0), 'head', 'gl', e, [0.9, 0.5, 0.8], 6, 3))  # 横長の瞳の目が光る
        out.append(K.tube('ear%d' % (s > 0), 'head', 'fc', [h + P(s * 3.4, 0.6, 0.4), h + P(s * 6.6, -0.8, 1.0)], [1.2, 0.0], 5, flat=0.4, up=(0, 1, 0), tip1=True))
        base = h + P(s * 3.0, 3.6, 0.6)
        if v == 'A':  # 大きな巻き角 1 回半（左右とも）。角の稜に雷の筋
            pts = spiral(base, s, 1.3 if s > 0 else 1.2, 3.4, 8.6, 7.4)
            rr = list(np.linspace(3.4, 0.8, len(pts)))
            rr[-1] = 0.0
            out.append(K.tube('horn%d' % (s > 0), 'head', 'hn', pts, rr, 7, tip1=True))
        elif v == 'B':  # 真上へねじれて伸びる避雷の角（螺旋の棒）
            pts = [base + P(s * 0.6 * math.sin(t * 9), t * 18.0, 0.6 * math.cos(t * 9) + t * 2.0) for t in np.linspace(0, 1, 10)]
            rr = list(np.linspace(2.0, 0.4, len(pts)))
            rr[-1] = 0.0
            out.append(K.tube('horn%d' % (s > 0), 'head', 'hn', pts, rr, 6, tip1=True))
        else:
            pts = spiral(base, s, 0.9, 2.0, 4.6, 4.0)
            rr = list(np.linspace(2.0, 0.6, len(pts)))
            rr[-1] = 0.0
            out.append(K.tube('horn%d' % (s > 0), 'head', 'hn', pts, rr, 6, tip1=True))
    return out


# ---- 脚・尾 --------------------------------------------------------------
def limbs(k):
    v = k['v']
    out = []
    for nm in ('fore_l', 'fore_r', 'hind_l', 'hind_r'):
        l = PIV[nm]
        s = 1 if l[0] > 0 else -1
        fore = nm.startswith('fore')
        kn = l + P(s * 0.4, -8.6, -0.8 if fore else 2.0)
        ft = P(l[0] + s * 0.4, 1.4, l[2] + (-0.4 if fore else 0.8))
        lo = v == 'G'  # G は面を減らす（1500 まで）
        out.append(K.blob(nm + '_wool', nm, 'wl', l + P(0, -1.0, 0), [3.6, 4.6, 4.0], 7 if lo else 8, 3 if lo else 4))  # 腿の毛（付け根を隠す）
        out.append(K.tube(nm + '_u', nm, 'fc', [l + P(0, 1.0, 0), l + P(0, -3.0, 0), kn], [2.4, 2.0, 1.4], 7))
        out.append(K.tube(nm + '_l', nm, 'fc', [kn + P(0, 0.4, 0), kn, ft + P(0, 1.4, 0), ft + P(0, 0.4, -0.2)], [1.4, 1.2, 1.0, 1.2], 5 if lo else 6))
        for j in (-1, 1):
            out.append(K.blob('%s_hoof%d' % (nm, j > 0), nm, 'hf', ft + P(j * 0.6, 0.4, -0.6), [0.9, 1.2, 1.4], 5 if lo else 6, 2 if lo else 3))
    t = PIV['tail']
    out.append(K.blob('tail', 'tail', 'wl', t + P(0, -1.8, -0.6), [2.8, 3.8, 3.0], 8, 3))
    return out


def build(v=None):
    v = v or PICK_V
    k = dict(v=v)
    return torso(k) + head(k) + limbs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 雷雲の毛（毛の房が雲の塊・大きな巻き角 1 回半）',
         'B': 'B 刈った毛（襟だけ・真上へねじれる避雷の角）',
         'C': 'C 長い毛の幕（地面近くまで垂れる毛・小さな巻き角）',
         'D': 'D 積乱雲の金床のこぶ・顔の前へ巻く大角（12/05）',
         'E': 'E 3 段の雲の胴・背へ流れる稲妻の角（12/05）',
         'F': 'F 首と肩だけの雲のたてがみ・横へ張る角（12/05）',
         'G': 'G F のたてがみ（縁が瘤）＋ D の前へ巻く大角（12/05 採用）'}


def sil_sheet(out, letters='ABC'):
    views = [('前', 0, 0), ('横', 90, 0), ('後ろ斜め', 150, 20)]
    W, H = 380, 320
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    res = []
    for r, v in enumerate(letters):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            im = K.render(F, yaw, pit, (W, H), 6.0, VIEW_C, flat=(200, 190, 180))
            pl = K.render([], yaw, pit, (W, H), 6.0, VIEW_C, bg=(0, 0, 0, 0), extra=[(p, (90, 130, 200)) for p in K.player_box(-22, -8)])
            im.alpha_composite(pl)
            sheet.paste(im, (i * W, y + 30))
        res.append((v, tri_count(F)))
    sheet.save(out)
    print(out, res)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/storm_ram_mesh_sil_1204.png'), sys.argv[3] if len(sys.argv) > 3 else 'ABC')
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='storm_ram_' + sys.argv[2])
        print('parts', len(F), 'tris', tri_count(F))
