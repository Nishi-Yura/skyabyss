# -*- coding: utf-8 -*-
"""牛頭の鍛冶番 ox_smith のメッシュの出発点（12/04 夜、docs/STYLE.md。道具は lordmesh.py）。

  python -I tools/models/mob/oxs_gen.py sil [<出力.png>]        # シルエット 3 案（胴の作りが違う 3 つ）
  python -I tools/models/mob/oxs_gen.py bb <案> <出力.bbmodel>
モチーフ（OxSmith.java）: 熔けた坑道の中ボス。大きな火ばさみで掴んで投げ、焼けた鉄の板の盾で打つ。前からの傷を盾で受ける。
人の形にしない: 前へ大きく屈んだ牛。頭は肩より前で低く、角は前へ。腕は地に届き、拳でなく蹄の手。
炉の巨人（樽の炉）と違えるため、胴は炉でなく鞴（ふいご）や金床で作る。骨の名前と支点は今の geo と同じ（前 = -Z、右 = -X）。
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
SKEL = json.loads((ROOT / 'tools/sources/ox_smith_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 24, -2)
PICK_V = 'A'


# 敵の武器（受け口の骨の形）は体と別のメッシュにする（lordmesh install → install_lowpoly.py --split。LowPolyGeoRenderer の OwnWeaponLayer が描く）
SPLIT = ('socket_main', 'socket_off')


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


# ---- 胴 ------------------------------------------------------------------
def torso(k):
    v = k['v']
    out = []
    b = PIV['body']
    out.append(K.blob('hips', 'body', 'hd', b + P(0, 1.0, 2.4), [8.6, 6.4, 7.4], 10, 5))
    # 前へ 45° 倒れた牛の胴。肩の瘤（牛の背の盛り上がり）が一番高い
    out.append(K.tube('trunk', 'torso', 'hd', [P(0, 19.0, 4.6), P(0, 25.0, 3.0), P(0, 31.0, 0.0), P(0, 36.0, -3.6), P(0, 39.0, -7.0)],
                      [8.2, 10.0, 11.0, 10.6, 8.0], 12, flat=0.92, up=(1, 0, 0)))
    out.append(K.blob('hump', 'torso', 'hd', P(0, 42.6, 0.4), [9.0, 8.4, 9.0], 10, 5))  # 牛の背の大きな瘤（頭より高い）
    if v == 'A':  # 鞴の胸: 胸から腹に革の蛇腹（5 段のひだ）、両脇に木の板、先に鉄の口
        for i in range(5):
            y = 35.0 - i * 3.0
            z = -8.4 + i * 0.8
            out.append(K.tube('fold%d' % i, 'torso', 'le', [P(-7.0 + i * 0.3, y, z + 1.0), P(0, y - 0.4, z - 1.2), P(7.0 - i * 0.3, y, z + 1.0)], [1.7, 1.9, 1.7], 6))
            if i < 4:  # ひだの谷から炉の火が漏れる（夜に胸が光る）
                out.append(K.tube('seam%d' % i, 'torso', 'gl', [P(-5.8 + i * 0.3, y - 1.5, z + 0.6), P(0, y - 1.9, z - 0.8), P(5.8 - i * 0.3, y - 1.5, z + 0.6)], [1.1, 1.3, 1.1], 5))
        # 瘤の後ろの炉の煙突（人の形から外す背の突起）と火の粉の口
        out.append(K.tube('chim', 'torso', 'ir', [P(3.0, 40.0, 4.0), P(4.4, 50.0, 7.0), P(5.0, 57.0, 8.4)], [2.8, 2.4, 2.2], 8))
        out.append(K.tube('chimcap', 'torso', 'ir', [P(5.0, 56.4, 8.4), P(5.1, 58.4, 8.7)], [3.4, 3.2], 8))
        out.append(K.blob('chimfire', 'torso', 'gl', P(5.1, 59.0, 8.7), [2.6, 1.6, 2.6], 6, 3))
        out.append(K.tube('chim2', 'torso', 'ir', [P(-3.4, 41.0, 5.0), P(-5.0, 48.0, 7.6)], [1.8, 1.4], 6))
        out.append(K.blob('chim2fire', 'torso', 'gl', P(-5.0, 48.2, 7.6), [1.4, 0.6, 1.4], 6, 3))
        for s in (-1, 1):
            out.append(K.blob('board%d' % (s > 0), 'torso', 'wd', P(s * 8.6, 29.0, -5.0), [1.4, 9.0, 4.6], 6, 3, rot=K.rot_m(-30, 0, s * 8)))
        out.append(K.tube('nozzle', 'torso', 'ir', [P(0, 21.0, -6.0), P(0, 17.0, -8.6)], [2.2, 1.2], 8))
        out.append(K.blob('ember', 'torso', 'gl', P(0, 16.6, -9.0), [1.0, 1.0, 1.0], 6, 3))
    elif v == 'B':  # 背に金床: 肩の瘤の上に鎖で括った黒い金床
        out.append(K.blob('anvil', 'torso', 'ir', P(0, 46.0, 3.0), [6.4, 3.0, 9.0], 6, 3))
        out.append(K.tube('horn', 'torso', 'ir', [P(0, 46.0, -5.0), P(0, 46.6, -11.0)], [2.6, 0.0], 6, tip1=True))
        for s in (-1, 1):
            out.append(K.tube('chain%d' % (s > 0), 'torso', 'ir', [P(s * 5.0, 46.0, 3.0), P(s * 10.0, 38.0, 1.0), P(s * 8.0, 30.0, -6.0)], 0.6, 4))
    else:  # C 煤の毛皮のたてがみ: 首から背へ長い毛の房、背に火の粉の煙突
        for i in range(6):
            z = -6.0 + i * 2.6
            out.append(K.tube('mane%d' % i, 'torso', 'hd', [P(0, 41.0 - i * 0.4, z), P((i % 2 - 0.5) * 3.0, 46.0 - i * 0.8, z + 3.0)], [2.4, 0.0], 6, tip1=True))
        out.append(K.tube('chim', 'torso', 'ir', [P(3.0, 40.0, 4.0), P(4.0, 52.0, 6.0)], [2.0, 1.6], 8))
    # 腰の革の前垂れ（鍛冶の前掛け）
    out.append(K.tube('apron', 'torso', 'le', [P(0, 26.0, -7.8), P(0, 16.0, -9.6), P(0, 8.0, -9.0), P(0, 3.6, -7.6)], [9.4, 10.6, 10.8, 10.0], 6, flat=0.2, up=(1, 0, 0)))  # 鍛冶の厚い革の前掛け: 脚の前を足首まで覆う
    for s_ in (-1, 1):  # 前掛けの横に垂れる焼けた鉄の札（左右で長さが違う）
        out.append(K.tube('tag%d' % (s_ > 0), 'torso', 'ir', [P(s_ * 10.6, 22.0, -6.6), P(s_ * 11.4, 12.0 + s_ * 2.0, -6.0)], [1.6, 1.3], 4, flat=0.4, up=(0, 0, 1)))
    for s_ in (-1, 1):  # 前掛けの革紐が背で X に交わる（後ろ姿を読ませる）
        out.append(K.tube('strap%d' % (s_ > 0), 'torso', 'le', [P(s_ * 9.4, 35.0, -5.0), P(s_ * 4.0, 41.6, 6.8), P(-s_ * 4.6, 34.0, 10.2), P(-s_ * 9.6, 25.0, 8.0)], [1.4, 1.5, 1.5, 1.4], 5))
    out.append(K.blob('buckle', 'torso', 'ir', P(0, 38.0, 9.8), [2.2, 2.2, 1.4], 6, 3))
    for i, x in enumerate((-1.4, 1.4)):  # 背の紐に差した火箸（左右で少し開く）
        out.append(K.tube('btong%d' % i, 'torso', 'ir', [P(x * 0.4 - 3.0, 41.0, 10.2), P(x - 3.4, 30.0, 11.4), P(x * 1.6 - 3.6, 21.0, 11.0)], [0.8, 0.7, 0.6], 4))
    out.append(K.tube('apron_b', 'body', 'hd', [P(0, 22.0, 7.4), P(0, 12.0, 9.4), P(0, 5.0, 8.6)], [9.0, 9.6, 8.0], 6, flat=0.3, up=(1, 0, 0)))  # 後ろの毛の垂れ
    return out


# ---- 頭 ------------------------------------------------------------------
def head(k):
    out = []
    h = PIV['head']
    c = h + P(0, -6.0, -10.0)
    out.append(K.tube('neckh', 'head', 'hd', [h + P(0, -0.6, 2.4), h + P(0, -1.4, -3.0), c + P(0, 0.6, 2.4)], [6.6, 6.2, 5.4], 10))
    out.append(K.blob('skull', 'head', 'hd', c + P(0, 1.0, 0.0), [5.6, 5.0, 5.4], 10, 5))
    out.append(K.tube('muzzle', 'head', 'hd', [c + P(0, 0.0, -3.0), c + P(0, -2.0, -7.0), c + P(0, -3.0, -8.6)], [4.4, 3.8, 3.2], 10, flat=0.8))
    out.append(K.blob('nose', 'head', 'sk', c + P(0, -2.8, -9.2), [3.0, 2.0, 1.2], 8, 3))
    pts = [c + P(math.sin(a) * 1.8, -5.0 + math.cos(a) * 1.8, -9.4) for a in np.linspace(0, 2 * math.pi, 9)]
    out.append(K.tube('ring', 'head', 'ir', pts, 0.4, 4))
    for s in (-1, 1):
        # 角: 横へ出てから前へ曲がる。左は先が折れて鉄の冠を嵌める
        base = c + P(s * 4.4, 3.6, 1.0)
        hp = [base - P(s * 1.4, 0, 0), base + P(s * 7.4, 1.6, 0.8), base + P(s * 14.0, 4.0, -3.4), base + P(s * 15.4, 5.4, -11.6)]  # 大きく横へ張る角
        if s > 0:  # 左の角は先が折れ、鉄の冠を嵌める
            hp = hp[:3]
            out.append(K.blob('hcap', 'head', 'ir', hp[-1], [2.4, 2.0, 2.4], 6, 3))
        out.append(K.tube('horn%d' % (s > 0), 'head', 'hn', hp, [3.4, 2.8, 2.0, 0.0][:len(hp)], 6, tip1=(s < 0)))
        out.append(K.blob('eye%d' % (s > 0), 'head', 'gl', c + P(s * 4.0, 1.6, -3.0), [0.7, 0.5, 0.6], 6, 3))
        out.append(K.blob('ear%d' % (s > 0), 'head', 'hd', c + P(s * 6.0, 1.0, 2.4), [2.4, 1.0, 1.4], 6, 3, rot=K.rot_m(0, 0, -s * 20)))
    return out


# ---- 腕と脚 --------------------------------------------------------------
def limbs(k):
    out = []
    for nm, s in (('arm_l', 1), ('arm_r', -1)):
        a = PIV[nm]
        out.append(K.blob(nm + '_sh', nm, 'hd', a + P(-s * 1.6, -1.0, 0.4), [6.2, 6.6, 6.6], 10, 5))
        el = a + P(s * 3.0, -12.6, -2.0)
        wr = el + P(s * 0.4, -14.0, -3.4)
        out.append(K.tube(nm + '_u', nm, 'hd', [a + P(-s * 0.6, 2.0, 0.4), a, el], [5.6, 5.4, 4.2], 9, flat=0.9))
        out.append(K.tube(nm + '_f', nm, 'hd', [el + P(0, 1.4, 0.4), el, wr], [4.4, 4.0, 3.4], 9, flat=0.9))
        out.append(K.blob(nm + '_hoof', nm, 'hf', wr + P(0, -1.6, -0.4), [3.0, 2.6, 3.0], 8, 4))  # 蹄の手（指は 2 つに割れる）
        out.append(K.tube(nm + '_cuff', nm, 'le', [wr + P(0, 3.6, 0.6), wr + P(0, 1.6, 0.2)], [3.8, 3.6], 8))
        if s < 0:  # 右: 長い火ばさみ。先が赤く焼ける
            g = wr + P(0, -1.6, 0)
            for j, dx in enumerate((-0.8, 0.8)):
                out.append(K.tube('tong%d' % j, 'socket_main', 'ir', [g + P(dx, 2.6, 2.0), g, g + P(dx * 1.6, -6.0, -8.0), g + P(dx * 2.6, -9.0, -13.0), g + P(dx * 1.0, -9.4, -16.0)], [0.7, 0.7, 0.7, 0.8, 0.6], 5))
            out.append(K.blob('tongjaw', 'socket_main', 'hot', g + P(0, -9.2, -14.6), [2.4, 1.4, 2.2], 6, 3))
            out.append(K.blob('pivot', 'socket_main', 'ir', g + P(0, -3.2, -4.4), [1.4, 1.4, 1.4], 6, 3))
        else:  # 左: 焼けた鉄の板の盾。縁は黒く、中は赤く焼ける。牛の頭の印の鋲
            g = wr + P(1.0, -1.0, -2.6)
            out.append(K.blob('shield', 'socket_off', 'hot', g + P(1.0, 0.0, -3.2), [1.6, 11.0, 8.4], 6, 3, rot=K.rot_m(10, -20, 0)))
            out.append(K.blob('shrim', 'socket_off', 'ir', g + P(1.6, 0.0, -3.0), [1.3, 12.0, 9.2], 6, 3, rot=K.rot_m(10, -20, 0)))
            for i, (dy, dz) in enumerate(((6.0, -1.0), (-6.0, -1.0), (0.0, -9.0), (0.0, 4.6))):
                out.append(K.blob('rivet%d' % i, 'socket_off', 'ir', g + P(-0.4, dy, dz - 3.0), [1.0, 1.0, 1.0], 6, 3))
    for nm, s in (('leg_l', 1), ('leg_r', -1)):
        l = PIV[nm]
        out.append(K.blob(nm + '_th', nm, 'hd', l + P(s * 0.6, -1.6, 0.6), [5.8, 6.8, 6.6], 10, 5))
        kn = l + P(s * 1.2, -8.0, -3.0)
        hk = P(l[0] + s * 1.6, 6.0, l[2] + 2.4)  # 牛の後ろ脚の逆の膝（飛節）
        ft = P(l[0] + s * 1.8, 1.4, l[2] - 0.6)
        out.append(K.tube(nm + '_u', nm, 'hd', [l + P(0, 1.6, 0.4), l, kn], [5.4, 5.2, 4.2], 9))
        out.append(K.tube(nm + '_l', nm, 'hd', [kn + P(0, 1.0, 0.4), kn, hk, ft + P(0, 1.4, 0)], [4.2, 4.0, 3.0, 2.8], 9))
        out.append(K.blob(nm + '_hoof', nm, 'hf', ft + P(0, -0.4, -0.6), [3.4, 1.8, 3.8], 8, 4))
    # 尾（腰から垂れる房）
    out.append(K.tube('tail', 'body', 'hd', [PIV['body'] + P(0, 2.0, 8.6), PIV['body'] + P(0, -6.0, 12.0), PIV['body'] + P(0.6, -12.0, 12.6)], [1.2, 0.9, 0.0], 5, tip1=True))
    return out


def build(v=None):
    v = v or PICK_V
    k = dict(v=v)
    return torso(k) + head(k) + limbs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'A': 'A 鞴の胸（革の蛇腹と木の板、腹の先に鉄の口）',
         'B': 'B 背に鎖で括った金床',
         'C': 'C 煤のたてがみと背の煙突'}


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
            im = K.render(F, yaw, pit, (W, H), 5.0, VIEW_C, flat=(200, 190, 180))
            pl = K.render([], yaw, pit, (W, H), 5.0, VIEW_C, bg=(0, 0, 0, 0), extra=[(p, (90, 130, 200)) for p in K.player_box(-22, -8)])
            im.alpha_composite(pl)
            sheet.paste(im, (i * W, y + 30))
        res.append((v, tri_count(F)))
    sheet.save(out)
    print(out, res)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/ox_smith_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='ox_smith_' + sys.argv[2])
        print('parts', len(F), 'tris', tri_count(F))
