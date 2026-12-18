# -*- coding: utf-8 -*-
"""野盗（bandit）の 3 案ラフ（12/02）。箱は 1 つずつ手で置いた数値（geo の座標、骨は今のまま）。
  python -I tools/models/mob/bandit_rough.py <出力フォルダ> [A|B|C ...]
描く倍率 1.0 なので 1 単位 = 1 画素。前は -Z、左は +X。
島の峠と野盗の野営の荒くれ（doc 44 の 4 章）。布で口を覆い、刃こぼれした鉈を右手に。光る所はない。
色: 灰茶の麻 / 焦げ茶の革 / 錆びた赤の覆面（差し色）/ 鉄。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/bandit_lowpoly.geo.json'

MATS = {
    'sh': {'ramp': ['#2c2822', '#3a352d', '#4a4439', '#5a5345', '#6b6352', '#7c7360', '#8d846f', '#9e957f'], 'pat': 'cloth'},
    'lt': {'ramp': ['#180f0a', '#23160e', '#2f1e13', '#3c2719', '#4a301f', '#593a26', '#69452d', '#7a5136'], 'pat': 'leather'},
    'mk': {'ramp': ['#3a0f0c', '#521510', '#6a1d15', '#82261b', '#983222', '#ac402b', '#bf5136', '#d06444'], 'pat': 'cloth'},
    'sk': {'ramp': ['#4e2c1e', '#653a28', '#7c4a33', '#925a3f', '#a66a4b', '#b77b59', '#c68c68', '#d49e7a'], 'pat': 'plain', 'noise': 0.4, 'bias': 0.3},
    'pn': {'ramp': ['#16171a', '#1e2024', '#272a2f', '#31343a', '#3c4046', '#484c53', '#545961', '#626770'], 'pat': 'cloth'},
    'bt': {'ramp': ['#0c0907', '#140f0b', '#1c1510', '#251c15', '#2f241b', '#3a2c21', '#463528', '#523f30'], 'pat': 'leather', 'noise': 0.7},
    'ir': {'ramp': ['#141518', '#1e2024', '#2a2d32', '#383c42', '#484d54', '#5b6168', '#72787f', '#8c9298'], 'pat': 'metal', 'noise': 0.5},
    'rp': {'ramp': ['#3e3020', '#4f3e2a', '#615035', '#746241', '#86744e', '#98865c', '#a8976b', '#b8a87c'], 'pat': 'wood', 'noise': 0.6},
    'wd': {'ramp': ['#22160c', '#301f11', '#3f2917', '#4e341e', '#5e4026', '#6f4d2f', '#815b38', '#936a43'], 'pat': 'wood'},
    'hr': {'ramp': ['#0e0c0b', '#171412', '#201c19', '#2a2420', '#352e28', '#403830', '#4c4239', '#594d43'], 'pat': 'hair'},
    'fr': {'ramp': ['#2a2018', '#3a2c20', '#4c3a2a', '#5e4934', '#70593f', '#82694b', '#947a58', '#a68c68'], 'pat': 'hair'},
    'st': {'ramp': ['#4a3e1e', '#5e4f26', '#73622f', '#887539', '#9c8844', '#ae9a50', '#beab5e', '#cdbb6e'], 'pat': 'hair'},
    'ey': {'ramp': ['#0e0e10', '#1a1a1e', '#e8e2d0', '#ffffff'] + ['#ffffff'] * 4, 'pat': 'plain', 'noise': 0},
}

# 顔（頭の前の面 8×8、左上から）。覆面が 5〜7 行目を隠すので、眉と目だけ。眉は内へ下がる（睨む）
FACE = [(1, 2, 'hr', 3), (2, 3, 'hr', 3), (6, 2, 'hr', 3), (5, 3, 'hr', 3),
        (1, 4, 'ey', 2), (2, 4, 'ey', 0), (5, 4, 'ey', 0), (6, 4, 'ey', 2),
        (1, 3, 'sk', 1), (6, 3, 'sk', 1)]

LR = {'leg_l': 'leg_r', 'left_arm': 'right_arm', 'left_forearm': 'right_forearm', 'offhand': 'weapon'}


def pairs(b, names):
    return [mirror(x, x.name[:-2] + '_r', LR.get(x.bone, x.bone)) for x in b if x.name in names]


def base():
    """体（プレイヤーの比率）・覆面・鉈。案ごとに頭と肩と背を足す"""
    b = [
        Box('leg_l', 'leg_l', [0.1, 3.4, -2], [4, 12, 2], 'pn'),
        Box('boot_l', 'leg_l', [-0.1, 0, -2.4], [4.2, 3.8, 2.3], 'bt'),
        Box('boot_top_l', 'leg_l', [-0.2, 3.2, -2.5], [4.3, 4.2, 2.4], 'lt'),
        Box('torso', 'body', [-4, 12, -2], [4, 24, 2], 'sh'),
        Box('vest_l', 'body', [0.8, 13.2, -2.4], [4.3, 23.8, -2], 'lt'),
        Box('vest_back', 'body', [-4.3, 13.2, 2], [4.3, 23.8, 2.4], 'lt'),
        Box('belt', 'body', [-4.4, 12.2, -2.6], [4.4, 13.6, 2.6], 'rp'),
        Box('knot', 'body', [-2.4, 11.2, -3], [-0.8, 13.8, -2.6], 'rp'),
        Box('pouch', 'body', [2.6, 10.4, -2.9], [4.6, 13.2, -0.8], 'lt'),
        Box('sleeve_l', 'left_arm', [4, 16.6, -1.5], [7, 24, 1.5], 'sh'),
        Box('fore_l', 'left_forearm', [4.3, 10.2, -1.4], [7.3, 16.8, 1.4], 'sk'),
        Box('wrap_l', 'left_forearm', [4.2, 12.4, -1.5], [7.4, 16.2, 1.5], 'rp'),
        Box('head', 'head', [-4, 24, -4], [4, 32, 4], 'sk', decals={'north': FACE}),
        Box('mask', 'head', [-4.3, 23.8, -4.4], [4.3, 27, 4.3], 'mk'),
        Box('mask_tail_a', 'head', [-0.2, 22.6, 4.3], [1.2, 26.8, 4.7], 'mk', rot=[0, 0, -14], pivot=[0.5, 26.4, 4.5]),
        Box('mask_tail_b', 'head', [-1.4, 22.2, 4.3], [0, 26.4, 4.7], 'mk', rot=[0, 0, 20], pivot=[-0.7, 26.4, 4.5]),
        # 右手の鉈（受け口 weapon。柄は前へ、刃は先ほど広い）
        Box('grip', 'weapon', [-6.5, 10, -3], [-5.5, 11, 1.2], 'wd'),
        Box('pommel', 'weapon', [-6.7, 9.8, 1.2], [-5.3, 11.2, 1.9], 'ir'),
        Box('guard', 'weapon', [-6.8, 9.4, -3.6], [-5.2, 11.6, -3], 'ir'),
        Box('blade', 'weapon', [-6.3, 8.6, -13.6], [-5.7, 11.6, -3.6], 'ir'),
        Box('blade_belly', 'weapon', [-6.25, 7.6, -14.6], [-5.75, 8.6, -8.6], 'ir'),
        Box('blade_tip', 'weapon', [-6.25, 8.6, -15.6], [-5.75, 11.0, -13.6], 'ir'),
    ]
    b += pairs(b, ('leg_l', 'boot_l', 'boot_top_l', 'vest_l', 'sleeve_l', 'fore_l', 'wrap_l'))
    return b


def rough_a():
    """A 垂れ頭巾: 先が背へ垂れる継ぎはぎの頭巾。肩に短い肩掛け、腰の後ろに水筒"""
    b = base() + [
        Box('hood', 'head', [-4.5, 24.5, -1.8], [4.5, 32.6, 4.7], 'sh'),
        Box('hood_top', 'head', [-4.5, 31.4, -4.7], [4.5, 32.6, -1.8], 'sh'),
        Box('hood_rim', 'head', [-4.6, 31.0, -4.9], [4.6, 31.6, -4.3], 'lt'),
        Box('hood_tail', 'head', [-2.4, 29, 3.8], [2.4, 32, 8.4], 'sh', rot=[-35, 0, 0], pivot=[0, 30.5, 4.4]),
        Box('hood_tip', 'head', [-1.5, 27, 7.0], [1.5, 29.4, 11.2], 'sh', rot=[-70, 0, 0], pivot=[0, 28.2, 7.7]),
        Box('cape', 'body', [-5, 19.8, -2.6], [5, 24.4, 2.8], 'sh'),
        Box('flask', 'body', [-4.4, 9.8, 2.2], [-1.8, 13.4, 4.6], 'lt'),
        Box('flask_cap', 'body', [-3.6, 13.4, 3.0], [-2.6, 14.4, 3.8], 'wd'),
    ]
    return b


def rough_b():
    """B 鍋兜と毛皮の肩: 凹んだ鉄の鍋兜を斜めに。左肩だけに毛皮の肩当てと、胸を斜めに渡る革帯"""
    b = base() + [
        Box('hair', 'head', [-4.2, 28.6, -1], [4.2, 31.4, 4.3], 'hr'),
        Box('brim', 'head', [-6.4, 30.2, -6.4], [6.4, 31, 6.4], 'ir', rot=[0, 0, 7], pivot=[0, 30.6, 0]),
        Box('crown', 'head', [-4.4, 31, -4.4], [4.4, 34.2, 4.4], 'ir', rot=[0, 0, 7], pivot=[0, 30.6, 0]),
        Box('crown_band', 'head', [-4.5, 31, -4.5], [4.5, 31.9, 4.5], 'lt', rot=[0, 0, 7], pivot=[0, 30.6, 0]),
        Box('fur', 'left_arm', [3.4, 21.2, -2.6], [8.4, 25.4, 2.6], 'fr'),
        Box('fur_low', 'left_arm', [3.8, 19.4, -2.2], [7.8, 21.4, 2.2], 'fr'),
        Box('sash', 'body', [-0.6, 11.4, -2.9], [1.2, 25.6, 2.9], 'lt', rot=[0, 0, -38], pivot=[0.3, 18.5, 0]),
        Box('sash_buckle', 'body', [-1.0, 17.6, -3.2], [1.6, 19.6, -2.8], 'ir', rot=[0, 0, -38], pivot=[0.3, 18.5, 0]),
    ]
    return b


def rough_c():
    """C 笠と蓑: 島の追い剥ぎ。広く浅い三段の笠を深くかぶり、肩から背へ藁の蓑。脛に巻いた布"""
    b = base() + [
        Box('hair', 'head', [-4.2, 30, -4.2], [4.2, 32.2, 4.2], 'hr'),
        Box('kasa0', 'head', [-7.2, 30.4, -7.2], [7.2, 31.2, 7.2], 'st'),
        Box('kasa1', 'head', [-5.2, 31.2, -5.2], [5.2, 32.2, 5.2], 'st'),
        Box('kasa2', 'head', [-3.0, 32.2, -3.0], [3.0, 33.4, 3.0], 'st'),
        Box('kasa_tie', 'head', [-4.3, 26.6, -1.2], [4.3, 30.4, -0.4], 'rp'),
        Box('mino', 'body', [-5.2, 13.6, -0.6], [5.2, 24.6, 3.6], 'st'),
        Box('mino_sh_l', 'left_arm', [3.6, 20.4, -2.2], [7.6, 24.8, 2.2], 'st'),
        Box('shin_l', 'leg_l', [-0.1, 4.2, -2.3], [4.1, 8.0, 2.2], 'sh'),
    ]
    b += pairs(b, ('mino_sh_l', 'shin_l'))
    return b


ROUGHS = {'A': rough_a, 'B': rough_b, 'C': rough_c}

if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for k in (sys.argv[2:] or ROUGHS):
        r = build(ROUGHS[k](), MATS, BONES, out / f'bandit_{k}.geo.json', out / f'bandit_{k}.png', 1,
                  'geometry.bandit_lowpoly')
        print(k, r)
