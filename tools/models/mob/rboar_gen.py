# -*- coding: utf-8 -*-
"""岩背の大猪 rock_boar のメッシュの出発点（12/04 夜、docs/STYLE.md。道具は lordmesh.py）。

  python -I tools/models/mob/rboar_gen.py sil [<出力.png>]        # シルエット 3 案（背の岩の作りが違う 3 つ）
  python -I tools/models/mob/rboar_gen.py bb <案> <出力.bbmodel>
モチーフ（doc 44 §5）: 岩鯨の土地の名のある強敵。背に岩を負う大猪。突進・背を震わせる（地揺れ）・牙の突き上げ。
猪の形: 肩が高く尻が低い前重り、短い脚、楔の鼻と鼻盤、上へ反る大きな牙。骨の名前と支点は今の geo と同じ（前 = -Z、右 = -X）。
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
SKEL = json.loads((ROOT / 'tools/sources/rock_boar_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 16, 0)
PICK_V = 'A'


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def rock(name, bone, c, r, rot=(0, 0, 0), mat='rk'):
    return K.blob(name, bone, mat, c, r, 6, 4, rot=K.rot_m(*rot))


def slab(name, bone, base, up, h, w, t, lean=0.0, mat='rk'):
    """背骨に立つ平たい岩の板: base から up の向きへ高さ h、幅 w（前後）、厚み t。先は欠けて斜め。"""
    a = K._unit(up)
    return K.tube(name, bone, mat, [base - a * 2.0, base + a * h * 0.6, base + a * h + P(0, 0, lean)], [w, w * 0.8, w * 0.25], 5, flat=t / w, up=(0, 0, 1))


# ---- 胴と背 --------------------------------------------------------------
def torso(k):
    v = k['v']
    out = []
    # 肩が高い前重りの胴（前の肩の瘤 → 尻へ下がる）
    out.append(K.tube('trunk', 'body', 'hd', [P(0, 21.0, -12.0), P(0, 21.6, -6.0), P(0, 20.0, 3.0), P(0, 18.4, 10.0), P(0, 17.6, 14.0)],
                      [7.0, 9.4, 8.6, 7.4, 5.0], 12, flat=0.92, up=(1, 0, 0)))
    out.append(K.blob('shmass', 'body', 'hd', P(0, 23.4, -6.0), [8.4, 6.4, 7.0], 10, 5))  # 肩の盛り上がり
    out.append(K.blob('belly', 'body', 'hd', P(0, 14.6, 0.0), [7.0, 4.0, 10.0], 10, 4))
    if v == 'A':  # 山の稜線: 背骨に沿って大小の岩の板が 7 枚。肩で一番高い
        for i, (z, h, x, lean) in enumerate(((-9.0, 8.0, 0.6, -1.0), (-5.4, 11.0, -0.8, -1.4), (-1.8, 9.0, 0.8, 0.0), (1.8, 7.4, -0.6, 0.8), (5.4, 6.0, 0.4, 1.2), (8.6, 4.4, -0.4, 1.6), (11.4, 3.0, 0.2, 1.6))):
            y = 27.0 - max(0.0, z + 4.0) * 0.36
            out.append(slab('ridge%d' % i, 'body', P(x, y, z), P(x * 0.12, 1.0, lean * 0.12), h * 1.3, 4.6 + h * 0.36, 5.6))  # 稜線は低く長い塊、左右へ互い違いに傾く（ひれに見せない）
        for s in (-1, 1):  # 脇の小岩（左右で数が違う）
            for j in range(3 if s > 0 else 2):
                out.append(rock('flank%d%d' % (j, s > 0), 'body', P(s * 7.4, 22.4 - j * 0.8, -4.0 + j * 5.6), [3.4, 2.6, 3.8], (j * 30, j * 50, s * 20)))
    elif v == 'B':  # 大岩の甲: 背を一つの丸い大岩が覆う（苔の帽子）
        out.append(rock('boulder', 'body', P(0, 26.0, -1.0), [10.6, 7.4, 13.0], (4, 0, 0)))
        out.append(rock('boulder2', 'body', P(3.0, 31.0, 2.0), [5.4, 3.4, 6.0], (0, 20, 8)))
    else:  # C 積み石: 肩と腰に石の塚 2 つ
        for j, (z, n) in enumerate(((-5.0, 4), (8.0, 3))):
            for i in range(n):
                out.append(rock('cairn%d%d' % (j, i), 'body', P((i % 2 - 0.5) * 1.6, 25.0 + i * 3.4, z), [4.6 - i, 1.8, 4.0 - i * 0.8], (0, i * 37, (i % 2 - 0.5) * 16)))
    # 背の剛毛（肩から首へ。岩のあいだの黒い毛の房）
    for i in range(5):
        z = -12.0 + i * 1.8
        out.append(K.tube('mane%d' % i, 'body', 'mn', [P(0, 24.0 - i * 0.2, z), P((i % 2 - 0.5) * 2.0, 28.0 - i * 0.6, z - 2.0)], [1.4, 0.0], 5, tip1=True))
    return out


# ---- 頭 ------------------------------------------------------------------
def head(k):
    out = []
    h = PIV['head']
    out.append(K.tube('hsock', 'head', 'hd', [h + P(0, 1.0, 4.0), h + P(0, 0.0, -1.0)], [7.0, 6.6], 10))
    # 楔の頭: 額は広く、鼻へ下りながら細る
    out.append(K.tube('skull', 'head', 'hd', [h + P(0, 1.4, 0.0), h + P(0, 0.0, -4.4), h + P(0, -2.6, -8.4), h + P(0, -4.0, -10.6)],
                      [7.2, 6.8, 5.2, 4.2], 10, flat=0.82, up=(1, 0, 0)))
    sn = h + P(0, -4.2, -11.4)
    out.append(K.blob('disc', 'head', 'sn', sn + P(0, 0, -0.4), [4.4, 3.6, 1.2], 10, 3))  # 鼻盤
    for s in (-1, 1):
        out.append(K.blob('nost%d' % (s > 0), 'head', 'bk', sn + P(s * 1.3, 0.0, -1.4), [0.7, 1.0, 0.4], 6, 3))
        # 牙: 鼻の脇から外へ出て、上へ大きく反る（左右で長さが違う）
        ln = 1.0 if s > 0 else 0.8
        b0 = sn + P(s * 3.0, -1.2, 2.4)
        out.append(K.tube('tusk%d' % (s > 0), 'head', 'tk', [b0 - P(s * 1.6, 0, -1.0), b0 + P(s * 2.0, -0.6, -1.2) * ln, b0 + P(s * 4.0, 3.0, -2.0) * ln, b0 + P(s * 4.2, 7.6, -0.6) * ln],
                          [1.4, 1.3, 1.0, 0.0], 6, tip1=True))
        e = h + P(s * 4.6, 0.6, -5.0)
        out.append(K.blob('eye%d' % (s > 0), 'head', 'gl', e, [0.8, 0.6, 0.7], 6, 3))
        out.append(K.tube('brow%d' % (s > 0), 'head', 'rk', [e + P(-s * 1.4, 1.6, 0.6), e + P(s * 1.6, 1.4, -0.8)], [1.2, 0.8], 5))
        out.append(K.tube('ear%d' % (s > 0), 'head', 'hd', [h + P(s * 4.6, 4.0, 1.4), h + P(s * 7.6, 6.0, 3.0)], [1.8, 0.0], 6, flat=0.4, up=(0, 0, 1), tip1=True))
    out.append(rock('hrock', 'head', h + P(0.8, 5.0, -1.6), [3.0, 2.0, 3.4], (10, 30, 8)))  # 額の岩の瘤
    return out


# ---- 脚・尾 --------------------------------------------------------------
def limbs(k):
    out = []
    for nm in ('fore_l', 'fore_r', 'hind_l', 'hind_r'):
        l = PIV[nm]
        s = 1 if l[0] > 0 else -1
        fore = nm.startswith('fore')
        kn = l + P(s * 0.8, -7.0, 1.0 if fore else -1.8)
        ft = P(l[0] + s * 1.2, 1.6, l[2] + (-0.6 if fore else 0.6))
        out.append(K.blob(nm + '_mass', nm, 'hd', l + P(s * 0.6, -1.4, 0), [4.4, 5.6, 5.0], 8, 4))
        out.append(K.tube(nm + '_u', nm, 'hd', [l + P(0, 2.0, 0), l, kn], [4.0, 3.8, 2.8], 8))
        out.append(K.tube(nm + '_l', nm, 'hd', [kn + P(0, 0.6, 0), kn, ft + P(0, 1.6, 0), ft + P(0, 0.2, -0.4)], [2.6, 2.2, 2.0, 1.8], 8))
        for j in (-1, 1):  # 割れた蹄（2 つ）
            out.append(K.blob('%s_hoof%d' % (nm, j > 0), nm, 'bk', ft + P(j * 0.9, 0.4, -0.8), [1.3, 1.6, 2.0], 6, 3))
    t = PIV['tail']
    out.append(K.tube('tailb', 'tail', 'hd', [t + P(0, 0.6, -1.0), t, t + P(0, -3.6, 1.6), t + P(0, -6.0, 1.4)], [1.4, 1.2, 0.8, 0.6], 5))
    out.append(K.tube('tuft', 'tail', 'mn', [t + P(0, -5.4, 1.4), t + P(0.4, -8.6, 1.8)], [1.4, 0.0], 5, tip1=True))
    return out


def build(v=None):
    v = v or PICK_V
    k = dict(v=v)
    return torso(k) + head(k) + limbs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 山の稜線（背骨に沿う岩の板 7 枚、肩で一番高い）',
         'B': 'B 大岩の甲（背を一つの丸い大岩が覆う）',
         'C': 'C 積み石（肩と腰に石の塚）'}


def sil_sheet(out):
    views = [('前', 0, 0), ('横', 90, 0), ('後ろ斜め', 150, 20)]
    W, H = 380, 320
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    res = []
    for r, v in enumerate('ABC'):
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
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/rock_boar_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='rock_boar_' + sys.argv[2])
        print('parts', len(F), 'tris', tri_count(F))
