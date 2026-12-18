# -*- coding: utf-8 -*-
"""嵐のひな鳥（mount_storm_chick）の箱の模型（12/03、グループ C の 10 体目）。
  python -I tools/models/mob/mount_storm_chick_final.py <作業フォルダ>
  → <作業フォルダ>/mount_storm_chick/mount_storm_chick_F.{geo.json,png}・_glow.png
第 4 章の乗り物。大きな丸いひな鳥。ふくらんだ灰青の羽毛・稲妻形の冠羽（光る）・黄色いくちばしと光る目・小さな翼（羽の段）・
太い 2 節の脚と 3 本の爪・短い尾羽・背の鞍。前は -Z、脚は leg_l/leg_r（_l は +X 側）、1 単位 = 1 画素（骨は今の geo のまま。座る高さ 28）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mount_kit import Box, seg, legs, saddle, run  # noqa: E402
from mobkit import mat  # noqa: E402

MATS = {
    'fe': mat('#1c2838', '#7a98b8', 'cloth', 0.55),
    'fd': mat('#0e1620', '#3a5068', 'cloth', 0.5),
    'wf': mat('#d4dce8', '#fcfeff', 'cloth', 0.4),
    'bk': mat('#8a5a10', '#f4c838', 'plain', 0.3),
    'lg': mat('#8a6a1c', '#e8b840', 'plain', 0.35),
    'ts': mat('#08080c', '#2a2c38', 'plain', 0.3),
    'sd': mat('#2a1a30', '#6a3a78', 'cloth', 0.3),
    'gl': mat('#58b0ff', '#f0fcff', 'plain', 0.1, glow=True),
}


def chick(P):
    b = [
        Box('torso', 'body', [-9.0, 14.0, -13.0], [9.0, 26.0, 5.0], 'fe'),
        Box('breast', 'body', [-7.4, 14.6, -15.0], [7.4, 24.0, -12.0], 'wf'),
        Box('back', 'body', [-8.0, 24.0, -11.0], [8.0, 27.0, 3.0], 'fd'),
        Box('rump', 'body', [-6.4, 17.0, 4.0], [6.4, 25.0, 8.0], 'fe'),
    ]
    # 羽毛の段（胸に細い横筋）
    for i, y in enumerate((17.0, 19.4, 21.8)):
        b.append(Box(f'tuft{i}', 'body', [-7.8, y, -13.6], [7.8, y + 0.8, -12.2], 'wf'))
    b += saddle('body', 6.4, 27.0, -8.0, 0.0, 'sd', 'ts')
    b += [
        Box('head', 'head', [-5.6, 23.0, -18.0], [5.6, 33.0, -7.0], 'fe'),
        Box('face', 'head', [-4.4, 24.0, -19.0], [4.4, 30.0, -17.4], 'wf'),
        Box('beak_up', 'head', [-2.0, 27.0, -23.4], [2.0, 30.0, -18.0], 'bk'),
        Box('beak_lo', 'head', [-1.6, 25.0, -22.0], [1.6, 27.2, -18.0], 'bk'),
        Box('eye_l', 'head', [4.6, 28.4, -17.0], [5.8, 31.0, -13.6], 'gl'),
        Box('eye_r', 'head', [-5.8, 28.4, -17.0], [-4.6, 31.0, -13.6], 'gl'),
        Box('brow_l', 'head', [3.8, 31.0, -16.6], [5.8, 32.0, -12.0], 'fd'),
        Box('brow_r', 'head', [-5.8, 31.0, -16.6], [-3.8, 32.0, -12.0], 'fd'),
    ]
    # 稲妻形の冠羽（三段のずれ）
    b += [
        Box('crest_a', 'crest', [-1.4, 33.0, -13.0], [1.4, 36.6, -10.0], 'gl'),
        Box('crest_b', 'crest', [-1.4, 36.0, -16.0], [1.4, 39.4, -13.0], 'gl'),
        Box('crest_c', 'crest', [-1.4, 38.6, -14.0], [1.4, 42.0, -11.0], 'gl'),
        Box('crest_base', 'crest', [-2.4, 32.6, -14.4], [2.4, 34.4, -9.6], 'fd'),
    ]
    for sx, s in ((1, 'l'), (-1, 'r')):
        x0, x1 = (9.0, 14.4) if sx > 0 else (-14.4, -9.0)
        b.append(Box(f'wing_{s}', f'wing_{s}', [x0, 17.0, -10.0], [x1, 26.0, 2.0], 'fd'))
        for i in range(3):
            y = 18.0 + i * 2.8
            xa, xb = (x1, x1 + 2.0) if sx > 0 else (x0 - 2.0, x0)
            b.append(Box(f'wing_f{s}{i}', f'wing_{s}', [xa, y, -9.0 + i], [xb, y + 2.0, 1.0 - i * 0.6], 'fe'))
        b.append(Box(f'wing_edge_{s}', f'wing_{s}', [x0, 25.4, -10.0], [x1, 26.4, 2.0], 'wf'))
    # 尾羽 3 枚
    for i, (dx, rz) in enumerate(((-2.4, 18), (0.0, 0), (2.4, -18))):
        b.append(Box(f'tail{i}', 'tail', [dx - 1.0, 21.0, 6.0], [dx + 1.0, 28.0, 14.0], 'fe' if i != 1 else 'fd', rot=[0, rz * 0.5, 0], pivot=[0, 23.0, 6.4]))
    b.append(Box('tail_glow', 'tail', [-0.7, 26.4, 13.0], [0.7, 28.4, 15.4], 'gl'))
    b += legs(P, 4.6, 3.6, 'lg', 'lg', 'ts', foot=(5.0, 1.6), toes=3, which=('l', 'r'))
    return b


if __name__ == '__main__':
    run(chick, MATS, 'storm_chick', sys.argv[1])
