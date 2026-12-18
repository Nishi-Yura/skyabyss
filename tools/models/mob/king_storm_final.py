# -*- coding: utf-8 -*-
"""雷の王（king_storm）の箱の模型（12/03、グループ B の 3 体目。三つの周 c0〜c2 は同じ形で骨の傾きだけ違う）。
  python -I tools/models/mob/king_storm_final.py <作業フォルダ>
  → <作業フォルダ>/king_storm_c{0,1,2}/king_storm_c{n}_F.{geo.json,png}・_glow.png
淵の王（doc 15 §淵の王の頭「閉じた鉄の兜」・§9.7「避雷針の林の王」）。脚がなく、腰から下は細る鉄の外套と五本の雷の尾（sw_tail0〜4）で宙に浮く。
閉じた鉄の兜（光る細い覗き窓と正面の稜・通気の孔・銅の帯と鋲・横の銅の管）、頭の上に碍子・銅の巻線・避雷針・光る玉、兜の縁から開く銅の針
（先が光る）、肩に避雷の小塔、銅の籠手。前は -Z、_l は -X、1 単位 = 1 画素（骨の位置は今の geo のまま。王は ×1.6）。
色: 鉄は青みの黒 / 銅は錆びた緑青と赤銅 / 光るのは覗き窓・針の先・玉・雷の尾だけ（青白）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
GEO = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/king_storm_c{c}_lowpoly.geo.json'

MATS = {
    'ir': {'ramp': ['#0b0d14', '#11141d', '#181c27', '#202532', '#292f3e', '#333a4b', '#3e4659', '#4a5368'], 'pat': 'plain', 'noise': 0.3},
    'cu': {'ramp': ['#4a2a1c', '#5c3624', '#70432c', '#865235', '#9c6140', '#b27249', '#c68558', '#d89a6c'], 'pat': 'plain', 'noise': 0.3},
    'vd': {'ramp': ['#1f4a43', '#285a52', '#326b61', '#3d7d72', '#499083', '#56a294', '#66b4a5', '#78c6b6'], 'pat': 'plain', 'noise': 0.3},
    'cl': {'ramp': ['#0c1018', '#121722', '#191f2c', '#212836', '#2a3242', '#343d4f', '#3f495c', '#4b566b'], 'pat': 'cloth', 'noise': 0.3},
    'hl': {'ramp': ['#030406', '#06080b', '#0a0c11', '#0e1117', '#13171f', '#191e28', '#212733', '#2a313f'], 'pat': 'plain', 'noise': 0.1},
    'gl': {'ramp': ['#3a78c8', '#4f90dc', '#68a8ec', '#82bef8', '#a0d2ff', '#bfe3ff', '#dcf2ff', '#ffffff'], 'pat': 'plain', 'noise': 0.1, 'glow': True},
}


def king(tail_pts):
    b = []
    # ===== 胸: 鉄の胴鎧と銅の帯
    b += [
        Box('torso', 'chest', [-6.4, 27.4, -3.6], [6.4, 40.6, 3.8], 'ir'),
        Box('breast', 'chest', [-5.2, 29.6, -4.4], [5.2, 38.6, -3.5], 'cl'),
        Box('band_a', 'chest', [-6.8, 36.6, -4.6], [6.8, 38.0, 4.2], 'cu'),
        Box('band_b', 'chest', [-6.8, 30.2, -4.6], [6.8, 31.6, 4.2], 'cu'),
        Box('spine_rod', 'chest', [-0.7, 28.0, 3.8], [0.7, 44.0, 5.2], 'cu'),
        Box('core', 'chest', [-1.4, 32.8, -4.8], [1.4, 35.6, -4.3], 'gl'),
    ]
    for i, yy in enumerate((34.0, 39.6, 28.8)):
        b.append(Box(f'rivet{i}', 'chest', [-6.0, yy, -4.9], [-5.0, yy + 1.0, -4.5], 'vd'))
        b.append(Box(f'rivetR{i}', 'chest', [5.0, yy, -4.9], [6.0, yy + 1.0, -4.5], 'vd'))
    # 肩の避雷の小塔（左右）
    for s, nm in ((-1, 'l'), (1, 'r')):
        b += [
            Box(f'pauld_{nm}', 'chest', [s * 6.2 - 3.2, 39.4, -3.8], [s * 6.2 + 3.2, 42.2, 3.8], 'ir'),
            Box(f'tower_{nm}', 'chest', [s * 8.2 - 0.7, 42.2, -0.7], [s * 8.2 + 0.7, 49.0, 0.7], 'cu'),
            Box(f'tower_c_{nm}', 'chest', [s * 8.2 - 1.3, 44.0, -1.3], [s * 8.2 + 1.3, 45.2, 1.3], 'vd'),
            Box(f'tower_tip_{nm}', 'chest', [s * 8.2 - 0.9, 49.0, -0.9], [s * 8.2 + 0.9, 51.0, 0.9], 'gl'),
        ]
    # ===== 兜（head）: 閉じた鉄・覗き窓・稜・銅の帯と管・避雷針
    b += [
        Box('neck', 'head', [-2.4, 39.8, -1.8], [2.4, 43.0, 3.0], 'cu'),
        Box('helm', 'head', [-5.0, 41.6, -4.6], [5.0, 50.2, 5.0], 'ir'),
        Box('helm_ridge', 'head', [-0.8, 42.0, -5.4], [0.8, 50.6, -4.5], 'ir'),
        Box('visor', 'head', [-4.0, 46.2, -5.0], [4.0, 47.4, -4.5], 'gl'),
        Box('visor_frame', 'head', [-4.4, 45.6, -4.9], [4.4, 48.0, -4.6], 'hl'),
        Box('band_helm', 'head', [-5.4, 43.4, -5.0], [5.4, 44.6, 5.4], 'cu'),
        Box('band_helm2', 'head', [-5.4, 49.0, -5.0], [5.4, 50.4, 5.4], 'cu'),
        Box('pipe_l', 'head', [-6.4, 42.6, -1.2], [-5.0, 49.2, 1.2], 'cu'),
        Box('pipe_r', 'head', [5.0, 42.6, -1.2], [6.4, 49.2, 1.2], 'cu'),
        Box('vent_l', 'head', [-3.6, 43.0, -5.0], [-1.0, 44.4, -4.6], 'hl'),
        Box('vent_r', 'head', [1.0, 43.0, -5.0], [3.6, 44.4, -4.6], 'hl'),
        Box('insul0', 'crown', [-2.0, 50.2, -2.0], [2.0, 52.2, 2.0], 'vd'),
        Box('insul1', 'crown', [-1.6, 52.2, -1.6], [1.6, 54.2, 1.6], 'vd'),
        Box('insul2', 'crown', [-1.2, 54.2, -1.2], [1.2, 56.0, 1.2], 'vd'),
        Box('coil', 'crown', [-1.5, 56.0, -1.5], [1.5, 58.8, 1.5], 'cu'),
        Box('rod_top', 'crown', [-0.5, 58.8, -0.5], [0.5, 66.0, 0.5], 'cu'),
        Box('orb', 'crown', [-1.5, 66.0, -1.5], [1.5, 69.0, 1.5], 'gl'),
    ]
    # 兜の縁から開く銅の針（先が光る）
    for i in range(8):
        import math
        a = math.radians(i * 45 + 22)
        x, z = math.cos(a), math.sin(a)
        b.append(seg(f'needle{i}', 'crown', (x * 4.6, 50.4, z * 4.6), (x * 11.0, 53.4 + (i % 2) * 2.0, z * 11.0), 0.9, 0.9, 'cu'))
        b.append(seg(f'needle_tip{i}', 'crown', (x * 10.4, 53.2 + (i % 2) * 2.0, z * 10.4), (x * 12.4, 53.9 + (i % 2) * 2.4, z * 12.4), 0.9, 0.9, 'gl'))
    # ===== 腕: 鉄の袖と銅の籠手
    for s, nm, arm, fore in ((-1, 'l', 'arm_l', 'fore_l'), (1, 'r', 'arm_r', 'fore_r')):
        b += [
            Box(f'sleeve_up_{nm}', arm, [s * 6.6 - 2.4, 30.0, -2.8], [s * 6.6 + 2.4, 39.8, 3.0], 'ir'),
            Box(f'cuff_{nm}', arm, [s * 6.6 - 2.8, 29.6, -3.2], [s * 6.6 + 2.8, 31.0, 3.4], 'cu'),
            Box(f'sleeve_lo_{nm}', fore, [s * 7.8 - 2.0, 20.6, -2.4], [s * 7.8 + 2.0, 29.8, 3.0], 'cl'),
            Box(f'gaunt_{nm}', fore, [s * 7.8 - 2.5, 17.4, -3.0], [s * 7.8 + 2.5, 21.6, 3.4], 'cu'),
            Box(f'gaunt_c_{nm}', fore, [s * 7.8 - 2.7, 20.0, -3.2], [s * 7.8 + 2.7, 20.8, 3.6], 'vd'),
        ]
        for i, dz in enumerate((-1.3, 0.0, 1.3)):
            b.append(seg(f'finger_{nm}{i}', fore, (s * 7.8 + (i - 1) * 0.7, 17.8, dz), (s * 7.8 + (i - 1) * 1.1, 12.8, dz - 0.4), 1.0, 1.0, 'cu'))
    # ===== 腰: 脚はなく、細る鉄の外套が下へ（robe_f / robe_b）
    b += [
        Box('pelvis', 'body', [-5.6, 20.6, -3.4], [5.6, 27.6, 3.8], 'ir'),
        Box('sash', 'body', [-6.0, 24.0, -3.8], [6.0, 25.6, 4.2], 'cu'),
        Box('cone_a', 'body', [-5.0, 16.6, -3.0], [5.0, 20.8, 3.4], 'cl'),
        Box('robe_f', 'robe_f', [-4.6, 10.4, -3.8], [4.6, 20.4, -2.2], 'ir'),
        Box('robe_f_c', 'robe_f', [-0.8, 11.0, -4.2], [0.8, 19.6, -3.7], 'gl'),
        Box('robe_f_t', 'robe_f', [-3.2, 6.6, -3.2], [3.2, 10.8, -1.8], 'ir'),
        Box('robe_b', 'robe_b', [-4.6, 10.4, 2.6], [4.6, 20.4, 4.4], 'ir'),
        Box('robe_b_t', 'robe_b', [-3.2, 6.6, 2.4], [3.2, 10.8, 3.8], 'ir'),
        Box('ring_a', 'body', [-5.4, 15.6, -3.6], [5.4, 16.8, 4.0], 'cu'),
        Box('ring_b', 'body', [-4.0, 11.0, -3.0], [4.0, 12.0, 3.4], 'cu'),
    ]
    # ===== 雷の尾（sw_tail0〜4: 腰から下へ折れ曲がって落ちる光る稲妻）
    off = [(-3.0, 1.0), (2.8, 1.4), (-1.6, -2.4), (3.4, -1.6), (0.2, 3.4)]
    for i, (px, py, pz) in enumerate(tail_pts):
        ox, oz = off[i]
        pts = [(px, py + 0.6, pz)] + [(px + ox * (2.2 + 1.5 * k) * (1 if k % 2 == 0 else 0.55), py - 5.0 * (k + 1), pz + oz * (2.2 + 1.5 * k) * (1 if k % 2 == 0 else 0.55)) for k in range(4)]
        for k in range(4):
            b.append(seg(f'tail{i}_{k}', f'sw_tail{i}', pts[k], pts[k + 1], 1.8 - k * 0.3, 1.8 - k * 0.3, 'gl' if k % 2 == 0 else 'vd'))
    return b


def tail_points():
    import json
    g = json.load(open(str(GEO).format(c=0), encoding='utf-8'))['minecraft:geometry'][0]
    d = {x['name']: x['pivot'] for x in g['bones'] if x['name'].startswith('sw_tail')}
    return [tuple(d[f'sw_tail{i}']) for i in range(5)]


if __name__ == '__main__':
    out = Path(sys.argv[1])
    pts = tail_points()
    for c in (0, 1, 2):
        nm = f'king_storm_c{c}'
        d = out / nm
        d.mkdir(parents=True, exist_ok=True)
        r = build(king(pts), MATS, Path(str(GEO).format(c=c)), d / f'{nm}_F.geo.json', d / f'{nm}_F.png', 1,
                  f'geometry.{nm}_lowpoly', glow_png=d / f'{nm}_glow.png')
        print(nm, r)
