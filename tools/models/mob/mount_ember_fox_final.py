# -*- coding: utf-8 -*-
"""熾の狐（mount_ember_fox）の箱の模型（12/03、グループ C の 3 体目）。
  python -I tools/models/mob/mount_ember_fox_final.py <作業フォルダ>
  → <作業フォルダ>/mount_ember_fox/mount_ember_fox_F.{geo.json,png}・_glow.png
第 5 章の乗り物。三尾の狐。朱の毛・白い胸と顎・黒い脚先・尖った耳と長い鼻づら・三本の尾（先が熾のように光る）・赤い鞍掛け。前は -Z、_fl は +X 側、
1 単位 = 1 画素（骨は今の geo のまま。座る高さ 28）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mount_kit import Box, seg, legs, chain, saddle, run  # noqa: E402
from mobkit import mat  # noqa: E402

MATS = {
    'fr': mat('#5a1c0c', '#d2561c', 'cloth', 0.45),
    'wh': mat('#8a8078', '#f6f0e6', 'cloth', 0.4),
    'dk': mat('#0a0807', '#34261e', 'plain', 0.3),
    'rd': mat('#3a0e10', '#8a2a2c', 'cloth', 0.3),
    'gl': mat('#d8541a', '#ffe08a', 'plain', 0.1, glow=True),
}


def fox(P):
    b = [
        Box('chest', 'body', [-5.6, 15.6, -13.0], [5.6, 26.0, 1.0], 'fr'),
        Box('hind', 'body', [-5.4, 16.6, 0.0], [5.4, 26.0, 11.0], 'fr'),
        Box('belly', 'body', [-4.4, 14.8, -9.0], [4.4, 16.6, 9.0], 'wh'),
        Box('ruff', 'body', [-4.8, 20.0, -14.6], [4.8, 27.6, -10.0], 'wh'),
    ]
    b += saddle('body', 5.0, 26.0, -4.0, 6.0, 'rd', 'dk')
    b.append(Box('neck_s', 'neck', [-3.4, 22.0, -16.0], [3.4, 31.0, -9.0], 'fr', rot=[22, 0, 0], pivot=[0, 23.0, -11.0]))
    b += [
        Box('skull', 'head', [-3.6, 25.4, -20.6], [3.6, 31.8, -14.0], 'fr'),
        Box('cheek_l', 'head', [2.6, 24.2, -22.0], [4.2, 28.2, -15.6], 'wh', rot=[0, 14, 0], pivot=[3, 26, -18]),
        Box('cheek_r', 'head', [-4.2, 24.2, -22.0], [-2.6, 28.2, -15.6], 'wh', rot=[0, -14, 0], pivot=[-3, 26, -18]),
        Box('muzzle', 'head', [-2.0, 25.2, -26.0], [2.0, 29.2, -20.0], 'wh'),
        Box('nose', 'head', [-1.2, 26.6, -26.8], [1.2, 28.8, -25.8], 'dk'),
        Box('eye_l', 'head', [3.2, 28.4, -19.4], [3.9, 29.6, -17.8], 'gl'),
        Box('eye_r', 'head', [-3.9, 28.4, -19.4], [-3.2, 29.6, -17.8], 'gl'),
        Box('stripe', 'head', [-0.9, 29.2, -22.0], [0.9, 31.9, -14.4], 'dk'),
    ]
    for s, nm in ((1, 'l'), (-1, 'r')):
        b.append(Box(f'ear_{nm}', f'ear_{nm}', [s * 2.4 + (0 if s > 0 else -3.6), 32.0, -19.0], [s * 2.4 + (3.6 if s > 0 else 0), 38.4, -16.6], 'fr', rot=[0, 0, s * 10], pivot=[s * 2.4, 33, -18]))
        b.append(Box(f'ear_in_{nm}', f'ear_{nm}', [s * 2.8 + (0 if s > 0 else -2.4), 32.4, -19.2], [s * 2.8 + (2.4 if s > 0 else 0), 36.6, -18.8], 'dk', rot=[0, 0, s * 10], pivot=[s * 2.4, 33, -18]))
    b += legs(P, 3.2, 2.4, 'fr', 'dk', 'dk', foot=(3.0, 1.8))
    # 三尾（各 2 節。先が熾）
    for nm, n2, c0 in (('tail_c', 'tail_c2', (0, 23.0, 10.6)), ('tail_l', 'tail_l2', (1.2, 23.0, 10.6)), ('tail_r', 'tail_r2', (-1.2, 23.0, 10.6))):
        p1, p2 = P[nm], P[n2]
        b.append(seg(f'{nm}_a', nm, p1, p2, 7.0, 7.0, 'fr'))
        tip = (p2[0] + (p2[0] - p1[0]) * 0.5, p2[1] + (p2[1] - p1[1]) * 0.5, p2[2] + (p2[2] - p1[2]) * 0.5)
        b.append(seg(f'{nm}_b', n2, p2, tip, 8.0, 8.0, 'fr'))
        b.append(seg(f'{nm}_tip', n2, (p2[0] + (tip[0] - p2[0]) * 0.5, p2[1] + (tip[1] - p2[1]) * 0.5, p2[2] + (tip[2] - p2[2]) * 0.5), (tip[0] + (tip[0] - p2[0]) * 0.35, tip[1] + (tip[1] - p2[1]) * 0.35, tip[2] + (tip[2] - p2[2]) * 0.35), 6.0, 6.0, 'gl'))
    return b


if __name__ == '__main__':
    run(fox, MATS, 'ember_fox', sys.argv[1])
