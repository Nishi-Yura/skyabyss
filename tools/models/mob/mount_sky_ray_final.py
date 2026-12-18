# -*- coding: utf-8 -*-
"""空エイ（mount_sky_ray）の箱の模型（12/03、グループ C の 9 体目）。
  python -I tools/models/mob/mount_sky_ray_final.py <作業フォルダ>
  → <作業フォルダ>/mount_sky_ray/mount_sky_ray_F.{geo.json,png}・_glow.png
第 5 章の乗り物。空を泳ぐ大きなエイ。平たい菱形の体・長い翼（2 節）・先の尖る翼端・細く長い尾と棘・背の青い斑（光る）・白い腹・小さな目・鞍。
前は -Z、_l は +X 側、1 単位 = 1 画素（骨は今の geo のまま）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mount_kit import Box, seg, saddle, run  # noqa: E402
from mobkit import mat  # noqa: E402

MATS = {
    'bk': mat('#10203a', '#4a78a8', 'cloth', 0.45),
    'dk': mat('#060c1a', '#1c3250', 'cloth', 0.35),
    'wh': mat('#7a8a9a', '#f0f6fa', 'cloth', 0.3),
    'sd': mat('#1c2a50', '#5a6ec8', 'cloth', 0.3),
    'ts': mat('#05060e', '#20243a', 'plain', 0.3),
    'gl': mat('#58b8f0', '#e0f8ff', 'plain', 0.1, glow=True),
}


def ray(P):
    b = [
        Box('core', 'body', [-9.0, 19.0, -14.0], [9.0, 25.0, 12.0], 'bk'),
        Box('nose', 'body', [-6.0, 19.6, -20.0], [6.0, 24.0, -13.0], 'bk'),
        Box('nose_tip', 'body', [-3.0, 20.4, -23.0], [3.0, 23.0, -19.0], 'dk'),
        Box('belly', 'body', [-8.0, 18.0, -12.0], [8.0, 19.4, 10.0], 'wh'),
        Box('brow_l', 'body', [3.6, 24.6, -17.0], [6.4, 26.0, -12.0], 'dk'),
        Box('brow_r', 'body', [-6.4, 24.6, -17.0], [-3.6, 26.0, -12.0], 'dk'),
        Box('eye_l', 'body', [5.6, 22.4, -18.6], [7.2, 24.4, -16.4], 'gl'),
        Box('eye_r', 'body', [-7.2, 22.4, -18.6], [-5.6, 24.4, -16.4], 'gl'),
    ]
    for i, (x, z) in enumerate(((-3.0, -8.0), (3.0, -4.0), (-3.4, 1.0), (3.0, 6.0))):
        b.append(Box(f'spot{i}', 'body', [x - 1.2, 25.0, z - 1.2], [x + 1.2, 25.6, z + 1.2], 'gl'))
    b += saddle('body', 5.6, 25.4, -6.0, 4.0, 'sd', 'ts')
    for sx, s in ((1, 'l'), (-1, 'r')):
        # 翼: 付け根の厚い板 → 第 2 節（薄く先細り）
        x0, x1, x2 = 9.0 * sx, 13.0 * sx, 27.0 * sx
        b.append(Box(f'wing_in_{s}', f'wing_{s}', [min(x0, x1 + 0.0), 20.4, -10.0], [max(x0, x1 + 0.0), 24.0, 10.0], 'bk'))
        lo, hi = sorted((x1, x2))
        b.append(Box(f'wing_mid_{s}', f'wing_{s}', [lo, 21.0, -8.0], [hi, 23.8, 9.0], 'bk'))
        b.append(Box(f'wing_mid_u_{s}', f'wing_{s}', [lo + 1 * (1 if sx > 0 else -1) * 0, 23.8, -4.0], [hi, 24.4, 5.0], 'dk'))
        b.append(Box(f'wing_under_{s}', f'wing_{s}', [lo, 20.4, -7.0], [hi, 21.2, 8.0], 'wh'))
        lo2, hi2 = sorted((x2, 42.0 * sx))
        b.append(Box(f'wing_tip_{s}', f'wing_{s}2', [lo2, 21.6, -3.0], [hi2, 23.6, 10.0], 'bk'))
        b.append(Box(f'wing_tip_under_{s}', f'wing_{s}2', [lo2, 21.0, -2.0], [hi2, 21.8, 9.0], 'wh'))
        lo3, hi3 = sorted((40.0 * sx, 47.0 * sx))
        b.append(Box(f'wing_pt_{s}', f'wing_{s}2', [lo3, 22.0, 3.0], [hi3, 23.2, 12.0], 'dk'))
        b.append(Box(f'wing_glow_{s}', f'wing_{s}2', [min(30.0 * sx, 34.0 * sx), 23.5, 2.0], [max(30.0 * sx, 34.0 * sx), 24.0, 5.0], 'gl'))
    # 尾（細く長く、棘）
    b.append(seg('tail_a', 'tail', (0, 22.0, 12.0), (0, 21.6, 24.0), 4.4, 3.0, 'bk'))
    b.append(seg('tail_b', 'tail', (0, 21.6, 24.0), (0, 21.0, 36.0), 2.6, 2.0, 'dk'))
    b.append(seg('tail_c', 'tail', (0, 21.0, 36.0), (0, 20.6, 44.0), 1.6, 1.4, 'ts'))
    b.append(Box('barb', 'tail', [-0.6, 21.6, 28.0], [0.6, 24.0, 30.4], 'wh'))
    b.append(Box('barb2', 'tail', [-0.6, 21.0, 33.0], [0.6, 23.4, 35.0], 'wh'))
    b.append(Box('tip_glow', 'tail', [-0.7, 20.0, 43.0], [0.7, 21.4, 47.0], 'gl'))
    return b


if __name__ == '__main__':
    run(ray, MATS, 'sky_ray', sys.argv[1])
