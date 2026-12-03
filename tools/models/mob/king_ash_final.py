# -*- coding: utf-8 -*-
"""灰の王（king_ash）の箱の模型（12/03、グループ B の 4 体目。三つの周 c0〜c2 は同じ形で骨の傾きだけ違う）。
  python -I tools/models/mob/king_ash_final.py <作業フォルダ>
  → <作業フォルダ>/king_ash_c{0,1,2}/king_ash_c{n}_F.{geo.json,png}・_glow.png
淵の王（doc 15 §淵の王の頭「炉」・§9.7「灯火の冠の僧」）。頭が炉: 鋳鉄の釜と帯と鋲、正面のアーチの焚き口（格子と燠）、横の光る通気口と庇、
三本の煙突（縁・つば・中の火・煤の垂れ）。煤の外套（sw_rag0〜11: 肩の後ろから垂れる十二枚のぼろ）、煤けた法衣、鉄の籠手と火箸の指。前は -Z、
_l は -X、1 単位 = 1 画素（骨の位置は今の geo のまま。王は ×1.6）。
色: 煤（黒茶）/ 鋳鉄（青みの黒）/ 錆びた赤茶 / 光るのは焚き口の燠・通気口・煙突の火・外套の縁の燠だけ（橙）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
GEO = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/king_ash_c{c}_lowpoly.geo.json'

MATS = {
    'sk': {'ramp': ['#0d0b0a', '#141110', '#1b1716', '#231e1c', '#2c2624', '#362f2c', '#413936', '#4d4440'], 'pat': 'cloth', 'noise': 0.35},
    'ir': {'ramp': ['#0b0c10', '#111318', '#181b21', '#20242b', '#292e36', '#333942', '#3e454f', '#4a525d'], 'pat': 'plain', 'noise': 0.3},
    'rs': {'ramp': ['#3a1d12', '#4b2616', '#5e311b', '#733d22', '#8a4b29', '#a05c30', '#b86f38', '#d0853f'], 'pat': 'plain', 'noise': 0.3},
    'hl': {'ramp': ['#040303', '#070505', '#0a0807', '#0e0b0a', '#13100e', '#191513', '#201b19', '#292220'], 'pat': 'plain', 'noise': 0.1},
    'gl': {'ramp': ['#a83c10', '#c8501a', '#e06a24', '#f2862e', '#fda040', '#ffba62', '#ffd48a', '#ffecb8'], 'pat': 'plain', 'noise': 0.1, 'glow': True},
}


def king(rag_pts):
    b = []
    # ===== 胸: 煤けた法衣の胴・鋳鉄の胸当て・帯
    b += [
        Box('torso', 'chest', [-6.4, 27.4, -3.6], [6.4, 40.6, 3.8], 'sk'),
        Box('plate', 'chest', [-5.4, 30.0, -4.4], [5.4, 38.4, -3.5], 'ir'),
        Box('plate_cross', 'chest', [-0.8, 30.4, -4.7], [0.8, 38.0, -4.3], 'rs'),
        Box('band_a', 'chest', [-6.8, 38.4, -4.6], [6.8, 40.0, 4.2], 'ir'),
        Box('band_b', 'chest', [-6.8, 29.0, -4.6], [6.8, 30.6, 4.2], 'ir'),
        Box('ember_heart', 'chest', [-1.6, 33.4, -4.9], [1.6, 36.2, -4.5], 'gl'),
    ]
    for i, yy in enumerate((31.0, 34.6, 38.6)):
        b.append(Box(f'rivet{i}', 'chest', [-5.2, yy, -4.8], [-4.2, yy + 0.9, -4.4], 'rs'))
        b.append(Box(f'rivetR{i}', 'chest', [4.2, yy, -4.8], [5.2, yy + 0.9, -4.4], 'rs'))
    # 肩の鉄の庇
    for s, nm in ((-1, 'l'), (1, 'r')):
        b += [Box(f'pauld_{nm}', 'chest', [s * 6.4 - 3.4, 39.6, -4.0], [s * 6.4 + 3.4, 42.0, 4.2], 'ir'),
              Box(f'pauld_rim_{nm}', 'chest', [s * 6.4 - 3.8, 39.2, -4.4], [s * 6.4 + 3.8, 40.2, 4.6], 'rs')]
    # ===== 炉の頭（head）: 鋳鉄の釜・焚き口・通気口・三本の煙突
    b += [
        Box('neck', 'head', [-2.4, 39.8, -1.8], [2.4, 42.8, 3.0], 'ir'),
        Box('pot', 'head', [-5.6, 41.4, -5.0], [5.6, 50.6, 5.4], 'ir'),
        Box('pot_band_a', 'head', [-6.0, 43.0, -5.4], [6.0, 44.2, 5.8], 'rs'),
        Box('pot_band_b', 'head', [-6.0, 48.4, -5.4], [6.0, 49.8, 5.8], 'rs'),
        Box('mouth_arch', 'head', [-3.6, 43.6, -5.5], [3.6, 48.0, -4.9], 'hl'),
        Box('mouth_top', 'head', [-2.8, 48.0, -5.5], [2.8, 48.8, -4.9], 'hl'),
        Box('mouth_fire', 'head', [-3.0, 44.0, -5.3], [3.0, 46.0, -5.0], 'gl'),
        Box('visor', 'head', [-4.4, 48.2, -5.6], [4.4, 49.0, -5.0], 'rs'),
        Box('vent_l', 'head', [-6.2, 45.2, -2.4], [-5.6, 48.0, 2.4], 'gl'),
        Box('vent_r', 'head', [5.6, 45.2, -2.4], [6.2, 48.0, 2.4], 'gl'),
        Box('vent_hood_l', 'head', [-6.8, 48.0, -3.0], [-5.2, 49.0, 3.0], 'ir'),
        Box('vent_hood_r', 'head', [5.2, 48.0, -3.0], [6.8, 49.0, 3.0], 'ir'),
    ]
    for i in range(4):  # 焚き口の格子
        x = -2.4 + i * 1.6
        b.append(Box(f'grate{i}', 'head', [x, 43.8, -5.6], [x + 0.5, 47.4, -5.4], 'ir'))
    for i, (x, h, w) in enumerate(((-3.4, 9.0, 3.0), (0.0, 12.0, 3.6), (3.4, 8.0, 2.8))):
        b += [
            Box(f'chim{i}', 'crown', [x - w / 2, 50.6, -w / 2], [x + w / 2, 50.6 + h, w / 2], 'ir'),
            Box(f'chim_rim{i}', 'crown', [x - w / 2 - 0.5, 50.6 + h, -w / 2 - 0.5], [x + w / 2 + 0.5, 51.6 + h, w / 2 + 0.5], 'rs'),
            Box(f'chim_fire{i}', 'crown', [x - w / 2 + 0.5, 51.0 + h, -w / 2 + 0.5], [x + w / 2 - 0.5, 51.8 + h, w / 2 - 0.5], 'gl'),
            Box(f'chim_soot{i}', 'crown', [x - w / 2 - 0.5, 46.0 + h * 0.6, w / 2], [x + w / 2 + 0.5, 50.0 + h, w / 2 + 0.6], 'sk'),
        ]
    # ===== 腕: 煤の袖と鉄の籠手・火箸の指
    for s, nm, arm, fore in ((-1, 'l', 'arm_l', 'fore_l'), (1, 'r', 'arm_r', 'fore_r')):
        b += [
            Box(f'sleeve_up_{nm}', arm, [s * 6.6 - 2.6, 29.8, -3.0], [s * 6.6 + 2.6, 39.8, 3.2], 'sk'),
            Box(f'cuff_{nm}', arm, [s * 6.6 - 3.0, 29.4, -3.4], [s * 6.6 + 3.0, 30.8, 3.6], 'rs'),
            Box(f'sleeve_lo_{nm}', fore, [s * 7.8 - 2.2, 20.4, -2.6], [s * 7.8 + 2.2, 29.6, 3.2], 'sk'),
            Box(f'gaunt_{nm}', fore, [s * 7.8 - 2.6, 17.0, -3.0], [s * 7.8 + 2.6, 21.2, 3.4], 'ir'),
        ]
        for i, dz in enumerate((-1.4, 1.4)):
            b.append(seg(f'tong_{nm}{i}', fore, (s * 7.8, 17.4, dz), (s * 7.8 + (0.8 if i else -0.8) * s, 10.4, dz * 0.4 - 1.2), 1.1, 1.1, 'ir'))
    # ===== 腰と裾
    b += [
        Box('pelvis', 'body', [-5.8, 17.4, -3.4], [5.8, 27.6, 3.8], 'sk'),
        Box('sash', 'body', [-6.2, 24.0, -3.8], [6.2, 25.6, 4.2], 'rs'),
        Box('robe_f', 'robe_f', [-6.8, 6.2, -5.0], [6.8, 23.6, -2.8], 'sk'),
        Box('robe_f_trim', 'robe_f', [-7.2, 5.8, -5.2], [7.2, 7.4, -2.6], 'ir'),
        Box('robe_f_ash', 'robe_f', [-3.0, 8.0, -5.4], [3.0, 14.0, -4.9], 'hl'),
        Box('robe_b', 'robe_b', [-6.8, 5.4, 2.8], [6.8, 23.6, 5.0], 'sk'),
        Box('robe_b_trim', 'robe_b', [-7.2, 5.0, 2.6], [7.2, 6.6, 5.2], 'ir'),
    ]
    for s, nm, leg in ((-1, 'l', 'leg_l'), (1, 'r', 'leg_r')):
        x = s * 3.4
        b += [Box(f'shin_{nm}', leg, [x - 1.8, 1.4, -1.8], [x + 1.8, 9.0, 2.0], 'ir'),
              Box(f'foot_{nm}', leg, [x - 2.2, 0.0, -4.0], [x + 2.2, 2.0, 2.6], 'rs')]
    # ===== 煤の外套（sw_rag0〜11: 肩の後ろから垂れるぼろ。縁が熾）
    for i, (px, py, pz) in enumerate(rag_pts):
        L = 32.0 - abs(i - 5.5) * 1.0 - (i % 4) * 4.5
        w = 0.8
        pz = pz + (0.9 if i % 2 else -0.3)
        b.append(Box(f'rag{i}', f'sw_rag{i}', [px - w, py - L, pz - 0.5], [px + w, py, pz + 0.5], 'sk'))
        b.append(Box(f'rag_ember{i}', f'sw_rag{i}', [px - w, py - L, pz - 0.6], [px + w, py - L + 1.2, pz + 0.6], 'gl' if i % 2 == 0 else 'rs'))
    return b


def rag_points():
    import json
    g = json.load(open(str(GEO).format(c=0), encoding='utf-8'))['minecraft:geometry'][0]
    d = {x['name']: x['pivot'] for x in g['bones'] if x['name'].startswith('sw_rag')}
    return [tuple(d[f'sw_rag{i}']) for i in range(12)]


if __name__ == '__main__':
    out = Path(sys.argv[1])
    pts = rag_points()
    for c in (0, 1, 2):
        nm = f'king_ash_c{c}'
        d = out / nm
        d.mkdir(parents=True, exist_ok=True)
        r = build(king(pts), MATS, Path(str(GEO).format(c=c)), d / f'{nm}_F.geo.json', d / f'{nm}_F.png', 1,
                  f'geometry.{nm}_lowpoly', glow_png=d / f'{nm}_glow.png')
        print(nm, r)
