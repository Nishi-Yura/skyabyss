# -*- coding: utf-8 -*-
"""旅の職人（npc_artisan）の清書（12/01、ラフ C 砥石の荷人を選んでもらった）。
  python -I tools/models/mob/npc_artisan_final.py <出力フォルダ>
形は一つ、章ごとの装い（doc 07 の 144 行）は絵だけ 4 枚: 一章 岩殻の石の縁 / 二章 塩の白 / 三章 銅の針金の襟 / 四章 煤の黒と火の糸。
ラフからの直し: 砥石を木の枠に載せ、取っ手を付ける / 腰に革の袋 2 つと砥石の小片 / 長靴のつま先に当て革 /
ズボンの膝に当て布 / 手に革の手袋 / 頭巾・肩掛け・前掛け・襟の縁に装いの色。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import npc_artisan_rough as R  # noqa: E402
from mobkit import Box as L, mirror, build  # noqa: E402

# 装いの色だけを替える（'tr' = 縁・襟・頭巾の縁、'sh' = 麻、'ap' = 前掛けの革）
TRIM = {
    'ch1': R.MATS['st'],
    'ch2': {'ramp': ['#8a8f94', '#a2a8ad', '#b8bec2', '#cbd0d3', '#dadee0', '#e6e9ea', '#f0f2f2', '#fafbfb'], 'pat': 'stone', 'noise': 0.8},
    'ch3': {'ramp': ['#4a1e0c', '#6a2e12', '#8a421a', '#a85824', '#c27032', '#d68a46', '#e6a462', '#f2c088'], 'pat': 'metal', 'noise': 0.6},
    'ch4': {'ramp': ['#7a1a08', '#a0280a', '#c43c0e', '#e05a14', '#f07c22', '#f89c3a', '#fcbc5c', '#ffd884'], 'pat': 'cloth', 'noise': 0.5},
}
SHIRT = {
    'ch1': R.MATS['sh'],
    'ch2': {'ramp': ['#6c6a62', '#86837a', '#a09d92', '#b8b5aa', '#ccc9c0', '#dcdad2', '#e8e7e0', '#f4f3ee'], 'pat': 'cloth'},
    'ch3': R.MATS['sh'],
    'ch4': {'ramp': ['#121112', '#1a191a', '#232123', '#2d2a2c', '#383436', '#433e41', '#4f494c', '#5c5558'], 'pat': 'cloth'},
}


def mats(ch):
    m = dict(R.MATS)
    m['tr'] = TRIM[ch]
    m['sh'] = SHIRT[ch]
    m['gl'] = {'ramp': ['#1a100a', '#26180f', '#342115', '#432b1b', '#523522', '#62402a', '#734c32', '#86593b'], 'pat': 'leather', 'noise': 0.8}
    return m


def model():
    b = R.base()
    # 襟を装いの色に
    for x in b:
        if x.name == 'collar':
            x.mat = 'tr'
    b += [
        L('apron', 'hem', [-3.2, 6, -2.8], [3.2, 12, -2.2], 'ap'),
        L('apron_rim', 'hem', [-3.3, 5.4, -2.9], [3.3, 6.2, -2.1], 'tr'),
        L('cape', 'body', [-5, 15.5, -0.5], [5, 21.8, 3.2], 'sh'),
        L('cape_rim', 'body', [-5.1, 15, -0.6], [5.1, 15.8, 3.3], 'tr'),
        L('hood', 'head', [-4.5, 22.5, -1.5], [4.5, 30.5, 4.8], 'sh'),
        L('hood_top', 'head', [-4.5, 29.4, -4.5], [4.5, 30.6, -1.5], 'sh'),
        L('hood_rim', 'head', [-4.6, 29.2, -4.7], [4.6, 30.0, -4.3], 'tr'),
        # 腰の袋 2 つと砥石の小片
        L('pouch_l', 'body', [3.2, 10.6, -2.9], [5.0, 13.4, -1.0], 'ap'),
        L('pouch2_r', 'body', [-4.8, 10.8, -0.6], [-3.4, 13.2, 1.8], 'ap'),
        L('whet', 'body', [-4.9, 11.2, 1.8], [-3.6, 13.8, 2.8], 'st'),
        # 膝の当て布・つま先の当て革・手袋
        L('knee_l', 'legL', [0.4, 6.0, -2.2], [3.5, 8.2, -1.9], 'tr'),
        L('toe_l', 'legL', [0.1, 0, -2.9], [3.8, 1.6, -2.3], 'gl'),
        L('glove_l', 'foreL', [4.5, 10.2, -1.5], [7.5, 12.2, 1.5], 'gl'),
        # 背の砥石: 段の丸 3 枚 + 縁の溝 + 木の枠と軸と取っ手
        L('frame_l', 'prop_back', [6.0, 13.6, 4.8], [7.0, 23.6, 8.0], 'wd'),
        L('frame_bar', 'prop_back', [-7.0, 13.0, 4.8], [7.0, 14.2, 8.0], 'wd'),
        L('axle', 'prop_back', [-7.4, 19.2, 5.8], [7.4, 20.8, 7.0], 'wd'),
        L('crank_l', 'prop_back', [7.0, 19.4, 6.0], [8.0, 23.0, 6.8], 'wd'),
        L('crank_grip_l', 'prop_back', [7.6, 22.4, 5.4], [8.6, 23.4, 9.0], 'wd'),
        L('strap_l', 'prop_back', [2.4, 12, 2.3], [3.6, 22, 3.3], 'ap'),
        L('hub', 'prop_back', [-1.6, 18.4, 4.6], [1.6, 21.6, 8.4], 'br'),
    ]
    for k, (w, h, d) in enumerate(((11.2, 5.6, 0), (8.8, 8.8, 0.2), (5.6, 11.2, 0.1))):
        b.append(L(f'wheel{k}', 'prop_back', [-w / 2, 20 - h / 2, 5.2 - d], [w / 2, 20 + h / 2, 7.6 + d], 'st'))
    out = []
    for x in b:
        out.append(x)
        if x.name in ('pouch_l', 'knee_l', 'toe_l', 'glove_l', 'frame_l', 'strap_l'):
            bone = {'legL': 'legR', 'foreL': 'foreR'}.get(x.bone, x.bone)
            out.append(mirror(x, x.name[:-2] + '_r', bone))
    return out


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for ch in ('ch1', 'ch2', 'ch3', 'ch4'):
        r = build(model(), mats(ch), R.BONES, out / f'npc_artisan_F.geo.json', out / f'npc_artisan_{ch}.png', 1,
                  'geometry.npc_artisan_lowpoly')
        print(ch, r)
