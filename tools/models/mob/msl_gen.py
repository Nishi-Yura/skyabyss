# -*- coding: utf-8 -*-
"""乗り物「星の山猫」mount_star_lynx のメッシュの出発点（12/07。敵の水準へ。道具は lordmesh.py）。

  python -I tools/models/mob/msl_gen.py bb <出力.bbmodel>
形は 12/03 の箱のモデルの大きさと骨のまま。鞍の上面は y 27.0（MountLook.seat 1.637）。
太い脚と大きな足、頬の毛の房、先に房毛のある三角の耳、上へ巻く短い尾。背に星座（星の玉と、それを結ぶ光る線は絵）。前は -Z。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
GEO = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/mount_star_lynx_lowpoly.geo.json'
VIEW_C = (0, 22, -2)
STAGE = 1
SEAT_TOP = 27.0



def P(*a):
    return np.array(a, float)


def skeleton(stage=None):
    bones = json.loads(GEO.read_text(encoding='utf-8'))['minecraft:geometry'][0]['bones']
    return [{'name': b['name'], 'parent': b.get('parent'), 'pivot': [float(x) for x in b.get('pivot', [0, 0, 0])]} for b in bones]


# 胴の輪: z, 半幅, 背の高さ, 腹の高さ（尻が肩より高い山猫の背）
# 12/14 遅く: 馬の背丈に見えたので、背（鞍）はそのまま腹を 2〜3 下げて胸を深く・胴を少し太く（見える脚を短く）
TORSO = [(-13.0, 5.6, 25.8, 14.6), (-9.5, 7.0, 26.0, 12.2), (-4.5, 7.2, 25.6, 12.6), (0.5, 6.8, 25.4, 13.4),
         (5.5, 7.0, 26.0, 14.0), (9.5, 6.8, 26.6, 15.0), (13.0, 5.4, 26.4, 17.0)]


def ring(z, w, yt, yb, n=12):
    yc = (yt + yb) / 2
    h = (yt - yb) / 2
    return [P(w * np.cos(2 * np.pi * j / n), yc + h * np.sin(2 * np.pi * j / n), z) for j in range(n)]


def surf(z, deg, lift=0.0):
    """胴の表面の点（z と、断面の角度。0 = +x、90 = 背）。"""
    zs = [r[0] for r in TORSO]
    w = np.interp(z, zs, [r[1] for r in TORSO])
    yt = np.interp(z, zs, [r[2] for r in TORSO])
    yb = np.interp(z, zs, [r[3] for r in TORSO])
    a = np.radians(deg)
    yc, h = (yt + yb) / 2, (yt - yb) / 2
    return P((w + lift) * np.cos(a), yc + (h + lift) * np.sin(a), z)


# 星座: 肩の上（4 つ）・尻の上（4 つ）・左右の脇（3 つずつ、鞍の布の下）。絵の線は SEGS を結ぶ
STAR_ZA = [(-11.6, 140), (-9.0, 102), (-6.2, 62), (-10.4, 40),
           (8.6, 125), (11.0, 85), (10.0, 40), (12.4, 58),
           (-3.0, 205), (1.2, 222), (5.4, 200),
           (-3.0, -25), (1.2, -42), (5.4, -20)]
STARS = [tuple(surf(z, a, 0.15)) for z, a in STAR_ZA]
SEGS = [(0, 1), (1, 2), (2, 3), (4, 5), (5, 6), (6, 7), (8, 9), (9, 10), (11, 12), (12, 13)]


def star(name, bone, z, deg, r):
    """胴の面に貼る 4 つ角の星（中が盛り上がる双角錐。角は胴の面に沿って伸びる）。"""
    c = surf(z, deg, 0.1)
    c2 = surf(z, deg, 1.1)
    nrm = K._unit(c2 - c)
    t1 = K._unit(np.cross(nrm, P(0, 0, 1)))
    t2 = np.cross(nrm, t1)
    V = [c + nrm * 0.9, c - nrm * 0.8]
    for j in range(8):
        a = np.pi / 4 * j
        rr = r if j % 2 == 0 else r * 0.34
        V.append(c + nrm * 0.12 + rr * (np.cos(a) * t1 + np.sin(a) * t2))
    F = []
    for j in range(8):
        a_, b_ = 2 + j, 2 + (j + 1) % 8
        F.append([0, a_, b_])
        F.append([1, b_, a_])
    return K.Part(name, bone, 'gl', V, F).orient()


def body_parts():
    out = []
    torso = K.loft('torso', 'body', 'fu', [ring(*r) for r in TORSO])
    # 12/14 Blockbench: 肩甲骨の 2 つの盛り上がり（肩の輪の背の左右の点を上へ）
    sh = (np.abs(torso.V[:, 2] + 9.5) < 0.01) & (np.abs(np.abs(torso.V[:, 0]) - 3.2) < 0.05) & (torso.V[:, 1] > 23.0)
    torso.V[sh, 1] += 0.8
    # 12/14 遅く Blockbench: 胸の竜骨（肩の輪の腹の 3 点）を前脚の間へ 1 下げる
    kl = (np.abs(torso.V[:, 2] + 9.5) < 0.01) & (torso.V[:, 1] < 15.0)
    torso.V[kl, 1] -= 1.0
    out.append(torso)
    # 鞍（濃い革）。上面 = SEAT_TOP
    out.append(K.blob('saddle', 'body', 'le', P(0, SEAT_TOP - 1.0, 1.4), [5.4, 1.0, 4.4], 10, 4))
    out.append(K.tube('pommel', 'body', 'le', [P(0, SEAT_TOP - 0.7, -2.4), P(0, SEAT_TOP + 0.9, -2.8)], [1.3, 0.9], 6))
    out.append(K.tube('cantle', 'body', 'le', [P(-4.0, SEAT_TOP - 0.5, 5.2), P(0, SEAT_TOP + 0.8, 5.7), P(4.0, SEAT_TOP - 0.5, 5.2)], [0.8, 1.0, 0.8], 5))
    out.append(K.blob('saddlecloth', 'body', 'cl', P(0, 25.4, 1.4), [7.0, 1.3, 5.4], 12, 4))
    out.append(K.tube('girth', 'body', 'le', [surf(1.4, d, 0.45) for d in (115, 165, 220, 270, 320, 15, 65)],  # 12/14 付け根: 腹の下へ垂れないよう胴の面へ沿わせる
                      [0.5] * 7, 5, flat=0.5))
    for i, (z, a) in enumerate(STAR_ZA):
        out.append(star('star_%d' % i, 'body', z, a, 1.9 if i % 4 == 1 else 1.4))
    return out


def head_parts():
    out = []
    out.append(K.tube('neck', 'neck', 'fu', [P(0, 22.4, -9.8), P(0, 24.2, -12.4), P(0, 25.6, -14.4)], [5.2, 4.7, 4.0], 9))
    # 頭: 丸く横に広い頭骨と短く平たい鼻面（犬のように長くしない）
    out.append(K.blob('skull', 'head', 'fu', P(0, 27.4, -16.8), [5.0, 3.8, 3.8], 12, 7))
    # 猫の口元: 左右 2 つの髭の膨らみ（白）と小さな逆三角の鼻、下に小さな顎
    for s in (-1, 1):
        out.append(K.blob('pad_' + ('l' if s < 0 else 'r'), 'head', 'cr', P(0.95 * s, 25.7, -19.9), [1.35, 1.0, 1.1], 7, 4))
    out.append(K.blob('nose', 'head', 'no', P(0, 26.7, -20.9), [0.85, 0.5, 0.45], 6, 3))
    out.append(K.blob('chin', 'head', 'cr', P(0, 24.5, -19.2), [1.3, 0.7, 1.0], 7, 4))
    for s in (-1, 1):
        sd = 'l' if s < 0 else 'r'
        # 頬の毛の房: 横へ張って下へ尖る 2 枚重ね
        out.append(K.tube('ruff_' + sd, 'head', 'cr', [P(3.4 * s, 26.2, -17.4), P(5.4 * s, 24.0, -16.6), P(5.8 * s, 20.4, -14.8)], [2.8, 2.3, 0.0], 6, flat=0.4, tip1=True))
        out.append(K.tube('ruffb_' + sd, 'head', 'fu', [P(3.8 * s, 27.0, -15.2), P(6.0 * s, 25.4, -14.6), P(7.0 * s, 22.8, -13.8)], [2.4, 1.9, 0.0], 6, flat=0.4, tip1=True))
        # 前を向いた大きな目
        # 猫の目: 大きなアーモンド形を外へ吊り上げる（縦の瞳は絵）
        out.append(K.blob('eye_' + sd, 'head', 'ey', P(2.2 * s, 27.9, -19.7), [1.25, 0.8, 0.6], 6, 4, rot=K.rot_m(0, 0, 18 * s)))
        out.append(K.blob('brow_' + sd, 'head', 'fu', P(2.3 * s, 29.0, -19.2), [1.4, 0.5, 0.8], 6, 3))
        # 耳: 高い三角、先に長い黒の房毛
        b0 = P(3.0 * s, 29.6, -16.0)
        ear = K.tube('ear_' + sd, 'head', 'fu', [b0, b0 + P(0.6 * s, 2.8, 0.2), b0 + P(1.0 * s, 5.4, 0.4)], [2.6, 1.7, 0.3], 4, flat=0.45)
        # 広い面を前へ向ける（耳の縦の軸のまわりに 90 度。少し外へ開く 20 度を足す）
        a = np.radians(90 - 20 * s)
        dx, dz = ear.V[:, 0] - b0[0], ear.V[:, 2] - b0[2]
        ear.V[:, 0] = b0[0] + dx * np.cos(a) + dz * np.sin(a)
        ear.V[:, 2] = b0[2] - dx * np.sin(a) + dz * np.cos(a)
        out.append(ear)
        out.append(K.tube('tuft_' + sd, 'head', 'so', [b0 + P(1.0 * s, 5.0, 0.4), b0 + P(0.9 * s, 6.9, 0.6), b0 + P(0.5 * s, 8.4, 0.9)], [0.6, 0.35, 0.0], 4, tip1=True))
    return out


def tail_parts():
    # 短い尾（先が黒い）
    return [K.tube('tail', 'tail', 'fu', [P(0, 24.6, 11.6), P(0, 25.8, 14.0), P(0, 26.4, 16.0)], [2.3, 2.1, 1.9], 8),
            K.tube('tailtip', 'tail', 'so', [P(0, 26.2, 15.6), P(0, 27.4, 17.2), P(0, 28.4, 18.1)], [1.9, 1.5, 0.0], 8, tip1=True)]


def leg_parts():
    out = []
    for nm, x, z, zk in (('fl', 3.6, -10.4, -10.8), ('fr', -3.6, -10.4, -10.8), ('bl', 3.6, 8.4, 11.0), ('br', -3.6, 8.4, 11.0)):
        up, lo = 'leg_' + nm, 'leg_' + nm + '_lo'
        s = float(np.sign(x))
        back = nm[0] == 'b'
        top = P(x, 23.0, z)
        knee = P(x * 1.02, 10.0, zk)
        if back:
            # 太い腿が後ろへ張り、飛節が後ろへ折れて前へ戻る長い後脚
            out.append(K.tube('thigh_' + nm, up, 'fu', [top, P(x * 1.15, 16.6, z + 3.8), knee + P(0, -0.6, 0)], [5.2, 4.4, 1.8], 9))  # 12/14 遅く: 腿を太く胴の脇へかぶせる  # 12/14 付け根: 腿の端を細く脛の中へ
            sh = K.tube('shin_' + nm, lo, 'fu', [knee + P(0, 2.8, 0), P(x, 5.8, zk + 2.8), P(x, 1.8, zk - 0.4)], [2.6, 1.8, 1.9], 8)  # 12/14 遅く: 飛節を後ろへ強く折る（Blockbench でさらに後ろへ）  # 12/14 付け根: 脛の頭を腿の中へ
            sh.V[8:16] += P(0, 0, 0.7)   # Blockbench: 飛節の輪をそのまま後ろへ
            out.append(sh)
        else:
            # 前脚は太い前腕がまっすぐ下りる
            th = K.tube('thigh_' + nm, up, 'fu', [top, P(x * 1.12, 16.0, z + 1.8), knee + P(0, -0.6, 0)], [4.8, 3.6, 1.7], 9)  # 12/14 遅く: 前腕の上を太く、肘を少し後ろへ（Blockbench で肘の輪を後ろ下へ）  # 12/14 付け根: 腿の端を細く脛の中へ
            th.V[9:18] += P(-0.4 * s, -0.6, 0.9)   # Blockbench: 肘の輪をそのまま後ろ下へ（12/14 遅く 2: 正面で内へ 0.4）
            out.append(th)
            # 脛は膝で太く、足首へ向けて細くなり、足先で少し広がる（細長い脚に見えないように）
            out.append(K.tube('shin_' + nm, lo, 'fu', [knee + P(0, 2.8, 0), knee + P(0, -1.6, -0.3), P(x * 0.9, 4.0, zk - 0.6), P(x * 0.86, 1.8, zk - 0.6)], [2.9, 2.4, 1.2, 2.3], 8))  # 12/14 遅く: 正面で柱に見えないよう手首を細く、足を胸の下へ寄せる  # 12/14 付け根: 脛の頭を腿の中へ（膝の段を消す）
        # 大きな丸い足（雪の上を歩く）と 3 つの指の盛り上がり
        fx = x if back else x * 0.86   # 前足は胸の下へ寄せる（12/14 遅く 2 Blockbench: 前足の外の指を外へ開く）
        out.append(K.blob('paw_' + nm, lo, 'fu', P(fx, 1.1, zk - 0.9), [3.3, 1.3, 3.6], 8, 4))  # 12/14 遅く: 足を大きく
        for j, dx in enumerate((-1.3, 0.0, 1.3)):
            out.append(K.blob('toe_%s%d' % (nm, j), lo, 'fu', P(fx + dx * 1.15, 1.3, zk - 3.8 + abs(dx) * 0.4) + (P(0.4 * s, 0, 0.3) if not back and dx * s > 0 else P(0, 0, 0)), [0.9, 0.85, 1.0], 6, 3))
    return out


def build(v=None, stage=None):
    return body_parts() + head_parts() + tail_parts() + leg_parts()


def tri_count(F):
    return sum(len(p.tris()) for p in F)


if __name__ == '__main__':
    if sys.argv[1] == 'bb':
        F = build()
        K.to_bb(F, skeleton(), sys.argv[2], name='mount_star_lynx')
        print('parts', len(F), 'tris', tri_count(F))
