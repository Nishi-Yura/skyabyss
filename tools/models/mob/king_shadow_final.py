# -*- coding: utf-8 -*-
"""影の王（king_shadow）の箱の模型（12/03、グループ B の 5 体目。三つの周 c0〜c2 は同じ形で骨の傾きだけ違う）。
  python -I tools/models/mob/king_shadow_final.py <作業フォルダ>
  → <作業フォルダ>/king_shadow_c{0,1,2}/king_shadow_c{n}_F.{geo.json,png}・_glow.png
淵の王（doc 15 §淵の王の頭「白い面と頭巾」・§9.7「這いずる影」）。深い頭巾（後ろへ垂れる尖り）、目のない白い面に光る一本の割れ目、背の黒い刃の後光と
銀の輪、細い黒の長い法衣に銀の鎖と留め具、青白い細い指、足もとへ長く広がる裾（sw_train0〜13）。前は -Z、_l は -X、1 単位 = 1 画素
（骨の位置は今の geo のまま。王は ×1.6）。
色: 黒（紫がかった）/ 銀 / 面は白 / 裾の縁は暗い紫 / 光るのは面の割れ目と刃の先だけ（白）。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
GEO = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/king_shadow_c{c}_lowpoly.geo.json'

MATS = {
    'bk': {'ramp': ['#06050a', '#0a090f', '#0f0e15', '#15141c', '#1b1a24', '#22212d', '#2a2937', '#333241'], 'pat': 'cloth', 'noise': 0.3},
    'pu': {'ramp': ['#1b1030', '#241640', '#2e1c50', '#392362', '#452b74', '#523486', '#613e98', '#7149aa'], 'pat': 'cloth', 'noise': 0.3},
    'sv': {'ramp': ['#6e7381', '#838998', '#99a0af', '#afb6c4', '#c4cad6', '#d6dbe4', '#e6e9ef', '#f4f6f9'], 'pat': 'plain', 'noise': 0.25},
    'ms': {'ramp': ['#b9bcc8', '#c6c9d4', '#d3d6de', '#dfe1e8', '#e8eaef', '#f0f1f5', '#f6f7fa', '#fcfdfe'], 'pat': 'plain', 'noise': 0.2},
    'hl': {'ramp': ['#020204', '#040407', '#07070b', '#0a0a0f', '#0e0e14', '#13131a', '#191922', '#20202a'], 'pat': 'plain', 'noise': 0.1},
    'gl': {'ramp': ['#9aa0c8', '#aeb4da', '#c2c8ea', '#d4daf6', '#e4e9fc', '#f0f3ff', '#f8faff', '#ffffff'], 'pat': 'plain', 'noise': 0.1, 'glow': True},
}


def king(train_pts):
    b = []
    # ===== 胸: 黒い長い法衣・銀の鎖と留め具
    b += [
        Box('torso', 'chest', [-5.8, 27.4, -3.2], [5.8, 40.6, 3.4], 'bk'),
        Box('coat_l', 'chest', [-6.2, 28.0, -3.9], [-0.2, 39.8, -3.1], 'bk'),
        Box('coat_r', 'chest', [0.2, 28.0, -3.9], [6.2, 39.8, -3.1], 'bk'),
        Box('lapel_l', 'chest', [-4.6, 33.0, -4.2], [-0.8, 39.6, -3.8], 'pu', rot=[0, 0, -8], pivot=[-0.8, 39.6, 0]),
        Box('lapel_r', 'chest', [0.8, 33.0, -4.2], [4.6, 39.6, -3.8], 'pu', rot=[0, 0, 8], pivot=[0.8, 39.6, 0]),
        Box('collar', 'chest', [-6.2, 38.6, -3.8], [6.2, 40.8, 4.0], 'pu'),
    ]
    for i, yy in enumerate((30.0, 33.4, 36.8)):
        b.append(Box(f'clasp{i}', 'chest', [-0.9, yy, -4.4], [0.9, yy + 1.0, -4.0], 'sv'))
    b.append(seg('chain_l', 'chest', (-5.0, 38.6, -4.2), (-0.4, 30.4, -4.6), 0.8, 0.8, 'sv'))
    b.append(seg('chain_r', 'chest', (5.0, 38.6, -4.2), (0.4, 30.4, -4.6), 0.8, 0.8, 'sv'))
    # ===== 頭（head）: 深い頭巾・白い面・尖り
    b += [
        Box('neck', 'head', [-2.0, 39.8, -1.6], [2.0, 43.0, 2.8], 'bk'),
        Box('hood', 'head', [-5.0, 41.2, -3.8], [5.0, 50.8, 5.4], 'bk'),
        Box('hood_brow', 'head', [-5.4, 47.8, -4.8], [5.4, 51.2, -2.2], 'bk'),
        Box('hood_side_l', 'head', [-5.4, 41.0, -4.6], [-4.0, 49.6, -0.6], 'bk'),
        Box('hood_side_r', 'head', [4.0, 41.0, -4.6], [5.4, 49.6, -0.6], 'bk'),
        Box('hood_chin', 'head', [-4.0, 40.4, -4.8], [4.0, 42.0, -2.8], 'bk'),
        Box('mask', 'head', [-3.4, 42.0, -5.0], [3.4, 49.4, -3.9], 'ms',
            decals={'north': [(3, y, 'gl', 7) for y in range(1, 6)] + [(2, 5, 'gl', 7), (4, 2, 'gl', 7)] + [(x, 6, 'hl', 1) for x in (1, 2)]}),
    ]
    # 後ろへ垂れる尖り
    b.append(seg('hood_tail0', 'head', (0, 49.4, 4.0), (0, 50.6, 9.0), 4.2, 4.2, 'bk'))
    b.append(seg('hood_tail1', 'head', (0, 50.6, 8.8), (0, 47.4, 14.0), 3.0, 3.0, 'pu'))
    b.append(seg('hood_tail2', 'head', (0, 47.4, 13.8), (0, 42.0, 17.4), 1.8, 1.8, 'bk'))
    # ===== 背の黒い刃の後光と銀の輪（crown 骨）
    for i in range(10):
        a = math.radians(i * 36 + 18)
        x, y = math.cos(a), math.sin(a)
        r0, r1 = 9.0, 17.0 + (i % 2) * 4.0
        cy = 47.0
        b.append(seg(f'blade{i}', 'crown', (x * r0, cy + y * r0, 6.4), (x * r1, cy + y * r1, 6.4), 1.8, 0.8, 'bk'))
        b.append(seg(f'blade_tip{i}', 'crown', (x * (r1 - 1.6), cy + y * (r1 - 1.6), 6.4), (x * (r1 + 1.0), cy + y * (r1 + 1.0), 6.4), 0.8, 0.8, 'gl' if i % 2 == 0 else 'sv'))
    for i in range(12):
        a0, a1 = math.radians(i * 30), math.radians(i * 30 + 32)
        b.append(seg(f'ring{i}', 'crown', (math.cos(a0) * 8.0, 47.0 + math.sin(a0) * 8.0, 5.6), (math.cos(a1) * 8.0, 47.0 + math.sin(a1) * 8.0, 5.6), 0.9, 0.9, 'sv'))
    # ===== 腕: 長い黒い袖・青白い細い指
    for s, nm, arm, fore in ((-1, 'l', 'arm_l', 'fore_l'), (1, 'r', 'arm_r', 'fore_r')):
        b += [
            Box(f'sleeve_up_{nm}', arm, [s * 6.4 - 2.2, 30.2, -2.6], [s * 6.4 + 2.2, 39.8, 2.8], 'bk'),
            Box(f'cuff_{nm}', arm, [s * 6.4 - 2.6, 29.8, -3.0], [s * 6.4 + 2.6, 31.2, 3.2], 'pu'),
            Box(f'sleeve_lo_{nm}', fore, [s * 7.6 - 2.6, 17.6, -2.8], [s * 7.6 + 2.6, 29.8, 3.4], 'bk'),
            Box(f'sleeve_hem_{nm}', fore, [s * 7.6 - 3.0, 16.6, -3.2], [s * 7.6 + 3.0, 18.0, 3.8], 'pu'),
            Box(f'hand_{nm}', fore, [s * 7.6 - 1.4, 13.8, -1.4], [s * 7.6 + 1.4, 16.8, 1.8], 'ms'),
        ]
        for i, dz in enumerate((-1.0, 0.0, 1.0)):
            b.append(seg(f'finger_{nm}{i}', fore, (s * 7.6 + (i - 1) * 0.7, 14.2, dz * 0.7), (s * 7.6 + (i - 1) * 1.0, 8.4 - (i == 1) * 1.0, dz * 0.9 - 0.4), 0.8, 0.8, 'ms'))
    # ===== 腰と長い裾（robe_f / robe_b）
    b += [
        Box('pelvis', 'body', [-5.4, 17.4, -3.0], [5.4, 27.6, 3.4], 'bk'),
        Box('sash', 'body', [-5.8, 24.0, -3.4], [5.8, 25.6, 3.8], 'sv'),
        Box('robe_f', 'robe_f', [-6.2, 3.0, -4.4], [6.2, 23.6, -2.8], 'bk'),
        Box('robe_f_slit', 'robe_f', [-0.6, 3.6, -4.7], [0.6, 20.0, -4.5], 'pu'),
        Box('robe_f_trim', 'robe_f', [-6.6, 2.6, -4.6], [6.6, 4.0, -2.6], 'pu'),
        Box('robe_b', 'robe_b', [-6.2, 2.4, 2.8], [6.2, 23.6, 4.6], 'bk'),
        Box('robe_b_trim', 'robe_b', [-6.6, 2.0, 2.6], [6.6, 3.4, 4.8], 'pu'),
    ]
    for s, nm, leg in ((-1, 'l', 'leg_l'), (1, 'r', 'leg_r')):
        b.append(Box(f'foot_{nm}', leg, [s * 3.4 - 1.8, 0.0, -3.4], [s * 3.4 + 1.8, 2.2, 2.0], 'bk'))
    # ===== 裾の長い広がり（sw_train0〜13: 足もとの輪から外へ這う布）
    for i, (px, py, pz) in enumerate(train_pts):
        n = math.hypot(px, pz - 0.4) or 1.0
        ux, uz = px / n, (pz - 0.4) / n
        L = 5.0 + (i % 3) * 2.0
        b.append(seg(f'train{i}_a', f'sw_train{i}', (px, py + 2.6, pz), (px + ux * L * 0.6, py - 2.6, pz + uz * L * 0.6), 2.4, 2.8, 'bk'))
        b.append(seg(f'train{i}_b', f'sw_train{i}', (px + ux * L * 0.6, py - 2.6, pz + uz * L * 0.6), (px + ux * L * 1.2, py - 5.6, pz + uz * L * 1.2), 1.2, 1.8, 'pu'))
    return b


def train_points():
    import json
    g = json.load(open(str(GEO).format(c=0), encoding='utf-8'))['minecraft:geometry'][0]
    d = {x['name']: x['pivot'] for x in g['bones'] if x['name'].startswith('sw_train')}
    return [tuple(d[f'sw_train{i}']) for i in range(14)]


if __name__ == '__main__':
    out = Path(sys.argv[1])
    pts = train_points()
    for c in (0, 1, 2):
        nm = f'king_shadow_c{c}'
        d = out / nm
        d.mkdir(parents=True, exist_ok=True)
        r = build(king(pts), MATS, Path(str(GEO).format(c=c)), d / f'{nm}_F.geo.json', d / f'{nm}_F.png', 1,
                  f'geometry.{nm}_lowpoly', glow_png=d / f'{nm}_glow.png')
        print(nm, r)
