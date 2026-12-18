# -*- coding: utf-8 -*-
"""薬師（npc_apothecary）の箱の模型（12/02、手順 1 のラフ。組 npc01）。
  python -I tools/models/mob/npc_apothecary_final.py <出力フォルダ>
都の東の大通りの南「薬師の店」の年配の薬師（doc 35。苔の軟膏・癒しの薬・毒消し…）。痩せて背の高い、穏やかな老女。
形: 頭を包む緑の頭巾（後ろへ三角の端が垂れ、うなじで結ぶ）/ 丸い眼鏡 / 足首まである緑の長い上着、膝下までの生成りの前掛け /
胸を斜めに渡る革帯に小瓶 4 本 / 腰の後ろ左右に干した薬草の束 / 左手に提げた丸い薬瓶。
色: 上着は深い薬草の緑、前掛けは生成り、縁と帯は濃い緑と革、肌は白め、髪は灰。光る所は左手の薬瓶の中身（淡い緑）1 つ。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, build  # noqa: E402
from ash_kit import check, rod_x, rod_z  # noqa: E402
from npc01_kit import PPU, bones, mat, pair, mir, legs, arm_up, arm_down, arm_hold_low, head  # noqa: E402

NAME = 'npc_apothecary'
MATS = {
    'sk': mat((232, 192, 160), noise=0.2, bias=-0.6),
    'hr': mat((150, 146, 138), 'hair'),
    'ct': mat((62, 88, 70), 'cloth', 0.3),
    'ap': mat((206, 204, 178), 'cloth', 0.3, lo=0.55, hi=1.2),
    'tr': mat((120, 74, 50), 'leather', 0.4),
    'hd': mat((150, 176, 120), 'cloth', 0.3),
    'lt': mat((112, 80, 52), 'leather', 0.5),
    'pn': mat((60, 66, 56), 'cloth', 0.3),
    'bt': mat((56, 46, 38), 'leather', 0.5),
    'wd': mat((140, 100, 60), 'wood', 0.3),
    'gs': mat((150, 190, 200), 'plain', 0.2),
    'ga': mat((190, 120, 60), 'plain', 0.2),
    'hb': mat((96, 120, 60), 'hair', 0.5),
    'fl': {'ramp': ['#2a6a4a', '#358060', '#409874', '#4cb08a', '#5cc8a0', '#76dcb6', '#9aecca', '#c6f8e2'], 'pat': 'plain', 'noise': 0.2, 'glow': True},
}
P = {'h': '#96928a', 's': '#e8c0a0', 'b': '#b4b0a8', 'g': '#c8b070', 'W': '#f4f0e8', 'k': '#202820', 'i': '#5a785a',
     'w': '#c89c80', 'd': '#cca084', 'm': '#9a5a50', 'G': '#d8ece8', 'l': '#c6f8e2', 'L': '#6cd4aa', 'p': '#ece4c8', 'q': '#7a5a3a'}

FACE = [
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hhhsssssssssshhh',
    'hssbbbssssbbbssh',
    'sgggggssssgggggs',
    'sgWkigsggsgikWgs',
    'sgggggssssgggggs',
    'swsssssddsssssws',
    'ssssssdssdssssss',
    'sswssssssssswsss',
    'ssssssmmmmssssss',
    'sssssssddsssssss',
    'ssssssssssssssss',
]


def body():
    tw = 4.0
    b = legs('pn', 'bt', 3.4)
    b += [
        Box('torso', 'body', [-tw, 11.8, -2.1], [tw, 21.6, 2.1], 'ct'),
        Box('collar', 'body', [-3.4, 20.4, -2.5], [3.4, 22.3, 2.5], 'tr'),
        Box('belt', 'body', [-4.2, 11.6, -2.4], [4.2, 12.8, 2.4], 'tr'),
        # 前掛け: 胸当てと、膝下までの垂れ
        Box('bib', 'body', [-2.8, 12.6, -2.5], [2.8, 19.6, -2.0], 'ap'),
        Box('apron', 'hem', [-3.1, 3.4, -2.95], [3.1, 12.2, -2.45], 'ap'),
        Box('back_panel', 'hem', [-4.3, 1.8, 1.9], [4.3, 12.2, 2.7], 'ct'),
        Box('hem_back', 'hem', [-4.9, 1.2, 1.7], [4.9, 2.4, 3.0], 'tr'),
        # 胸を斜めに渡る革帯（前と後ろ）
        rod_z('sash_f', 'body', (3.4, 21.0, -2.35), (-3.4, 12.4, -2.35), 1.2, 0.5, 'lt'),
        rod_z('sash_b', 'body', (3.4, 21.0, 2.35), (-3.4, 12.4, 2.35), 1.2, 0.5, 'lt'),
    ]
    # 帯の小瓶 4 本（青・琥珀を交互）と栓
    for k in range(4):
        t = 0.18 + 0.2 * k
        x, y = 3.4 - 6.8 * t, 21.0 - 8.6 * t
        b.append(Box(f'vial{k}', 'body', [x - 0.6, y - 1.2, -3.2], [x + 0.6, y + 0.8, -2.4], 'gs' if k % 2 == 0 else 'ga'))
        b.append(Box(f'cork{k}', 'body', [x - 0.4, y + 0.7, -3.1], [x + 0.4, y + 1.3, -2.5], 'wd'))
    b += pair(
        # 足首まで届く長い上着の脇と前の裾（hem）
        Box('skirt_l', 'hem', [3.7, 1.8, -2.5], [4.5, 12.2, 2.5], 'ct'),
        Box('front_l', 'hem', [1.2, 1.8, -2.7], [4.4, 12.2, -1.9], 'ct'),
        Box('hemrim_l', 'hem', [1.1, 1.2, -3.0], [4.9, 2.4, -1.7], 'tr'),
        Box('hemside_l', 'hem', [3.6, 1.2, -2.8], [4.9, 2.4, 2.9], 'tr'),
        # 腰の後ろの薬草の束と結び
        Box('herb_l', 'body', [1.0, 7.6, 2.7], [3.0, 12.0, 3.9], 'hb'),
        Box('herbtie_l', 'body', [0.8, 11.0, 2.6], [3.2, 12.0, 4.0], 'lt'),
        Box('pocket_l', 'hem', [0.8, 7.0, -3.15], [2.8, 9.0, -2.9], 'ap'),
        arm_up(tw, 'ct', 2.8),
    )
    b += arm_hold_low(tw + 1.4, 'ct', 'sk', 'tr')
    rarm = arm_down(tw, 'ct', 2.8, 'sk', 'tr')
    b += [mir(x) for x in rarm]
    # 左手に提げた丸い薬瓶（受け口 prop_l）
    flask = Box('flask', 'prop_l', [3.9, 6.0, -6.7], [6.9, 9.6, -3.7], 'fl')
    fa = ['GGGGGG', 'GllllG', 'GLLLLG', 'GLLLLG', 'GLLLLG', 'GLLLLG', 'GGGGGG']
    for f in ('north', 'south', 'east', 'west'):
        flask.art[f] = (fa, P, 'lL')
    lab = Box('label', 'prop_l', [4.6, 7.0, -6.85], [6.2, 8.4, -6.6], 'ap')
    b += [flask, lab,
          Box('fneck', 'prop_l', [4.8, 9.4, -5.8], [6.0, 11.0, -4.6], 'gs'),
          Box('fcork', 'prop_l', [4.9, 10.8, -5.7], [5.9, 11.8, -4.7], 'wd')]
    return b


def head_parts():
    b = [head('sk', FACE, P)]
    b += [
        Box('kerch', 'head', [-4.4, 27.4, -4.4], [4.4, 30.1, 4.4], 'hd'),
        Box('kerch_crown', 'head', [-3.6, 29.9, -3.2], [3.6, 30.9, 3.8], 'hd'),
        Box('kerch_rim', 'head', [-4.5, 27.2, -4.55], [4.5, 28.0, -4.1], 'tr'),
        Box('kerch_back', 'hairB', [-4.4, 23.0, 3.9], [4.4, 28.0, 4.55], 'hd'),
        Box('knot', 'hairB', [-1.2, 23.0, 4.3], [1.2, 24.8, 5.5], 'hd'),
        rod_x('kpoint0', 'hairB', (0, 23.4, 4.7), (0, 20.2, 5.5), 3.0, 0.6, 'hd'),
        rod_x('kpoint1', 'hairB', (0, 20.6, 5.4), (0, 18.6, 5.9), 1.6, 0.6, 'hd'),
    ]
    b += pair(
        Box('kside_l', 'head', [3.95, 24.0, -1.8], [4.5, 27.6, 4.4], 'hd'),
        Box('hlock_l', 'head', [3.9, 23.6, -3.6], [4.3, 27.4, -1.7], 'hr'),
        Box('knotend_l', 'hairB', [1.0, 23.2, 4.6], [2.6, 24.2, 5.2], 'hd', rot=[0, 0, -30], pivot=[1.0, 23.8, 4.9]),
        Box('temple_l', 'head', [3.95, 26.2, -4.1], [4.35, 26.6, -0.6], 'ga'),
    )
    return b


def model():
    return body() + head_parts()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    boxes = model()
    check(boxes, MATS)
    r = build(boxes, MATS, bones(NAME), out / f'{NAME}_F.geo.json', out / f'{NAME}_F.png', PPU,
              f'geometry.{NAME}_lowpoly', glow_png=out / f'{NAME}_glow.png')
    print(r)
