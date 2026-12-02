# -*- coding: utf-8 -*-
"""鯨追いのイサナ（whale_chaser）の箱の模型（12/02、手順 1）。
  python -I tools/models/mob/whale_chaser_final.py <出力フォルダ>
何度も出会う重要人物。鯨を待ち、次の巨神へ導く旅の男（doc 07 の 3.4・3.5）。骨は今の geo のまま。
root が Y に 180° 回っているので、geo の座標では前が +Z（顔・外套の前は south、背の袋は -Z）。1 単位 = 1 画素。
形: 痩せて背が高い。膝下までの前の開いた長外套（脇の裾が二枚に割れて歩く脚が見える）・とても広いつばの帽子（鯨骨の留め具を左右に、
後ろの帯に差した羽が上へ反る）・赤い襟巻き・無精髭。背の袋に丸めた地図（横に寝かせる）・左下に鍋・右に遠眼鏡の筒。
色: 外套は潮の濃い青緑の油布（骨の白のボタン 2 列）/ 帽子と革は焦げ茶 / 襟巻きは褪せた赤 / 地図は生成り / 遠眼鏡は真鍮。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/whale_chaser_lowpoly.geo.json'

MATS = {
    'ct': {'ramp': ['#0f1d1d', '#152a29', '#1c3735', '#244542', '#2d544f', '#38645d', '#46756c', '#57877c'], 'pat': 'plain', 'noise': 0.3},
    'hb': {'ramp': ['#1a120d', '#241913', '#2f2119', '#3a2a1f', '#463326', '#523d2e', '#5f4836', '#6d5440'], 'pat': 'plain', 'noise': 0.3},
    'lt': {'ramp': ['#1c120c', '#2a1b11', '#3a2617', '#4c321e', '#5e3f26', '#714d30', '#865d3a', '#9c6f46'], 'pat': 'plain', 'noise': 0.3},
    'rd': {'ramp': ['#3a0e0c', '#521410', '#6a1c15', '#82251b', '#992f22', '#ad3b2b', '#c04a36', '#d05c44'], 'pat': 'plain', 'noise': 0.3},
    'sk': {'ramp': ['#5a3424', '#70412c', '#885236', '#9c6242', '#b0744f', '#c0855e', '#cf986f', '#dcab84'], 'pat': 'plain', 'noise': 0.4, 'bias': 0.3},
    'hr': {'ramp': ['#18181a', '#222224', '#2d2d30', '#39393c', '#46464a', '#545458', '#636367', '#737377'], 'pat': 'plain', 'noise': 0.3},
    'pn': {'ramp': ['#16181c', '#1e2127', '#272b32', '#30353e', '#3a404a', '#454c57', '#515965', '#5e6774'], 'pat': 'plain', 'noise': 0.3},
    'bt': {'ramp': ['#0e0a08', '#16100c', '#1f1711', '#291f17', '#34281d', '#403124', '#4d3b2c', '#5b4635'], 'pat': 'plain', 'noise': 0.3},
    'bn': {'ramp': ['#6e6450', '#837861', '#988d74', '#aca288', '#bfb69c', '#d0c8b0', '#dfd8c3', '#ece7d5'], 'pat': 'plain', 'noise': 0.3},
    'mp': {'ramp': ['#6a5a3e', '#7f6d4c', '#94815c', '#a8956d', '#baa880', '#cab993', '#d8c9a6', '#e4d7b8'], 'pat': 'plain', 'noise': 0.4},
    'br': {'ramp': ['#4a2e0c', '#6a4412', '#8c5c1a', '#ac7624', '#c8923a', '#dcae54', '#ecc874', '#f8e2a0'], 'pat': 'plain', 'noise': 0.3},
    'ir': {'ramp': ['#121418', '#1b1e24', '#252931', '#30353f', '#3c424e', '#4a515e', '#5a626f', '#6e7682'], 'pat': 'plain', 'noise': 0.3},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#0b1414', 'K': '#1c3735', 'o': '#e4ddc8', 'O': '#b9b099', 's': '#bdb59c', 'S': '#8f8873',
    'h': '#2d2d30', 'H': '#18181a', 'g': '#46464a', 'w': '#f0ece0', 'e': '#101418', 'n': '#885236', 'm': '#3a1c14',
    'b': '#39393c', 'B': '#545458', 'l': '#3a2617', 'L': '#714d30', 'r': '#992f22', 'R': '#c04a36', 'q': '#6a1c15',
    'y': '#dcae54', 'Y': '#8c5c1a', 'p': '#cab993', 'P': '#94815c', 'f': '#ece7d5', 'F': '#a8a08a', 'd': '#5f4836',
    'c': '#2d544f', 'C': '#46756c',
}

# 顔（頭の前 7 x 8、上が額）: 帽子のつばの影・眉・白目と黒目・鼻・無精髭と口
FACE = [
    'HHHHHHH',
    'hhggghh',
    '.HH.HH.',
    '.ew.we.',
    '...n...',
    'b..n..b',
    'bbmmmbb',
    '.bbBbb.',
]
# 外套の前（7 x 11）: 開いた襟から覗く麻のシャツ・前の合わせの暗い線・骨のボタン 2 列
COAT_S = [
    '.......',
    '.......',
    'CkssskC',
    '.Kksk K',
    'cO.k.Oc',
    '...k...',
    'cO.k.Oc',
    '...k...',
    'cO.k.Oc',
    '...k...',
    '.......',
]
COAT_S = [ln.replace(' ', '.') for ln in COAT_S]
# 外套の背（7 x 11）: 真ん中の縫い目と肩の切り替え
COAT_N = [
    '.......',
    '.......',
    'KKKKKKK',
    '...K...',
    '...k...',
    '...k...',
    '...k...',
    '...k...',
    '...k...',
    '...k...',
    '.......',
]
# 帽子の帯（9 x 1 の繰り返し）・鯨骨の留め具（東西の面 3 x 2）
CLASP = ['fFf', 'FfF']
# 羽（後ろの帯から上へ反る。7 x 9、東の面。左が後ろ）
FEATHER = [
    '......f',
    '.....fF',
    '....fFf',
    '...fFr.',
    '..fFr..',
    '.fFr...',
    '.Fr....',
    'Fr.....',
    'r......',
]
# 丸めた地図の端（3 x 2）と結び紐
MAP_END = ['pPp', 'PpP']


def isana():
    b = [
        # 脚: 細長い。長靴の口を折り返す
        Box('leg_l', 'legL', [0.3, 3.2, -1.3], [2.8, 10.6, 1.3], 'pn'),
        Box('boot_l', 'legL', [0.1, 0, -1.5], [3.0, 3.6, 1.9], 'bt',
            art={'south': (['LLL', 'lll', '...', '...'], P, '')}),
        Box('boot_cuff_l', 'legL', [0.0, 3.2, -1.6], [3.1, 4.2, 1.6], 'lt'),
        # 胴: 痩せた外套の上身頃・襟巻き・革のベルト
        Box('torso', 'body', [-3.5, 10, -2], [3.5, 21, 2], 'ct',
            art={'south': (COAT_S, P, ''), 'north': (COAT_N, P, '')}),
        Box('belt', 'body', [-3.7, 11, -2.2], [3.7, 12.2, 2.2], 'lt',
            art={'south': (['..lyl..'], P, ''), 'north': (['..lLl..'], P, '')}),
        Box('buckle', 'body', [-0.8, 10.9, 2.15], [0.8, 12.3, 2.45], 'br'),
        Box('scarf', 'body', [-3.8, 19.6, -2.3], [3.8, 21.4, 2.3], 'rd',
            art={'south': (['RRRRrRR', 'rqrrqrr'], P, '')}),
        Box('scarf_tail', 'body', [0.6, 15.4, 2.1], [2.4, 19.8, 2.7], 'rd', rot=[-6, 0, 8], pivot=[1.5, 19.6, 2.4],
            art={'south': (['RR', 'rr', 'rq', 'rr', 'qq'], P, '')}),
        # 外套の裾（膝下まで）: 背の一枚と、前の左右に割れた二枚（脚が見える）
        # 裾は左右に割って脚の骨に付ける（12/02 ユーザーの答え: NPC の長い裾は脚へ。歩きで脚先が裾から出ない）
        Box('skirt_back_l', 'legL', [0.0, 5.2, -2.9], [4.3, 11.6, -0.3], 'ct',
            art={'north': (['.' * 4] * 5 + ['KKKK'], P, '')}),
        Box('flap_l', 'legL', [2.9, 5.2, -0.4], [4.3, 11.6, 2.5], 'ct', rot=[0, 8, 0], pivot=[3.6, 11, -0.4],
            art={'south': (['K.', 'O.', '..', 'O.', '..', 'KK'], P, '')}),
        # 腕: 長い袖・折り返しの袖口・手
        Box('sleeve_l', 'armL', [3.5, 9.4, -1.4], [6.3, 20.6, 1.4], 'ct'),
        Box('cuff_l', 'armL', [3.3, 8.6, -1.6], [6.5, 10.2, 1.6], 'lt'),
        Box('hand_l', 'armL', [3.8, 7.0, -1.1], [6.0, 8.8, 1.1], 'sk'),
        Box('shoulder_l', 'armL', [3.3, 19.4, -1.7], [6.6, 20.9, 1.7], 'ct'),
        # 頭: 顔・無精髭・後ろへ垂れる髪
        Box('head', 'head', [-3.5, 21, -3.5], [3.5, 29, 3.5], 'sk', art={'south': (FACE, P, '')}),
        Box('nose', 'head', [-0.5, 23.8, 3.4], [0.5, 25.6, 4.1], 'sk'),
        Box('ear_l', 'head', [3.4, 24.2, -0.6], [3.9, 25.8, 0.6], 'sk'),
        Box('hair_back', 'hair', [-3.8, 22.2, -3.8], [3.8, 28.8, -1.2], 'hr'),
        Box('hair_side_l', 'hair', [3.3, 23.0, -3.6], [3.8, 28.8, -0.6], 'hr'),
        Box('tail_tie', 'hair', [-1.0, 21.0, -4.4], [1.0, 23.2, -3.4], 'hr'),
        Box('tie_band', 'hair', [-1.1, 22.6, -4.5], [1.1, 23.2, -3.3], 'lt'),
        # 帽子: とても広いつば（前と後ろを少し下へ）・山・帯・左右の鯨骨の留め具・後ろの羽
        Box('brim', 'hat', [-7, 28.6, -7], [7, 29.4, 7], 'hb',
            art={'up': (['d' * 14] + ['d' + '.' * 12 + 'd'] * 12 + ['d' * 14], P, '')}),
        Box('brim_front', 'hat', [-5.5, 28.6, 6.4], [5.5, 29.4, 8.2], 'hb', rot=[22, 0, 0], pivot=[0, 29.0, 6.6]),
        Box('brim_back', 'hat', [-5.5, 28.0, -8.4], [5.5, 28.8, -6.4], 'hb', rot=[16, 0, 0], pivot=[0, 28.8, -6.6]),
        Box('crown', 'hat', [-3.9, 29.2, -3.9], [3.9, 32.6, 3.9], 'hb'),
        Box('crown_top', 'hat', [-3.2, 32.4, -3.2], [3.2, 33.2, 3.2], 'hb'),
        Box('band', 'hat', [-4.05, 29.3, -4.05], [4.05, 30.5, 4.05], 'rd'),
        Box('clasp_l', 'hat', [3.95, 29.0, -1.6], [4.6, 31.0, 1.6], 'bn', art={'east': (CLASP, P, '')}),
        Box('feather', 'hat', [0, 30.0, -10.6], [0, 37.0, -3.6], 'cl', rim=False, rot=[-42, 0, 0], pivot=[0, 30.2, -4.0],  # 12/02 Blockbench: 羽をもっと後ろへ反らす
            art={'east': ([ln for ln in FEATHER], P, ''), 'west': ([ln[::-1] for ln in FEATHER], P, '')}),
        # 背の袋: 袋・かぶせ・丸めた地図（横）・鍋（左下）・遠眼鏡の筒（右）
        Box('pack', 'pack', [-3.3, 11.0, -6.4], [3.3, 19.4, -1.8], 'lt',
            art={'north': (['LLLLLLL', 'lllllll', 'l.....l', '...y...', '.......', '.......', 'l.....l', '.......'], P, '')}),
        Box('pack_flap', 'pack', [-3.5, 16.6, -6.7], [3.5, 19.6, -1.8], 'hb'),
        Box('map_roll', 'pack', [-4.9, 19.4, -5.4], [4.9, 21.8, -3.0], 'mp',
            art={'north': (['.l......l.', '.l......l.'], P, ''), 'south': (['.l......l.', '.l......l.'], P, ''),
                 'up': (['.l......l.', '.l......l.'], P, ''),
                 'east': (MAP_END, P, ''), 'west': (MAP_END, P, '')}),
        Box('pot', 'pack', [1.0, 8.4, -7.2], [4.2, 11.2, -4.0], 'ir'),
        Box('pot_rim', 'pack', [0.8, 10.8, -7.4], [4.4, 11.4, -3.8], 'ir'),
        Box('pot_strap', 'pack', [2.2, 11.2, -6.0], [3.0, 12.4, -5.2], 'lt'),
        Box('glass_case', 'pack', [-5.0, 11.4, -5.0], [-3.2, 19.8, -3.2], 'lt'),
        Box('glass_cap', 'pack', [-5.2, 19.6, -5.2], [-3.0, 20.6, -3.0], 'br'),
        Box('glass_foot', 'pack', [-5.2, 11.0, -5.2], [-3.0, 11.8, -3.0], 'br'),
        Box('strap_l', 'body', [1.6, 13.0, 1.9], [2.6, 20.0, 2.25], 'lt'),
    ]
    by = {x.name: x for x in b}
    pairs = {'leg_l': ('leg_r', 'legR'), 'boot_l': ('boot_r', 'legR'), 'boot_cuff_l': ('boot_cuff_r', 'legR'),
             'flap_l': ('flap_r', 'legR'), 'skirt_back_l': ('skirt_back_r', 'legR'), 'sleeve_l': ('sleeve_r', 'armR'), 'cuff_l': ('cuff_r', 'armR'),
             'hand_l': ('hand_r', 'armR'), 'shoulder_l': ('shoulder_r', 'armR'), 'ear_l': ('ear_r', 'head'),
             'hair_side_l': ('hair_side_r', 'hair'), 'clasp_l': ('clasp_r', 'hat'), 'strap_l': ('strap_r', 'body')}
    for src, (nm, bone) in pairs.items():
        b.append(mirror(by[src], nm, bone))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(isana(), MATS, BONES, out / 'whale_chaser_F.geo.json', out / 'whale_chaser_F.png', 1,
              'geometry.whale_chaser_lowpoly', glow_png=out / 'whale_chaser_glow.png')
    print(r)
