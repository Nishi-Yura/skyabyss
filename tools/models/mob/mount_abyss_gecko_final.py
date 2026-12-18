# -*- coding: utf-8 -*-
"""深淵のヤモリ（mount_abyss_gecko）の箱の模型（12/03、グループ C の 7 体目）。
  python -I tools/models/mob/mount_abyss_gecko_final.py <作業フォルダ>
  → <作業フォルダ>/mount_abyss_gecko/mount_abyss_gecko_F.{geo.json,png}・_glow.png
第 6 章の乗り物。深淵に棲む大きなヤモリ。青黒い滑らかな皮・背に並ぶ光る斑・丸く大きな目（光る）・外へ大きく張る脚と吸盤の指・扁平な頭・
ひれの付く長い尾（先が光る）・黒い鞍掛け。前は -Z、_fl は +X 側、1 単位 = 1 画素（骨は今の geo のまま。座る高さ 25）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mount_kit import Box, seg, legs, chain, saddle, run  # noqa: E402
from mobkit import mat  # noqa: E402

MATS = {
    'sk': mat('#080e1c', '#2a4468', 'cloth', 0.45),
    'dk': mat('#04070e', '#14223a', 'cloth', 0.35),
    'bl': mat('#1c3a52', '#6a9ab4', 'cloth', 0.35),
    'pd': mat('#10202e', '#3a5a74', 'plain', 0.3),
    'ts': mat('#05060a', '#1c2030', 'plain', 0.3),
    'gl': mat('#2a90c8', '#c8f4ff', 'plain', 0.1, glow=True),
}


def gecko(P):
    b = [
        Box('torso', 'body', [-8.0, 10.0, -12.0], [8.0, 21.0, 8.0], 'sk'),
        Box('hip', 'body', [-8.6, 10.0, 4.0], [8.6, 20.4, 11.0], 'sk'),
        Box('belly', 'body', [-6.8, 8.6, -10.0], [6.8, 10.6, 9.0], 'bl'),
    ]
    for i, (x, z) in enumerate(((-3.6, -8.0), (3.4, -5.0), (-3.0, -1.0), (3.6, 3.0), (-3.2, 7.0), (2.4, 9.6))):
        b.append(Box(f'spot{i}', 'body', [x - 1.2, 20.6, z - 1.2], [x + 1.2, 21.5, z + 1.2], 'gl'))
    b += saddle('body', 6.4, 21.4, -4.0, 6.0, 'ts', 'pd')
    b += [
        Box('skull', 'head', [-5.6, 14.0, -26.0], [5.6, 22.6, -12.0], 'sk'),
        Box('snout', 'head', [-4.0, 14.0, -31.0], [4.0, 19.6, -25.0], 'dk'),
        Box('jaw', 'head', [-3.6, 12.6, -30.0], [3.6, 14.6, -21.0], 'bl'),
        Box('eye_bulge_l', 'head', [3.6, 20.4, -24.0], [7.2, 24.4, -19.0], 'sk'),
        Box('eye_bulge_r', 'head', [-7.2, 20.4, -24.0], [-3.6, 24.4, -19.0], 'sk'),
        Box('eye_l', 'head', [5.6, 21.0, -24.4], [7.0, 23.8, -21.6], 'gl'),
        Box('eye_r', 'head', [-7.0, 21.0, -24.4], [-5.6, 23.8, -21.6], 'gl'),
        Box('nostril_l', 'head', [1.4, 18.6, -31.4], [2.6, 19.6, -30.6], 'ts'),
        Box('nostril_r', 'head', [-2.6, 18.6, -31.4], [-1.4, 19.6, -30.6], 'ts'),
    ]
    b += legs(P, 4.0, 3.2, 'sk', 'dk', 'pd', foot=(4.4, 1.2), toes=3, fz=0.0)
    for s in ('fl', 'fr', 'bl', 'br'):
        k = P[f'leg_{s}_lo']
        for i in (-1, 0, 1):
            b.append(Box(f'pad_{s}{i}', f'leg_{s}_lo', [k[0] + i * 1.8 - 0.8, 0.0, k[2] - 4.0], [k[0] + i * 1.8 + 0.8, 1.0, k[2] - 1.0], 'gl'))
    b += chain(P, ['tail'], [6.0], ['sk'], tip=(0, 15.0, 24.0))
    b.append(seg('tail2', 'tail', (0, 15.0, 24.0), (0, 14.0, 32.0), 4.0, 4.0, 'dk'))
    b.append(seg('tail_tip', 'tail', (0, 14.0, 32.0), (0, 14.0, 37.0), 3.0, 3.0, 'gl'))
    b.append(Box('fin', 'tail', [-0.5, 14.0, 14.0], [0.5, 20.0, 30.0], 'pd'))
    return b


if __name__ == '__main__':
    run(gecko, MATS, 'abyss_gecko', sys.argv[1])
