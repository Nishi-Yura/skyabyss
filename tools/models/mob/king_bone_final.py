# -*- coding: utf-8 -*-
"""骨の王（king_bone）の箱の模型（12/03、グループ B の 1 体目。三つの周 c0〜c2 は同じ形で、骨 root 系の傾きだけ geo が違う）。
  python -I tools/models/mob/king_bone_final.py <作業フォルダ>
  → <作業フォルダ>/king_bone_c{0,1,2}/king_bone_c{n}_F.{geo.json,png}・_glow.png
淵の王（doc 15 §淵の王の頭・§9.7「肋の檻の王」）。黒い法衣と骨。獣の頭蓋（長い鼻づら・開いた下あご・一本ずつの牙・窪みの奥の赤い灯・
巻いた角・頭頂の骨の棘の冠）、胸の前を回る肋の檻、腰から垂れる肋の裳裾（sw_rib0〜9）、骨の肩当て、骨の爪の手。前は -Z、_l は -X、
1 単位 = 1 画素（骨の位置は今の geo のまま。王は ×1.6 で出る）。
色: 法衣は青みの黒 / 縁取りは暗い紅 / 骨は生成り / 光るのは眼窩の灯と胸の窪みの灯だけ（赤）。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
GEO = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/king_bone_c{c}_lowpoly.geo.json'

MATS = {
    'rb': {'ramp': ['#07070b', '#0c0c12', '#121218', '#18181f', '#1f1f27', '#27272f', '#303039', '#3a3a44'], 'pat': 'cloth', 'noise': 0.3},
    'cr': {'ramp': ['#240608', '#300a0c', '#3c0e10', '#491315', '#56181a', '#641e1f', '#722625', '#802e2c'], 'pat': 'cloth', 'noise': 0.3},
    'bn': {'ramp': ['#5e5646', '#756c58', '#8c826b', '#a39982', '#b9af98', '#cdc4ae', '#ded6c2', '#ede7d6'], 'pat': 'plain', 'noise': 0.35},
    'dk': {'ramp': ['#2c2820', '#38332a', '#443e34', '#514a3e', '#5e5648', '#6c6354', '#7a705f', '#887e6b'], 'pat': 'plain', 'noise': 0.3},
    'hl': {'ramp': ['#030304', '#060608', '#09090c', '#0d0d11', '#121217', '#18181e', '#1f1f27', '#27272f'], 'pat': 'plain', 'noise': 0.1},
    'gl': {'ramp': ['#a81814', '#c4241c', '#dc3524', '#ee4a2c', '#f96a3c', '#ff8c58', '#ffb084', '#ffd4b8'], 'pat': 'plain', 'noise': 0.1, 'glow': True},
}


def king(rib_pts):
    b = []
    # ===== 胸（chest）: 黒い法衣の胴・背骨・肋の檻
    b += [
        Box('torso', 'chest', [-6.2, 27.4, -3.4], [6.2, 40.6, 3.6], 'rb'),
        Box('collar', 'chest', [-6.8, 38.6, -3.8], [6.8, 40.6, 4.0], 'cr'),
        Box('alcove', 'chest', [-3.4, 30.6, -3.8], [3.4, 37.6, -3.3], 'hl'),
        Box('heart_lamp', 'chest', [-1.2, 33, -4.0], [1.2, 35.6, -3.6], 'gl'),
        Box('spine', 'chest', [-1.0, 27.6, 3.6], [1.0, 42.6, 5.0], 'bn'),
    ]
    for i, yy in enumerate((29.0, 31.8, 34.6, 37.4)):
        reach = 7.6 - abs(i - 1.5) * 0.5
        b += [Box(f'ribf{i}', 'chest', [-reach, yy, -4.6], [-3.6, yy + 1.2, -3.4], 'bn'),
              Box(f'ribs{i}', 'chest', [-reach - 0.6, yy, -4.6], [-reach, yy + 1.2, 3.2], 'bn')]
        b += [mirror(b[-2], f'ribfR{i}', 'chest'), mirror(b[-2], f'ribsR{i}', 'chest')]
    for i, yy in enumerate((41.0, 36.0, 31.0)):
        b.append(seg(f'back_spike{i}', 'chest', (0, yy, 5.0), (0, yy + 2.6, 8.8 - i * 0.6), 1.2, 1.0, 'bn'))
    # 肩の骨の重ね板（左右）
    for s, name in ((-1, 'l'), (1, 'r')):
        for k in range(3):
            x0 = s * (6.2 + k * 1.6)
            b.append(Box(f'plate_{name}{k}', 'chest', [min(x0, x0 + s * 3.6), 40.8 - k * 1.8, -3.6 + k * 0.4], [max(x0, x0 + s * 3.6), 42.8 - k * 1.8, 3.8 - k * 0.4],
                         'bn' if k != 1 else 'dk', rot=[0, 0, s * (10 + k * 8)], pivot=[s * 6.2, 41.0, 0]))
    # ===== 頭（head）: 獣の頭蓋
    b += [
        Box('neck', 'head', [-1.6, 39.8, -1.4], [1.6, 43.6, 2.8], 'bn'),
        Box('cranium', 'head', [-4.4, 42.0, -3.6], [4.4, 49.6, 4.8], 'bn'),
        Box('snout', 'head', [-2.8, 42.4, -10.4], [2.8, 46.4, -3.4], 'bn', rot=[-5, 0, 0], pivot=[0, 45.0, -3.6]),
        Box('brow', 'head', [-4.8, 47.4, -4.4], [4.8, 48.8, -2.6], 'dk', rot=[-10, 0, 0], pivot=[0, 48.0, -3.4]),
        Box('cheek_l', 'head', [-5.0, 43.0, -3.4], [-4.2, 46.6, 1.0], 'bn'),
        Box('cheek_r', 'head', [4.2, 43.0, -3.4], [5.0, 46.6, 1.0], 'bn'),
        Box('socket_l', 'head', [-3.6, 45.4, -3.8], [-1.0, 47.6, -3.2], 'hl'),
        Box('socket_r', 'head', [1.0, 45.4, -3.8], [3.6, 47.6, -3.2], 'hl'),
        Box('eye_l', 'head', [-2.9, 45.9, -3.9], [-1.7, 46.9, -3.6], 'gl'),
        Box('eye_r', 'head', [1.7, 45.9, -3.9], [2.9, 46.9, -3.6], 'gl'),
        Box('nose', 'head', [-0.9, 44.0, -10.8], [0.9, 45.4, -9.6], 'hl'),
        # 下あご（少し開く）
        Box('mandible', 'head', [-2.4, 39.6, -9.6], [2.4, 41.6, -2.8], 'bn', rot=[14, 0, 0], pivot=[0, 41.0, -3.0]),
        Box('mandible_tip', 'head', [-1.8, 38.4, -10.2], [1.8, 40.2, -8.6], 'bn', rot=[14, 0, 0], pivot=[0, 41.0, -3.0]),
    ]
    for i, x in enumerate((-2.2, -0.7, 0.7, 2.2)):
        b.append(Box(f'tooth_u{i}', 'head', [x - 0.35, 40.6 + (0.6 if i in (1, 2) else 0), -10.2], [x + 0.35, 42.6, -9.4], 'bn'))
        b.append(Box(f'tooth_l{i}', 'head', [x - 0.35, 40.4, -9.6], [x + 0.35, 42.0 + (0 if i in (1, 2) else 0.6), -8.8], 'bn', rot=[14, 0, 0], pivot=[0, 41.0, -3.0]))
    for sx, nm in ((-1, 'l'), (1, 'r')):
        b.append(Box(f'fang_{nm}', 'head', [sx * 2.4 - 0.45, 39.6, -9.9], [sx * 2.4 + 0.45, 42.4, -9.0], 'bn'))
        # 巻いた角（外へ張り、後ろへ巻く）
        pts = [(sx * 4.2, 48.0, -0.4), (sx * 7.4, 49.4, -1.0), (sx * 9.6, 52.4, -0.4), (sx * 9.4, 55.6, 1.6), (sx * 7.4, 56.6, 3.0)]
        for i in range(len(pts) - 1):
            b.append(seg(f'horn_{nm}{i}', 'head', pts[i], pts[i + 1], 2.0 - i * 0.3, 2.0 - i * 0.3, 'dk' if i % 2 else 'bn'))
    # 頭頂の骨の棘の冠（crown 骨）
    for i, (x, z, h) in enumerate(((-2.8, -0.4, 4.6), (0.0, -1.4, 6.2), (2.8, -0.4, 4.6), (-1.4, 2.6, 3.6), (1.4, 2.6, 3.6))):
        b.append(seg(f'crown{i}', 'crown', (x, 49.2, z), (x * 1.15, 49.2 + h, z * 1.1), 1.4, 1.4, 'bn'))
    # ===== 腕（左 = -X）: 黒い袖・骨の籠手・爪
    for s, nm, arm, fore in ((-1, 'l', 'arm_l', 'fore_l'), (1, 'r', 'arm_r', 'fore_r')):
        b += [
            Box(f'sleeve_up_{nm}', arm, [s * 6.4 - 2.2, 30.4, -2.6], [s * 6.4 + 2.2, 40.0, 2.8], 'rb'),
            Box(f'cuff_{nm}', arm, [s * 6.4 - 2.6, 30.0, -3.0], [s * 6.4 + 2.6, 31.4, 3.2], 'cr'),
            Box(f'sleeve_lo_{nm}', fore, [s * 7.6 - 1.9, 20.4, -2.2], [s * 7.6 + 1.9, 30.0, 2.8], 'rb'),
            Box(f'gaunt_{nm}', fore, [s * 7.6 - 2.3, 17.6, -2.8], [s * 7.6 + 2.3, 22.0, 3.2], 'bn'),
        ]
        for i, dz in enumerate((-1.6, -0.5, 0.6, 1.7)):
            b.append(seg(f'claw_{nm}{i}', fore, (s * 7.6 + (i - 1.5) * 1.0, 18.2, dz), (s * 7.6 + (i - 1.5) * 1.3, 12.6, dz - 0.6 - (0.5 if i in (1, 2) else 0)), 0.9, 0.9, 'bn'))
    # ===== 法衣の裾（robe_f / robe_b）と腰
    b += [
        Box('pelvis', 'body', [-5.6, 17.4, -3.2], [5.6, 27.6, 3.6], 'rb'),
        Box('sash', 'body', [-6.0, 24.4, -3.6], [6.0, 26.4, 4.0], 'cr'),
        Box('robe_f', 'robe_f', [-6.4, 7.4, -4.6], [6.4, 23.6, -2.8], 'rb'),
        Box('robe_f_trim', 'robe_f', [-6.8, 7.0, -4.8], [6.8, 8.6, -2.6], 'cr'),
        Box('robe_f_slit', 'robe_f', [-0.8, 8.6, -4.9], [0.8, 20.6, -4.7], 'hl'),
        Box('robe_b', 'robe_b', [-6.4, 6.6, 2.8], [6.4, 23.6, 4.8], 'rb'),
        Box('robe_b_trim', 'robe_b', [-6.8, 6.2, 2.6], [6.8, 7.8, 5.0], 'cr'),
    ]
    # ===== 脚（左 = -X）: 骨の細い脚と爪の足
    for s, nm, leg in ((-1, 'l', 'leg_l'), (1, 'r', 'leg_r')):
        x = s * 3.4
        b += [
            Box(f'thigh_{nm}', leg, [x - 1.5, 10.0, -1.6], [x + 1.5, 21.0, 1.6], 'bn'),
            Box(f'knee_{nm}', leg, [x - 1.9, 9.0, -2.4], [x + 1.9, 11.4, 1.8], 'dk'),
            Box(f'shin_{nm}', leg, [x - 1.2, 1.6, -1.2], [x + 1.2, 9.4, 1.4], 'bn'),
            Box(f'heel_{nm}', leg, [x - 1.6, 0.0, -0.6], [x + 1.6, 2.2, 2.4], 'bn'),
        ]
        for i, dx in enumerate((-1.1, 0.0, 1.1)):
            b.append(seg(f'toe_{nm}{i}', leg, (x + dx * 0.5, 1.0, -0.4), (x + dx * 1.3, 0.5, -5.6), 1.1, 0.9, 'bn'))
    # ===== 肋の裳裾（sw_rib0〜9: 腰の輪から外下へ垂れる反った肋）
    cx, cz = 0.0, 0.45
    for i, (px, py, pz) in enumerate(rib_pts):
        dx, dz = px - cx, pz - cz
        n = math.hypot(dx, dz) or 1.0
        ux, uz = dx / n, dz / n
        p0 = (px, py + 0.6, pz)
        p1 = (px + ux * 2.6, py - 4.6, pz + uz * 2.6)
        p2 = (px + ux * 3.4, py - 10.6, pz + uz * 3.4)
        p3 = (px + ux * 2.4, py - 14.4, pz + uz * 2.4)
        pts = [p0, p1, p2, p3]
        for k in range(3):
            b.append(seg(f'swrib{i}_{k}', f'sw_rib{i}', pts[k], pts[k + 1], 1.8 - k * 0.3, 1.5 - k * 0.3, 'bn' if k != 1 else 'dk'))
    return b


def rib_points():
    import json
    g = json.load(open(str(GEO).format(c=0), encoding='utf-8'))['minecraft:geometry'][0]
    d = {x['name']: x['pivot'] for x in g['bones'] if x['name'].startswith('sw_rib')}
    return [tuple(d[f'sw_rib{i}']) for i in range(10)]


if __name__ == '__main__':
    out = Path(sys.argv[1])
    pts = rib_points()
    for c in (0, 1, 2):
        nm = f'king_bone_c{c}'
        d = out / nm
        d.mkdir(parents=True, exist_ok=True)
        r = build(king(pts), MATS, Path(str(GEO).format(c=c)), d / f'{nm}_F.geo.json', d / f'{nm}_F.png', 1,
                  f'geometry.{nm}_lowpoly', glow_png=d / f'{nm}_glow.png')
        print(nm, r)
