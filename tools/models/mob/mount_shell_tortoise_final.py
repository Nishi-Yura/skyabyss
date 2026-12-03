# -*- coding: utf-8 -*-
"""殻の陸亀（mount_shell_tortoise）の箱の模型（12/03、グループ C の 5 体目）。
  python -I tools/models/mob/mount_shell_tortoise_final.py <作業フォルダ>
  → <作業フォルダ>/mount_shell_tortoise/mount_shell_tortoise_F.{geo.json,png}・_glow.png
第 3 章の乗り物。大きな甲羅の亀。段になった丸い甲羅（縁の板・背の稜・苔と小さな貝）・太い短い脚と爪・低い頭と鉤の嘴・短い尾・甲羅の背に鞍。
前は -Z、_fl は +X 側、1 単位 = 1 画素（骨は今の geo のまま。座る高さ 32）。甲羅は body 骨。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mount_kit import Box, seg, legs, chain, saddle, run  # noqa: E402
from mobkit import mat  # noqa: E402

MATS = {
    'sh': mat('#2a2a22', '#7a735a', 'plain', 0.45),
    'sr': mat('#3a362a', '#9a9272', 'plain', 0.4),
    'sk': mat('#1c2a1e', '#5a7a52', 'cloth', 0.4),
    'ms': mat('#1e3a1a', '#58922e', 'plain', 0.4),
    'bn': mat('#6a6050', '#e2d8bc', 'plain', 0.3),
    'dk': mat('#080a08', '#2a2e28', 'plain', 0.3),
    'rd': mat('#1c2c3a', '#3c6a8a', 'cloth', 0.3),
    'gl': mat('#a8d84a', '#f4ffb0', 'plain', 0.1, glow=True),
}


def tortoise(P):
    b = [
        Box('plastron', 'body', [-10.0, 13.6, -13.0], [10.0, 17.0, 14.0], 'bn'),
        Box('shell_lo', 'body', [-14.0, 16.4, -15.0], [14.0, 24.0, 16.0], 'sh'),
        Box('shell_mid', 'body', [-12.0, 24.0, -13.0], [12.0, 29.6, 14.0], 'sh'),
        Box('shell_top', 'body', [-9.0, 29.6, -10.0], [9.0, 32.0, 11.0], 'sr'),
        Box('ridge', 'body', [-1.6, 31.8, -11.0], [1.6, 33.0, 12.0], 'sr'),
        Box('rim_f', 'body', [-11.0, 16.0, -16.4], [11.0, 21.6, -14.6], 'sr'),
        Box('rim_b', 'body', [-11.0, 16.0, 15.0], [11.0, 21.6, 17.0], 'sr'),
        Box('rim_l', 'body', [13.8, 16.0, -12.0], [15.8, 21.6, 13.0], 'sr'),
        Box('rim_r', 'body', [-15.8, 16.0, -12.0], [-13.8, 21.6, 13.0], 'sr'),
    ]
    # 甲羅の板の継ぎ目（暗い溝）と苔・小さな貝
    for z in (-6.0, 2.0, 9.0):
        b.append(Box(f'seam{z}', 'body', [-12.2, 24.0, z], [12.2, 29.7, z + 0.7], 'dk'))
    b += [Box('moss1', 'body', [-12.4, 21.0, -6.0], [-9.0, 26.0, 2.0], 'ms'), Box('moss2', 'body', [8.0, 22.0, 4.0], [12.4, 27.0, 12.0], 'ms'),
          Box('moss3', 'body', [-6.0, 30.4, 3.0], [-2.0, 32.2, 8.0], 'ms')]
    for i, (x, y, z) in enumerate(((11.6, 20.0, -8.0), (-10.8, 23.0, 7.0), (6.0, 29.4, -6.0), (-5.0, 31.4, -2.0))):
        b.append(Box(f'barn{i}', 'body', [x - 1.2, y, z - 1.2], [x + 1.2, y + 2.0, z + 1.2], 'bn'))
    b.append(Box('glow_a', 'body', [-0.8, 32.9, -4.0], [0.8, 33.5, -2.0], 'gl'))
    b.append(Box('glow_b', 'body', [-0.8, 32.9, 4.0], [0.8, 33.5, 6.0], 'gl'))
    b += saddle('body', 6.0, 33.0, -3.0, 6.0, 'rd', 'dk', name='saddle')
    # 首と頭
    b.append(seg('neck_s', 'neck', (0, 15.4, -12.0), (0, 17.4, -20.6), 6.4, 6.4, 'sk'))
    b += [
        Box('skull', 'head', [-3.6, 14.6, -26.0], [3.6, 21.0, -19.6], 'sk'),
        Box('beak', 'head', [-2.4, 14.0, -28.4], [2.4, 17.6, -25.0], 'bn'),
        Box('beak_up', 'head', [-2.0, 16.4, -28.8], [2.0, 18.0, -26.0], 'bn'),
        Box('eye_l', 'head', [3.2, 18.0, -24.0], [4.0, 19.4, -22.4], 'gl'),
        Box('eye_r', 'head', [-4.0, 18.0, -24.0], [-3.2, 19.4, -22.4], 'gl'),
        Box('brow', 'head', [-3.8, 19.6, -25.0], [3.8, 21.2, -22.0], 'sr'),
    ]
    b += legs(P, 6.4, 5.6, 'sk', 'sk', 'dk', foot=(7.0, 2.4), toes=3)
    b += chain(P, ['tail'], [3.6], ['sk'], tip=(0, 12.0, 21.0))
    return b


if __name__ == '__main__':
    run(tortoise, MATS, 'shell_tortoise', sys.argv[1])
