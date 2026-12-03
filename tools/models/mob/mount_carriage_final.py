# -*- coding: utf-8 -*-
"""馬車（mount_carriage）の箱の模型（12/03、グループ C の 11 体目）。
  python -I tools/models/mob/mount_carriage_final.py <作業フォルダ>
  → <作業フォルダ>/mount_carriage/mount_carriage_F.{geo.json,png}・_glow.png
荷台＋二頭の馬（a_ は +X、b_ は -X）。木の荷台・金具の縁・布の幌の枠・御者台・ランタン（光る）・木の車輪（輪と 8 本の縁板と軸）・
栗毛の馬（たてがみ・尾・白い額・蹄・手綱）。前は -Z、1 単位 = 1 画素（骨は今の geo のまま）。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mount_kit import Box, seg, legs, run  # noqa: E402
from mobkit import mat  # noqa: E402

MATS = {
    'wd': mat('#2a1a10', '#8a5a34', 'plank', 0.45) if False else mat('#2a1a10', '#8a5a34', 'plain', 0.5),
    'wl': mat('#1c1008', '#5a3a20', 'plain', 0.45),
    'ir': mat('#0a0c10', '#4a5262', 'plain', 0.3),
    'cl': mat('#5a4a30', '#d8c8a0', 'cloth', 0.4),
    'rd': mat('#3a0e10', '#a8343c', 'cloth', 0.3),
    'hr': mat('#2a1208', '#7a4220', 'cloth', 0.5),
    'hd': mat('#140a04', '#3a2010', 'cloth', 0.4),
    'mn': mat('#0a0604', '#2a1a10', 'cloth', 0.4),
    'wh': mat('#6a6a64', '#f4f2ea', 'cloth', 0.3),
    'hv': mat('#06060a', '#2a2a36', 'plain', 0.3),
    'gl': mat('#f0a020', '#fff4b0', 'plain', 0.1, glow=True),
}


def wheel(name, bone, c, r):
    """車輪: 軸を x にした円板。8 枚の縁板＋ハブ＋スポーク"""
    cx, cy, cz = c
    out = [Box(f'{name}_hub', bone, [cx - 2.0, cy - 2.0, cz - 2.0], [cx + 2.0, cy + 2.0, cz + 2.0], 'ir')]
    for i in range(8):
        a = math.radians(i * 45.0)
        py, pz = cy + math.cos(a) * (r - 1.2), cz + math.sin(a) * (r - 1.2)
        ln = 2 * math.pi * (r - 1.2) / 8 * 0.62
        out.append(Box(f'{name}_rim{i}', bone, [cx - 1.4, py - 1.5, pz - ln], [cx + 1.4, py + 1.5, pz + ln], 'wl', rot=[-i * 45.0, 0, 0], pivot=[cx, py, pz]))
    for i in range(4):
        out.append(Box(f'{name}_sp{i}', bone, [cx - 0.7, cy - 0.7, cz - (r - 2.0)], [cx + 0.7, cy + 0.7, cz + (r - 2.0)], 'wd', rot=[i * 45.0, 0, 0], pivot=[cx, cy, cz]))
    return out


def horse(P, p, sx):
    """sx=+1 は a_（+X）、-1 は b_"""
    bd = P[f'{p}body']
    x = bd[0]
    b = [
        Box(f'{p}torso', f'{p}body', [x - 5.4, 19.0, -33.0], [x + 5.4, 31.0, -9.0], 'hr'),
        Box(f'{p}chest', f'{p}body', [x - 4.8, 20.0, -35.0], [x + 4.8, 30.0, -31.0], 'hr'),
        Box(f'{p}rump', f'{p}body', [x - 5.0, 21.0, -14.0], [x + 5.0, 31.0, -7.0], 'hr'),
        Box(f'{p}belly', f'{p}body', [x - 4.0, 18.0, -29.0], [x + 4.0, 20.0, -12.0], 'hd'),
        Box(f'{p}blanket', f'{p}body', [x - 5.8, 26.0, -26.0], [x + 5.8, 31.4, -16.0], 'rd'),
        Box(f'{p}harness', f'{p}body', [x - 5.7, 22.0, -33.4], [x + 5.7, 24.0, -31.6], 'hv'),
    ]
    b.append(seg(f'{p}neck_s', f'{p}neck', (x, 28.0, -32.0), (x, 35.0, -38.0), 6.0, 5.0, 'hr'))
    b.append(Box(f'{p}mane', f'{p}neck', [x - 0.9, 30.0, -37.6], [x + 0.9, 38.0, -31.0], 'mn', rot=[-32, 0, 0], pivot=[x, 30.0, -34.0]))
    b += [
        Box(f'{p}skull', f'{p}head', [x - 3.0, 31.0, -47.0], [x + 3.0, 38.0, -40.0], 'hr'),
        Box(f'{p}muzzle', f'{p}head', [x - 2.4, 30.0, -50.0], [x + 2.4, 34.4, -46.0], 'hd'),
        Box(f'{p}blaze', f'{p}head', [x - 0.9, 33.0, -47.4], [x + 0.9, 38.4, -44.0], 'wh'),
        Box(f'{p}eye_l', f'{p}head', [x + 2.9, 34.4, -45.0], [x + 3.4, 36.0, -43.4], 'hv'),
        Box(f'{p}eye_r', f'{p}head', [x - 3.4, 34.4, -45.0], [x - 2.9, 36.0, -43.4], 'hv'),
        Box(f'{p}bridle', f'{p}head', [x - 3.2, 33.0, -45.4], [x + 3.2, 34.0, -44.2], 'hv'),
        Box(f'{p}ear_l_s', f'{p}ear_l', [x + 2.0, 37.0, -43.0], [x + 3.6, 40.4, -41.4], 'hr'),
        Box(f'{p}ear_r_s', f'{p}ear_r', [x - 3.6, 37.0, -43.0], [x - 2.0, 40.4, -41.4], 'hr'),
    ]
    b += legs(P, 3.4, 2.8, 'hr', 'hr', 'hv', pre=p, foot=(3.8, 1.8))
    for s in ('fl', 'fr', 'bl', 'br'):
        k = P[f'{p}leg_{s}_lo']
        b.append(Box(f'{p}sock_{s}', f'{p}leg_{s}_lo', [k[0] - 1.8, 1.8, k[2] - 1.8], [k[0] + 1.8, 5.2, k[2] + 1.8], 'wh'))
    b.append(seg(f'{p}tail_s', f'{p}tail', P[f'{p}tail'], (x, 18.0, -3.0), 3.4, 2.0, 'mn'))
    return b


def carriage(P):
    b = [
        Box('bed', 'cart', [-12.0, 14.0, 2.0], [12.0, 17.0, 40.0], 'wd'),
        Box('side_l', 'cart', [11.0, 17.0, 6.0], [13.0, 26.0, 40.0], 'wd'),
        Box('side_r', 'cart', [-13.0, 17.0, 6.0], [-11.0, 26.0, 40.0], 'wd'),
        Box('back_w', 'cart', [-13.0, 17.0, 38.0], [13.0, 28.0, 40.4], 'wd'),
        Box('front_w', 'cart', [-13.0, 17.0, 4.0], [13.0, 30.0, 6.0], 'wd'),
        Box('rail_l', 'cart', [10.6, 25.6, 6.0], [13.4, 27.2, 40.4], 'ir'),
        Box('rail_r', 'cart', [-13.4, 25.6, 6.0], [-10.6, 27.2, 40.4], 'ir'),
        Box('pole', 'cart', [-1.2, 15.0, -22.0], [1.2, 17.0, 4.0], 'wl'),
        Box('axle_f', 'cart', [-17.0, 7.0, 5.0], [17.0, 9.0, 7.0], 'ir'),
        Box('axle_b', 'cart', [-17.0, 9.0, 32.0], [17.0, 11.0, 34.0], 'ir'),
        Box('seat', 'cart', [-8.0, 30.0, 6.0], [8.0, 32.0, 14.0], 'rd'),
        Box('seat_back', 'cart', [-8.0, 32.0, 12.6], [8.0, 38.0, 14.6], 'rd'),
        Box('seat_post_l', 'cart', [7.0, 26.0, 6.0], [9.0, 30.0, 8.0], 'wl'),
        Box('seat_post_r', 'cart', [-9.0, 26.0, 6.0], [-7.0, 30.0, 8.0], 'wl'),
    ]
    # 幌の枠と布（荷台の後ろ半分）
    for i, z in enumerate((18.0, 26.0, 34.0)):
        b.append(Box(f'hoop_l{i}', 'cart', [10.8, 26.0, z], [12.2, 38.0, z + 1.4], 'wl'))
        b.append(Box(f'hoop_r{i}', 'cart', [-12.2, 26.0, z], [-10.8, 38.0, z + 1.4], 'wl'))
        b.append(Box(f'hoop_t{i}', 'cart', [-12.2, 37.0, z], [12.2, 39.0, z + 1.4], 'wl'))
    b.append(Box('canopy', 'cart', [-12.6, 38.6, 17.0], [12.6, 40.6, 36.4], 'cl'))
    b.append(Box('canopy_l', 'cart', [11.0, 28.0, 17.4], [12.6, 38.8, 36.0], 'cl'))
    b.append(Box('canopy_r', 'cart', [-12.6, 28.0, 17.4], [-11.0, 38.8, 36.0], 'cl'))
    # 後ろの腰掛け 3 つ（選定 A の「御者台と後ろの三つの腰掛け」。座る所は MountEntity.CARRIAGE_SEATS）
    b += [x for z in (18.4, 26.4, 34.0) for x in (Box(f'bench{int(z)}', 'cart', [-9.0, 19.0, z], [9.0, 21.0, z + 3.0], 'rd'),
                                                  Box(f'bench{int(z)}_leg_l', 'cart', [6.0, 17.0, z + 0.5], [8.0, 19.0, z + 2.5], 'wl'),
                                                  Box(f'bench{int(z)}_leg_r', 'cart', [-8.0, 17.0, z + 0.5], [-6.0, 19.0, z + 2.5], 'wl'))]
    # ランタン
    b += [Box('lamp_post', 'cart', [11.6, 30.0, 7.0], [12.8, 36.0, 8.2], 'ir'), Box('lamp', 'cart', [10.8, 35.0, 6.2], [13.6, 39.0, 9.0], 'gl')]
    b += wheel('wf_l', 'wheel_fl', (16.6, 8.0, 6.0), 8.0) + wheel('wf_r', 'wheel_fr', (-16.6, 8.0, 6.0), 8.0)
    b += wheel('wb_l', 'wheel_bl', (16.6, 10.0, 33.0), 10.0) + wheel('wb_r', 'wheel_br', (-16.6, 10.0, 33.0), 10.0)
    b += horse(P, 'a_', 1) + horse(P, 'b_', -1)
    # 二頭をつなぐくびき棒
    b.append(Box('yoke', 'root', [-13.0, 29.0, -34.0], [13.0, 31.0, -32.0], 'wl'))
    return b


if __name__ == '__main__':
    run(carriage, MATS, 'carriage', sys.argv[1])
