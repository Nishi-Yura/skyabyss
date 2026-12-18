# -*- coding: utf-8 -*-
"""背晶の大蜥蜴の頭の試作（12/01 3 周目。「まだチープ」を受けて作り方を変えた）。頭・顎・首だけ。
  python -I tools/models/mob/crystal_lizard_head.py <出力フォルダ>
変えたこと（docs/review/mob_rebuild_plan.md の決まり 7〜9。参照 = Crystal Spider・Wynncraft の Orphion）:
  - 体の色を結晶から離す: 炭の灰（少し冷たい）/ 腹・顎の下 = 黄土 / 角と牙 = 骨の白 / 結晶と雷の模様 = 水色〜白（光る）。
  - 下地は広い面にゆるい陰だけ（乱数のまだらと斑をやめる）。
  - 細かい情報は描いた絵で入れる: 首と頬の雷のジグザグ（光る）、鱗の板の線、鼻の穴と口の線。下の ART の文字の絵が 1 字 = 1 画素。
  - 首の背の結晶は厚さ 0 の板に透ける絵で描く（箱の角柱にしない）。
  - 頭を楔にする: 額の板と鼻先を回して前を下げる。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box as L, mirror, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/crystal_lizard_lowpoly.geo.json'

MATS = {
    'bd': {'ramp': ['#1a1c21', '#23262c', '#2d3038', '#383c45', '#454a54', '#545a65', '#666d79', '#7b8390'], 'pat': 'plain', 'noise': 0.35, 'grad': 1.0},
    'bd2': {'ramp': ['#121317', '#191b20', '#212329', '#2a2d34', '#343840', '#40444d', '#4c515b', '#5a606b'], 'pat': 'plain', 'noise': 0.3, 'grad': 0.8},
    'bl': {'ramp': ['#4a3a22', '#604c2c', '#7a6238', '#937846', '#aa8e56', '#bea46a', '#d0b882', '#e2cea0'], 'pat': 'plain', 'noise': 0.3, 'grad': 0.5},
    'tw': {'ramp': ['#6a5e4c', '#847660', '#9e9078', '#b8aa90', '#cec2a8', '#e0d6c0', '#eee8d8', '#fbf8ee'], 'pat': 'plain', 'noise': 0.2, 'grad': 0.9},
    'ey': {'ramp': ['#4fc8f0'] * 4 + ['#8fe4ff'] * 4, 'pat': 'plain', 'glow': True, 'noise': 0, 'grad': 0},
    'dk': {'ramp': ['#040405'] * 8, 'pat': 'plain', 'noise': 0},
    'tg': {'ramp': ['#2a0a10', '#3c0e16', '#50141c', '#661a22', '#7c222a', '#922c32', '#a8383c', '#be4646'], 'pat': 'plain', 'noise': 0.4},
    'pl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
    'ms': {'ramp': ['#4a525e', '#5c6572', '#6f7886', '#838c99', '#97a0ac', '#aab2bd', '#bcc3cc', '#ced4db'], 'pat': 'plain', 'noise': 0.25, 'grad': 0.8},  # 額と鼻筋の淡い仮面
}

# 絵の色（字 → 色）。光る字は GLOW
PAL = {
    'k': '#08090b',   # 線（黒）
    'o': '#6e7684',   # 鱗の板の明るい縁
    'O': '#14161a',   # 鱗の板の影
    'y': '#9ff0ff',   # 雷（光る）
    'Y': '#f0feff',   # 雷の芯（光る）
    'a': '#2f6fb0', 'b': '#4f9fe0', 'c': '#8fd4fa', 'd': '#cdf2ff', 'w': '#ffffff',   # 結晶（暗 → 明）
    'n': '#0d0e11',   # 鼻の穴
    'u': '#937846',   # 黄土の線
    'm': '#aab2bd',   # 仮面の淡い灰
    'M': '#6f7886',   # 仮面の影
    't': '#eee8d8',   # 歯
}
GLOW = 'yYabcdw'

# 首の脇（east/west、24×19 画素）: 鱗の板の線と、首の付け根から頬へ走る雷のジグザグ
NECK_SIDE = [
    '........................',
    '..ooooo.......ooooo.....',
    '.o.....o.....o.....o....',
    '........................',
    '......ooooo......oooo...',
    '.....o.....o....o....o..',
    '........................',
    '..y.....................',
    '..Yy........yy..........',
    '...Yy......yYy..........',
    '....Yy....yY.Yy.......yy',
    '.....Yy..yY...Yy.....yYy',
    '......YyyY.....Yy...yY..',
    '.......YY.......YyyyY...',
    '.................YYY....',
    '........................',
    '..ooooo.......oooooo....',
    '.o.....o.....o......o...',
    '........................',
]
# 頬（skull の east/west、18×13 画素）: 目の後ろへ抜ける雷と鱗の線
SKULL_SIDE = [
    '..................',
    '....oooo.....oooo.',
    '...o....o...o.....',
    '..................',
    '..................',
    'yy................',
    'YYy...............',
    '..Yy....yy........',
    '...Yy..yYY........',
    '....YyyY..........',
    '.....YY...........',
    '..................',
    '..................',
]
# 額の上（up、25×20 画素）: 真ん中の稜線と、左右に重なる鱗の板
BROW_TOP = [
    '.........................',
    '..OOOO.....oOo.....OOOO..',
    '.o....O....oOo....O....o.',
    '...........oOo...........',
    '....OOOO...oOo...OOOO....',
    '...o....O..oOo..O....o...',
    '...........oOo...........',
    '.OOOO......oOo......OOOO.',
    'o....O.....oOo.....O....o',
    '...........oOo...........',
    '....OOOO...oOo...OOOO....',
    '...o....O..oOo..O....o...',
    '...........oOo...........',
    '.OOOO......oOo......OOOO.',
    'o....O.....oOo.....O....o',
    '...........oOo...........',
    '....OOOO...oOo...OOOO....',
    '...o....O..oOo..O....o...',
    '...........oOo...........',
    '.........................',
]
# 結晶の板（12×18 画素。左が明るく右が暗い、白い縁、根元は暗い）
SHARD = [
    '.....ww.....',
    '....wddw....',
    '....wdcw....',
    '...wddcbw...',
    '...wdccbw...',
    '..wddcbbbw..',
    '..wdccbbaw..',
    '..wdcbbbaw..',
    '.wddcbbbaaw.',
    '.wdccbbbaaw.',
    '.wdcbbbaaaw.',
    '.wdcbbbaaaw.',
    'wddcbbbaaaaw',
    'wdccbbbaaaaw',
    'wdcbbbaaaaaw',
    'wdcbbbaaaaaw',
    'wcbbbaaaaaaw',
    'waaaaaaaaaaw',
]


def art(lines):
    return (lines, PAL, GLOW)


def head():
    b = [
        L('skull', 'head', [-6.0, 19.8, -31], [6.0, 26.2, -22], 'bd', art={'east': art(SKULL_SIDE), 'west': art(SKULL_SIDE)}),
        # 額の板（張り出しで目の上に影）・鼻先は段で下げて楔に
        L('brow', 'head', [-6.4, 26.2, -32.5], [6.4, 27.6, -23], 'bd2', art={'up': art(BROW_TOP)}),
        L('snout', 'head', [-4.4, 19.8, -39.5], [4.4, 24.2, -31], 'bd'),
        L('snout_top', 'head', [-3.2, 24.2, -37.5], [3.2, 25.0, -31], 'bd2'),
        L('nose', 'head', [-3.4, 19.9, -41], [3.4, 23.2, -39.5], 'bd',
          art={'north': art(['..............', '..nn......nn..', '..............', '..............', '..............', '..............'])}),
        L('socket_l', 'head', [4.4, 22.4, -32], [6.2, 25.0, -28], 'dk'),
        L('eye_l', 'head', [4.8, 22.9, -32.4], [6.5, 24.4, -29], 'ey', rim=False),
        L('fang_l', 'head', [2.9, 17.8, -39.4], [3.9, 20, -38.4], 'tw'),
        L('fang2_l', 'head', [3.4, 18.4, -35.5], [4.2, 20, -34.7], 'tw'),
        L('mouth', 'head', [-4.6, 19.2, -39.6], [4.6, 19.8, -26], 'dk'),
        L('jaw', 'jaw', [-4.2, 16.6, -39], [4.2, 19.3, -25], 'bd'),
        L('jaw_under', 'jaw', [-3.6, 15.9, -37.5], [3.6, 16.7, -25.5], 'bl'),
        L('chin', 'jaw', [-2.8, 15.0, -37], [2.8, 15.7, -31], 'bl'),
        L('tongue', 'jaw', [-3.2, 19.3, -37], [3.2, 19.6, -26], 'tg', rim=False),
        L('tooth_l', 'jaw', [2.4, 19.3, -38.6], [3.3, 20.7, -37.7], 'tw'),
    ]
    y, z, x = 26.6, -26.5, 4.6
    for i, (ln, ang, w) in enumerate(((6.5, 14, 1.0), (5, 26, 0.75), (4, 40, 0.5))):
        b.append(L(f'horn{i}_l', 'head', [x - w, y - w, z], [x + w, y + w, z + ln + 0.4], 'tw', rot=[ang, 0, 0], pivot=[x, y, z]))
        y += ln * math.sin(math.radians(ang))
        z += ln * math.cos(math.radians(ang))
    out = []
    for x in b:
        out.append(x)
        if '_l' in x.name:
            out.append(mirror(x, x.name.replace('_l', '_r', 1)))
    return out


def neck():
    b = [
        L('neck', 'neck', [-5.8, 15, -25.5], [5.8, 24.4, -14], 'bd', art={'east': art(NECK_SIDE), 'west': art(NECK_SIDE)}),
        L('neck_top', 'neck', [-3.6, 24.4, -24.5], [3.6, 25.2, -14.5], 'bd2'),
        L('throat', 'neck', [-3.4, 14.4, -24.5], [3.4, 15.2, -16], 'bl'),
    ]
    # 首の背の結晶の板（厚さ 0、左右へ少し開いた 2 枚で 1 本）
    for i, (z, h, tilt) in enumerate(((-23.5, 11, -16), (-19.5, 15, -6), (-15.5, 10, 10))):
        for side, ry in (('a', 32), ('b', -32)):
            hh = h
            b.append(L(f'shard{i}{side}', 'neck', [0, 24.6, z - 3.6], [0, 24.6 + hh, z + 3.6], 'pl', rot=[tilt, ry, 0], pivot=[0, 24.6, z],
                       art={'east': art(SHARD), 'west': art(SHARD)}, rim=False))
    return b


# 頬の板の外の面（east/west、26×9 画素）: 目の後ろから首へ抜ける雷と、鱗の線
CHEEK_SIDE = [
    '..........................',
    '.......oooo.......oooo....',
    '......o....o.....o....o...',
    '..........................',
    'yy........................',
    'YYyy..........yy..........',
    '..YYyy......yyYY..........',
    '....YYyy..yyYY............',
    '......YYyyYY..............',
]


# 額の上（up、22×22 画素）: 淡い仮面の上に、光る雷の紋（Orphion の額の金の紋にあたる）
FOREHEAD_TOP = [
    '......................',
    '......................',
    '..........yy..........',
    '.........yYy..........',
    '........yYy...........',
    '.......yYy............',
    '......yYYyyyyy........',
    '......yyyyYYYy........',
    '.........yYYy.........',
    '........yYy...........',
    '.......yYy............',
    '......yYy.............',
    '......yy..............',
    '......................',
    '..M................M..',
    '..MM..............MM..',
    '...MM............MM...',
    '....MM..........MM....',
    '.....MM........MM.....',
    '......................',
    '......................',
    '......................',
]
# 目の丘の外の面（east/west、12×6 画素。左右の目で面の向きが逆になるので、目は左右対称に描く）: 光る箱をやめ、暗い縁取りのアーモンド形の目を描く（ゴーグルに見えたため。12/02）
EYE_HILL = [
    '............',
    '...kkkkkk...',
    '..kcyYYyck..',
    '..kyYkkYyk..',
    '...kkkkkk...',
    '............',
]
# 目（east/west、8×4 画素）: 光る縁と白い芯、縦の瞳（使っていない）
EYE_SIDE = ['.bbbbbbbb.', 'bcyYkkYycb', 'bcyYkkYycb', 'bcyYkkYycb', '.bbbbbbbb.']
# 頬の下の縁に歯の列（26×9 の最後の行）
CHEEK_SIDE2 = CHEEK_SIDE[:-1] + ['t.t.t.t.t.t.t...........'.ljust(26, '.')]


def head2():
    """回した箱で組む頭（12/02、Orphion と見比べて作り直し中）。
    上から見て鼻先へ絞る V の楔、前へ傾く額、正面から V に見える眉、大きく光る目、淡い仮面と額の雷の紋、口の歯の列。
    回しの向き（箱の X は + で前が下がる、Y は + で左（+X）の箱の前が内へ寄る、Z は - で +X の端が上がる。撮って確かめた）。継ぎ目は相手の箱へ沈める。"""
    nost = art(['............', '..nn....nn..', '............', '............', '............', '............'])
    b = [
        # 芯（回さない。まわりの板が沈む相手）
        L('cranium', 'head', [-5.0, 20.4, -30.5], [5.0, 25.4, -22], 'bd2'),
        L('snoutcore', 'head', [-3.2, 20.4, -41], [3.2, 23.4, -29.5], 'bd2'),
        # 目の丘（鰐・大蜥蜴のように頭の上の脇に盛り上がる）。外の面に光る目、上に外へ下がる眉の縁
        L('eyehill_l', 'head', [3.2, 23.0, -32.8], [6.2, 26.0, -26.6], 'bd', rot=[0, 8, 0], pivot=[4.7, 25.3, -26.6],
          art={'east': art(EYE_HILL), 'west': art(EYE_HILL)}),  # geo の東西は Blockbench・ゲームで入れ替わるので両方に描く
        L('browlip_l', 'head', [3.4, 26.0, -33.2], [6.4, 26.8, -27.2], 'bd2', rot=[0, 8, -10], pivot=[4.7, 25.3, -26.6]),
        # 額: 目の丘のあいだの淡い仮面に雷の紋（前へ傾く）
        L('forehead', 'head', [-3.4, 25.2, -33.5], [3.4, 26.4, -22.4], 'ms', rot=[7, 0, 0], pivot=[0, 25.8, -22.4], art={'up': art(FOREHEAD_TOP)}),
        L('bridge', 'head', [-2.0, 23.2, -41.2], [2.0, 24.4, -32], 'ms', rot=[5, 0, 0], pivot=[0, 23.8, -32]),
        L('nose', 'head', [-2.2, 20.8, -42.2], [2.2, 23.0, -40.6], 'bd', art={'north': art(['n......n', '........', '........', '........'])}),
        # 頬の板: 前を内へ 10° 絞る（上から見て V）。目の下まで。下の縁に歯の列
        L('cheek_l', 'head', [3.4, 20.2, -39.5], [5.6, 23.9, -22.5], 'bd', rot=[0, 10, 0], pivot=[4.5, 22, -22.5],
          art={'east': art(CHEEK_SIDE2[2:]), 'west': art(CHEEK_SIDE2[2:])}),
        L('jowl_l', 'head', [5.0, 19.8, -27.5], [6.8, 23.6, -21.8], 'bd2', rot=[0, 6, 0], pivot=[5.9, 21.7, -21.8]),
        L('fang_l', 'head', [2.4, 17.8, -40.4], [3.4, 20.6, -39.4], 'tw', rot=[0, 10, 0], pivot=[4.5, 22, -22.5]),
        L('mouth', 'head', [-3.4, 19.6, -41.2], [3.4, 20.4, -24], 'dk'),
        # 下顎
        L('jaw_l', 'jaw', [1.6, 16.2, -40.5], [3.8, 19.8, -24.5], 'bd', rot=[0, 10, 0], pivot=[2.7, 18, -24.5]),
        L('chin', 'jaw', [-2.2, 16.0, -40.6], [2.2, 19.4, -31], 'bd'),
        L('jawcore', 'jaw', [-2.6, 16.4, -31.5], [2.6, 19.4, -25], 'bd2'),
        L('jaw_under', 'jaw', [-2.0, 15.6, -38], [2.0, 16.4, -26], 'bl'),
        L('tongue', 'jaw', [-1.8, 19.3, -39], [1.8, 19.6, -26], 'tg', rim=False),
        L('tooth_l', 'jaw', [1.4, 19.6, -40.0], [2.3, 21.0, -39.1], 'tw', rot=[0, 10, 0], pivot=[2.7, 18, -24.5]),
    ]
    # 角: 頬骨の上から後ろへ、節ごとに起こす
    y, z, x = 26.0, -25.5, 4.6
    for i, (ln, ang, w) in enumerate(((6.5, 14, 1.0), (5, 26, 0.75), (4, 40, 0.5))):
        b.append(L(f'horn{i}_l', 'head', [x - w, y - w, z], [x + w, y + w, z + ln + 0.4], 'tw', rot=[ang, 0, 0], pivot=[x, y, z]))
        y += ln * math.sin(math.radians(ang))
        z += ln * math.cos(math.radians(ang))
    out = []
    for x in b:
        out.append(x)
        if '_l' in x.name:
            out.append(mirror(x, x.name.replace('_l', '_r', 1)))
    return out


def model(v=1):
    return (head2() if v == 2 else head()) + neck()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    v = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    out.mkdir(parents=True, exist_ok=True)
    nm = 'crystal_lizard_H' if v == 1 else 'crystal_lizard_H2'
    r = build(model(v), MATS, BONES, out / f'{nm}.geo.json', out / f'{nm}.png', 2,
              'geometry.crystal_lizard_lowpoly', glow_png=out / f'{nm}_glowmask.png')
    print(r)
