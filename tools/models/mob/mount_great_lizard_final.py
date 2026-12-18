# -*- coding: utf-8 -*-
"""大とかげ（mount_great_lizard）の箱の模型（12/03、グループ C の 6 体目）。
  python -I tools/models/mob/mount_great_lizard_final.py <作業フォルダ>
  → <作業フォルダ>/mount_great_lizard/mount_great_lizard_F.{geo.json,png}・_glow.png
第 1 章の乗り物。平たく長い大とかげ。オリーブの鱗・背の稜の骨板・黄色い腹・開く顎と並ぶ歯・外へ張る脚と太い爪・三節の長い尾・褐色の鞍掛け。
前は -Z、_fl は +X 側、1 単位 = 1 画素（骨は今の geo のまま。座る高さ 26）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mount_kit import Box, seg, legs, chain, saddle, run  # noqa: E402
from mobkit import mat  # noqa: E402

MATS = {
    'sc': mat('#1c2a14', '#5a7a34', 'cloth', 0.5),
    'dk': mat('#0e160a', '#2e4220', 'cloth', 0.4),
    'bl': mat('#6a5a22', '#d8c46a', 'cloth', 0.35),
    'bn': mat('#6a604a', '#eae0c0', 'plain', 0.3),
    'ts': mat('#08090a', '#242820', 'plain', 0.3),
    'br': mat('#2a1a10', '#6a4a30', 'cloth', 0.3),
    'gl': mat('#c8a020', '#fff0a0', 'plain', 0.1, glow=True),
}


def lizard(P):
    b = [
        Box('torso', 'body', [-6.4, 14.0, -15.0], [6.4, 25.0, 6.0], 'sc'),
        Box('hip', 'body', [-6.8, 14.0, 2.0], [6.8, 24.4, 10.0], 'sc'),
        Box('belly', 'body', [-5.6, 12.6, -13.0], [5.6, 14.6, 9.0], 'bl'),
    ]
    for i, z in enumerate(range(-12, 10, 4)):
        b.append(Box(f'plate{i}', 'body', [-1.0, 24.6, z], [1.0, 27.6 - abs(z + 1) * 0.12, z + 2.4], 'bn'))
    b += saddle('body', 5.2, 25.0, -8.0, 0.0, 'br', 'ts')
    # 首（長く前へ）と頭
    b.append(seg('neck_s', 'neck', (0, 19.6, -13.0), (0, 20.8, -21.4), 8.4, 7.4, 'sc'))
    b += [
        Box('skull', 'head', [-4.2, 18.6, -31.0], [4.2, 25.6, -21.6], 'sc'),
        Box('snout', 'head', [-3.0, 18.4, -36.4], [3.0, 23.0, -30.0], 'dk'),
        Box('nostril_l', 'head', [1.0, 22.4, -36.6], [2.2, 23.2, -35.6], 'ts'),
        Box('nostril_r', 'head', [-2.2, 22.4, -36.6], [-1.0, 23.2, -35.6], 'ts'),
        Box('eye_l', 'head', [3.8, 22.8, -27.4], [4.8, 24.6, -25.4], 'gl'),
        Box('eye_r', 'head', [-4.8, 22.8, -27.4], [-3.8, 24.6, -25.4], 'gl'),
        Box('brow_l', 'head', [3.2, 24.6, -28.0], [5.0, 26.0, -24.4], 'bn'),
        Box('brow_r', 'head', [-5.0, 24.6, -28.0], [-3.2, 26.0, -24.4], 'bn'),
        Box('jaw', 'jaw', [-3.4, 17.0, -35.0], [3.4, 19.6, -24.0], 'bl', rot=[10, 0, 0], pivot=[0, 20, -24.6]),
    ]
    for i, x in enumerate((-2.4, -0.8, 0.8, 2.4)):
        b.append(Box(f'tooth_u{i}', 'head', [x - 0.4, 17.0, -35.6], [x + 0.4, 19.0, -34.6], 'bn'))
        b.append(Box(f'tooth_l{i}', 'jaw', [x - 0.4, 19.4, -34.6], [x + 0.4, 21.2, -33.6], 'bn', rot=[10, 0, 0], pivot=[0, 20, -24.6]))
    b += legs(P, 4.6, 3.8, 'sc', 'dk', 'ts', foot=(5.2, 1.8), toes=3)
    b += chain(P, ['tail', 'tail2', 'tail3'], [8.0, 6.0, 4.0], ['sc', 'sc', 'dk'], tip=(0, 14.4, 34.0))
    for i, (z, y) in enumerate(((6.0, 22.0), (12.0, 21.0), (18.0, 20.0), (24.0, 18.6))):
        b.append(Box(f'tailplate{i}', 'tail', [-0.8, y, z], [0.8, y + 2.6 - i * 0.4, z + 2.0], 'bn'))
    return b


if __name__ == '__main__':
    run(lizard, MATS, 'great_lizard', sys.argv[1])
