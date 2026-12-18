# -*- coding: utf-8 -*-
"""地図描きのセキ（npc_guest_camp_mapmaker）の箱の模型（12/02、手順 1 のラフ。組 npc05）。
  python -I tools/models/mob/npc_guest_camp_mapmaker_final.py <出力フォルダ>
灰の荒野の野営にいる痩せた地図描き。地図の白いところが落ち着かない男（dialogue guest_camp_mapmaker、tools/rough/lowpoly/npc2/cast_folk.py の案 a）。
形: 鍔の広い平らな帽子 / 肩を覆う短い肩掛けと真鍮の留め金 / 膝までの長い外套（前が割れる）/ 背に斜めの革の地図筒（前を斜めの負い紐が横切る）/
左手は前へ曲げて巻いた地図 3 本を抱え、右手に羽根ペン。顔は細い目・まっすぐな眉・無精髭・目の下の疲れ。
色: 外套は灰をかぶった枯れ草色 / 肩掛けと帽子は炭の灰 / 地図は生成り、紐だけ赤 / 革は焦げ茶 / 差し色は真鍮。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, seg  # noqa: E402
from npc05_kit import pair, mat, grid, make, rod_x, draw  # noqa: E402

NAME = 'npc_guest_camp_mapmaker'

MATS = {
    'sk': mat('#6e4a34', '#d8a984', 'plain', 0.2),
    'hr': mat('#1e1814', '#5a4a3e', 'hair'),
    'ct': mat('#3e3826', '#a89a72', 'cloth'),          # 外套（灰をかぶった枯れ草色）
    'mn': mat('#24221f', '#6e6a62', 'cloth'),          # 肩掛け・帽子（炭の灰）
    'sh': mat('#7a7262', '#ece4d0', 'cloth'),          # 襯衣
    'pn': mat('#231e18', '#5e5242', 'cloth'),          # 脚衣
    'bt': mat('#140f0b', '#4e3b2c', 'leather', 0.6),   # 長靴
    'lt': mat('#24160e', '#8a5c3a', 'leather', 0.6),   # 革（筒・帯・袋）
    'br': mat('#4a2e0c', '#f2d68a', 'metal', 0.3),     # 真鍮
    'pp': mat('#8a7e64', '#f6efdc', 'plain', 0.2),     # 地図の紙
    'rd': mat('#4a0e0a', '#d24a34', 'cloth', 0.2),     # 紐の赤
    'qu': mat('#6a6a6a', '#fbfbfb', 'plain', 0.2),     # 羽根
}

P = {'s': '#cc9670', 'd': '#9c6a4c', 'h': '#3a2f28', 'b': '#2a221c', 'W': '#efe9dc', 'k': '#2a2420',
     'n': '#8a5a40', 'm': '#5a2e24', 't': '#7a6050'}

FACE = grid([
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hhhhhshhhhhshhhh',
    'hssssssssssssssh',
    'ssssssssssssssss',
    'sbbbbbssssbbbbbs',
    'ssWkkdssssdkkWss',
    'ssddssssssssddss',
    'sssssssddsssssss',
    'sssssssssdssssss',
    'ssssssnnnnssssss',
    'ssssssssssssssss',
    'sstssmmmmmmsstss',
    'stttssssssssttts',
    'stttttttttttttts',
    'ssttttttttttttss',
], 16, 16)

CP = {'S': '#e6dcc4', 'e': '#3a3424', 'B': '#e0b860', 'L': '#6a5e40'}


def coat_front(x, y, w, h):
    """外套の前: 胸に V の襯衣、合わせの縫い目、真鍮のボタン 3 つ"""
    c = (w - 1) / 2
    half = 4.5 - y * 0.55
    if y < 8 and abs(x - c) < half:
        return 'S'
    if y < 9 and abs(abs(x - c) - half) < 1:
        return 'e'
    if y >= 8 and abs(x - c) < 1:
        return 'B' if y in (10, 11, 15, 16) else 'e'
    return '.'


def head():
    b = [Box('head', 'head', [-4, 21.6, -4], [4, 29.6, 4], 'sk', art={'north': (FACE, P, '')})]
    b += [Box('hair_back', 'hairB', [-4.3, 22.8, 3.6], [4.3, 28.6, 4.5], 'hr')]
    b += pair(Box('hair_side_l', 'head', [3.8, 24.6, -1.2], [4.35, 28.6, 4.3], 'hr'),
              Box('ear_l', 'head', [3.9, 24.6, -0.6], [4.6, 26.4, 0.8], 'sk'))
    # 鍔の広い平らな帽子（前を少し下げる）
    b += [
        Box('brim', 'head', [-7.2, 28.3, -7.4], [7.2, 29.1, 7.0], 'mn', rot=[-5, 0, 0], pivot=[0, 28.7, 0]),
        Box('crown', 'head', [-4.4, 28.9, -4.4], [4.4, 32.0, 4.4], 'mn'),
        Box('crown_top', 'head', [-3.6, 31.8, -3.6], [3.6, 32.8, 3.6], 'mn'),
        Box('band', 'head', [-4.5, 29.0, -4.5], [4.5, 30.0, 4.5], 'lt'),
    ]
    return b


def body():
    torso = Box('torso', 'body', [-4, 11.6, -2], [4, 21.6, 2], 'ct')
    draw(torso, 'north', coat_front, CP)
    b = [torso,
         Box('collar', 'body', [-3.4, 20.6, -2.4], [3.4, 22.4, 2.4], 'ct'),
         Box('belt', 'body', [-4.2, 12.4, -2.25], [4.2, 13.6, 2.25], 'lt'),
         Box('buckle', 'body', [-0.9, 12.3, -2.5], [0.9, 13.7, -2.2], 'br'),
         # 肩を覆う短い肩掛けと留め金
         Box('mantle', 'body', [-7.3, 18.0, -2.6], [7.3, 21.9, 2.6], 'mn'),
         Box('mantle_top', 'body', [-5.0, 21.6, -2.6], [5.0, 22.6, 2.6], 'mn'),
         Box('clasp', 'body', [-1.0, 20.2, -2.95], [1.0, 22.0, -2.55], 'br'),
         # 前を斜めに横切る地図筒の負い紐と、背の地図筒
         seg('strap_f', 'body', (4.6, 18.2, -2.15), (-4.0, 11.8, -2.15), 0.9, 0.5, 'lt'),
         Box('pouch_r', 'body', [-4.6, 10.6, -2.6], [-2.4, 13.4, -0.4], 'lt'),
         Box('pouch_rim_r', 'body', [-4.7, 12.6, -2.7], [-2.3, 13.5, -0.3], 'lt'),
         ]
    # 背の地図筒（右の腰から左の肩の上へ）と口の真鍮
    b += [seg('tube', 'prop_back', (-4.6, 8.6, 3.9), (4.0, 25.6, 3.9), 3.0, 3.0, 'lt'),
          seg('tube_cap', 'prop_back', (2.75, 22.9, 3.9), (4.2, 25.8, 3.9), 3.4, 3.4, 'br'),
          seg('tube_foot', 'prop_back', (-4.8, 8.2, 3.9), (-4.0, 9.8, 3.9), 3.4, 3.4, 'br'),
          Box('roll_out', 'prop_back', [3.6, 25.0, 3.0], [5.0, 27.4, 4.8], 'pp', rot=[0, 0, -27], pivot=[4.2, 25.6, 3.9])]
    # 外套の裾（hem）: 後ろ・両脇・前の 2 枚（真ん中が割れて脚が見える）
    back = Box('coat_back', 'hem', [-4.3, 5.0, 1.3], [4.3, 11.9, 2.4], 'ct')
    side = Box('coat_side_l', 'hem', [3.4, 5.4, -2.4], [4.4, 11.9, 2.4], 'ct')
    front = Box('coat_front_l', 'hem', [1.0, 5.6, -2.5], [4.4, 11.9, -1.5], 'ct')
    draw(front, 'north', lambda x, y, w, h: 'e' if x == 0 else ('L' if y == h - 1 else '.'), CP)
    b += [back] + pair(side, front)
    # 脚と長靴（折り返し）
    b += pair(Box('leg_l', 'legL', [0.05, 3.6, -1.9], [3.8, 11.8, 1.9], 'pn'),
              Box('boot_l', 'legL', [-0.15, 0, -2.4], [4.0, 4.4, 2.1], 'bt'),
              Box('boot_cuff_l', 'legL', [-0.3, 4.0, -2.2], [4.15, 5.2, 2.2], 'bt'))
    return b


def arms():
    # 上の腕（袖）は左右とも下へ。左の前腕は前へ曲げて地図を抱え、右の前腕は下ろして羽根ペン
    sl = Box('sleeve_l', 'armL', [4.0, 15.0, -1.6], [7.0, 21.6, 1.6], 'ct')
    b = pair(sl)
    b += [rod_x('fore_l', 'foreL', (4.9, 16.3, 0.4), (4.9, 15.0, -5.4), 2.7, 2.7, 'ct'),
          Box('cuff_l', 'foreL', [3.4, 13.4, -6.2], [6.4, 16.4, -4.9], 'mn'),
          Box('hand_l', 'foreL', [2.6, 13.6, -7.4], [5.4, 15.8, -5.9], 'sk')]
    b += [Box('fore_r', 'foreR', [-6.9, 11.4, -1.4], [-4.1, 16.2, 1.4], 'ct'),
          Box('cuff_r', 'foreR', [-7.0, 11.0, -1.5], [-4.0, 12.4, 1.5], 'mn'),
          Box('hand_r', 'foreR', [-6.6, 9.4, -1.2], [-4.4, 11.2, 1.2], 'sk')]
    # 右手の羽根ペン（軸と羽根の板）
    b += [rod_x('quill', 'prop_r', (-5.5, 9.8, -1.6), (-5.5, 14.6, -4.0), 0.5, 0.5, 'lt'),
          rod_x('vane', 'prop_r', (-5.5, 12.0, -2.7), (-5.5, 15.6, -4.5), 0.3, 1.4, 'qu')]
    # 左手の巻いた地図 3 本（胸の前に横に抱える）。端の面に渦を描く
    end = (['.pppp.', 'pPPPPp', 'pPeePp', 'pPeePp', 'pPPPPp', '.pppp.'],
           {'p': '#c8bc9c', 'P': '#efe6cc', 'e': '#8a7e64'}, '')
    rolls = [Box('roll1', 'prop_l', [-2.6, 15.6, -8.6], [6.4, 18.6, -5.6], 'pp'),
             Box('roll2', 'prop_l', [-1.6, 13.4, -8.4], [5.6, 16.0, -5.8], 'pp'),
             Box('roll3', 'prop_l', [-3.0, 13.0, -6.0], [3.8, 15.8, -3.2], 'pp')]
    for r in rolls:
        for f in ('east', 'west'):
            lines = [''.join(end[0][int(yy * 6 / len(range(int(round((r.to[1] - r.frm[1]) * 2)))))]
                             [int(xx * 6 / int(round((r.to[2] - r.frm[2]) * 2)))]
                             for xx in range(int(round((r.to[2] - r.frm[2]) * 2))))
                     for yy in range(int(round((r.to[1] - r.frm[1]) * 2)))]
            r.art[f] = (lines, end[1], '')
    b += rolls + [Box('tie1', 'prop_l', [1.2, 15.5, -8.7], [2.0, 18.7, -5.5], 'rd')]
    return b


def model():
    return head() + body() + arms()


if __name__ == '__main__':
    make(NAME, model(), MATS, sys.argv[1])
