# -*- coding: utf-8 -*-
"""塩の王（king_salt）の箱の模型（12/03、グループ B の 2 体目。三つの周 c0〜c2 は同じ形で骨の傾きだけ違う）。
  python -I tools/models/mob/king_salt_final.py <作業フォルダ>
  → <作業フォルダ>/king_salt_c{0,1,2}/king_salt_c{n}_F.{geo.json,png}・_glow.png
淵の王（doc 15 §淵の王の頭「塩の晶の冠」・§9.7「結晶の冠の王」）。白い塩の法衣、顔は残す（目の光る塩の面）、頭の上に六角の柱と尖った晶の冠
（真ん中の大きな晶・外へ開く晶・光る細い晶）、首もとの塩の殻と小さな晶、肩と背に生える晶、袖の先に塩の結晶の爪。前は -Z、_l は -X、
1 単位 = 1 画素（骨の位置は今の geo のまま。王は ×1.6）。
色: 塩（青みの白）/ 晶（淡い青緑）/ 法衣の縁は灰青 / 光るのは目・冠の芯・胸の晶だけ（青緑の白）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
GEO = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/king_salt_c{c}_lowpoly.geo.json'

MATS = {
    'sl': {'ramp': ['#7b8493', '#8e97a6', '#a2abb9', '#b7bfcb', '#cad0da', '#dadee6', '#e8ebf0', '#f6f7fa'], 'pat': 'plain', 'noise': 0.3},
    'cl': {'ramp': ['#5f8a86', '#719c97', '#85aea8', '#9abfb8', '#afd0c9', '#c3e0d9', '#d6eee8', '#e9f8f4'], 'pat': 'plain', 'noise': 0.2},
    'gy': {'ramp': ['#3d4452', '#485060', '#545c6d', '#616a7b', '#6f7889', '#7d8697', '#8c95a5', '#9ba4b3'], 'pat': 'cloth', 'noise': 0.3},
    'hl': {'ramp': ['#06080c', '#0a0d13', '#0e121a', '#131822', '#191f2a', '#202734', '#29313f', '#333c4b'], 'pat': 'plain', 'noise': 0.1},
    'gl': {'ramp': ['#4fb8a8', '#66ccbb', '#7fdccb', '#98e8d9', '#b2f2e6', '#cbf9f1', '#e2fdf8', '#ffffff'], 'pat': 'plain', 'noise': 0.1, 'glow': True},
}


TIPS = []


def crystal(name, bone, base, tip, w, mat='cl'):
    # 夜に晶が暗いので、肩・背・冠の晶の先に光る小さな晶を足す（12/03。晶の中に根もとを埋め、先を 1.6 伸ばす。太さは晶の 0.7）
    if mat == 'cl' and name.startswith(('sh_cry', 'back_cry', 'crown_cry')):
        d = [tip[i] - base[i] for i in range(3)]
        ln = sum(v * v for v in d) ** 0.5
        a = [base[i] + d[i] * 0.45 for i in range(3)]
        e = [tip[i] + d[i] / ln * 1.6 for i in range(3)]
        TIPS.append(seg(name + '_tip', bone, a, e, max(1.4, w * 0.7), max(1.4, w * 0.7), 'gl'))
    return seg(name, bone, base, tip, w, w, mat)


def king():
    TIPS.clear()
    b = []
    # ===== 胸: 白い法衣・灰青の襟と帯・胸の光る晶
    b += [
        Box('torso', 'chest', [-6.2, 27.4, -3.4], [6.2, 40.6, 3.6], 'sl'),
        Box('collar', 'chest', [-7.0, 38.4, -4.0], [7.0, 40.8, 4.2], 'gy'),
        Box('breast_l', 'chest', [-6.0, 31.0, -3.9], [-0.4, 38.0, -3.3], 'gy'),
        Box('breast_r', 'chest', [0.4, 31.0, -3.9], [6.0, 38.0, -3.3], 'gy'),
        Box('heart_cryst', 'chest', [-1.2, 32.4, -4.8], [1.2, 36.6, -3.8], 'gl'),
        Box('heart_cap', 'chest', [-1.8, 31.6, -4.4], [1.8, 32.6, -3.6], 'cl'),
        Box('heart_cap2', 'chest', [-1.8, 36.4, -4.4], [1.8, 37.4, -3.6], 'cl'),
    ]
    # 背と肩に生える晶
    for i, (x, y, dx, dz) in enumerate(((-3.0, 38.0, -1.2, 2.0), (2.4, 36.0, 1.0, 2.2), (-1.0, 32.0, -0.4, 2.8), (4.6, 41.0, 1.6, 1.0), (-4.8, 42.0, -1.8, 1.0))):
        b.append(crystal(f'back_cry{i}', 'chest', (x, y, 4.2), (x + dx * 2, y + 7.0 - i, 4.6 + dz * 2.6), 2.6 - i * 0.2))
    for s, nm in ((-1, 'l'), (1, 'r')):
        b.append(crystal(f'sh_cry_{nm}0', 'chest', (s * 7.4, 40.6, 0.0), (s * 11.8, 47.4, -0.4), 3.2))
        b.append(crystal(f'sh_cry_{nm}1', 'chest', (s * 8.8, 39.6, 1.8), (s * 13.0, 43.4, 3.2), 2.4))
        b.append(crystal(f'sh_cry_{nm}2', 'chest', (s * 7.0, 39.6, -2.0), (s * 10.0, 44.0, -3.8), 2.0))
    # ===== 頭: 顔を残した塩の面・首の殻・晶の冠
    b += [
        Box('neck', 'head', [-2.2, 39.8, -1.6], [2.2, 43.4, 2.8], 'sl'),
        Box('shell', 'head', [-4.6, 39.2, -3.6], [4.6, 41.6, 4.0], 'sl'),
        Box('face', 'head', [-3.8, 41.4, -3.6], [3.8, 49.0, 3.8], 'sl',
            decals={'north': [(1, 3, 'hl', 0), (2, 3, 'hl', 0), (1, 4, 'gl', 6), (2, 4, 'gl', 6), (5, 3, 'hl', 0), (6, 3, 'hl', 0), (5, 4, 'gl', 6), (6, 4, 'gl', 6), (3, 1, 'hl', 1), (4, 1, 'hl', 1), (3, 0, 'hl', 1), (4, 0, 'hl', 1)]}),
        Box('brow', 'head', [-4.2, 46.6, -4.0], [4.2, 47.8, -3.0], 'gy'),
        Box('crown_band', 'head', [-4.4, 48.4, -4.0], [4.4, 50.0, 4.2], 'gy'),
        Box('crown_core', 'head', [-1.4, 49.4, -1.4], [1.4, 59.0, 1.4], 'gl'),
    ]
    for i, (x, z, ex, ez, h) in enumerate(((0, 0, 0, 0, 13.0), (-3.0, -2.0, -3.6, -2.2, 9.6), (3.0, -2.0, 3.8, -2.0, 9.0), (-3.2, 2.0, -4.4, 2.6, 10.2), (3.2, 2.2, 4.2, 2.8, 8.6),
                                           (0.0, 3.6, 0.2, 4.4, 8.0), (0.0, -3.4, 0.0, -4.4, 7.4))):
        w = 3.6 if i == 0 else 2.6
        b.append(crystal(f'crown_cry{i}', 'crown', (x, 49.6, z), (x + ex, 49.6 + h, z + ez), w, 'cl' if i % 2 == 0 else 'sl'))
    for i, (x, z) in enumerate(((-2.0, -1.0), (2.0, -1.0), (0.0, 2.4))):
        b.append(seg(f'crown_thin{i}', 'crown', (x, 53.0, z), (x * 1.7, 60.0 + i, z * 1.6), 0.9, 0.9, 'gl'))
    # ===== 腕: 白い袖・灰青の縁・塩の晶の爪
    for s, nm, arm, fore in ((-1, 'l', 'arm_l', 'fore_l'), (1, 'r', 'arm_r', 'fore_r')):
        b += [
            Box(f'sleeve_up_{nm}', arm, [s * 6.4 - 2.4, 30.2, -2.8], [s * 6.4 + 2.4, 40.0, 3.0], 'sl'),
            Box(f'cuff_{nm}', arm, [s * 6.4 - 2.8, 29.8, -3.2], [s * 6.4 + 2.8, 31.4, 3.4], 'gy'),
            Box(f'sleeve_lo_{nm}', fore, [s * 7.6 - 2.1, 20.4, -2.4], [s * 7.6 + 2.1, 30.0, 3.0], 'sl'),
            Box(f'cuff2_{nm}', fore, [s * 7.6 - 2.5, 19.2, -2.8], [s * 7.6 + 2.5, 21.2, 3.4], 'gy'),
            Box(f'hand_{nm}', fore, [s * 7.6 - 1.8, 16.0, -2.0], [s * 7.6 + 1.8, 19.6, 2.4], 'sl'),
        ]
        for i, dz in enumerate((-1.2, 0.0, 1.2)):
            b.append(crystal(f'claw_{nm}{i}', fore, (s * 7.6 + (i - 1) * 0.9, 16.4, dz), (s * 7.6 + (i - 1) * 1.8, 10.0 - (1 if i == 1 else 0), dz - 0.8), 1.3))
    # ===== 法衣の裾と腰
    b += [
        Box('pelvis', 'body', [-5.6, 17.4, -3.2], [5.6, 27.6, 3.6], 'sl'),
        Box('sash', 'body', [-6.0, 24.2, -3.6], [6.0, 26.4, 4.0], 'gy'),
        Box('robe_f', 'robe_f', [-6.6, 6.0, -4.8], [6.6, 23.6, -2.8], 'sl'),
        Box('robe_f_panel', 'robe_f', [-2.4, 6.6, -5.2], [2.4, 21.0, -4.7], 'gy'),
        Box('robe_f_trim', 'robe_f', [-7.0, 5.6, -5.0], [7.0, 7.2, -2.6], 'gy'),
        Box('robe_b', 'robe_b', [-6.6, 5.0, 2.8], [6.6, 23.6, 5.0], 'sl'),
        Box('robe_b_trim', 'robe_b', [-7.0, 4.6, 2.6], [7.0, 6.2, 5.2], 'gy'),
    ]
    for i, (x, y) in enumerate(((-5.0, 8.0), (-1.6, 6.2), (2.2, 7.4), (5.2, 9.4))):
        b.append(crystal(f'hem_cry{i}', 'robe_f', (x, y + 0.6, -4.2), (x + 0.4, y - 3.6, -5.6), 2.0))
    # ===== 脚: 裾から出る塩の脚と晶の足
    for s, nm, leg in ((-1, 'l', 'leg_l'), (1, 'r', 'leg_r')):
        x = s * 3.4
        b += [
            Box(f'thigh_{nm}', leg, [x - 1.8, 9.0, -1.8], [x + 1.8, 21.0, 1.8], 'sl'),
            Box(f'shin_{nm}', leg, [x - 1.5, 1.4, -1.5], [x + 1.5, 9.6, 1.7], 'sl'),
            Box(f'foot_{nm}', leg, [x - 2.0, 0.0, -3.6], [x + 2.0, 2.0, 2.4], 'gy'),
        ]
    return b + TIPS


if __name__ == '__main__':
    out = Path(sys.argv[1])
    for c in (0, 1, 2):
        nm = f'king_salt_c{c}'
        d = out / nm
        d.mkdir(parents=True, exist_ok=True)
        r = build(king(), MATS, Path(str(GEO).format(c=c)), d / f'{nm}_F.geo.json', d / f'{nm}_F.png', 1,
                  f'geometry.{nm}_lowpoly', glow_png=d / f'{nm}_glow.png')
        print(nm, r)
