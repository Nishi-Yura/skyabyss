# -*- coding: utf-8 -*-
"""巡礼のヨシロウ（npc_guest_camp_pilgrim）の箱の模型（12/02、手順 1 のラフ。組 npc05）。
  python -I tools/models/mob/npc_guest_camp_pilgrim_final.py <出力フォルダ>
鐘の野の野営にいる老人。祠を四十年巡り、膝が悪くてこの先へ行けない（dialogue guest_camp_pilgrim、cast_folk.py の案 a）。
形: 生成りの丸い頭巾と肩掛け / 胸まで届く白い長い髭と太い白眉 / 足もとまでの長衣（hem、二段に広がる）と帯の垂れ /
広い袖 / 左手を低く前へ出して真鍮の手鈴 / 背に屋根つきの木の笈（扉と真鍮の金具、上に巻いた茣蓙、両脇に小さな鈴）。
色: 頭巾と肩掛けは生成り / 長衣は灰茶 / 帯は焦げ茶 / 笈は古い木 / 鈴は真鍮（鐘の野の主題）。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box  # noqa: E402
from npc05_kit import pair, mat, grid, make, draw, rod_x  # noqa: E402

NAME = 'npc_guest_camp_pilgrim'

MATS = {
    'sk': mat('#5e3a26', '#cf9a70', 'plain', 0.2),
    'wh': mat('#8c8a86', '#f6f4f0', 'hair', 0.3),       # 白い髭と眉
    'hd': mat('#7a6e56', '#eee4cc', 'cloth'),           # 頭巾・肩掛け（生成り）
    'rb': mat('#2a2018', '#8c7656', 'cloth'),           # 長衣（灰茶）
    'tr': mat('#1e140c', '#7a5a38', 'cloth'),           # 帯
    'wd': mat('#2a1a0e', '#a07850', 'wood'),            # 笈の木
    'br': mat('#4a2e0c', '#f2d68a', 'metal', 0.3),      # 真鍮
    'st': mat('#5a4a22', '#d8c48a', 'cloth', 0.4),      # 茣蓙・草鞋
    'tb': mat('#8a8680', '#f4f2ee', 'cloth', 0.2),      # 足袋
}

P = {'s': '#c48c64', 'd': '#9a6a48', 'W': '#eeece8', 'w': '#c4c2bc', 'k': '#2a2018', 'n': '#a8744e', 'm': '#6a3a2a'}

FACE = grid([
    'ssssssssssssssss',
    'ssssssssssssssss',
    'sddddssssssdddds',
    'ssssssssssssssss',
    'sWWWWWssssWWWWWs',
    'swWWWssssssWWWws',
    'sssdkksssskkdsss',
    'sddssssssssssdds',
    'sssssssnnsssssss',
    'ssssssnnnnssssss',
    'sssWWWWWWWWWWsss',
    'ssWWWWmmmmWWWWss',
    'sWWWWWWWWWWWWWWs',
    'WWWWwWWWWWWwWWWW',
    'WWWWWWWWWWWWWWWW',
    'WWWWWWWWWWWWWWWW',
], 16, 16)

DP = {'d': '#4a3a24', 'D': '#2a1e12', 'b': '#e8c870', 'B': '#8a6420', 'g': '#c8b490'}


def door(x, y, w, h):
    """笈の前（背の外側）の扉 2 枚: 縁の暗い線と真ん中の合わせ、角の真鍮の金具"""
    c = (w - 1) / 2
    if x in (0, w - 1) or y in (0, h - 1) or abs(x - c) < 0.6:
        return 'D'
    if (y in (1, 2, h - 3, h - 2)) and (x in (1, 2, w - 3, w - 2)):
        return 'b'
    if y == h // 2 and abs(x - c) < 2.6:
        return 'B'
    return '.'


def head():
    b = [Box('head', 'head', [-4, 21.6, -4], [4, 29.6, 4], 'sk', art={'north': (FACE, P, '')})]
    # 胸まで届く長い髭（2 段で先が細い）
    b += [Box('beard', 'head', [-3.6, 18.4, -4.6], [3.6, 23.0, -2.6], 'wh'),
          Box('beard_tip', 'head', [-2.4, 16.2, -4.4], [2.4, 18.8, -2.8], 'wh')]
    # 丸い頭巾: 後ろ・両脇・上の殻と額の縁
    b += [Box('hood_back', 'head', [-4.7, 22.2, 3.6], [4.7, 30.4, 5.2], 'hd'),
          Box('hood_top', 'head', [-4.7, 29.4, -4.6], [4.7, 31.0, 5.2], 'hd'),
          Box('hood_rim', 'head', [-4.8, 29.0, -4.9], [4.8, 30.0, -4.1], 'hd'),
          Box('hood_crown', 'head', [-3.6, 30.8, -3.2], [3.6, 31.8, 4.2], 'hd')]
    b += pair(Box('hood_side_l', 'head', [3.9, 22.0, -3.4], [4.8, 29.6, 5.2], 'hd'))
    return b


def body():
    torso = Box('torso', 'body', [-4, 11.6, -2], [4, 21.6, 2], 'rb')
    draw(torso, 'north', lambda x, y, w, h: 'g' if abs(x - y * 0.45 - 4) < 0.8 and y < 12 else '.', DP)
    b = [torso,
         # 肩掛けと真鍮の留め金
         Box('mantle', 'body', [-6.9, 16.4, -2.7], [6.9, 22.0, 2.7], 'hd'),
         Box('mantle_neck', 'body', [-4.6, 21.6, -2.9], [4.6, 22.8, 2.9], 'hd'),
         Box('clasp', 'body', [-1.0, 20.0, -3.05], [1.0, 21.6, -2.65], 'br'),
         # 帯と前の垂れ
         Box('sash', 'body', [-4.25, 11.8, -2.3], [4.25, 13.4, 2.3], 'tr'),
         Box('sash_tail_a', 'hem', [-2.6, 6.8, -2.95], [-1.2, 12.0, -2.45], 'tr'),
         Box('sash_tail_b', 'hem', [-1.0, 7.8, -2.95], [0.4, 12.0, -2.45], 'tr'),
         ]
    # 足もとまでの長衣（hem）: 二段に広がる
    up = Box('robe_up', 'hem', [-4.5, 6.6, -2.6], [4.5, 12.0, 2.6], 'rb')
    lo = Box('robe_lo', 'hem', [-5.1, 1.4, -3.3], [5.1, 7.0, 3.3], 'rb')
    draw(lo, 'north', lambda x, y, w, h: 'g' if x == w // 2 + 2 else ('D' if y == h - 1 else '.'), DP)
    b += [up, lo]
    # 足: 足袋と草鞋
    b += pair(Box('shin_l', 'legL', [0.5, 1.0, -1.4], [3.3, 4.0, 1.4], 'tb'),
              Box('sandal_l', 'legL', [0.3, 0, -2.6], [3.5, 1.0, 1.6], 'st'),
              Box('thong_l', 'legL', [1.5, 0.9, -2.5], [2.3, 1.5, -1.4], 'tr'))
    # 背の笈: 箱・屋根・巻いた茣蓙・両脇の小さな鈴・肩の負い紐
    box = Box('oi', 'prop_back', [-4.6, 9.8, 2.6], [4.6, 23.8, 7.6], 'wd')
    draw(box, 'south', door, DP)
    b += [box,
          Box('oi_roof', 'prop_back', [-5.6, 23.6, 1.8], [5.6, 25.0, 8.6], 'wd'),
          Box('oi_roof_top', 'prop_back', [-4.6, 24.8, 2.6], [4.6, 25.8, 7.6], 'wd'),
          Box('oi_foot', 'prop_back', [-4.9, 9.2, 2.3], [4.9, 10.4, 7.9], 'wd'),
          Box('mat_roll', 'prop_back', [-6.0, 25.6, 3.4], [6.0, 28.4, 6.6], 'st'),
          Box('mat_tie', 'prop_back', [-2.8, 25.4, 3.2], [-2.0, 28.6, 6.8], 'tr')]
    b += pair(Box('mat_tie2_l', 'prop_back', [2.0, 25.4, 3.2], [2.8, 28.6, 6.8], 'tr'),
              Box('bell_l', 'prop_back', [4.6, 17.0, 4.4], [6.0, 18.6, 5.8], 'br'),
              Box('bell_cord_l', 'prop_back', [4.6, 18.4, 4.9], [5.2, 21.0, 5.3], 'tr'),
              Box('strap_l', 'body', [1.8, 13.6, -2.4], [3.0, 22.2, -2.05], 'tr'))
    return b


def arms():
    # 広い袖: 上の腕は太く、肘から先は袖口が下へ垂れる
    b = pair(Box('sleeve_l', 'armL', [3.9, 15.2, -1.9], [7.4, 21.6, 1.9], 'rb'))
    # 左は低く前へ出して手鈴を持つ（肘 (5.3,16,-0.6) → 手 (5.2,12.2,-4.4)）
    b += [rod_x('fore_l', 'foreL', (5.5, 16.6, -0.2), (5.4, 12.8, -4.0), 3.2, 3.2, 'rb'),
          Box('cuff_l', 'foreL', [3.6, 11.0, -5.2], [7.2, 14.4, -3.0], 'rb'),
          Box('hand_l', 'foreL', [4.2, 11.2, -5.6], [6.4, 13.0, -3.6], 'sk')]
    # 右は下ろして、袖口が手首の下まで垂れる
    b += [Box('fore_r', 'foreR', [-7.2, 11.6, -1.8], [-3.9, 16.2, 1.8], 'rb'),
          Box('cuff_r', 'foreR', [-7.5, 10.0, -2.1], [-3.6, 12.4, 2.1], 'rb'),
          Box('hand_r', 'foreR', [-6.6, 8.8, -1.1], [-4.4, 10.4, 1.1], 'sk')]
    # 手鈴: 木の柄・真鍮の鈴（裾が広がる 2 段）・舌
    b += [Box('bell_grip', 'prop_l', [4.7, 10.4, -5.0], [5.7, 12.0, -4.0], 'wd'),
          Box('bell_top', 'prop_l', [4.1, 8.6, -5.6], [6.3, 10.6, -3.4], 'br'),
          Box('bell_mouth', 'prop_l', [3.6, 6.8, -6.1], [6.8, 8.8, -2.9], 'br'),
          Box('bell_tongue', 'prop_l', [4.8, 6.0, -4.9], [5.6, 7.0, -4.1], 'wd')]
    return b


def model():
    return head() + body() + arms()


if __name__ == '__main__':
    make(NAME, model(), MATS, sys.argv[1])
