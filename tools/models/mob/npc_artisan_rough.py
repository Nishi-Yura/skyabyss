# -*- coding: utf-8 -*-
"""旅の職人（npc_artisan）の 3 案ラフ。箱は 1 つずつ手で置いた数値（geo の座標、骨は今のまま）。
  python -I tools/models/mob/npc_artisan_rough.py <出力フォルダ> [A|B|C ...]
描く倍率 1.0 なので 1 単位 = 1 画素（プレイヤーの肌と同じ細かさ）。前は -Z。
一章の装い（岩殻の石の縁）: 生成りの麻 / 焦げ茶の革 / 石の灰 / 真鍮（差し色）。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/npc_artisan_lowpoly.geo.json'

MATS = {
    'sh': {'ramp': ['#4a4030', '#64573f', '#7e7050', '#988a64', '#b0a27a', '#c4b890', '#d6cca6', '#e6dfc0'], 'pat': 'cloth'},
    'ap': {'ramp': ['#1c120c', '#2a1b11', '#3a2617', '#4c321e', '#5e3f26', '#714d30', '#865d3a', '#9c6f46'], 'pat': 'leather'},
    'st': {'ramp': ['#26292c', '#33373b', '#42474c', '#52585e', '#646b72', '#777f86', '#8c949b', '#a3abb1'], 'pat': 'stone'},
    'br': {'ramp': ['#4a2e0c', '#6a4412', '#8c5c1a', '#ac7624', '#c8923a', '#dcae54', '#ecc874', '#f8e2a0'], 'pat': 'metal', 'noise': 0.4},
    'sk': {'ramp': ['#5a3424', '#74442e', '#8e573a', '#a66a48', '#bb7e58', '#cc926a', '#daa67e', '#e6ba94'], 'pat': 'plain', 'noise': 0.4, 'bias': 0.3},
    'hr': {'ramp': ['#141110', '#1e1a17', '#29231f', '#352e28', '#433a32', '#52473d', '#62564a', '#736558'], 'pat': 'hair'},
    'pn': {'ramp': ['#16161a', '#1f1f25', '#292931', '#33343d', '#3e3f49', '#4a4b56', '#575865', '#666775'], 'pat': 'cloth'},
    'bt': {'ramp': ['#0e0a08', '#16100c', '#1f1711', '#291f17', '#34281d', '#403124', '#4d3b2c', '#5b4635'], 'pat': 'leather', 'noise': 0.7},
    'wd': {'ramp': ['#2a1a0e', '#3a2514', '#4c311b', '#5e3e23', '#704b2b', '#835a35', '#976b40', '#ab7d4d'], 'pat': 'wood'},
    'ir': {'ramp': ['#121418', '#1b1e24', '#252931', '#30353f', '#3c424e', '#4a515e', '#5a626f', '#6e7682'], 'pat': 'metal', 'noise': 0.5},
    'ey': {'ramp': ['#101418', '#1c2430', '#f0ece0', '#ffffff'] + ['#ffffff'] * 4, 'pat': 'plain', 'noise': 0},
}

# 顔（頭の前の面 8×8、左上から）: 眉・目（白目と黒目）・鼻の影・口ひげ
FACE = [(1, 3, 'hr', 3), (2, 3, 'hr', 3), (5, 3, 'hr', 3), (6, 3, 'hr', 3),
        (1, 4, 'ey', 2), (2, 4, 'ey', 0), (5, 4, 'ey', 0), (6, 4, 'ey', 2),
        (3, 5, 'sk', 1), (4, 5, 'sk', 2),
        (2, 6, 'hr', 3), (3, 6, 'hr', 4), (4, 6, 'hr', 4), (5, 6, 'hr', 3),
        (3, 7, 'sk', 1), (4, 7, 'sk', 1)]


def base():
    b = [
        Box('leg_l', 'legL', [0, 3.5, -2], [3.9, 11.8, 2], 'pn'),
        Box('boot_l', 'legL', [-0.2, 0, -2.4], [4.1, 4, 2.3], 'bt'),
        Box('torso', 'body', [-4.4, 11.8, -2.2], [4.4, 21.6, 2.2], 'sh'),
        Box('belt', 'body', [-4.6, 12, -2.5], [4.6, 13.4, 2.5], 'ap'),
        Box('buckle', 'body', [-1, 12.1, -2.8], [1, 13.3, -2.5], 'br'),
        Box('bib', 'body', [-3, 13.4, -2.7], [3, 19.4, -2.2], 'ap'),
        Box('collar', 'body', [-3.2, 20.6, -2.6], [3.2, 21.9, 2.6], 'st'),
        Box('sleeve_l', 'armL', [4.4, 15.5, -1.6], [7.6, 21.6, 1.6], 'sh'),
        Box('fore_l', 'foreL', [4.6, 10.3, -1.4], [7.4, 15.6, 1.4], 'sk'),
        Box('wrap_l', 'foreL', [4.5, 12.2, -1.5], [7.5, 14, 1.5], 'ap'),
        Box('head', 'head', [-4, 21.6, -4], [4, 29.6, 4], 'sk', decals={'north': FACE}),
        Box('hair', 'head', [-4.3, 28.2, -4.3], [4.3, 30.2, 4.3], 'hr'),
        Box('hair_side_l', 'head', [3.8, 25, -1], [4.3, 28.2, 4.3], 'hr'),
        Box('hair_back', 'hairB', [-4.3, 23.5, 3.7], [4.3, 28.2, 4.4], 'hr'),
        Box('ear_l', 'head', [4, 25, -0.5], [4.6, 26.6, 0.8], 'sk'),
        # 額へ押し上げた眼鏡（真鍮の縁 2 つと革の帯）
        Box('gog_band', 'head', [-4.25, 27.3, -4.25], [4.25, 28.3, 4.25], 'ap'),
        Box('gog_l', 'head', [0.6, 27, -4.9], [3.2, 28.8, -4.2], 'br'),
        # 右手の槌（受け口 prop_r。柄は前へ）
        Box('ham_grip', 'prop_r', [-5.4, 10.6, -7.6], [-4.4, 11.6, -0.6], 'wd'),
        Box('ham_head', 'prop_r', [-6.2, 9.1, -10], [-3.6, 12.9, -7.4], 'ir'),
        Box('ham_band', 'prop_r', [-6.3, 10.4, -10.1], [-3.5, 11.6, -7.3], 'br'),
    ]
    pairs = ('leg_l', 'boot_l', 'sleeve_l', 'fore_l', 'wrap_l', 'hair_side_l', 'ear_l', 'gog_l')
    b += [mirror(x, x.name[:-2] + '_r', {'legL': 'legR', 'armL': 'armR', 'foreL': 'foreR'}.get(x.bone, x.bone))
          for x in b if x.name in pairs]
    return b


def rough_a():
    """A 背負い棚: 木の背負子（2 本の柱と横木）に道具箱と巻いた布。頭は額の眼鏡と短い髭。前掛けは膝まで"""
    b = base() + [
        Box('apron', 'hem', [-3.2, 5, -2.8], [3.2, 12, -2.2], 'ap'),
        Box('apron_rim', 'hem', [-3.3, 4.4, -2.9], [3.3, 5.2, -2.1], 'st'),
        Box('pole_l', 'prop_back', [2.8, 5, 2.3], [4.1, 31, 3.6], 'wd'),
        Box('bar1', 'prop_back', [-4.1, 9, 2.5], [4.1, 10.3, 3.5], 'wd'),
        Box('bar2', 'prop_back', [-4.1, 24.5, 2.5], [4.1, 25.8, 3.5], 'wd'),
        Box('crate', 'prop_back', [-3.6, 10.3, 3.6], [3.6, 18, 8], 'wd'),
        Box('crate_rim', 'prop_back', [-3.8, 17.2, 3.4], [3.8, 18.4, 8.2], 'st'),
        Box('roll', 'prop_back', [-4.8, 25.8, 2.8], [4.8, 28.8, 6.4], 'st'),
        Box('pick', 'prop_back', [3.8, 13, 8], [4.6, 23, 8.8], 'wd', rot=[0, 0, -12], pivot=[4.2, 18, 8.4]),
        Box('pick_head', 'prop_back', [2, 21.5, 7.8], [7, 23, 9], 'ir', rot=[0, 0, -12], pivot=[4.2, 18, 8.4]),
    ]
    b.append(mirror(next(x for x in b if x.name == 'pole_l'), 'pole_r'))
    return b


def rough_b():
    """B 巻き布と鍔広: 両肩へ渡した太い道具の巻き、石の肩当て、平たい鍔の帽子。前掛けはすねまで長い"""
    b = base() + [
        Box('apron', 'hem', [-3.4, 2.5, -2.8], [3.4, 12, -2.2], 'ap'),
        Box('apron_rim', 'hem', [-3.5, 1.8, -2.9], [3.5, 2.7, -2.1], 'st'),
        Box('roll', 'body', [-6.5, 21.2, 0.3], [6.5, 24.6, 4.4], 'ap'),
        Box('roll_tie_l', 'body', [3.4, 20.9, 0], [4.4, 24.9, 4.7], 'st'),
        Box('pad_l', 'armL', [4.2, 19.6, -2.1], [8.1, 22, 2.1], 'st'),
        Box('brim', 'head', [-6.6, 29.4, -6.6], [6.6, 30.2, 6.6], 'ap'),
        Box('crown', 'head', [-4.3, 30.2, -4.3], [4.3, 32.6, 4.3], 'ap'),
        Box('crown_band', 'head', [-4.4, 30.2, -4.4], [4.4, 31, 4.4], 'st'),
    ]
    b += [mirror(x, x.name[:-2] + '_r', 'armR' if x.bone == 'armL' else x.bone) for x in b if x.name in ('roll_tie_l', 'pad_l')]
    return b


def rough_c():
    """C 砥石の荷人: 背に大きな丸い砥石（段の丸）と木の軸。頭巾と短い肩掛け"""
    b = base() + [
        Box('apron', 'hem', [-3.2, 6, -2.8], [3.2, 12, -2.2], 'ap'),
        Box('apron_rim', 'hem', [-3.3, 5.4, -2.9], [3.3, 6.2, -2.1], 'st'),
        Box('cape', 'body', [-5, 15.5, -0.5], [5, 21.8, 3.2], 'sh'),
        Box('hood', 'head', [-4.5, 22.5, -1.5], [4.5, 30.5, 4.8], 'sh'),
        Box('hood_top', 'head', [-4.5, 29.4, -4.5], [4.5, 30.6, -1.5], 'sh'),
        Box('axle', 'prop_back', [-1.6, 18.4, 3.4], [1.6, 21.6, 9.4], 'wd'),
        Box('strap_l', 'prop_back', [2.4, 12, 2.3], [3.6, 22, 3.3], 'ap'),
    ]
    # 段の丸（横長・正方・縦長の 3 枚を重ね、前後の厚さをずらして面が重ならないように）
    for k, (w, h, d) in enumerate(((11.2, 5.6, 0), (8.8, 8.8, 0.2), (5.6, 11.2, 0.1))):
        b.append(Box(f'wheel{k}', 'prop_back', [-w / 2, 20 - h / 2, 5.2 - d], [w / 2, 20 + h / 2, 7.6 + d], 'st'))
    b.append(mirror(next(x for x in b if x.name == 'strap_l'), 'strap_r'))
    return b


ROUGHS = {'A': rough_a, 'B': rough_b, 'C': rough_c}

if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for k in (sys.argv[2:] or ROUGHS):
        r = build(ROUGHS[k](), MATS, BONES, out / f'npc_artisan_{k}.geo.json', out / f'npc_artisan_{k}.png', 1,
                  'geometry.npc_artisan_lowpoly')
        print(k, r)
