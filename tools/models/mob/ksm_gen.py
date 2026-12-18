# -*- coding: utf-8 -*-
"""塩の王 king_salt のメッシュの出発点（12/04、docs/STYLE.md 第 3・5 章。見本は骨の王 kbm_gen.py・灰の王 kam_gen.py）。

  python -I tools/models/mob/ksm_gen.py sil [<出力.png>]        # シルエット 3 案
  python -I tools/models/mob/ksm_gen.py bb <案> <出力.bbmodel>   # 出発点を Blockbench（free）へ。開くのは ksm.py open
モチーフ（12/03 の箱の版 晶冠の王 から残すもの）: 白い塩の法衣（層の線と金の縫い目）、頭の上を回る青緑の晶の冠（太さ違い・1 本は折れて
欠片が浮く）、肩の晶 1 組、浮く手（晶の爪）、胸と手の宝石、顔は左 = 大きな縦の裂け目・右 = 小さな点、左頬の晶と涙の筋。
冠の骨（crown）は待機で y 軸のまわりを回るので、晶は冠の支点の軸のまわりに並べる。骨の名前と支点は今の geo と同じ。座標は geo と同じ（前 = -Z）。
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
from kam_gen import shell, loop_tube, ring  # noqa: E402  殻・環・輪の汎用の形

ROOT = Path(__file__).resolve().parents[3]
SKEL = json.loads((ROOT / 'tools/sources/king_salt_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
CROWN = np.array([0.0, 46.8, 0.72])


def skeleton(c=0):
    return SKEL['c%d' % c]['bones']


def P(*a):
    return np.array(a, float)


def crystal(name, bone, mat, base, d, ln, r, sides=6, ph=0.0):
    """六角の晶（根元は少し細く、先は尖る）。d = 向き。"""
    d = K._unit(d)
    return K.tube(name, bone, mat, [base - d * r * 0.8, base + d * ln * 0.18, base + d * ln * 0.72, base + d * ln],
                  [r * 0.75, r, r * 0.92, 0.0], sides, tip1=True, phase=ph)


def robe(k):
    """v3: 法衣 = 下へ細って浮く塩の雫（地に着かない。灰の王の鐘形と違う体つき）。
    前の体 robe_f0 は閉じた雫、後ろ robe_b0 は背から垂れる塩の板の尾。左の腹から晶の群れ、脚の骨には垂れる晶。"""
    out = [K.blob('waist', 'body', 'sa2', P(0, 22.4, 1.0), [5.0, 3.0, 4.2], 10, 4)]
    out.append(loop_tube('belt', 'body', 'au', 0, 23.0, 1.0, 5.3, 4.5, 0.6, 16, 4))
    prof = [(24.2, 4.6, 3.8), (19.6, 6.8, 5.4), (14.0, 6.2, 5.0), (9.0, 4.4, 3.8), (5.4, 2.2, 2.0)]
    jit = [0.0, 0.5, -0.3, 0.7, -0.2, 0.4, -0.5, 0.2, 0.6, -0.4, 0.3, -0.1]
    rings_ = []
    for r_, (y, rx, rz) in enumerate(prof):
        rg = ring(0, y, 1.0, rx, rz, 12, math.pi / 12 + 0.35 * r_)
        for m in range(len(rg)):
            d = rg[m] - P(0, y, 1.0)
            rg[m] = rg[m] + d * (jit[(m + 3 * r_) % 12] * 0.09)
            rg[m][1] += jit[(m * 5 + r_) % 12] * 0.5 * (r_ >= 3)
        rings_.append(rg)
    out.append(K.loft('robe_f0', 'robe_f', 'sa', rings_, tip1=P(0.6, 1.8, 0.8)))
    out.append(loop_tube('robe_band', 'robe_f', 'au', 0, 19.0, 1.0, 6.85, 5.45, 0.45, 18, 4))
    rows_b = [(23.0, 4.6, 4.2, 1.2), (16.0, 6.4, 5.6, 1.6), (9.0, 5.0, 5.0, 2.2), (4.4, 3.4, 4.2, 2.8)]
    hb = [2.6, 0.0, 3.4, 0.8, 4.0, 0.4, 3.0, 0.0, 2.2]
    out.append(shell('robe_b0', 'robe_b', 'sa2', -64, 64, rows_b, 9, 0.7, hem=lambda j: hb[j]))
    # 左の腹から斜め下へ生える晶の群れ（非対称）
    for i, (x, y, z, ln, r, d) in enumerate(((-6.0, 15.0, -1.8, 7.0, 1.4, P(-0.9, -0.5, -0.3)),
                                            (-6.4, 11.0, 0.8, 4.6, 1.0, P(-1.0, -0.8, 0.1)),
                                            (-4.4, 9.4, -2.6, 3.6, 0.8, P(-0.6, -1.0, -0.6)))):
        out.append(crystal('hemc%d' % i, 'robe_f', 'cr', P(x, y, z), d, ln, r))
    # 脚の骨: 雫の底から垂れる晶（歩くと揺れる）
    for s, lg, ln in ((-1, 'leg_l', 6.6), (1, 'leg_r', 4.8)):
        out.append(crystal(lg + '_sh', lg, 'cr', P(s * 1.4, 8.6, 0.8), P(s * 0.25, -1.0, 0.0), ln, 0.9))
    return out


def torso(k):
    """胸: 上へ細る塩の外套（肩は丸い塊）+ 金の縫い目の帯 + 胸の宝石 + 肩の晶 1 組。"""
    prof = [(24.6, 4.4, 3.6), (28.0, 5.6, 4.4), (32.0, 6.4, 4.8), (36.0, 6.8, 4.8), (39.0, 6.0, 4.2), (41.0, 3.6, 3.0)]
    rings_ = [ring(0, y, 1.0, rx * k['w'], rz, 10, math.pi / 10, 0.15) for y, rx, rz in prof]
    out = [K.loft('mantle', 'chest', 'sa2', rings_)]  # v3: 胴は灰がかった塩（白は肩掛けと雫に）
    for s in (-1, 1):
        out.append(K.blob('shoulder%d' % (s > 0), 'chest', 'sa2', P(s * 6.0 * k['w'], 38.4, 1.0), [2.6, 2.2, 3.0], 8, 4,  # v3: 小さく灰へ（白い箱に見えた）
                          fn=lambda p, d: p + P(0, 0.6, 0) * max(0, d[1])))
    # 金の縫い目: 胸の前の V と腰の帯
    v = [P(-5.2 * k['w'], 39.6, -2.4), P(-2.6, 33.0, -4.5), P(0, 29.0, -4.4), P(2.6, 33.0, -4.5), P(5.2 * k['w'], 39.6, -2.4)]
    out.append(K.tube('seam_v', 'chest', 'au', v, 0.42, 4, phase=math.pi / 4))
    out.append(K.blob('gem', 'chest', 'gl', P(0, 33.6, -4.6), [1.5, 1.9, 0.9], 4, 3, rot=K.rot_m(0, 0, 45)))
    out.append(K.blob('gem_set', 'chest', 'au', P(0, 33.6, -4.2), [2.0, 2.4, 0.7], 4, 3, rot=K.rot_m(0, 0, 45)))
    # v2: 肩掛け（塩の層が肩から胸の上へ垂れる殻。裾は金）: 円筒の胴の広い面を割る
    sw = k['w']
    rows = [(41.2, 4.2 * sw, 3.4, 1.0), (39.4, 7.4 * sw, 5.4, 1.0), (36.6, 8.0 * sw, 5.9, 1.0), (34.4, 7.6 * sw, 5.6, 1.0)]
    hs = [0.0, 1.4, 0.5, 2.0, 0.2, 1.2, 0.0, 1.8, 0.6, 1.0, 0.0, 1.6, 0.3]
    out.append(shell('shawl', 'chest', 'sa', -180, 180, rows, 13, 0.7, hem=lambda j: -hs[j]))
    out.append(loop_tube('shawl_hem', 'chest', 'au', 0, 34.9, 1.0, 7.6 * sw, 5.6, 0.4, 18, 4))
    # v2: 背の晶の群れ（左寄り・大小 4 本、背骨の線から斜め後ろ上へ）
    for i, (x, y, ln, r, dx) in enumerate(((-2.0, 35.0, 10.0, 1.8, -0.5), (1.2, 33.6, 6.6, 1.3, 0.4), (-3.8, 31.6, 5.0, 1.0, -0.9), (0.2, 30.4, 3.6, 0.8, 0.1))):
        out.append(crystal('bkc%d' % i, 'chest', 'cr', P(x, y, 5.0), P(dx, 0.9, 0.8), ln * k['cr'], r))
    # 肩の晶 1 組: 左は太く長く、右は細く外へ倒れる
    out.append(crystal('shc0', 'chest', 'cr', P(-7.0 * k['w'], 39.4, 1.4), P(-0.35, 1.0, 0.3), 9.5 * k['cr'], 1.9))
    out.append(crystal('shc0b', 'chest', 'cr', P(-5.4 * k['w'], 39.6, 2.6), P(-0.1, 1.0, 0.5), 5.5 * k['cr'], 1.1))
    out.append(crystal('shc1', 'chest', 'cr', P(7.0 * k['w'], 39.2, 1.2), P(0.6, 1.0, 0.2), 6.5 * k['cr'], 1.2))
    return out


def head(k):
    """頭: 上下に長い塩の面（鼻・口なし、顎は細い）。左目 = 大きな縦の裂け目、右目 = 小さな点。左頬の晶と涙の筋。"""
    hy = k['hy']
    out = [K.blob('face', 'head', 'sa', P(0, hy, -0.6), [3.5, 4.8, 3.6], 8, 5,
                  fn=lambda p, d: p - P(0, 1.2, 0) * max(0, -d[1]) ** 2 + P(0, 0, -0.7) * max(0, -d[2]) * max(0, 1 - abs(d[1])))]
    out.append(K.blob('eyeL_s', 'head', 'sk', P(-1.4, hy + 0.6, -4.0), [0.95, 2.6, 0.6], 6, 4, rot=K.rot_m(0, 0, 8)))
    out.append(K.blob('eyeL', 'head', 'gl', P(-1.4, hy + 0.4, -4.4), [0.45, 2.0, 0.3], 4, 3, rot=K.rot_m(0, 0, 8)))
    out.append(K.blob('eyeR_s', 'head', 'sk', P(1.7, hy + 1.3, -3.85), [0.8, 0.8, 0.5], 6, 4))
    out.append(K.blob('eyeR', 'head', 'gl', P(1.7, hy + 1.3, -4.25), [0.4, 0.4, 0.25], 4, 3))
    out.append(crystal('cheek', 'head', 'cr', P(-2.8, hy - 1.2, -2.6), P(-0.6, 0.5, -0.5), 2.8, 0.6))
    out.append(K.tube('tear', 'head', 'au', [P(-1.4, hy - 1.4, -4.1), P(-1.45, hy - 3.2, -3.6)], 0.25, 4, flat=0.6))
    out.append(K.blob('skull', 'head', 'sa2', P(0, hy + 2.4, 0.6), [3.0, 2.0, 3.2], 8, 4))
    # 冠（crown）: 冠の支点の軸のまわりを回る晶の輪。太さと長さを不揃いに、2 番は折れて欠片 3 つが浮く
    out.append(K.loft('crown_ring', 'crown', 'au', [ring(CROWN[0], CROWN[1] - 0.6, CROWN[2], 3.6, 3.6, 12, 0.0),
                                                   ring(CROWN[0], CROWN[1] + 0.3, CROWN[2], 3.9, 3.9, 12, 0.0)]))
    spec = [(0, 9.0, 1.7, 0.10), (60, 5.5, 1.0, 0.30), (125, 4.0, 1.4, 0.15), (180, 7.5, 1.3, 0.20), (240, 4.6, 0.9, 0.35), (300, 6.2, 1.2, 0.25)]
    for i, (deg, ln, r, tilt) in enumerate(spec):
        a = math.radians(deg)
        base = CROWN + P(math.sin(a) * 3.5, 0.2, -math.cos(a) * 3.5)
        d = P(math.sin(a) * tilt, 1.0, -math.cos(a) * tilt)
        if i == 2:  # 折れた晶: 短い根元 + 浮く欠片
            out.append(crystal('crn%d' % i, 'crown', 'cr', base, d, ln * 0.5, r))
            out[-1].V[-1] += 0  # 先は尖らせたまま（折れ口は絵で描く）
            for j in range(3):
                c = base + K._unit(d) * (ln * 0.75 + j * 1.6) + P(0.4 * (j - 1), 0, 0.3 * j)
                out.append(K.blob('crn%d_frag%d' % (i, j), 'crown', 'cr', c, [0.55 - 0.1 * j, 0.8 - 0.12 * j, 0.55 - 0.1 * j], 4, 3,
                                  rot=K.rot_m(20 * j, 30 * j, 15)))
        else:
            out.append(crystal('crn%d' % i, 'crown', 'cr', base, d, ln * k['cr'], r))
    return out


def hand(s, k):
    """浮く手: 上腕の位置に浮く塩の板（arm）と、晶の爪の手（fore）。手の甲に宝石。"""
    a, f = ('arm_l', 'fore_l') if s < 0 else ('arm_r', 'fore_r')
    sh = P(s * 9.6 * k['w'], 35.2, 0.6)
    out = [K.blob(a + '_plate', a, 'sa', sh, [1.8, 3.2, 2.2], 6, 4, rot=K.rot_m(0, 0, s * -12))]
    out.append(K.tube(a + '_band', a, 'au', [sh + P(0, 1.4, 0), sh + P(0, 0.8, 0)], 2.1, 6, phase=math.pi / 6))
    wr = P(s * 10.8 * k['w'], 24.6 + k.get('hand_y', 0.0), -1.0)
    out.append(K.blob(f + '_palm', f, 'sa', wr, [2.3, 2.6, 1.4], 8, 4,
                      fn=lambda p, d: p + P(0, -0.6, 0) * max(0, -d[1])))
    out.append(K.blob(f + '_cuff', f, 'au', wr + P(0, 2.4, 0.2), [2.0, 0.8, 1.6], 8, 3))
    out.append(K.blob(f + '_gem', f, 'gl', wr + P(-s * 0.1, 0.4, -1.4), [0.6, 0.8, 0.4], 4, 3, rot=K.rot_m(0, 0, 45)))
    for j in range(4):
        x = (-1.5 + j) * 1.05
        base = wr + P(x, -2.0, -0.3)
        ln = [3.6, 4.6, 4.2, 3.0][j]
        out.append(crystal('%s_cl%d' % (f, j), f, 'cr', base, P(x * 0.18, -1.0, -0.25), ln, 0.55, 5))
    out.append(crystal(f + '_th', f, 'cr', wr + P(-s * 2.2, -0.6, -0.6), P(-s * 0.7, -0.8, -0.4), 2.6, 0.5, 5))
    return out


DIMS = {
    'A': dict(w=1.0, hy=44.2, flare=1.15, cr=1.0),                # 晶冠の塔: 広がる法衣・高い冠
    'B': dict(w=1.25, hy=43.4, flare=0.9, cr=0.8, hand_y=-3.0),   # 塩柱の巨人: 肩が広く冠は低い
    'C': dict(w=0.85, hy=45.0, flare=1.4, cr=1.3, hand_y=4.0),    # 晶の尼僧: 細い肩・大きな裾・高い冠・手を胸の前へ
}


def build(v='A'):
    k = DIMS[v]
    return robe(k) + torso(k) + head(k) + hand(-1, k) + hand(1, k)


def tri_count(F):
    return sum(len(f) - 2 for p in F for f in p.F)


def sil_sheet(out):
    views = [(0, 0), (90, 0), (180, 0)]
    W, H = 300, 380
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    names = {'A': 'A 晶冠の塔（広がる法衣・高い冠）', 'B': 'B 塩柱の巨人（広い肩・低い冠）', 'C': 'C 晶の尼僧（細い肩・大きな裾）'}
    res = []
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形   前 / 横 / 後ろ' % (names[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (yaw, pit) in enumerate(views):
            im = K.render(F, yaw, pit, (W, H), 5.0, (0, 30, 0), flat=(214, 206, 190))
            pl = K.render([], 0, 0, (W, H), 5.0, (0, 30, 0), bg=(0, 0, 0, 0), extra=[(p, (90, 130, 200)) for p in K.player_box(-24)])
            im.alpha_composite(pl)
            sheet.paste(im, (i * W, y + 30))
        res.append((v, tri_count(F)))
    sheet.save(out)
    print(out, res)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/king_salt_mesh_sil_1204.png'))
    elif cmd == 'bb-torso':
        F = torso(DIMS['C'])
        K.to_bb(F, skeleton(0), sys.argv[2], name='king_salt_torso')
        print('parts', len(F), 'tris', tri_count(F))
    elif cmd == 'bb-v3':
        k = DIMS['C']
        F = robe(k) + head(k)[:9] + [p for p in torso(k) if p.name in ('mantle', 'shawl')]
        F = [p for p in F if p.name != 'skull'] + [p for p in head(k) if p.name == 'skull']
        K.to_bb(F, skeleton(0), sys.argv[2], name='king_salt_v3')
        print('parts', len(F), 'tris', tri_count(F))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(0), sys.argv[3], name='king_salt_' + sys.argv[2])
        print('parts', len(F), 'tris', tri_count(F))
