# -*- coding: utf-8 -*-
"""鯨の仔（mount_whale_calf）の箱の模型（12/03、グループ C の 8 体目）。
  python -I tools/models/mob/mount_whale_calf_final.py <作業フォルダ>
  → <作業フォルダ>/mount_whale_calf/mount_whale_calf_F.{geo.json,png}・_glow.png
第 2 章の乗り物。陸を歩く鯨の仔。丸い大きな頭と小さな目・青灰の背と白い腹・背の潮吹きの穴と小さなフジツボ・ひれ足の短い脚・二節の尾びれ・
群青の鞍掛け。前は -Z、_fl は +X 側、1 単位 = 1 画素（骨は今の geo のまま。座る高さ 35）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mount_kit import Box, seg, legs, chain, saddle, run  # noqa: E402
from mobkit import mat  # noqa: E402

MATS = {
    'bk': mat('#0e1c2c', '#4a6e8e', 'cloth', 0.45),
    'wh': mat('#6a7a86', '#eaf2f6', 'cloth', 0.35),
    'dk': mat('#060c14', '#1c2e40', 'plain', 0.3),
    'bn': mat('#6a665a', '#e0d8c0', 'plain', 0.3),
    'sd': mat('#0a1830', '#1e48a0', 'cloth', 0.3),
    'gl': mat('#58c8e8', '#e0faff', 'plain', 0.1, glow=True),
}


def calf(P):
    b = [
        Box('torso', 'body', [-11.0, 11.0, -12.0], [11.0, 33.0, 10.0], 'bk'),
        Box('rump', 'body', [-9.0, 12.0, 8.0], [9.0, 30.0, 17.0], 'bk'),
        Box('belly', 'body', [-9.6, 9.6, -10.0], [9.6, 12.6, 14.0], 'wh'),
        Box('throat', 'body', [-8.0, 11.0, -14.0], [8.0, 20.0, -11.0], 'wh'),
        Box('blowhole', 'body', [-1.6, 33.0, -6.0], [1.6, 34.0, -3.0], 'dk'),
    ]
    for i, (x, y, z) in enumerate(((10.8, 24.0, -6.0), (-10.8, 28.0, 2.0), (6.0, 33.0, 8.0), (-7.0, 32.6, -8.0), (10.8, 18.0, 6.0))):
        sx = 1 if x > 0 else -1
        if abs(x) > 10:
            b.append(Box(f'barn{i}', 'body', [x - (0 if sx > 0 else 1.6), y, z - 1.2], [x + (1.6 if sx > 0 else 0), y + 2.4, z + 1.2], 'bn'))
        else:
            b.append(Box(f'barn{i}', 'body', [x - 1.2, y, z - 1.2], [x + 1.2, y + 1.6, z + 1.2], 'bn'))
    b += saddle('body', 7.6, 33.4, -2.0, 8.0, 'sd', 'dk')
    b += [
        Box('head', 'head', [-9.0, 12.0, -27.0], [9.0, 31.0, -12.0], 'bk'),
        Box('snout', 'head', [-7.0, 11.0, -30.0], [7.0, 21.0, -26.0], 'bk'),
        Box('lip', 'head', [-7.4, 14.0, -30.4], [7.4, 15.0, -25.0], 'wh'),
        Box('chin', 'head', [-6.0, 9.6, -28.0], [6.0, 14.0, -18.0], 'wh'),
        Box('eye_l', 'head', [8.6, 20.0, -23.0], [9.6, 22.4, -20.4], 'gl'),
        Box('eye_r', 'head', [-9.6, 20.0, -23.0], [-8.6, 22.4, -20.4], 'gl'),
        Box('crown', 'head', [-4.0, 31.0, -22.0], [4.0, 33.4, -14.0], 'dk'),
    ]
    b += legs(P, 5.8, 5.0, 'bk', 'wh', 'dk', foot=(7.0, 2.4))
    b += chain(P, ['tail', 'tail2'], [9.0, 6.0], ['bk', 'bk'], tip=(0, 21.0, 32.0))
    b.append(Box('fluke_l', 'tail2', [0.0, 20.4, 26.0], [11.0, 21.6, 35.0], 'bk', rot=[0, -10, 0], pivot=[0, 21, 26]))
    b.append(Box('fluke_r', 'tail2', [-11.0, 20.4, 26.0], [0.0, 21.6, 35.0], 'bk', rot=[0, 10, 0], pivot=[0, 21, 26]))
    return b


if __name__ == '__main__':
    run(calf, MATS, 'whale_calf', sys.argv[1])
