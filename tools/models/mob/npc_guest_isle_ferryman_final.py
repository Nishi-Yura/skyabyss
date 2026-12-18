# -*- coding: utf-8 -*-
"""霜の渡し守（npc_guest_isle_ferryman）の箱の模型（12/02、手順 1 のラフ。組 npc08）。
  python -I tools/models/mob/npc_guest_isle_ferryman_final.py <出力フォルダ>
霜の小島への二つめの渡しの両岸に立つ、寒さに慣れた大柄な船頭（doc 40。台詞は「霜の小島のこと」: 昔は氷で陸とつながっていた）。前は -Z。肩の骨が広い（5.4）。
形: 耳当てを垂らした毛皮の帽子（前の毛皮は折り返し、後ろの垂れは hairB）/ 霜の付いた四角い鉄灰の髭・赤い鼻と頬 /
厚い綿入れの外套（横の縫い目）に毛皮の大きな襟・前立て・裾の帯 / 太い革帯 / 毛皮の長靴と指なしの手袋 /
背に横向きに丸めた縞の毛布を 2 本の帯で / 右手に先が鉤と穂の鳶口（氷を割り舟を寄せる。渡し守 3 人のうち鉤はこの人だけ）。
色: 海豹の焦げ茶の外套（裾の上に赤と生成りの菱の織りの帯）/ 狼の灰の毛皮 / 鉄灰の髭に白い霜 / 冷たい鉄。赤い外套 + 白い毛皮は聖ニコラスに見えるので避けた。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, seg  # noqa: E402
from ferry_kit import pivots, pair, mat, fill, grid, forearm, save  # noqa: E402

NAME = 'npc_guest_isle_ferryman'
PV = pivots(NAME)

MATS = {
    'sk': mat('#5a3426', '#e0a888', noise=0.3),
    'ct': mat('#20140c', '#8e6440', 'cloth', 0.3),
    'fu': mat('#3e3a36', '#c4bcae', 'hair', 0.4),
    'bd': mat('#2e2c2a', '#8e8a84', 'hair', 0.4),
    'lt': mat('#1a120c', '#6a4c34', 'leather', 0.6),
    'ir': mat('#1e2228', '#b4c0cc', 'metal', 0.4),
    'bl': mat('#1e2834', '#6e8296', 'cloth', 0.3),
    'mt': mat('#262c34', '#7a8898', 'cloth', 0.3),
    'pn': mat('#1c1c22', '#55555f', 'cloth', 0.3),
    'wd': mat('#2a1c12', '#8a6a4a', 'wood', 0.4),
}

P = {
    's': '#c88a6a', 'G': '#77736c', 'g': '#4a4744', 'e': '#1a1210', 'r': '#d46a5a', 'R': '#b8443a', 'n': '#a06048',
    'W': '#f8fbff', 'B': '#cfe4f0', 'q': '#170d07', 'T': '#a8302a', 'U': '#e8e2d4', 'f': '#8a867e', 'k': '#2a1c12', 'Q': '#c8d0d8',
}

FACE = [
    'ssssssssssssssss',
    'ssssssssssssssss',
    'ssssssssssssssss',
    'ssssssssssssssss',
    'ssGGGGGssGGGGGss',
    'sssseesssseessss',
    'ssrrsssRRsssrrss',
    'ssrssRRRRRRssrss',
    'ssGGGGGGGGGGGGss',
    'sGGGGGggggGGGGGs',
    'GGGGGGGGGGGGGGGG',
    'GgGGGgGGGGgGGGgG',
    'GGGgGGGGgGGGgGGG',
    'GgGGGGgGGGGgGGGG',
    'GGGgGGGGGgGGGgGG',
    'GGGGGGGGGGGGGGGG',
]


def head():
    hd = Box('head', 'head', [-4, 21.6, -4], [4, 29.6, 4], 'sk')
    fill(hd, 'north', FACE, P)
    b = [hd]
    # 毛皮の帽子: 丸い冠・革の天辺・前の折り返し・両脇の耳当て（ひも）・後ろの垂れ（hairB）
    b += [Box('hat_crown', 'head', [-4.6, 27.8, -4.6], [4.6, 31.2, 4.6], 'fu'),
          Box('hat_top', 'head', [-3.6, 31.0, -3.6], [3.6, 32.4, 3.6], 'lt'),
          Box('hat_front', 'head', [-4.8, 27.6, -5.4], [4.8, 30.8, -4.3], 'fu'),
          Box('hat_back', 'hairB', [-4.5, 23.4, 3.9], [4.5, 28.6, 5.0], 'fu')]
    b += pair(Box('flap_l', 'head', [3.95, 22.2, -2.6], [5.0, 28.4, 3.0], 'fu'))
    b += pair(Box('flap_tie_l', 'head', [4.2, 19.8, -0.4], [4.8, 22.4, 0.2], 'lt'))
    # 霜の付いた四角い髭（下の縁に氷の粒）
    beard = Box('beard', 'head', [-3.6, 19.0, -4.6], [3.6, 24.4, -3.6], 'bd')

    def frost(x, y):
        # 霜: 下の縁に点々と白い粒、ところどころ下へ垂れる
        if y == 10:
            return 'W' if x % 4 == 1 else '.'
        if y == 9 and x % 2 == 1:
            return 'B'
        if y in (5, 7) and (x * 5 + y) % 7 == 0:
            return 'B'
        return 'g' if (x * 3 + y // 2) % 5 == 0 else '.'
    fill(beard, 'north', grid(14, 11, frost), P)
    b.append(beard)
    return b


def body():
    b = []
    # 綿入れの外套: 横の縫い目、背は菱の刺し子
    torso = Box('torso', 'body', [-5.0, 11.6, -2.9], [5.0, 21.6, 2.7], 'ct')
    quilt = lambda x, y: 'q' if y % 4 == 3 else '.'
    fill(torso, 'north', grid(20, 20, quilt), P)
    fill(torso, 'south', grid(20, 20, lambda x, y: 'q' if (x + y) % 6 == 0 or (x - y) % 6 == 0 else '.'), P)
    fill(torso, 'east', grid(11, 20, quilt), P)
    fill(torso, 'west', grid(11, 20, quilt), P)
    b.append(torso)
    # 毛皮の前立て（木の留め具）と大きな襟
    plack = Box('placket', 'body', [-1.1, 11.6, -3.3], [1.1, 20.6, -2.7], 'fu')
    fill(plack, 'north', grid(4, 18, lambda x, y: 'k' if (y % 6 in (2, 3) and x in (1, 2)) else '.'), P)
    b.append(plack)
    collar = Box('collar', 'body', [-5.5, 20.0, -3.5], [5.5, 23.2, 3.3], 'fu')
    tuft = lambda w: grid(w, 6, lambda x, y: 'f' if (y >= 4 and (x + y) % 3 == 0) else '.')
    fill(collar, 'north', tuft(22), P)
    fill(collar, 'south', tuft(22), P)
    b.append(collar)
    # 太い革帯と鉄の留め金（前と後ろ）
    b.append(Box('belt', 'body', [-5.2, 12.4, -3.15], [5.2, 14.4, 2.95], 'lt'))
    b.append(Box('buckle', 'body', [-1.4, 12.1, -3.6], [1.4, 14.7, -3.0], 'ir'))
    b.append(Box('buckle_b', 'body', [-1.4, 12.1, 2.8], [1.4, 14.7, 3.4], 'ir'))
    # 外套の裾（hem で揺れる）と毛皮の帯
    skirt = Box('skirt', 'hem', [-5.2, 6.6, -3.1], [5.2, 12.4, 2.9], 'ct')
    def band(split):
        # 裾の上の織りの帯（赤と生成りの段の菱）
        def f(x, y):
            if y >= 8:
                d = abs((x % 6) - 2.5)
                return 'T' if (y - 8) in (0, 3) else ('U' if d < (y - 8) * 1.2 - 0.5 else 'T')
            if split and x in (9, 10, 11):
                return 'q'
            return 'q' if y % 4 == 3 else '.'
        return f
    fill(skirt, 'north', grid(21, 12, band(True)), P)
    fill(skirt, 'south', grid(21, 12, band(False)), P)
    fill(skirt, 'east', grid(12, 12, band(False)), P)
    fill(skirt, 'west', grid(12, 12, band(False)), P)
    b.append(skirt)
    b.append(Box('skirt_fur', 'hem', [-5.45, 5.6, -3.35], [5.45, 7.4, 3.15], 'fu'))
    # 脚: ズボン・革の長靴・毛皮の折り返し
    b += pair(Box('leg_l', 'legL', [0.2, 5.0, -2.0], [3.8, 12.0, 2.0], 'pn'))
    b += pair(Box('boot_l', 'legL', [-0.1, 0.0, -3.1], [4.1, 4.6, 2.3], 'lt'))
    b += pair(Box('boot_fur_l', 'legL', [-0.3, 4.0, -2.6], [4.3, 5.8, 2.5], 'fu'))
    # 膨らんだ袖・前腕・毛皮の袖口・指なしの手袋
    for side, sgn in (('l', 1), ('r', -1)):
        arm = 'armL' if sgn > 0 else 'armR'
        fore = 'foreL' if sgn > 0 else 'foreR'
        prop = PV['prop_l'] if sgn > 0 else PV['prop_r']
        x0, x1 = sorted((sgn * 4.8, sgn * 8.6))
        b.append(Box(f'sleeve_{side}', arm, [x0, 15.0, -2.7], [x1, 21.9, 2.7], 'ct'))
        b.append(forearm(f'fore_{side}', fore, PV[fore], prop, 3.2, 'ct', over=1.4))
        px, py, pz = prop
        b.append(Box(f'cuff_{side}', fore, [px - 1.9, py - 0.2, pz - 1.6], [px + 1.9, py + 2.2, pz + 1.9], 'fu'))
        b.append(Box(f'mitt_{side}', fore, [px - 1.5, py - 1.6, pz - 1.5], [px + 1.5, py + 1.2, pz + 1.5], 'mt'))
    # 背の丸めた縞の毛布（端に渦）と 2 本の帯
    roll = Box('bedroll', 'prop_back', [-6.0, 18.0, 2.7], [6.0, 21.4, 6.1], 'bl')
    stripes = lambda x, y: 'U' if x % 8 in (1, 2) else ('T' if x % 8 == 5 else '.')
    for f, h in (('north', 7), ('south', 7), ('up', 7), ('down', 7)):
        fill(roll, f, grid(24, h, stripes), P)
    swirl = ['..ffff..', '.f....f.', 'f..ff..f', 'f.f..f.f', 'f.f.ff.f', '.f.f...f', '..f..ff.']
    fill(roll, 'east', [ln[:7] for ln in swirl], P)
    fill(roll, 'west', [ln[:7][::-1] for ln in swirl], P)
    b.append(roll)
    b += pair(Box('roll_strap_l', 'prop_back', [2.4, 17.6, 2.6], [3.4, 21.8, 6.4], 'lt'))
    # 右手の鳶口: 少し外へ傾け、上に鉄の穂と前へ曲がる鉤
    px, py, pz = PV['prop_r']
    dx = -0.2
    at = lambda y, ox=0.0, oz=0.0: [px + dx * (y - py) + ox, y, pz + oz]
    b.append(seg('hook_shaft', 'prop_r', at(0.8), at(30.2), 1.2, 1.2, 'wd'))
    b.append(seg('hook_band', 'prop_r', at(28.4), at(30.6), 1.7, 1.7, 'ir'))
    b.append(seg('hook_spike', 'prop_r', at(30.2), at(34.6), 0.9, 0.9, 'ir'))
    b.append(seg('hook_arm', 'prop_r', at(29.6), at(31.4, -2.8), 1.0, 1.0, 'ir'))
    b.append(seg('hook_curl', 'prop_r', at(31.6, -2.6), at(28.6, -3.6), 0.9, 0.9, 'ir'))
    return b


def model():
    return head() + body()


if __name__ == '__main__':
    print(save(NAME, model(), MATS, sys.argv[1]))
