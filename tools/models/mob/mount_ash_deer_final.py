# -*- coding: utf-8 -*-
"""燠の鹿（mount_ash_deer）の箱の模型（12/03、グループ C の 2 体目）。
  python -I tools/models/mob/mount_ash_deer_final.py <作業フォルダ>
  → <作業フォルダ>/mount_ash_deer/mount_ash_deer_F.{geo.json,png}・_glow.png
第 1 章の乗り物。灰を被った細身の鹿。炭色の毛・灰白の腹と喉・熾が脈打つ背の斑・二叉に広がる熾の角（先が光る）・細い脚と黒い蹄・短い尾・黒い鞍掛け。
前は -Z、_fl は +X 側、1 単位 = 1 画素（骨は今の geo のまま。座る高さ 30）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mount_kit import Box, seg, legs, chain, saddle, run  # noqa: E402
from mobkit import mat  # noqa: E402

MATS = {
    'ch': mat('#14110f', '#4a403a', 'cloth', 0.45),
    'as': mat('#6a6560', '#d8d2c8', 'cloth', 0.4),
    'em': mat('#5a2a14', '#a04a22', 'plain', 0.3),
    'dk': mat('#080706', '#2a2422', 'plain', 0.3),
    'bl': mat('#1a1614', '#3a322e', 'cloth', 0.3),
    'gl': mat('#c8501a', '#ffd070', 'plain', 0.1, glow=True),
}


def deer(P):
    b = [
        Box('chest', 'body', [-5.8, 17.4, -13.0], [5.8, 28.6, 1.0], 'ch'),
        Box('hind', 'body', [-5.4, 18.0, 0.0], [5.4, 28.0, 13.0], 'ch'),
        Box('belly', 'body', [-4.8, 16.6, -8.0], [4.8, 18.4, 10.0], 'as'),
        Box('withers', 'body', [-4.2, 28.0, -10.0], [4.2, 30.0, -2.0], 'ch'),
    ]
    b += saddle('body', 5.0, 28.6, -2.0, 7.0, 'bl', 'dk')
    # 背の熾の斑
    for i, (x, z) in enumerate(((-2.4, -8.0), (2.2, -5.0), (-1.6, 4.0), (2.4, 9.0), (-2.4, 11.0))):
        b.append(Box(f'spot{i}', 'body', [x - 1.0, 28.0, z - 1.0], [x + 1.0, 28.9 if i % 2 else 28.4, z + 1.0], 'gl'))
    # 首（斜めに上へ）と頭
    b.append(Box('neck_s', 'neck', [-3.4, 27.0, -16.6], [3.4, 38.0, -8.6], 'ch', rot=[26, 0, 0], pivot=[0, 28.0, -10.0]))
    b.append(Box('throat', 'neck', [-2.6, 26.0, -17.4], [2.6, 36.0, -12.0], 'as', rot=[26, 0, 0], pivot=[0, 28.0, -10.0]))
    b += [
        Box('skull', 'head', [-3.4, 31.4, -22.8], [3.4, 37.6, -15.6], 'ch'),
        Box('muzzle', 'head', [-2.4, 30.4, -28.0], [2.4, 34.4, -22.0], 'as'),
        Box('nose', 'head', [-1.8, 31.0, -28.6], [1.8, 33.4, -27.8], 'dk'),
        Box('eye_l', 'head', [3.0, 34.6, -21.6], [3.8, 35.8, -20.0], 'gl'),
        Box('eye_r', 'head', [-3.8, 34.6, -21.6], [-3.0, 35.8, -20.0], 'gl'),
    ]
    for s, nm in ((1, 'l'), (-1, 'r')):
        b.append(Box(f'ear_{nm}', f'ear_{nm}', [s * 2.4 + (0 if s > 0 else -4.2), 36.6, -21.8], [s * 2.4 + (4.2 if s > 0 else 0), 40.6, -20.2], 'ch', rot=[0, 0, s * 34], pivot=[s * 2.4, 37.4, -21]))
        # 角: 根元から外上へ、二叉に分かれる
        main = [(s * 2.4, 37.4, -17.6), (s * 4.6, 42.4, -17.2), (s * 7.0, 47.4, -18.4), (s * 7.4, 52.0, -21.6)]
        for i in range(3):
            b.append(seg(f'ant_{nm}{i}', 'head', main[i], main[i + 1], 1.7 - i * 0.2, 1.7 - i * 0.2, 'em'))
        br = [(s * 4.6, 42.4, -17.2), (s * 2.6, 46.6, -19.6), (s * 1.8, 51.0, -23.2)]
        for i in range(2):
            b.append(seg(f'ant_br_{nm}{i}', 'head', br[i], br[i + 1], 1.4, 1.4, 'em'))
        b.append(seg(f'ant_tip_{nm}', 'head', (s * 7.4, 52.0, -21.6), (s * 8.0, 56.0, -25.0), 1.3, 1.3, 'gl'))
        b.append(seg(f'ant_brtip_{nm}', 'head', (s * 1.8, 51.0, -23.2), (s * 1.4, 54.6, -26.6), 1.1, 1.1, 'gl'))
    b += legs(P, 3.6, 2.6, 'ch', 'bl', 'dk', foot=(3.4, 2.0))
    b += chain(P, ['tail'], [3.2], ['as'], tip=(0, 23.6, 16.4))
    return b


if __name__ == '__main__':
    run(deer, MATS, 'ash_deer', sys.argv[1])
