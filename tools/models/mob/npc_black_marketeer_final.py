# -*- coding: utf-8 -*-
"""顔を隠した商人（npc_black_marketeer）の箱の模型（12/02、手順 1 のラフ。組 npc01）。
  python -I tools/models/mob/npc_black_marketeer_final.py <出力フォルダ>
都の裏通りの闇市の商人（doc 35。店 black_market）。名も顔も明かさない、目つきの鋭い痩せた男。
形: 頭より一回り大きい深い頭巾、額の上へ庇のように張り出し、背へ垂れる（同じ裏通りの墓守の鍔広帽と分ける）/ 鼻から下を覆う紫の面布 / 肩を覆う紫の短い外套と、膝まで垂れる背の外套 /
金の縁の長い黒い上着、手袋 / 左手に提げた金の口紐の銭袋 / 腰の左右に小袋。
色: 上着・頭巾は黒に近い紫がかった灰、外套と面布は渋い紫、縁・留め金・口紐は古い金、目は金色。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, build  # noqa: E402
from ash_kit import check  # noqa: E402
from npc01_kit import PPU, bones, mat, pair, mir, legs, arm_up, arm_down, arm_hold_low, head  # noqa: E402

NAME = 'npc_black_marketeer'
MATS = {
    'sk': mat((214, 166, 128), noise=0.2),
    'ct': mat((44, 42, 50), 'cloth', 0.3, lo=0.5, hi=1.5),
    'mn': mat((92, 56, 92), 'cloth', 0.3),
    'hd': mat((58, 50, 66), 'cloth', 0.3, lo=0.5, hi=1.45),
    'ht': mat((40, 34, 46), 'leather', 0.4, lo=0.5, hi=1.6),
    'mk': mat((80, 60, 90), 'cloth', 0.3),
    'gd': mat((196, 164, 90), 'metal', 0.3),
    'gv': mat((40, 32, 34), 'leather', 0.4, lo=0.5, hi=1.6),
    'pn': mat((34, 32, 38), 'cloth', 0.3, lo=0.5, hi=1.5),
    'bt': mat((30, 24, 26), 'leather', 0.4, lo=0.5, hi=1.7),
    'lt': mat((70, 50, 40), 'leather', 0.5),
}
P = {'x': '#1a161e', 'h': '#24202a', 's': '#c69a74', 'S': '#a87e5c', 'B': '#18141a', 'Y': '#f0c850', 'k': '#2a1a08',
     'd': '#8a6248', 'M': '#4a3654', 'G': '#d8b464', 'g': '#8c6e38'}

FACE = [
    'xxxxxxxxxxxxxxxx',
    'xxxxxxxxxxxxxxxx',
    'xxxxxxxxxxxxxxxx',
    'hhhhhhhhhhhhhhhh',
    'hhhhhSSSSSSSSShh',
    'SSBBBssssssBBBSS',
    'SsssBBssssBBsssS',
    'sYYYksssssskYYYs',
    'sddddssssssdddds',
    'MMMMMMMMMMMMMMMM',
    'MMMMMMMMMMMMMMMM',
    'MMMMMMMMMMMMMMMM',
    'MMMMMMMMMMMMMMMM',
    'MMMMMMMMMMMMMMMM',
    'MMMMMMMMMMMMMMMM',
    'MMMMMMMMMMMMMMMM',
]
MASK = [
    'GGGGGGGGGGGGGGGG',
    '................',
    '.......gg.......',
    '......gGGg......',
    '.......gg.......',
    '................',
    '................',
    'g.g.g.g.g.g.g.g.',
]


def body():
    tw = 4.0
    b = legs('pn', 'bt', 4.0, 'ct')
    b += [
        Box('torso', 'body', [-tw, 11.8, -2.1], [tw, 21.6, 2.1], 'ct'),
        Box('belt', 'body', [-4.2, 11.4, -2.4], [4.2, 12.8, 2.4], 'lt'),
        Box('buckle', 'body', [-0.9, 11.5, -2.65], [0.9, 12.7, -2.35], 'gd'),
        # 肩を覆う紫の短い外套（前）と留め金
        Box('mantle_f', 'body', [-4.3, 15.4, -2.7], [4.3, 22.0, -1.6], 'mn'),
        Box('mantle_rim', 'body', [-4.4, 14.8, -2.8], [4.4, 15.6, -1.5], 'gd'),
        Box('clasp', 'body', [-1.0, 19.6, -3.1], [1.0, 21.4, -2.6], 'gd'),
        Box('cowl', 'body', [-4.5, 20.4, -3.0], [4.5, 22.6, 3.2], 'hd'),
        # 背の外套（上は胴、下は裾の骨）
        Box('cape_up', 'body', [-4.6, 11.4, 2.0], [4.6, 22.0, 3.2], 'mn'),
        Box('cape_lo', 'hem', [-4.6, 3.6, 2.1], [4.6, 11.8, 3.3], 'mn'),
        Box('cape_rim', 'hem', [-4.7, 3.0, 2.0], [4.7, 4.0, 3.4], 'gd'),
    ]
    b += pair(
        # 長い上着の前の裾（金の縁）と脇
        Box('front_l', 'hem', [0.4, 3.0, -2.7], [4.4, 12.0, -1.9], 'ct'),
        Box('frim_l', 'hem', [0.2, 3.0, -2.85], [0.9, 12.0, -1.8], 'gd'),
        Box('skirt_l', 'hem', [3.7, 3.0, -2.5], [4.5, 12.0, 2.3], 'ct'),
        Box('pouch_l', 'body', [2.0, 9.6, -3.2], [3.8, 12.0, -2.2], 'lt'),
        # 肩の外套（腕の骨に載せる）
        Box('cape_arm_l', 'armL', [3.8, 16.0, -2.5], [7.6, 22.3, 2.5], 'mn'),
        Box('cape_armrim_l', 'armL', [3.7, 15.4, -2.6], [7.7, 16.2, 2.6], 'gd'),
        arm_up(tw, 'ct', 2.8),
    )
    b += arm_hold_low(tw + 1.4, 'ct', 'gv', 'gv')
    b += [mir(x) for x in arm_down(tw, 'ct', 2.8, 'gv', 'gv')]
    # 左手に提げた銭袋（受け口 prop_l）: 紫の袋・金の口紐・覗く金貨
    bag = Box('bag', 'prop_l', [4.0, 7.2, -6.6], [6.8, 10.2, -3.8], 'mn')
    b += [bag,
          Box('bag_neck', 'prop_l', [4.6, 10.0, -5.8], [6.2, 11.4, -4.6], 'mn'),
          Box('bag_tie', 'prop_l', [4.4, 10.2, -6.0], [6.4, 10.8, -4.4], 'gd'),
          Box('coin', 'prop_l', [4.8, 11.0, -6.3], [6.0, 12.2, -6.0], 'gd')]
    bag.art['north'] = (['......', '..GG..', '.GggG.', '.GggG.', '..GG..', '......'], P, '')
    bag.art['south'] = bag.art['north']
    # 背の外套の金の刺繍（前の留め金と対）
    cl = next(x for x in b if x.name == 'cape_lo')
    w = 18
    sig = ['.' * 7 + 'GGGG' + '.' * 7, '.' * 6 + 'G' + 'gg' + 'G' + '.' * 8, '.' * 7 + 'GGGG' + '.' * 7]
    sig[1] = '.' * 6 + 'GggggG' + '.' * 6
    cl.art['south'] = (['.' * w] * 6 + sig + ['.' * w] * (16 - 9), P, '')
    return b


def head_parts():
    b = [head('sk', FACE, P)]
    mask = Box('mask', 'head', [-4.0, 21.5, -4.3], [4.0, 25.5, -3.9], 'mk')
    mask.art['north'] = (MASK + [], P, '')
    b += [
        mask,
        # 深い頭巾: 頭より一回り大きい殻・額の上の庇・丸い頂・背へ垂れる端
        Box('hood_top', 'head', [-4.9, 28.2, -5.0], [4.9, 30.8, 5.0], 'hd'),
        Box('hood_crest', 'head', [-3.6, 30.6, -4.2], [3.6, 31.8, 4.0], 'hd'),
        Box('hood_lip', 'head', [-4.9, 27.4, -6.4], [4.9, 29.2, -4.6], 'hd'),
        Box('hood_liprim', 'head', [-5.0, 27.2, -6.6], [5.0, 27.8, -5.6], 'gd'),
        Box('hood_back', 'hairB', [-4.9, 21.6, 4.0], [4.9, 28.4, 5.2], 'hd'),
        Box('hood_tail', 'hairB', [-3.4, 17.6, 4.4], [3.4, 22.0, 5.4], 'hd'),
        Box('hood_tail2', 'hairB', [-2.0, 15.4, 4.6], [2.0, 17.8, 5.3], 'hd'),
    ]
    b += pair(
        Box('hood_side_l', 'head', [3.95, 21.6, -5.6], [4.95, 28.4, 4.9], 'hd'),
        Box('hood_rim_l', 'head', [3.85, 21.6, -5.8], [5.05, 27.6, -5.2], 'mn'),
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
