# -*- coding: utf-8 -*-
"""星の山猫（mount_star_lynx）の箱の模型（12/03、グループ C の 4 体目）。
  python -I tools/models/mob/mount_star_lynx_final.py <作業フォルダ>
  → <作業フォルダ>/mount_star_lynx/mount_star_lynx_F.{geo.json,png}・_glow.png
第 7 章の乗り物。夜空の毛の山猫。藍の毛に光る星の斑・頬の房毛・耳の先の房・長い脚と大きな足・しなる長い尾（先が白く光る）・紺の鞍掛け。
前は -Z、_fl は +X 側、1 単位 = 1 画素（骨は今の geo のまま。座る高さ 29）。耳の骨はないので耳は頭の骨に付ける。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mount_kit import Box, seg, legs, chain, saddle, run  # noqa: E402
from mobkit import mat  # noqa: E402

MATS = {
    'fu': mat('#0c1030', '#3a4682', 'cloth', 0.45),
    'lt': mat('#2a3468', '#8a98c8', 'cloth', 0.4),
    'dk': mat('#04050e', '#1c2040', 'plain', 0.3),
    'nv': mat('#0a0c20', '#222a58', 'cloth', 0.3),
    'gl': mat('#9aa8e8', '#ffffff', 'plain', 0.1, glow=True),
}


def lynx(P):
    b = [
        Box('chest', 'body', [-5.6, 15.4, -12.0], [5.6, 27.4, 1.0], 'fu'),
        Box('hind', 'body', [-5.2, 16.4, 0.0], [5.2, 26.8, 12.0], 'fu'),
        Box('belly', 'body', [-4.4, 14.6, -8.0], [4.4, 16.6, 9.0], 'lt'),
        Box('ruff', 'body', [-4.8, 18.0, -13.8], [4.8, 26.4, -9.0], 'lt'),
    ]
    b += saddle('body', 5.0, 27.0, -3.0, 6.0, 'nv', 'dk')
    # 背と腰の星の斑
    for i, (x, y, z) in enumerate(((-3.0, 25.6, -7.0), (2.4, 26.4, -2.0), (-1.4, 25.6, 6.0), (3.0, 24.0, 9.0), (-4.8, 21.0, 2.0), (4.8, 22.0, -6.0))):
        if abs(x) > 4.4:
            b.append(Box(f'star{i}', 'body', [(x - 0.5 if x > 0 else x - 0.2), y - 1.0, z - 1.0], [(x + 0.2 if x > 0 else x + 0.5), y + 1.0, z + 1.0], 'gl'))
        else:
            b.append(Box(f'star{i}', 'body', [x - 1.0, y, z - 1.0], [x + 1.0, y + 0.9, z + 1.0], 'gl'))
    b.append(Box('neck_s', 'neck', [-3.6, 22.0, -15.6], [3.6, 31.4, -8.6], 'fu', rot=[20, 0, 0], pivot=[0, 23.0, -10.0]))
    b += [
        Box('skull', 'head', [-4.0, 24.4, -19.6], [4.0, 31.4, -12.4], 'fu'),
        Box('cheek_l', 'head', [3.4, 22.0, -18.6], [5.4, 27.4, -13.0], 'lt', rot=[0, 0, 12], pivot=[4, 27, -16]),
        Box('cheek_r', 'head', [-5.4, 22.0, -18.6], [-3.4, 27.4, -13.0], 'lt', rot=[0, 0, -12], pivot=[-4, 27, -16]),
        Box('muzzle', 'head', [-2.2, 24.0, -23.2], [2.2, 28.4, -18.6], 'lt'),
        Box('nose', 'head', [-1.2, 25.6, -23.8], [1.2, 27.4, -22.8], 'dk'),
        Box('eye_l', 'head', [3.6, 27.4, -18.4], [4.3, 28.8, -16.6], 'gl'),
        Box('eye_r', 'head', [-4.3, 27.4, -18.4], [-3.6, 28.8, -16.6], 'gl'),
    ]
    for s, nm in ((1, 'l'), (-1, 'r')):
        b.append(Box(f'ear_{nm}', 'head', [s * 2.2 + (0 if s > 0 else -3.2), 31.0, -17.6], [s * 2.2 + (3.2 if s > 0 else 0), 36.0, -15.0], 'fu', rot=[0, 0, s * 8], pivot=[s * 2.2, 31, -16]))
        b.append(seg(f'tuft_{nm}', 'head', (s * 3.4, 35.6, -16.4), (s * 4.2, 39.8, -16.4), 1.2, 1.4, 'dk'))
    b += legs(P, 3.8, 2.8, 'fu', 'lt', 'dk', foot=(4.4, 2.0), toes=3)
    b += chain(P, ['tail'], [3.4], ['fu'], tip=(0, 26.0, 20.0))
    b.append(seg('tail_up', 'tail', (0, 26.0, 20.0), (0, 31.0, 26.0), 3.0, 3.0, 'fu'))
    b.append(seg('tail_tip', 'tail', (0, 31.0, 26.0), (0, 34.0, 29.0), 3.0, 3.0, 'gl'))
    return b


if __name__ == '__main__':
    run(lynx, MATS, 'star_lynx', sys.argv[1])
