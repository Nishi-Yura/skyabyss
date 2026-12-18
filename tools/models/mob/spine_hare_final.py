# -*- coding: utf-8 -*-
"""棘うさぎ（spine_hare）の箱の模型（12/02、全自動の 1 案で清書）。
  python -I tools/models/mob/spine_hare_final.py <出力フォルダ>
岩鯨の夜の草原。背の骨の棘を立てて 1 本飛ばす射手の予習（doc 44）。前は -Z、左は -X、1 単位 = 1 画素。骨は今の geo のまま。
形: 丸く背を曲げた胴（腰が大きく胸は小さい）・大きな腿と長い後ろ足・細い前脚・長い耳（左は先が裂ける）・丸い白い尾。
背の 5 本の棘は骨ごとに回る（休みは寝て、撃つ前に立つ）。棘は象牙の細い軸の箱に焦げ茶の先、根もとに厚さ 0 の板の返し。
色: 岩の灰茶の毛 / 背の濃い縞（岩の層）/ 腹と尾は薄いクリーム / 骨の棘は象牙に焦げ茶の先 / 耳の内と鼻は桃 / 目は黒に赤い光。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/spine_hare_lowpoly.geo.json'

MATS = {
    'fu': {'ramp': ['#3b3732', '#4a453e', '#59534a', '#686157', '#776f63', '#867d70', '#958b7d', '#a3998a'], 'pat': 'hair', 'noise': 0.45},
    'fd': {'ramp': ['#1f1c19', '#29251f', '#332e27', '#3d372f', '#474037', '#524a40', '#5d5449', '#685e52'], 'pat': 'hair'},
    'fl': {'ramp': ['#7d7262', '#8e8371', '#9f9480', '#b0a58f', '#bfb59f', '#cdc4ae', '#d9d1bc', '#e4ddc9'], 'pat': 'hair', 'noise': 0.6},
    'bn': {'ramp': ['#6e6450', '#837861', '#988d74', '#aca288', '#bfb69c', '#d0c8b0', '#dfd8c3', '#ece7d5'], 'pat': 'plain', 'noise': 0.4},
    'pk': {'ramp': ['#5e3434', '#723f3f', '#874c4b', '#9b5a58', '#ae6966', '#c07a75', '#cf8b85', '#dc9c95'], 'pat': 'plain', 'noise': 0.3},
    'ey': {'ramp': ['#0a0807', '#120c0a', '#1a100d', '#221410', '#2a1813'] + ['#2a1813'] * 3, 'pat': 'plain', 'noise': 0},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#0a0807', 'r': '#b03a2a', 'R': '#e0705a', 'd': '#29251f', 'D': '#16130f', 'f': '#686157', 'F': '#867d70',
    'l': '#b0a58f', 'L': '#e4ddc9', 'p': '#9b5a58', 'P': '#cf8b85', 'w': '#ece7d5', 'W': '#d0c8b0', 's': '#988d74',
    'b': '#4a3624', 'B': '#2a1d12',
}

# 背の棘 5 本: 骨の支点（geo のまま）と長さ
SPINES = [(0, 8.7848, -4.6, 6), (1, 9.6542, -2.3, 7), (2, 9.9, 0.0, 8), (3, 9.6542, 2.3, 7), (4, 8.7848, 4.6, 6)]


def hare():
    b = [
        # 胴: 小さな胸・背を丸めた真ん中・大きな腰
        Box('chest', 'body', [-2.4, 4.6, -5.6], [2.4, 8.6, -2.0], 'fu',
            art={'north': (['.FF.', 'FllF', '.ll.', '.ll.'], P, '')}),
        Box('mid', 'body', [-2.8, 4.4, -2.6], [2.8, 9.4, 2.4], 'fu'),
        Box('rump', 'body', [-3.2, 3.8, 1.8], [3.2, 9.0, 6.6], 'fu',
            art={'south': (['......', '.FFFF.'], P, '')}),
        Box('belly', 'body', [-2.0, 4.0, -4.4], [2.0, 4.6, 4.4], 'fl'),
        Box('saddle', 'body', [-2.2, 9.4, -2.2], [2.2, 9.8, 2.0], 'fd'),
        # 尾: 丸い白い房
        Box('tail_puff', 'tail', [-1.3, 6.0, 6.4], [1.3, 8.6, 8.4], 'fl', art={'south': (['.L.', 'LLl', 'lLl'], P, '')}),
        # 頭: 丸い頭・短い鼻づら・桃の鼻・白い前歯
        Box('skull', 'head', [-2.2, 6.6, -9.4], [2.2, 10.4, -5.4], 'fu',
            art={'up': (['.dd.', 'dddd', 'dFFd', '.dd.'], P, '')}),
        Box('snout', 'head', [-1.5, 6.8, -10.6], [1.5, 8.8, -9.2], 'fl',
            art={'north': (['pPp', 'lwl'], P, ''), 'up': (['.P.'], P, '')}),
        Box('cheek_l', 'head', [-2.6, 6.8, -8.8], [-2.0, 8.2, -6.4], 'fl'),
        Box('eye_l', 'head', [-2.4, 8.2, -8.4], [-2.2, 10.2, -6.4], 'ey', art={'west': (['kk', 'Rk'], P, '')}),
        # 耳: 長く立つ。左は先が裂け、右は少し外へ倒れる
        Box('ear_l', 'ear_l', [-1.9, 10.0, -7.0], [-0.5, 16.6, -6.2], 'fu', rot=[-10, 0, -8], pivot=[-1.1, 10.4, -6.4],
            art={'north': (['d.', 'dd', 'Pd', 'Pf', 'Pf', 'pf', 'pf'], P, ''), 'south': (['d.', 'dd'], P, '')}),
        Box('ear_r', 'ear_r', [0.5, 10.0, -7.0], [1.9, 16.0, -6.2], 'fu', rot=[-14, 0, 16], pivot=[1.1, 10.4, -6.4],
            art={'north': (['dd', 'fP', 'fP', 'fp', 'fp', 'fp'], P, ''), 'south': (['dd'], P, '')}),
        # 前脚: 細い
        Box('arm_l', 'fore_l', [-2.8, 1.0, -4.8], [-1.6, 5.8, -3.6], 'fu'),
        Box('paw_l', 'fore_l', [-2.9, 0, -5.8], [-1.5, 1.2, -3.6], 'fl', art={'up': (['ww', 'l.', '..'], P, '')}),
        # 後ろ脚: 大きな腿と長い足（爪は白）
        Box('thigh_l', 'hind_l', [-4.0, 2.0, 1.2], [-2.8, 7.6, 6.0], 'fu',
            art={'west': (['......', '..dd..', '.d..d.', '......', '......', '......'], P, '')}),
        Box('foot_l', 'hind_l', [-3.9, 0, -0.6], [-2.7, 1.4, 6.0], 'fl',
            art={'up': (['w', 'l'] + ['.'] * 5, P, ''), 'north': (['ww'], P, '')}),
    ]
    for i, y, z, L in SPINES:
        bone = f'spine{i}'
        b += [
            Box(f'socket{i}', bone, [-1.0, y - 0.8, z - 1.0], [1.0, y + 0.6, z + 1.0], 'bn',
                art={f: (['ss'], P, '') for f in ('north', 'south', 'east', 'west')}),
            # 軸は象牙の細い箱、先の 2 画素は焦げ茶、根もとに厚さ 0 の板の返し
            Box(f'quill{i}', bone, [-0.6, y, z - 0.6], [0.6, y + L, z + 0.6], 'bn',
                art={f: (['B', 'b'] + ['.'] * (L - 3) + ['s'], P, '') for f in ('north', 'south', 'east', 'west')}),
            Box(f'barb{i}', bone, [0, y + 0.4, z - 1.6], [0, y + 2.4, z + 1.6], 'cl', rim=False,
                art={f: (['.w..', 'wWss'], P, '') for f in ('east', 'west')}),
        ]
    by = {x.name: x for x in b}
    # 背の岩の層の縞（横の面）と胸・腰の毛
    for n in ('mid', 'rump', 'chest'):
        by[n].tiles = [(('east', 'west'), ['f'], P, '', 0), (('east', 'west'), ['l'], P, '', -1)]
    pairs = {'cheek_l': ('cheek_r', 'head'), 'eye_l': ('eye_r', 'head'), 'arm_l': ('arm_r', 'fore_r'), 'paw_l': ('paw_r', 'fore_r'),
             'thigh_l': ('thigh_r', 'hind_r'), 'foot_l': ('foot_r', 'hind_r')}
    for src, (nm, bone) in pairs.items():
        b.append(mirror(by[src], nm, bone))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(hare(), MATS, BONES, out / 'spine_hare_F.geo.json', out / 'spine_hare_F.png', 1, 'geometry.spine_hare_lowpoly')
    print(r)
