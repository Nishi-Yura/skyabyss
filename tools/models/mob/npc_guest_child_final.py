# -*- coding: utf-8 -*-
"""雷を怖がる子（npc_guest_child）の箱の模型（12/02、手順 1 のラフ。組 npc05）。
  python -I tools/models/mob/npc_guest_child_final.py <出力フォルダ>
三章（雷の土地）で、使われていない寝台に隠れていた女の子。「あの子も連れてきてあげればよかった」（dialogue guest_child、cast.py の guest_child）。
形: 大きな丸い頭（幅 10。骨は大人のままなので背は変えず、頭・細い肩と胴・大きな目で子どもに見せる）/ 揃えた前髪と肩までの横髪 /
寝台から持ってきた継ぎはぎの毛布を肩にかける / ふくらんだ袖・生成りの前掛け・赤い蝶結び / 短い裾から細い脚 / 左手を前へ曲げて布の人形を抱える。
色: 服はくすんだ藍 / 前掛けと襟は生成り / 毛布は黄土・紺・赤の継ぎはぎ / 髪は栗色 / 人形は生成りに毛糸の髪。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box  # noqa: E402
from npc05_kit import pair, mat, grid, make, draw, rod_x  # noqa: E402

NAME = 'npc_guest_child'

MATS = {
    'sk': mat('#8a6050', '#fadcc6', 'plain', 0.2),
    'hr': mat('#1e100a', '#7a4426', 'hair'),            # 濃い栗色の髪
    'dr': mat('#1e2436', '#76849e', 'cloth'),           # 服（くすんだ藍）
    'ap': mat('#7e7462', '#f4eee0', 'cloth'),           # 前掛け・襟・袖
    'rd': mat('#4a100c', '#d85a48', 'cloth', 0.2),      # 蝶結び
    'bl': mat('#4a3410', '#d8a850', 'cloth'),           # 毛布の地（黄土）
    'st': mat('#5a5048', '#ece4da', 'cloth', 0.2),      # 長靴下
    'bt': mat('#1c120c', '#6a4430', 'leather', 0.6),    # 靴
    'dl': mat('#7a6e5a', '#f0e6d0', 'cloth', 0.2),      # 人形の布
    'yn': mat('#3a1408', '#c45a30', 'hair', 0.2),       # 人形の毛糸の髪
}

P = {'s': '#f4cfb6', 'h': '#5a3018', 'b': '#4a2c18', 'k': '#2a1a14', 'W': '#ffffff', 'K': '#7a5038',
     'p': '#f0a092', 'n': '#e0ae94', 'm': '#8a3a34'}

FACE = grid([
    'hhhhhhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhhhhhh',
    'hhhsshhhhsshhhhsshhh',
    'hhsssssssssssssssshh',
    'hsssssbbssssbbsssssh',
    'hsbbbssssssssssbbbsh',
    'hssssssssssssssssssh',
    'hsskkksssssssskkkssh',
    'hssWkKssssssssKkWssh',
    'hssskksssssssskksssh',
    'hpppssssssssssssppph',
    'hssssssssnnssssssssh',
    'hssssssssssssssssssh',
    'hssssssssmmssssssssh',
    'hssssssssmmssssssssh',
    'hssssssssssssssssssh',
    'hhsssssssssssssssshh',
    'hhsssssssssssssssshh',
], 20, 20)

BP = {'o': '#d8a850', 'O': '#8a6424', 'n': '#2e3c6a', 'N': '#56689c', 'r': '#b4483a', 'R': '#e0786a',
      'x': '#2a1a10', 'c': '#f4eee0', 'C': '#b8ae98'}


def patch(x, y, w, h):
    """毛布の継ぎはぎ: 4×4 の布を 3 色で並べ、継ぎ目に暗い縫い目"""
    if x % 5 == 4 or y % 5 == 4:
        return 'x'
    k = (x // 5 * 7 + y // 5 * 3) % 3
    return ('o', 'n', 'r')[k] if (x + y) % 3 else ('O', 'N', 'R')[k]


def apron(x, y, w, h):
    if x in (0, w - 1):
        return 'C'
    return 'c'


def head():
    b = [Box('head', 'head', [-5, 21.0, -5], [5, 31.0, 5], 'sk', art={'north': (FACE, P, '')})]
    b += [Box('hair_top', 'head', [-5.3, 29.2, -5.3], [5.3, 31.3, 5.3], 'hr'),
          Box('hair_crown', 'head', [-4.3, 31.1, -4.3], [4.3, 31.9, 4.6], 'hr'),
          Box('hair_back', 'hairB', [-5.3, 22.2, 4.6], [5.3, 30.4, 5.6], 'hr'),
          Box('fringe', 'head', [-5.3, 28.6, -5.4], [5.3, 29.4, -4.9], 'hr')]
    # 肩まで届く横髪（左右）と小さな耳
    b += pair(Box('lock_l', 'head', [4.7, 20.4, -4.4], [6.4, 29.4, 0.6], 'hr', rot=[0, 0, 8], pivot=[5.2, 29.4, -1.9]),
              Box('hair_side_l', 'head', [4.75, 22.6, 0.4], [5.4, 29.4, 5.3], 'hr'))
    return b


def body():
    torso = Box('torso', 'body', [-3.4, 11.6, -1.8], [3.4, 21.2, 1.8], 'dr')
    pin = Box('apron_bib', 'body', [-2.4, 12.4, -2.1], [2.4, 18.6, -1.8], 'ap')
    draw(pin, 'north', apron, BP)
    b = [torso, pin,
         Box('collar', 'body', [-3.0, 20.0, -2.2], [3.0, 21.4, 2.2], 'ap'),
         Box('bow', 'body', [-1.6, 19.0, -2.6], [1.6, 20.4, -2.1], 'rd'),
         Box('bow_knot', 'body', [-0.5, 18.8, -2.8], [0.5, 20.6, -2.4], 'rd'),
         Box('waist', 'body', [-3.6, 11.8, -2.0], [3.6, 12.8, 2.0], 'rd')]
    # 肩にかけた継ぎはぎの毛布: 背を腰まで覆い、肩の上で前へ折れる
    blk = Box('blanket', 'body', [-4.4, 11.2, 1.9], [4.4, 21.8, 3.0], 'bl')
    draw(blk, 'south', patch, BP)
    top = Box('blanket_top', 'body', [-4.4, 20.6, -2.4], [4.4, 21.8, 3.0], 'bl')
    draw(top, 'up', patch, BP)
    b += [blk, top]
    flap = Box('blanket_flap_l', 'body', [2.4, 13.6, -2.6], [4.4, 21.0, -1.7], 'bl')
    draw(flap, 'north', patch, BP)
    b += pair(flap)
    # 短い裾（hem）と前掛け
    skirt = Box('skirt', 'hem', [-4.0, 6.6, -2.4], [4.0, 12.0, 2.4], 'dr')
    flare = Box('skirt_lo', 'hem', [-4.6, 5.4, -2.9], [4.6, 7.4, 2.9], 'dr')
    apr = Box('apron', 'hem', [-2.6, 5.8, -3.1], [2.6, 12.0, -2.4], 'ap')
    draw(apr, 'north', apron, BP)
    b += [skirt, flare, apr]
    # 細い脚: 長靴下と丸い靴
    b += pair(Box('leg_l', 'legL', [0.45, 2.0, -1.3], [3.15, 11.8, 1.3], 'st'),
              Box('shoe_l', 'legL', [0.25, 0, -2.2], [3.35, 2.2, 1.5], 'bt'))
    return b


def arms():
    # ふくらんだ袖と細い腕。左は前へ曲げて人形を抱え、右は下ろす
    b = pair(Box('puff_l', 'armL', [3.2, 17.4, -1.9], [6.4, 21.4, 1.9], 'ap'),
             Box('arm_l', 'armL', [3.7, 15.2, -1.1], [5.9, 17.8, 1.1], 'dr'))
    b += [rod_x('fore_l', 'foreL', (4.6, 16.2, 0.2), (4.6, 15.0, -5.0), 2.2, 2.2, 'dr'),
          Box('hand_l', 'foreL', [3.0, 14.0, -6.4], [5.4, 15.8, -4.8], 'sk')]
    b += [Box('fore_r', 'foreR', [-5.9, 11.8, -1.1], [-3.7, 15.6, 1.1], 'dr'),
          Box('hand_r', 'foreR', [-5.8, 10.0, -1.0], [-3.8, 12.0, 1.0], 'sk')]
    # 布の人形（毛糸の髪・ボタンの目・赤い服）を胸の前に抱える
    dface = ['yyyyyy', 'yddddy', 'ykddky', 'yddddy', 'ydmmdy', 'yddddy']
    dp = {'y': '#c45a30', 'd': '#f0e6d0', 'k': '#2a1a14', 'm': '#b4483a'}
    dhead = Box('doll_head', 'prop_l', [1.4, 15.4, -8.0], [4.4, 18.4, -5.4], 'dl', art={'north': (dface, dp, '')})
    b += [dhead,
          Box('doll_hair', 'prop_l', [1.2, 17.8, -7.6], [4.6, 18.8, -5.0], 'yn'),
          Box('doll_body', 'prop_l', [1.7, 12.6, -7.6], [4.1, 15.6, -5.6], 'rd'),
          Box('doll_arm_a', 'prop_l', [0.9, 13.6, -7.2], [1.8, 15.4, -6.2], 'dl'),
          Box('doll_arm_b', 'prop_l', [4.0, 13.6, -7.2], [4.9, 15.4, -6.2], 'dl'),
          Box('doll_leg_a', 'prop_l', [1.9, 11.4, -7.3], [2.8, 12.8, -6.1], 'dl'),
          Box('doll_leg_b', 'prop_l', [3.0, 11.4, -7.3], [3.9, 12.8, -6.1], 'dl')]
    return b


def model():
    return head() + body() + arms()


if __name__ == '__main__':
    make(NAME, model(), MATS, sys.argv[1])
