# -*- coding: utf-8 -*-
"""角獣（mount_horn_beast）の箱の模型（12/03、グループ C の 1 体目）。
  python -I tools/models/mob/mount_horn_beast_final.py <作業フォルダ>
  → <作業フォルダ>/mount_horn_beast/mount_horn_beast_F.{geo.json,png}・_glow.png
第 1 章の乗り物。牛のように重い獣。肩の瘤・長い毛の深い茶の体・前へ巻く象牙の太い角・白い鼻すじ・暗い蹄・房の尾・赤い鞍掛け。前は -Z、_fl は +X 側、
1 単位 = 1 画素（骨は今の geo のまま。座る高さ 33）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mount_kit import Box, seg, legs, chain, saddle, run  # noqa: E402
from mobkit import mat  # noqa: E402

MATS = {
    'hd': mat('#2c1d16', '#7a5640', 'cloth', 0.45),
    'hl': mat('#4a3426', '#a07a5a', 'cloth', 0.4),
    'iv': mat('#9a8e78', '#f2ead6', 'plain', 0.3),
    'dk': mat('#0c0a0a', '#3a3030', 'plain', 0.3),
    'rd': mat('#3a0c10', '#8a2630', 'cloth', 0.3),
    'wh': mat('#a09a90', '#f2eee6', 'cloth', 0.35),
    'gl': mat('#c88a20', '#ffd870', 'plain', 0.1, glow=True),
}


def beast(P):
    b = [
        Box('chest', 'body', [-8.4, 17.0, -14.0], [8.4, 32.0, 2.0], 'hd'),
        Box('hind', 'body', [-7.6, 18.0, 0.0], [7.6, 31.0, 14.4], 'hd'),
        Box('belly', 'body', [-7.0, 15.6, -8.0], [7.0, 18.2, 10.0], 'hl'),
        Box('hump', 'body', [-5.6, 31.0, -11.0], [5.6, 35.4, -2.0], 'hd'),
        Box('mane', 'body', [-4.4, 33.0, -14.0], [4.4, 35.8, -8.0], 'hl'),
    ]
    b += saddle('body', 6.6, 32.4, -2.0, 8.0, 'rd', 'hl')
    # 首と頭
    b.append(Box('neck_s', 'neck', [-5.0, 28.0, -18.0], [5.0, 37.0, -8.0], 'hd', rot=[28, 0, 0], pivot=[0, 29.0, -10.0]))
    b += [
        Box('skull', 'head', [-5.4, 30.0, -26.0], [5.4, 38.8, -17.4], 'hd',
            decals={'north': [(3, 3, 'gl', 4), (8, 3, 'gl', 4)] if False else []}),
        Box('muzzle', 'head', [-3.8, 29.0, -31.6], [3.8, 34.6, -25.0], 'hl'),
        Box('nose', 'head', [-3.2, 29.4, -32.2], [3.2, 32.6, -31.4], 'dk'),
        Box('blaze', 'head', [-1.0, 34.6, -31.0], [1.0, 38.9, -20.0], 'wh'),
        Box('eye_l', 'head', [4.8, 34.6, -24.4], [5.6, 36.0, -22.6], 'gl'),
        Box('eye_r', 'head', [-5.6, 34.6, -24.4], [-4.8, 36.0, -22.6], 'gl'),
        Box('jaw', 'head', [-3.0, 27.8, -30.0], [3.0, 30.0, -22.0], 'hl'),
    ]
    for s, nm in ((1, 'l'), (-1, 'r')):
        pts = [(s * 4.6, 37.4, -20.6), (s * 9.4, 38.8, -21.4), (s * 11.4, 42.4, -24.4), (s * 10.4, 46.0, -29.4), (s * 7.6, 47.6, -33.4)]
        for i in range(4):
            b.append(seg(f'horn_{nm}{i}', 'head', pts[i], pts[i + 1], 3.8 - i * 0.7, 3.8 - i * 0.7, 'iv'))
        b.append(Box(f'ear_{nm}', f'ear_{nm}', [s * 3.2 + (0.4 if s > 0 else -4.6), 36.0, -22.0], [s * 3.2 + (4.6 if s > 0 else -0.4), 38.0, -19.6], 'hd', rot=[0, 0, s * 18], pivot=[s * 3.2, 37.0, -21]))
    # 脚・尾
    b += legs(P, 6.2, 4.4, 'hd', 'hl', 'dk', foot=(5.4, 2.4))
    b += chain(P, ['tail'], [3.0], ['hd'], tip=(0, 20.0, 17.0))
    b.append(Box('tuft', 'tail', [-2.4, 14.6, 15.6], [2.4, 21.0, 19.8], 'hl'))
    return b


if __name__ == '__main__':
    run(beast, MATS, 'horn_beast', sys.argv[1])
