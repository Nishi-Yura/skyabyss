# -*- coding: utf-8 -*-
"""岩殻虫（rock_shell_beetle）の箱の模型（12/02、全自動の 1 案で清書）。
  python -I tools/models/mob/rock_shell_beetle_final.py <出力フォルダ>
岩鯨の盾持ちの予習。前の灰青の殻は傷が半分、背と腹は通る。立ち上がって体当たり（doc 44）。前は -Z、左は -X、1 単位 = 1 画素。骨は今の geo のまま。
形: 前に灰青の大きな岩の盾（頭を覆い、上の縁が厚く、両の頬で回り込む）・後ろは低く丸い焦げ茶の岩の甲（層の段・合わせ目の線・
大小の岩の瘤・上に苔の房）・盾の下から覗く小さな頭と白い大顎・左右 3 対の太い脚（白い爪）。
色: 盾は灰青（主題の色。傷が半分になる所をはっきり分ける）/ 甲は焦げ茶の岩 / 脚と腹は黒茶 / 苔は青緑 / 大顎と爪は骨の白 / 目は琥珀。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/rock_shell_beetle_lowpoly.geo.json'

MATS = {
    'sh': {'ramp': ['#2c333b', '#38414b', '#454f5a', '#525d69', '#606b78', '#6e7a87', '#7d8995', '#8c98a3'], 'pat': 'stone', 'noise': 0.5},
    'cp': {'ramp': ['#1e1915', '#28211b', '#322a22', '#3d3329', '#483d31', '#54473a', '#605243', '#6c5d4d'], 'pat': 'stone', 'noise': 0.5},
    'lg': {'ramp': ['#120f0d', '#1a1613', '#221d19', '#2a241f', '#332c26', '#3c342d', '#463d35', '#50463d'], 'pat': 'plain', 'noise': 0.4},
    'ms': {'ramp': ['#1d3a32', '#24473c', '#2c5546', '#356351', '#3f725c', '#4a8167', '#569073', '#62a07f'], 'pat': 'hair', 'noise': 0.7},
    'bn': {'ramp': ['#6e6450', '#837861', '#988d74', '#aca288', '#bfb69c', '#d0c8b0', '#dfd8c3', '#ece7d5'], 'pat': 'plain', 'noise': 0.3},
    'ey': {'ramp': ['#0c0a08', '#3a2208', '#a8661a', '#d9a23a', '#f0c96a'] + ['#f0c96a'] * 3, 'pat': 'plain', 'noise': 0},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#0c0a08', 'a': '#d9a23a', 'A': '#f0c96a', 'g': '#38414b', 'G': '#1f252b', 'h': '#7d8995', 'H': '#a3aeb8',
    'c': '#28211b', 'C': '#14100d', 'e': '#605243', 'm': '#2c5546', 'M': '#4a8167', 'n': '#62a07f',
    'w': '#ece7d5', 'W': '#bfb69c', 's': '#988d74',
}

# 盾の正面（13 x 7）: 岩の層の段と、斜めに走る大きな割れ。上の縁は明るい
SHIELD = [
    'hhHhhhhhhHhhh',
    '.h......G..h.',
    '.......G.....',
    'gg....GG...gg',
    '.gg..G..G..g.',
    '....G....G...',
    '.g.G......g..',
]
# 甲の上（10 x 9）: 真ん中の合わせ目と、左右の段
DOME_UP = [
    '....CC....',
    '.c..Cc..c.',
    '.c..Cc..c.',
    '....Cc....',
    'c...Cc...c',
    'c...Cc...c',
    '....Cc....',
    '.c..Cc..c.',
    '....CC....',
]


def legs(bone, z, x0):
    """左の脚 1 本（腿は外へ水平、脛は下へ、先に白い爪）"""
    return [
        Box(f'femur_{bone}', bone, [x0 - 3.6, 4.8, z - 0.7], [x0, 6.2, z + 0.7], 'lg', rot=[0, 0, -18], pivot=[x0, 5.5, z]),
        Box(f'tibia_{bone}', bone, [x0 - 4.4, 0.6, z - 0.6], [x0 - 3.0, 6.6, z + 0.6], 'lg', rot=[0, 0, 8], pivot=[x0 - 3.7, 6.2, z]),
        Box(f'claw_{bone}', bone, [x0 - 4.9, 0, z - 1.0], [x0 - 3.3, 0.8, z + 0.6], 'bn'),
    ]


def beetle():
    b = [
        # 甲: 低い胴・丸い上・てっぺん
        Box('shell_low', 'body', [-6.0, 2.8, -5.4], [6.0, 8.0, 6.2], 'cp'),
        Box('shell_dome', 'body', [-5.0, 8.0, -4.6], [5.0, 10.4, 5.0], 'cp', art={'up': (DOME_UP, P, '')}),
        Box('shell_top', 'body', [-3.2, 10.4, -3.0], [3.2, 11.4, 3.6], 'cp', art={'up': (['..CC..'] * 7, P, '')}),
        Box('shell_tail', 'body', [-4.6, 3.4, 6.0], [4.6, 7.0, 7.6], 'cp', art={'south': (['eeeeeeeee', '.........', 'CCCC.CCCC'], P, '')}),
        Box('belly', 'body', [-4.4, 1.8, -4.4], [4.4, 2.8, 5.4], 'lg'),
        # 岩の瘤（大小）
        Box('knob_a', 'body', [3.0, 9.0, 0.6], [5.6, 11.6, 3.6], 'cp', rot=[0, 0, -18], pivot=[4.2, 9.5, 2.0]),
        Box('knob_b', 'body', [-5.6, 7.6, 2.4], [-3.6, 9.6, 4.6], 'cp', rot=[0, 0, 14], pivot=[-4.6, 8.0, 3.4]),
        Box('knob_c', 'body', [-1.8, 11.2, 3.4], [-0.2, 12.2, 5.0], 'cp'),
        # 苔の房（青緑の差し色）
        Box('moss_a', 'body', [-3.0, 11.4, -1.6], [-0.6, 12.0, 1.8], 'ms', art={'up': (['Mn', 'mM', 'Mm'], P, '')}),
        Box('moss_b', 'body', [0.8, 11.4, 1.0], [3.0, 11.9, 3.2], 'ms'),
        Box('moss_c', 'body', [-5.2, 9.6, 2.4], [-3.8, 10.1, 4.4], 'ms'),
        Box('moss_hang', 'body', [6.05, 4.0, -1.0], [6.05, 8.0, 3.0], 'cl', rim=False,
            art={'east': (['MnMn', 'm.Mm', 'm..m', '...m'], P, ''), 'west': (['nMnM', 'mM.m', 'm..m', 'm...'], P, '')}),
        # 頭: 盾の下から覗く。大顎は骨の白
        Box('head_box', 'head', [-2.6, 2.4, -10.6], [2.6, 5.8, -6.0], 'lg',
            art={'north': (['.....', 'ka.ak', '.....'], P, '')}),
        Box('mandible_l', 'head', [-2.9, 2.6, -13.0], [-1.7, 3.6, -10.2], 'bn', rot=[0, -22, 0], pivot=[-2.3, 3.1, -10.4],
            art={'up': (['.', 'w', 'w'], P, '')}),
        # 盾: 灰青の岩の大きな板。上の縁と両の頬
        Box('shield_face', 'shield', [-6.5, 2.4, -8.2], [6.5, 9.4, -6.4], 'sh', rot=[-14, 0, 0], pivot=[0, 5.0, -6.0],
            art={'north': (SHIELD, P, '')}),
        Box('shield_lip', 'shield', [-5.6, 9.0, -8.0], [5.6, 10.6, -5.6], 'sh', rot=[-14, 0, 0], pivot=[0, 5.0, -6.0],
            art={'up': (['HHhHHhhHHhH', 'hhhhhhhhhhh'], P, '')}),
        Box('shield_cheek_l', 'shield', [-7.4, 2.6, -7.8], [-6.0, 8.6, -4.4], 'sh', rot=[0, 18, 0], pivot=[-6.4, 5.0, -6.4],
            art={'west': (['.hh.', '....', 'gg..', '....', '..gg', '....'], P, '')}),
    ]
    for bone, z, x0 in (('leg_fl', -5.0, -5.0), ('leg_ml', 0.0, -6.0), ('leg_bl', 5.0, -5.0)):
        b += legs(bone, z, x0)
    by = {x.name: x for x in b}
    by['shell_low'].tiles = [(('east', 'west', 'south'), ['e'], P, '', 0), (('east', 'west', 'south'), ['C'], P, '', -1),
                             (('east', 'west'), ['..', '..', 'c.'], P, '', 1)]
    by['shell_dome'].tiles = [(('east', 'west', 'south', 'north'), ['e'], P, '', 0)]
    pairs = {'mandible_l': ('mandible_r', 'head'), 'shield_cheek_l': ('shield_cheek_r', 'shield')}
    for bl, br in (('leg_fl', 'leg_fr'), ('leg_ml', 'leg_mr'), ('leg_bl', 'leg_br')):
        for part in ('femur', 'tibia', 'claw'):
            pairs[f'{part}_{bl}'] = (f'{part}_{br}', br)
    for src, (nm, bone) in pairs.items():
        b.append(mirror(by[src], nm, bone))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(beetle(), MATS, BONES, out / 'rock_shell_beetle_F.geo.json', out / 'rock_shell_beetle_F.png', 1,
              'geometry.rock_shell_beetle_lowpoly')
    print(r)
