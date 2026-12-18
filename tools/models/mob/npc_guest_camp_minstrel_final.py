# -*- coding: utf-8 -*-
"""楽師のシオネ（npc_guest_camp_minstrel）の箱の模型（12/02、手順 1 のラフ。組 npc05）。
  python -I tools/models/mob/npc_guest_camp_minstrel_final.py <出力フォルダ>
潮の浜の野営にいる若い女の歌い手。舟が返って楽の箱をなくしたので、手は空いている（dialogue guest_camp_minstrel、cast_folk.py の案 a）。
形: 頭を包む青緑の布（後ろで結び、端が背へ垂れる）/ 腰まで届く紺の長い髪（hairB で揺れる）/ 赤い襟巻きの端が胸に垂れる /
大きくふくらんだ生成りの袖 / 胸の紐の編み上げ / 二段に広がる長い裾（hem）と金の縁 / 背の負い紐は空（楽の箱をなくした）。
色: 布と胴は青緑 / 髪は紺 / 襟巻きと腰帯は珊瑚の赤 / 袖は生成り / 縁は金。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, seg  # noqa: E402
from npc05_kit import pair, mat, grid, make, draw  # noqa: E402

NAME = 'npc_guest_camp_minstrel'

MATS = {
    'sk': mat('#7a5446', '#f2d2bc', 'plain', 0.2),
    'hr': mat('#0e1220', '#3a4a6e', 'hair'),            # 紺の髪
    'kc': mat('#123a40', '#5aa6a8', 'cloth'),           # 頭の布・胴（青緑）
    'sk2': mat('#0e2c32', '#3e868c', 'cloth'),          # 裾（少し暗い青緑）
    'sc': mat('#4a120e', '#e0705a', 'cloth'),           # 襟巻き・腰帯（珊瑚の赤）
    'cr': mat('#857a62', '#f6f0e0', 'cloth'),           # 袖（生成り）
    'gd': mat('#5a3a0c', '#f4d47c', 'metal', 0.3),      # 金の縁
    'bt': mat('#1c120c', '#7a5236', 'leather', 0.6),    # 靴
    'lt': mat('#24160e', '#8a5c3a', 'leather', 0.6),    # 負い紐
}

P = {'s': '#ecc4a8', 'd': '#c8987c', 'h': '#1e2640', 'H': '#34446a', 'b': '#1a1e30', 'W': '#fbf6ee', 'k': '#1c4c54',
     'K': '#5ab0b4', 'l': '#141420', 'p': '#e89a8a', 'm': '#b44c48', 'n': '#d4a88c'}

FACE = grid([
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hHhhhhhhhhhhhhHh',
    'hhhhssshhhhhhhhh',
    'hhssssssssssshhh',
    'hsbbbssssssbbbsh',
    'hssssssssssssssh',
    'hslllsssssslllsh',
    'hsWKksssssskKWsh',
    'hsWkksssssskkWsh',
    'hssssssssssssssh',
    'hpppssnnssssppph',
    'hssssssssssssssh',
    'hsssssmmmmsssssh',
    'hssssssssssssssh',
    'hhsssssssssssshh',
], 16, 16)

BP = {'g': '#f4d47c', 'G': '#a87a24', 'c': '#f6f0e0', 'r': '#e0705a'}


def bodice(x, y, w, h):
    """胸の編み上げ: 真ん中に生成りの合わせと金の紐の X、上の縁は生成りの襟ぐり"""
    c = (w - 1) / 2
    if y < 2:
        return 'c'
    if abs(x - c) < 1.5 and y < 14:
        return 'g' if (y % 4 in (1, 2) and abs(x - c) < 1) else 'c'
    if abs(x - c) < 3 and y < 14 and (x + y) % 4 == 0:
        return 'G'
    return '.'


def head():
    b = [Box('head', 'head', [-4, 21.6, -4], [4, 29.6, 4], 'sk', art={'north': (FACE, P, '')})]
    # 頭を包む布: 頭頂・額の帯・後ろの結び目
    cap = Box('kerchief', 'head', [-4.45, 27.4, -4.45], [4.45, 30.4, 4.45], 'kc')
    band = Box('kerchief_band', 'head', [-4.6, 27.0, -4.6], [4.6, 28.0, 3.0], 'kc')
    draw(band, 'north', lambda x, y, w, h: 'g' if y == 0 else '.', BP)
    b += [cap, band, Box('kerchief_top', 'head', [-3.7, 30.0, -3.7], [3.7, 30.9, 3.9], 'kc'),
          Box('knot', 'hairB', [-1.4, 26.4, 4.2], [1.4, 28.6, 5.6], 'kc')]
    # 結び目から背へ垂れる布の端 2 本（hairB で揺れる）
    b += [Box('tail_a', 'hairB', [-1.6, 20.8, 4.9], [-0.2, 26.8, 5.5], 'kc', rot=[0, 0, -8], pivot=[-0.9, 26.8, 5.2]),
          Box('tail_b', 'hairB', [0.3, 21.8, 5.0], [1.7, 26.8, 5.6], 'kc', rot=[0, 0, 10], pivot=[1.0, 26.8, 5.3])]
    # 腰までの長い髪（hairB）と、耳の前に垂れる房
    # 頭の後ろから背へ沿って下り、毛先は細くなる
    b += [Box('hair_long', 'hairB', [-4.2, 21.4, 3.7], [4.2, 27.8, 4.9], 'hr'),
          Box('hair_low', 'hairB', [-4.0, 15.4, 2.3], [4.0, 22.0, 4.1], 'hr'),
          Box('hair_tip', 'hairB', [-3.0, 13.2, 2.2], [3.0, 15.8, 3.6], 'hr')]
    b += pair(Box('lock_l', 'head', [3.7, 19.4, -3.6], [4.6, 27.4, -1.2], 'hr'),
              Box('hair_side_l', 'head', [3.9, 21.6, -1.2], [4.45, 27.4, 4.2], 'hr'),
              Box('shell_l', 'head', [4.3, 27.2, -2.4], [5.0, 28.6, -0.8], 'gd'))
    return b


def body():
    torso = Box('torso', 'body', [-3.8, 11.6, -2], [3.8, 21.4, 2], 'kc')
    draw(torso, 'north', bodice, BP)
    b = [torso,
         # 珊瑚の襟巻きと、胸に垂れる端 2 本
         Box('scarf', 'body', [-3.6, 20.2, -2.6], [3.6, 22.3, 2.6], 'sc'),
         Box('scarf_end_a', 'body', [0.8, 15.6, -2.9], [2.2, 20.6, -2.3], 'sc', rot=[0, 0, 6], pivot=[1.5, 20.6, -2.6]),
         Box('scarf_end_b', 'body', [2.0, 16.6, -3.0], [3.2, 20.6, -2.4], 'sc', rot=[0, 0, -8], pivot=[2.6, 20.6, -2.7]),
         # 腰帯と後ろの結びの垂れ
         Box('sash', 'body', [-4.0, 11.8, -2.3], [4.0, 13.4, 2.3], 'sc'),
         Box('sash_bow', 'body', [-1.6, 11.6, 2.2], [1.6, 13.8, 3.2], 'sc'),
         # 空の負い紐（楽の箱をなくした）: 前と後ろを斜めに渡る
         seg('strap_f', 'body', (-4.0, 20.4, -2.2), (3.6, 13.6, -2.2), 0.8, 0.4, 'lt'),
         seg('strap_b', 'body', (-4.0, 20.4, 2.2), (3.6, 13.6, 2.2), 0.8, 0.4, 'lt'),
         Box('strap_ring', 'body', [2.8, 13.0, 2.0], [4.2, 14.4, 2.8], 'gd'),
         ]
    # 二段に広がる長い裾（hem）
    up = Box('skirt_up', 'hem', [-4.4, 7.4, -2.6], [4.4, 12.0, 2.6], 'kc')
    lo = Box('skirt_lo', 'hem', [-5.3, 2.4, -3.4], [5.3, 7.8, 3.4], 'sk2')
    rim = Box('skirt_rim', 'hem', [-5.4, 2.2, -3.5], [5.4, 3.0, 3.5], 'gd')
    for f in ('north', 'south', 'east', 'west'):
        draw(lo, f, lambda x, y, w, h: 'g' if y == 1 and x % 4 < 2 else '.', BP)
    b += [up, lo, rim]
    # 脚（裾の下に靴だけ見える）
    b += pair(Box('leg_l', 'legL', [0.4, 2.0, -1.6], [3.4, 9.0, 1.6], 'sk2'),
              Box('boot_l', 'legL', [0.2, 0, -2.3], [3.6, 2.6, 1.8], 'bt'))
    return b


def arms():
    # 大きくふくらんだ生成りの袖、肘から先は青緑の細い袖と金の縁
    b = pair(Box('puff_l', 'armL', [3.6, 16.8, -2.1], [7.6, 21.8, 2.1], 'cr'),
             Box('sleeve_l', 'armL', [4.2, 14.8, -1.4], [7.0, 17.2, 1.4], 'cr'))
    b += pair(Box('fore_l', 'foreL', [4.3, 11.6, -1.3], [6.9, 16.0, 1.3], 'kc'),
              Box('cuff_l', 'foreL', [4.2, 11.2, -1.4], [7.0, 12.0, 1.4], 'gd'),
              Box('hand_l', 'foreL', [4.5, 9.4, -1.1], [6.7, 11.4, 1.1], 'sk'))
    return b


def model():
    return head() + body() + arms()


if __name__ == '__main__':
    make(NAME, model(), MATS, sys.argv[1])
