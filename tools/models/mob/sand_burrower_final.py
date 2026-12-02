# -*- coding: utf-8 -*-
"""砂潜り（sand_burrower）の箱の模型（12/02、全自動の 1 案で清書）。
  python -I tools/models/mob/sand_burrower_final.py <出力フォルダ>
潮の地上の敵。砂の下を泳ぎ、真上に来た人へ飛び出して噛む（doc 44）。前は -Z、左は -X、1 単位 = 1 画素。骨は今の geo のまま。
形: 体より広い平たい楔の頭（砂を掘る鋤の鼻）・上へ開く上あご（骨 jaw。支点 z -7.5 の後ろで蝶番）・頭の上に突き出た潜望の目・
低く長い胴（背が少し高い）・2 節の尾の先に縦の三日月のひれ・前の左右に掻き出しの櫂のひれ（白い爪）・背から尾の先まで小さな棘の板の列。
色: 体は砂色（暗い焦げ茶の縞）/ 腹は明るい生成り / 鰭の膜と棘は潮の青緑（差し色）/ 歯・爪・唇の線は骨の白 / 口の中は暗い赤 /
光る所は目（淡い青緑）だけ。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/sand_burrower_lowpoly.geo.json'

MATS = {
    'sd': {'ramp': ['#4a3a24', '#5c482d', '#6f5836', '#836840', '#97794b', '#a98a57', '#b99b65', '#c8ab74'], 'pat': 'plain', 'noise': 0.4},
    'bl': {'ramp': ['#8a7c62', '#9b8d71', '#ac9e80', '#bcae90', '#cabd9f', '#d6caad', '#e1d6bb', '#ebe1c8'], 'pat': 'plain', 'noise': 0.3},
    'dk': {'ramp': ['#1c1510', '#251c15', '#2e241b', '#382c21', '#423427', '#4c3d2e', '#574635', '#62503c'], 'pat': 'plain', 'noise': 0.3},
    'mo': {'ramp': ['#2a0c0c', '#380f10', '#461414', '#541a19', '#62201e', '#702823', '#7e3028', '#8c382e'], 'pat': 'plain', 'noise': 0.2},
    'bn': {'ramp': ['#6e6450', '#837861', '#988d74', '#aca288', '#bfb69c', '#d0c8b0', '#dfd8c3', '#ece7d5'], 'pat': 'plain', 'noise': 0.3},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#120c08', 'd': '#3a2c1f', 'D': '#251c15', 's': '#97794b', 'S': '#c8ab74', 'y': '#dccd9c',
    'b': '#e1d6bb', 'w': '#ece7d5', 'W': '#bfb69c',
    't': '#1f5a55', 'T': '#2e7c72', 'u': '#49a394', 'U': '#7fd0bd',
    'e': '#9ff0dc', 'E': '#e4fff6', 'r': '#62201e',
}

# 胴の横（11 x 6、前が左の西の面）: 背から下りる焦げ茶の縞と、下の生成りの腹の帯
BODY_W = [
    'SsdssdDssdS',
    'sdDsdDsdDds',
    'ssdssdssdss',
    'sssssssssss',
    'yyyyyyyyyyy',
    'bbbbbbbbbbb',
]
# 胴の上（7 x 11）: 横の縞が背でつながる
BODY_UP = [
    'sssssss',
    'dDDdDDd',
    'sssssss',
    'ssdDdss',
    'dDDdDDd',
    'sssssss',
    'ssdDdss',
    'dDDdDDd',
    'sssssss',
    'ssdDdss',
    'sssssss',
]
# 頭の上（9 x 7、上が前）: 鋤の縁の明るい線と、両の目の間の暗い溝
HEAD_UP = [
    'SSSSSSSSS',
    'ssssDssss',
    'sdssDssds',
    'ssssDssss',
    'sdDsssDds',
    'sssssssss',
    'dDDdDdDDd',
]
# 上あごの前（7 x 3）: 鼻の穴と、下の縁の白い唇
JAW_N = [
    'sSsssSs',
    'skssks.',
    'wwwwwww',
]
# 尾の三日月のひれ（7 x 7、東の面。左が前）
TAIL_FIN = [
    '.....Tu',
    '...tTu.',
    '.ttTU..',
    'ttTU...',
    '.ttTU..',
    '...tTu.',
    '.....Tu',
]
# 背の棘の板（12 x 3、東の面）
DORSAL = [
    '.u...u...',
    'uT..uT..u',
    'TT.uTT.uT',
    'TTTTTTTTT',
]
TAIL_SPINES = [
    'u...u...',
    'Tu..Tu..',
    'TTTTTTTT',
]
# 上の歯（7 x 2、北の面）・下の歯
FANGS_UP = ['wwWwwWw', 'w.w.w.w']
FANGS_LO = ['.w.w.w.', 'wWwWwWw']


def burrower():
    b = [
        # 胴: 低く長い。背の盛り上がり。腹は生成り
        Box('body_main', 'body', [-3.6, 0.6, -5.2], [3.6, 6.0, 5.8], 'sd',
            art={'west': (BODY_W, P, ''), 'east': ([ln[::-1] for ln in BODY_W], P, ''), 'up': (BODY_UP, P, '')}),
        Box('body_hump', 'body', [-2.8, 6.0, -3.6], [2.8, 7.2, 4.2], 'sd',
            art={'up': (['ssdss', 'dDDDd', 'sssss', 'ssdss', 'dDDDd', 'sssss', 'ssdss', 'sssss'], P, '')}),
        Box('belly', 'body', [-3.0, 0.0, -4.6], [3.0, 0.6, 5.2], 'bl'),
        Box('dorsal', 'body', [0, 7.2, -3.4], [0, 11.2, 5.6], 'cl', rim=False,
            art={'east': (DORSAL, P, ''), 'west': ([ln[::-1] for ln in DORSAL], P, '')}),
        # 頭: 広い平たい楔（後ろの頭蓋）と、下あご（下の歯）
        Box('skull', 'head', [-4.8, 0.8, -8.0], [4.8, 5.4, -1.0], 'sd',
            art={'up': (HEAD_UP, P, ''), 'west': (['SssssssS', 'sdDsdDs', 'sssssss', 'yyyyyyy', 'bbbbbbb'], P, '')}),
        Box('cheek_l', 'head', [-5.6, 1.0, -7.4], [-4.6, 4.0, -2.6], 'sd', rot=[0, 14, 0], pivot=[-4.8, 2.5, -5.0],
            art={'west': (['SSSSS', 'sdsds', 'sssss'], P, '')}),
        Box('lower_jaw', 'head', [-3.6, 0.6, -11.2], [3.6, 2.6, -7.6], 'bl',
            art={'up': (['wwwwwww', 'rrrrrrr', 'rrrrrrr', 'rrrrrrr'], P, ''), 'north': (['wwwwwww', 'bbbbbbb'], P, '')}),
        Box('fangs_lo', 'head', [-3.2, 2.6, -10.9], [3.2, 3.8, -10.9], 'cl', rim=False,
            art={'north': (FANGS_LO[::-1][::-1], P, ''), 'south': (FANGS_LO, P, '')}),
        Box('eye_l', 'head', [-4.0, 5.2, -7.2], [-2.2, 7.0, -5.4], 'sd',
            art={'north': (['SS', 'eE'], P, 'eE'), 'west': (['SS', 'Ee'], P, 'eE'), 'up': (['SS', 'ss'], P, '')}),
        # 上あご（上へ開く鋤の鼻）: 鼻先・口の中の天井・上の牙
        Box('snout', 'jaw', [-3.4, 2.6, -11.8], [3.4, 5.0, -7.5], 'sd',
            art={'north': (JAW_N, P, ''), 'down': (['rrrrrrr'] * 4, P, ''),
                 'up': (['SSSSSSS', 'sssDsss', 'sssDsss', 'ssdDdss'], P, '')}),
        Box('snout_tip', 'jaw', [-2.4, 2.8, -12.8], [2.4, 4.2, -11.6], 'sd', rot=[12, 0, 0], pivot=[0, 3.0, -11.8],
            art={'up': (['SSSSS', 'sssss'], P, ''), 'north': (['SSSSS'], P, '')}),
        Box('fangs_up', 'jaw', [-3.2, 1.6, -11.0], [3.2, 2.6, -11.0], 'cl', rim=False,
            art={'north': (FANGS_UP, P, ''), 'south': ([ln[::-1] for ln in FANGS_UP], P, '')}),
        # 尾: 2 節（下へ少し垂れる）と三日月のひれ、棘の列
        Box('tail_a', 'tail', [-2.6, 0.8, 5.0], [2.6, 4.8, 10.6], 'sd', rot=[-4, 0, 0], pivot=[0, 3.0, 6.0],
            art={'up': (['sssss', 'dDDDd', 'sssss', 'ssdss', 'dDDDd', 'sssss'], P, ''),
                 'west': (['sdDssdD', 'ssssss', 'yyyyyy', 'bbbbbb'], P, '')}),
        Box('tail_b', 'tail', [-1.7, 1.0, 10.0], [1.7, 3.6, 14.6], 'sd', rot=[-8, 0, 0], pivot=[0, 2.6, 10.4],
            art={'up': (['sss', 'dDd', 'sss', 'dDd', 'sss'], P, '')}),
        Box('tail_fin', 'tail', [0, -0.6, 13.6], [0, 6.4, 20.6], 'cl', rim=False, rot=[-8, 0, 0], pivot=[0, 2.6, 10.4],
            art={'east': (TAIL_FIN, P, ''), 'west': ([ln[::-1] for ln in TAIL_FIN], P, '')}),
        Box('tail_spines', 'tail', [0, 4.8, 5.4], [0, 6.6, 13.4], 'cl', rim=False, rot=[-6, 0, 0], pivot=[0, 3.0, 6.0],
            art={'east': (TAIL_SPINES, P, ''), 'west': ([ln[::-1] for ln in TAIL_SPINES], P, '')}),
        # 前の櫂のひれ（左。右は鏡）: 平たい板・青緑の膜・白い爪 3 本
        Box('paddle_l', 'fin_l', [-8.6, 1.6, -3.6], [-3.0, 2.6, -0.2], 'sd', rot=[0, 0, -18], pivot=[-3.6, 2.4, -2.0],
            art={'up': (['SSSSSS', 'ssdsss', 'sdssds', 'ssssss'], P, '')}),
        Box('web_l', 'fin_l', [-9.6, 1.4, -0.2], [-4.0, 1.4, 2.4], 'cl', rim=False, rot=[0, 0, -18], pivot=[-3.6, 2.4, -2.0],
            art={'up': (['TTTTTT', '.tTTt.', '..tt..'], P, ''), 'down': (['TTTTTT', '.tTTt.', '..tt..'], P, '')}),
        Box('claw_l', 'fin_l', [-8.8, 1.5, -4.6], [-5.8, 2.5, -3.4], 'bn', rot=[0, 0, -18], pivot=[-3.6, 2.4, -2.0],
            art={'up': (['w.w', 'www', 'WWW'], P, ''), 'north': (['w.w', 'WWW'], P, '')}),
    ]
    by = {x.name: x for x in b}
    pairs = {'cheek_l': ('cheek_r', 'head'), 'eye_l': ('eye_r', 'head'),
             'paddle_l': ('paddle_r', 'fin_r'), 'web_l': ('web_r', 'fin_r'), 'claw_l': ('claw_r', 'fin_r')}
    for src, (nm, bone) in pairs.items():
        b.append(mirror(by[src], nm, bone))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(burrower(), MATS, BONES, out / 'sand_burrower_F.geo.json', out / 'sand_burrower_F.png', 1,
              'geometry.sand_burrower_lowpoly', glow_png=out / 'sand_burrower_glow.png')
    print(r)
