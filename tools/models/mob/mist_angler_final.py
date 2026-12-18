# -*- coding: utf-8 -*-
"""霧の漁り火（mist_angler）の箱の模型（12/02、手順 1 の設計ファイル）。
  python -I tools/models/mob/mist_angler_final.py <出力フォルダ>
潮の浜・沼の夜の敵（doc 44）。沈んだ漁師の霊が提げる灯。距離をとって漂い、網を投げ、竿の灯を揺らして霧を呼ぶ。
前は -Z。この敵だけ左は +X（骨 left_arm の支点 x +5）。1 単位 = 1 画素。骨は今の geo のまま。
形: 大きな平たい円錐の菅笠（縁から濡れた海藻が垂れる）・肩から裾へ三段に広がる蓑・脚の無い霧の下半身（後ろへ細く流れる）・
痩せた青白い腕・右手に前へ傾けた長い竹竿と、その先に吊る鉄の籠の灯・左手に丸めた投げ網。網打ち（足で立つ網の塊）とは笠・竿・霧の尾で分ける。
色: 蓑と笠は濡れた藁のくすんだ黄緑 / 肌は水死人の青白い灰緑 / 霧は冷たい灰青 / 海藻は暗い緑 / 竿は古い竹 / 籠は黒い鉄。
光る所は竿の先の灯（青緑の漁り火）だけ。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/mist_angler_lowpoly.geo.json'

MATS = {
    'st': {'ramp': ['#2a2817', '#35321e', '#403c25', '#4c472c', '#585234', '#655e3c', '#726a45', '#80774f'], 'pat': 'hair', 'noise': 0.2},  # 12/02 手順 2: まだらを弱めた
    'sh': {'ramp': ['#2a2817', '#35321e', '#403c25', '#4c472c', '#585234', '#655e3c', '#726a45', '#80774f'], 'pat': 'plain', 'noise': 0.15},  # 笠（12/02: hair の筋が小さな面で黒い点に見えた）
    'sk': {'ramp': ['#3c4a40', '#4b5a4f', '#5b6b5f', '#6b7c6f', '#7c8d80', '#8d9e90', '#9eaea0', '#b0bfb1'], 'pat': 'plain', 'noise': 0.5},
    'ms': {'ramp': ['#3a4a50', '#46585e', '#53666c', '#61757b', '#70848a', '#809399', '#90a2a8', '#a1b2b7'], 'pat': 'plain', 'noise': 0.6, 'grad': 1.4},
    'bb': {'ramp': ['#3c3420', '#4a4027', '#594d2f', '#685a37', '#776841', '#86764b', '#958456', '#a49262'], 'pat': 'wood', 'noise': 0.3},
    'fe': {'ramp': ['#0e1012', '#141619', '#1a1d20', '#212428', '#282c30', '#2f3439', '#373c42', '#40464c'], 'pat': 'metal', 'noise': 0.2},
    'rp': {'ramp': ['#3a3322', '#463e2a', '#524932', '#5f553b', '#6c6145', '#796d4f', '#867a59', '#938663'], 'pat': 'plain', 'noise': 0.4},
    'gl': {'ramp': ['#3fb89c', '#52c8ab', '#66d6b9', '#7ae2c6', '#8fecd2', '#a6f4de', '#c0faea', '#defff6'], 'pat': 'plain', 'noise': 0.2, 'glow': True},
    'dk': {'ramp': ['#07090a', '#0c0f10', '#121618', '#181d20', '#1f2528', '#262d30', '#2e3539', '#363e42'], 'pat': 'plain', 'noise': 0.2},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#07090a', 'K': '#181d20', 'e': '#c9d6cb', 'E': '#8d9e90',
    's': '#2a2817', 'S': '#80774f', 'y': '#94895c',
    'g': '#1d3324', 'G': '#2f4d36', 'h': '#456a4c',
    'm': '#70848a', 'M': '#a1b2b7', 'n': '#53666c',
    'f': '#0e1012', 'F': '#373c42', 'c': '#8fecd2', 'C': '#defff6',
    'r': '#524932', 'R': '#867a59',
}

# 顔（北の面、5 x 5）: 笠の影の下の落ちくぼんだ目、こけた頬、垂れた口
FACE = [
    'KKKKK',
    'KekeK',
    '.E.E.',
    '.....',
    '.KKK.',
]
# 海藻の房（透ける板、3 x 6。上が笠の縁）
WEED = [
    'GgG',
    'gGh',
    'G.g',
    'g.G',
    'h..',
    'g..',
]
# 霧の渦（透ける板、6 x 6）: 霧の下半身の脇から後ろへほどける
MIST = [
    '...mMM...',
    '..mn..M..',
    '.mn.mmM..',
    'mn.mn..M.',
    'n..n.mM..',
    '.n..nn...',
    '..n....m.',
    '...nn.m..',
    '.....n...',
]
# 霧の尾（透ける板、9 x 7、東の面。左が前）: 後ろへ細くほどける
TRAIL = [
    'mMm......',
    'mmMMm....',
    '.nmmMMm..',
    '..nnmmMm.',
    '....nnmM.',
    '......nmm',
    '........n',
]


def straw_fringe(rows=2):
    """蓑の裾の藁の筋（面の下の行に繰り返す）"""
    # 12/02 手順 2: 黒い点の列はざらついて見えたので、明るい藁の先の縁取りと、その下の中間の陰に
    return [(('north', 'south', 'east', 'west'), ['SySSySSy'], P, '', -2), (('north', 'south', 'east', 'west'), ['rSrrSrSr'], P, '', -1)]


def angler():
    b = [
        # 霧の下半身（骨 tail）: 段ごとに細く、後ろへ反って流れる
        Box('mist_a', 'tail', [-3.8, 7.4, -2.8], [3.8, 11.0, 3.0], 'ms'),
        Box('mist_b', 'tail', [-2.8, 4.6, -1.6], [2.8, 8.0, 3.6], 'ms', rot=[14, 0, 0], pivot=[0, 8.0, 1.0]),
        Box('mist_c', 'tail', [-1.8, 2.4, 0.0], [1.8, 5.2, 4.8], 'ms', rot=[28, 0, 0], pivot=[0, 6.0, 1.6]),
        Box('mist_d', 'tail', [-1.0, 1.6, 2.6], [1.0, 3.4, 7.4], 'ms', rot=[40, 0, 0], pivot=[0, 4.0, 3.0]),
        Box('mist_curl_l', 'tail', [3.0, 1.0, -1.6], [3.0, 10.0, 7.4], 'cl', rim=False,
            art={'east': (MIST, P, ''), 'west': ([ln[::-1] for ln in MIST], P, '')}),
        Box('mist_trail', 'tail', [0, -0.6, 3.0], [0, 6.4, 12.0], 'cl', rim=False,
            art={'east': (TRAIL, P, ''), 'west': ([ln[::-1] for ln in TRAIL], P, '')}),
        # 蓑（骨 body）: 肩を覆う笠のような肩掛け・胴・広がる裾。中に暗い胴
        Box('core', 'body', [-3.6, 10.6, -2.6], [3.6, 23.0, 2.6], 'dk'),
        Box('cape_r', 'body', [-7.0, 17.4, -4.0], [0.4, 23.8, 3.8], 'st', rot=[0, 0, CAPE], pivot=[0, 24.0, 0]),
        Box('mino_top', 'body', [-4.0, 21.6, -3.4], [4.0, 25.0, 3.4], 'st'),
        Box('mino_mid', 'body', [-4.4, 13.6, -3.2], [4.4, 19.4, 3.4], 'st'),
        Box('skirt_r', 'body', [-5.2, 9.0, -3.6], [0.4, 14.6, 3.8], 'st', rot=[0, 0, -SKIRT], pivot=[0, 14.6, 0]),
        Box('mino_hump', 'body', [-4.6, 19.6, 2.8], [4.6, 25.0, 4.8], 'st'),
        Box('collar', 'body', [-3.0, 23.6, -3.0], [3.0, 25.2, 2.0], 'st'),
        # 頭（骨 head）: 顔・あご・笠（平たい円錐、少し前へ傾ける）・縁の海藻
        Box('face', 'head', [-2.5, 24.6, -3.4], [2.5, 29.4, 1.6], 'sk'),
        Box('jaw', 'head', [-1.8, 23.8, -3.0], [1.8, 25.0, -0.6], 'sk'),
        Box('brim', 'head',  # 12/02 Blockbench: 笠を 8° → 12° に深く（顔を影に）
            [-7.0, 28.8, -7.6], [7.0, 29.8, 6.4], 'sh', rot=[12, 0, 0], pivot=[0, 29.0, -0.6]),
        Box('cone_a', 'head', [-5.0, 29.6, -5.6], [5.0, 31.0, 4.4], 'sh', rot=[12, 0, 0], pivot=[0, 29.0, -0.6]),
        Box('cone_b', 'head', [-3.4, 30.8, -4.0], [3.4, 32.2, 2.8], 'sh', rot=[12, 0, 0], pivot=[0, 29.0, -0.6]),
        Box('cone_c', 'head', [-1.8, 32.0, -2.4], [1.8, 33.4, 1.2], 'sh', rot=[12, 0, 0], pivot=[0, 29.0, -0.6]),
        Box('cone_tip', 'head', [-0.6, 33.2, -1.2], [0.6, 34.2, 0.0], 'rp', rot=[12, 0, 0], pivot=[0, 29.0, -0.6]),
        Box('weed_fl', 'head', [-6.0, 23.4, -6.8], [-3.0, 29.4, -6.8], 'cl', rim=False, rot=[8, 0, 0], pivot=[0, 29.0, -0.6],
            art={'north': (WEED, P, ''), 'south': ([ln[::-1] for ln in WEED], P, '')}),
        Box('weed_sl', 'head', [-6.6, 22.4, -3.0], [-6.6, 29.4, 2.0], 'cl', rim=False, rot=[8, 0, 0], pivot=[0, 29.0, -0.6],
            art={'west': (WEED, P, ''), 'east': ([ln[::-1] for ln in WEED], P, '')}),
        # 右腕（-X）: 肩は蓑に沈める・痩せた二の腕・前腕・竿を握る手
        Box('upper_r', 'right_arm', [-6.6, 17.6, -1.0], [-4.6, 22.6, 1.0], 'sk'),
        Box('fore_r', 'right_forearm', [-6.6, 12.4, -1.0], [-4.8, 18.2, 1.0], 'sk'),
        Box('cuff_r', 'right_forearm', [-6.9, 15.6, -1.3], [-4.5, 17.0, 1.3], 'st'),
        Box('hand_r', 'right_forearm', [-6.9, 10.8, -1.8], [-4.7, 12.8, 0.4], 'sk'),
        # 竿（骨 weapon、支点は手）: 前へ傾けた竹竿と、先の曲がり
        Box('rod', 'weapon', [-6.5, 9.4, -1.5], [-5.5, 31.0, -0.5], 'bb', rot=[ROD, 0, 0], pivot=[-6.0, 12.4, -1.0]),
        Box('rod_tip', 'weapon', [-6.4, 29.6, -10.0], [-5.6, 30.6, -7.4], 'bb'),
        # 灯（骨 lantern、支点は竿の先）: 吊り紐・笠・青緑に光る籠・底
        Box('cord', 'lantern', [-6.2, 27.4, -9.2], [-5.8, 30.0, -8.8], 'rp'),
        Box('lamp_cap', 'lantern', [-7.8, 26.6, -10.8], [-4.2, 27.6, -7.2], 'fe'),
        Box('lamp_cap_top', 'lantern', [-6.8, 27.6, -9.8], [-5.2, 28.2, -8.2], 'fe'),
        Box('lamp_glow', 'lantern', [-7.4, 23.4, -10.4], [-4.6, 26.6, -7.6], 'gl'),
        Box('lamp_base', 'lantern', [-7.8, 22.6, -10.8], [-4.2, 23.4, -7.2], 'fe'),
    ]
    by = {x.name: x for x in b}
    # 籠の格子（四つの面）: 縁と真ん中の縦の鉄の棒、内は明るい灯
    cage = ['cCc', 'CCC', 'cCc']
    by['lamp_glow'].art = {f: (cage, P, 'cC') for f in ('north', 'south', 'east', 'west')}
    by['face'].art = {'north': (FACE, P, '')}
    by['jaw'].decals = {'north': [(1, 0, 'dk', 2), (2, 0, 'dk', 2)]}
    # 蓑の藁の筋と、段の裾のほつれ
    for n in ('cape_r', 'skirt_r'):
        by[n].tiles = straw_fringe()
    by['brim'].tiles = [(('north', 'south', 'east', 'west'), ['S'], P, '', -1)]  # 12/02: 黒白の繰り返しは点に見えたので明るい縁の線に
    by['cone_a'].tiles = [(('north', 'south', 'east', 'west'), ['y'], P, '', 0)]
    by['rod'].tiles = [(('north', 'south', 'east', 'west'), ['r'], P, '', 6), (('north', 'south', 'east', 'west'), ['r'], P, '', 13)]
    # 霧の段の下の縁をほどく
    for n in ('mist_a', 'mist_b', 'mist_c'):
        by[n].tiles = [(('north', 'south', 'east', 'west'), ['M.mn'], P, '', -1)]
    # 左腕（+X）は右の鏡。左手には丸めた投げ網
    for src, nm, bone in (('upper_r', 'upper_l', 'left_arm'), ('fore_r', 'fore_l', 'left_forearm'), ('cuff_r', 'cuff_l', 'left_forearm'),
                          ('hand_r', 'hand_l', 'left_forearm'), ('weed_fl', 'weed_fr', 'head'), ('weed_sl', 'weed_sr', 'head'),
                          ('mist_curl_l', 'mist_curl_r', 'tail'), ('cape_r', 'cape_l', 'body'), ('skirt_r', 'skirt_l', 'body')):
        b.append(mirror(by[src], nm, bone))
    b += [
        Box('handnet', 'left_forearm', [4.0, 8.6, -2.2], [7.4, 11.6, 1.0], 'rp',
            art={f: (['RrRr', 'r.r.', '.r.r'], P, '') for f in ('north', 'south')}),
        Box('handnet_float', 'left_forearm', [5.0, 7.6, -1.4], [6.4, 8.8, 0.0], 'fe'),
        Box('weed_back', 'head', [-1.5, 22.6, 6.2], [1.5, 29.2, 6.2], 'cl', rim=False, rot=[8, 0, 0], pivot=[0, 29.0, -0.6],
            art={'north': (WEED, P, ''), 'south': (WEED, P, '')}),
    ]
    return b


ROD = 24
CAPE = 14
SKIRT = 8

if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(angler(), MATS, BONES, out / 'mist_angler_F.geo.json', out / 'mist_angler_F.png', 1,
              'geometry.mist_angler_lowpoly', glow_png=out / 'mist_angler_glow.png')
    print(r)
