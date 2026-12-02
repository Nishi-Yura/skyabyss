# -*- coding: utf-8 -*-
"""取引所の番（npc_trade_keeper）の箱の模型（12/02、手順 1 のラフ。組 npc18）。
  python -I tools/models/mob/npc_trade_keeper_final.py <出力フォルダ>
都の東の大通りの取引所の受付の机の向こうに立つ番（doc 35 6.11）。旅人どうしの品を「出したときに預かる」口数の少ない中年の男。
形: 頭より細い背の高い平らな帽子（金の帯に預かり札を左右に 1 枚ずつ差す）/ 丸眼鏡と整えた口髭 / 膝までの青緑の長い上着、金の釦の 2 列 /
左手に提げた真鍮の天秤（受け口 prop_l）/ 右手に抱えた帳面（prop_r）/ 腰の右の後ろに鍵の束、左に預かり札の束。
色: 上着と帽子は深い青緑、縁・釦・天秤は古い金、襟巻きと札は生成り。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, dbl  # noqa: E402
from ash_kit import draw, rod_x  # noqa: E402
from npc_ember_kit import pivots, mir, pair, M, arm, legs, face_box, run  # noqa: E402

NAME = 'npc_trade_keeper'
PV = pivots(NAME)
MATS = {
    'sk': M('#8a5a3c', '#f6c8a0', 'plain', 0.2),
    'ct': M('#10262a', '#5a9490', 'cloth', 0.3),
    'cd': M('#0a1418', '#2c4a4c', 'cloth', 0.3),
    'ht': M('#0c1c20', '#467a76', 'cloth', 0.3),
    'pn': M('#16181c', '#4a4e56', 'cloth', 0.3),
    'bt': M('#140c08', '#5a3e2a', 'leather', 0.4),
    'lt': M('#20140c', '#7a5634', 'leather', 0.4),
    'gd': M('#5a3a12', '#ffe8a8', 'metal', 0.3),
    'cr': M('#8a7c62', '#fff6e0', 'cloth', 0.2),
    'bk': M('#2a0e0c', '#9a3a2c', 'leather', 0.4),
    'hr': M('#1c1a1a', '#6a6460', 'hair', 0.4),
}
P = {'h': '#3a3634', 'H': '#2e2a28', 's': '#eab48c', 'S': '#c48e68', 'G': '#e0b458', 'w': '#f4f0e6', 'e': '#1a2a2c',
     'b': '#2a2624', 'm': '#3a302a', 'l': '#9a5848', 'n': '#b07a58', 'C': '#d8ccb4', 'c': '#a89a80', 'R': '#9a3a2c',
     'g': '#a87c30', 'T': '#2a5250', 'D': '#16302e', 'k': '#4a3a22'}

FACE = [
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hhssssssssssssHh',
    'hsssssssssssssSh',
    'hsbbbbssssbbbbsh',
    'hssssssssssssssh',
    'hGGGGGssssGGGGGh',
    'sGwwwGGGGGGwwwGs',
    'sGweeGssssGeewGs',
    'sGGGGGsnnsGGGGGs',
    'ssssssnSSnssssss',
    'sssmmmmmmmmmmsss',
    'ssmmmmssssmmmmss',
    'sssssslllsssssss',
    'ssssssssssssssss',
    'SSSSSSSSSSSSSSSS',
]


def hair_side(x, y, w, h):
    # 横・後ろ: 撫でつけた暗い髪。後ろは襟足まで、横はもみあげの下まで
    return hair_to(10)(x, y, w, h)


def hair_to(lim):
    return lambda x, y, w, h: ('H' if y == lim - 1 or (x % 4 == 2 and y > 1) else 'h') if y < lim else '.'


def head_parts():
    hd = face_box(FACE, P)
    draw(hd, 'south', hair_to(13), P)
    # 横の耳と眼鏡のつる（両側）
    def side(x, y, w, h):
        if y == 7 and x < 7:
            return 'G'
        if 9 <= y <= 11 and 7 <= x <= 9:
            return 'S'
        return hair_side(x, y, w, h)
    draw(hd, 'east', lambda x, y, w, h: side(w - 1 - x, y, w, h), P)
    draw(hd, 'west', side, P)
    b = [hd]
    # 背の高い平らな帽子: 頭より細い胴・金の帯・張り出す平らな天板
    crown = Box('hat', 'head', [-3.6, 28.8, -3.6], [3.6, 33.6, 3.6], 'ht')
    band = Box('hat_band', 'head', [-3.75, 29.6, -3.75], [3.75, 30.8, 3.75], 'gd')
    top = Box('hat_top', 'head', [-4.0, 33.2, -4.0], [4.0, 34.2, 4.0], 'ht')
    # 帯の前の紋（両替の印: 秤の皿）を前と後ろに
    em = dbl(['.GG.', 'G..G', 'GGGG'])

    def emblem(x, y, w, h):
        x0, y0 = (w - 8) // 2, h - 9
        if 0 <= x - x0 < 8 and 0 <= y - y0 < 6:
            return em[y - y0][x - x0]
        return '.'
    draw(crown, 'north', emblem, P)
    draw(crown, 'south', emblem, P)
    b += [crown, band, top]
    # 帯に差した預かり札（左右）
    b += pair([Box('tag_l', 'head', [3.6, 30.0, -0.8], [4.1, 34.6, 1.0], 'cr')], ('tag_l',))
    tag = b[-2]
    draw(tag, 'east', lambda x, y, w, h: 'R' if y == 1 else ('c' if y in (3, 4, 6) and 0 < x < w - 1 else '.'), P)
    draw(tag, 'west', lambda x, y, w, h: 'R' if y == 1 else ('c' if y in (3, 4, 6) and 0 < x < w - 1 else '.'), P)
    b[-1] = mir(tag, 'tag_r')
    return b


def body():
    b = legs('pn', 'bt', 4.0)
    torso = Box('torso', 'body', [-4.35, 11.8, -2.2], [4.35, 21.8, 2.2], 'ct')

    def coat_front(x, y, w, h):
        cx = w / 2
        # 首元の生成りの襟巻き（三角）
        if y < 6 and abs(x - cx + 0.5) < 6 - y:
            return 'C' if abs(x - cx + 0.5) < 5 - y else 'c'
        # 前の合わせ（暗い線）と金の釦 2 列
        if abs(x - cx + 0.5) < 1:
            return 'D'
        if y >= 7 and (y - 7) % 4 == 0 and x in (int(cx) - 4, int(cx) + 3):
            return 'G'
        if y >= 7 and (y - 7) % 4 == 1 and x in (int(cx) - 4, int(cx) + 3):
            return 'g'
        # 胸の左右の縁取りの線
        if x in (1, w - 2):
            return 'T'
        return '.'
    draw(torso, 'north', coat_front, P)
    draw(torso, 'south', lambda x, y, w, h: 'D' if abs(x - w / 2 + 0.5) < 1 and y > h - 6 else ('T' if x in (1, w - 2) else '.'), P)
    b += [
        torso,
        Box('belt', 'body', [-4.5, 11.4, -2.45], [4.5, 12.8, 2.45], 'lt'),
        Box('buckle', 'body', [-1.0, 11.5, -2.7], [1.0, 12.7, -2.4], 'gd'),
        Box('back_skirt', 'hem', [-4.5, 4.4, 1.4], [4.5, 11.8, 2.6], 'ct'),
        Box('back_rim', 'hem', [-4.6, 4.0, 1.3], [4.6, 4.8, 2.7], 'gd'),
        # 腰の右の後ろ（帳面と手に当たらない所）: 鍵の束（輪と 3 本の鍵）
        Box('key_ring', 'body', [-5.0, 9.6, 0.6], [-4.4, 11.6, 2.4], 'gd'),
        Box('key_a', 'body', [-5.1, 7.4, 0.8], [-4.5, 9.8, 1.4], 'gd'),
        Box('key_b', 'body', [-5.1, 6.8, 1.7], [-4.5, 9.8, 2.3], 'gd'),
        Box('key_bit', 'body', [-5.1, 6.8, 2.3], [-4.5, 7.6, 2.8], 'gd'),
        # 腰の左: 紐で束ねた預かり札
        Box('tags_l', 'body', [4.4, 8.4, -1.4], [5.0, 11.6, 0.8], 'cr'),
        Box('tags_tie', 'body', [4.35, 10.4, -1.5], [5.05, 11.0, 0.9], 'bk'),
    ]
    # 長い上着の前の裾（金の縁）と脇
    fr = Box('front_l', 'hem', [0.3, 4.4, -2.75], [4.5, 11.8, -1.6], 'ct')
    rim = Box('frim_l', 'hem', [0.1, 4.4, -2.9], [0.8, 11.8, -1.5], 'gd')
    hrim = Box('fhem_l', 'hem', [0.1, 4.0, -2.9], [4.6, 4.8, -1.5], 'gd')
    sk = Box('skirt_l', 'hem', [3.9, 4.4, -2.6], [4.65, 11.8, 2.5], 'ct')
    draw(fr, 'north', lambda x, y, w, h: 'G' if (x, y) in ((w - 3, 2), (w - 3, 6)) else '.', P)
    b += pair([fr, rim, hrim, sk], ('front_l', 'frim_l', 'fhem_l', 'skirt_l'))
    # 腕: 左は天秤を前へ提げる、右は帳面を抱える。生成りの袖口
    b += arm(PV, 'L', 'ct', 'sk', cuff='cr')
    b += arm(PV, 'R', 'ct', 'sk', cuff='cr')
    # 背の腰の金の釦 2 つ（前の釦と対）
    bs = next(x for x in b if x.name == 'back_skirt')
    draw(bs, 'south', lambda x, y, w, h: 'D' if abs(x - w / 2 + 0.5) < 1 and y > 3 else ('G' if y == 1 and x in (w // 2 - 4, w // 2 + 3) else '.'), P)
    return b


def scale():
    """左手に提げた天秤（受け口 prop_l）"""
    ex, ey, ez = PV['foreL']
    hx, hy, hz = PV['prop_l']
    cx = (ex + hx) / 2 + 0.6
    hz += 0.1
    y = hy - 3.6
    b = [Box('sc_grip', 'prop_l', [cx - 0.35, y, hz - 0.35], [cx + 0.35, hy - 1.2, hz + 0.35], 'gd'),
         Box('sc_beam', 'prop_l', [cx - 4.4, y - 0.4, hz - 0.4], [cx + 4.4, y + 0.4, hz + 0.4], 'gd'),
         Box('sc_needle', 'prop_l', [cx - 0.3, y + 0.3, hz - 0.6], [cx + 0.3, y + 2.0, hz - 0.3], 'gd')]
    for k, ex_ in (('a', cx - 3.9), ('b', cx + 3.9)):
        b += [Box(f'sc_str_{k}', 'prop_l', [ex_ - 0.25, y - 3.4, hz - 0.25], [ex_ + 0.25, y - 0.3, hz + 0.25], 'gd'),
              Box(f'sc_pan_{k}', 'prop_l', [ex_ - 1.6, y - 4.2, hz - 1.6], [ex_ + 1.6, y - 3.4, hz + 1.6], 'gd'),
              Box(f'sc_cap_{k}', 'prop_l', [ex_ - 0.6, y - 0.7, hz - 0.6], [ex_ + 0.6, y + 0.7, hz + 0.6], 'gd')]
    # 片方の皿に載った品（小さな包み）
    b.append(Box('sc_parcel', 'prop_l', [cx + 2.9, y - 3.5, hz - 0.9], [cx + 4.9, y - 2.1, hz + 0.9], 'cr'))
    return b


def ledger():
    """右手に提げた帳面（受け口 prop_r）"""
    ex, ey, ez = PV['foreR']
    hx, hy, hz = PV['prop_r']
    cx = (ex + hx) / 2 - 0.6
    cov = Box('book', 'prop_r', [cx - 0.9, hy - 5.4, hz - 2.4], [cx + 0.9, hy - 0.6, hz + 2.2], 'bk')
    pages = Box('book_pg', 'prop_r', [cx - 0.75, hy - 5.2, hz - 2.6], [cx + 0.75, hy - 0.8, hz + 2.0], 'cr')
    clasp = Box('book_cl', 'prop_r', [cx - 1.0, hy - 3.4, hz - 0.4], [cx + 1.0, hy - 2.6, hz + 0.4], 'gd')
    for f in ('east', 'west'):
        draw(cov, f, lambda x, y, w, h: 'G' if x in (1, w - 2) or y in (1, h - 2) else '.', P)
    return [cov, pages, clasp]


def model():
    return head_parts() + body() + scale() + ledger()


if __name__ == '__main__':
    run(NAME, model(), MATS)
