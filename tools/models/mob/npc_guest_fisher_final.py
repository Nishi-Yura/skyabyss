# -*- coding: utf-8 -*-
"""浜を捨てた漁師（npc_guest_fisher）の箱の模型（12/02、手順 1 のラフ。組 npc07）。
  python -I tools/models/mob/npc_guest_fisher_final.py <出力フォルダ>
東の浜の漁師。潮殻が寄った晩に網を捨てて都へ逃げてきた口下手な男（町の頼み ch2_net）。前は -Z。骨は今の geo のまま。
形: 後ろへ垂れる鍔の油合羽の帽子（サウスウェスター）/ 胸から脛までの油合羽の前掛け / 袖をまくった紺の編み物 /
背に破れた網を詰めた袋と浮き（コルク）/ 右手に前へ突き出した竿と垂れた糸と浮き / 太い髭 / 長い防水の長靴。
色: 帽子と前掛けは黄土の油合羽 / 編み物は暗い青緑 / 網は麻の茶 / 浮きは朱。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box  # noqa: E402
from ash_kit import draw, rod_x  # noqa: E402
from npc07_kit import pair, mat, face, write  # noqa: E402

MATS = {
    'oi': mat('#4a3608', '#f0cc5c', 'plain', 0.3),      # 油合羽
    'sw': mat('#14222a', '#5a7a86', 'cloth', 0.3),      # 編み物
    'pn': mat('#1a1e22', '#5c646c', 'cloth', 0.3),
    'bt': mat('#0c1010', '#3e4a46', 'leather', 0.5),    # 長靴
    'sk': mat('#6a3e26', '#e0aa80', 'plain', 0.2),
    'hr': mat('#20160e', '#7a5a3c', 'hair', 0.3),
    'rp': mat('#3a2a16', '#b89a68', 'cloth', 0.4),      # 網と縄
    'fl': mat('#6a1a0c', '#f08a5a', 'plain', 0.3),      # 浮き
    'wd': mat('#2a1a0c', '#a07a4c', 'wood', 0.4),
    'ln': mat('#8a8a84', '#f0f0e8', 'plain', 0),
}

P = {'s': '#cc9670', 'd': '#9a6440', 'h': '#5a4028', 'H': '#3a2818', 'w': '#f0ece0', 'e': '#2a3a44',
     'n': '#ac744e', 'r': '#c47a5a', 'm': '#2a160c', 'b': '#2e2014'}

FACE = [
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hhsshhhsshhhsshh',
    'ssssssssssssssss',
    'sbbbbsssssssbbbb',
    'ssssssssssssssss',
    'ssweessssssseews',
    'sddddssssssdddds',
    'sssssssnnsssssss',
    'srrssssnnssssrrs',
    'shHHHHHHHHHHHHhs',
    'shHHHHmmmmHHHHhs',
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
]
FACE[4] = 'sbbbbssssssbbbbs'


def net_fn(x, y, w, h):
    """網の菱形の目（縄の色の暗い線）"""
    return 'k' if (x + y) % 6 == 0 or (x - y) % 6 == 0 else '.'


def rib_fn(x, y, w, h):
    """編み物の縦の畝"""
    return 'k' if x % 3 == 2 else '.'


NP = {'k': '#241a0c'}
RP = {'k': '#0e181e'}


def model():
    head = Box('head', 'head', [-4, 21.6, -4], [4, 29.6, 4], 'sk')
    head.art['north'] = face(FACE, P)
    b = [
        head,
        # 髭（顎の下まで）と耳の前の髭
        Box('beard', 'head', [-4.2, 21.0, -4.6], [4.2, 23.6, -3.6], 'hr'),
        Box('burn_l', 'head', [3.6, 21.4, -4.3], [4.35, 26.2, -0.6], 'hr'),
        Box('hair_l', 'head', [3.7, 24.0, -0.8], [4.3, 28.6, 4.3], 'hr'),
        Box('hair_back', 'hairB', [-4.3, 23.4, 3.6], [4.3, 28.6, 4.4], 'hr'),
        Box('ear_l', 'head', [4.0, 24.6, -0.6], [4.6, 26.2, 0.8], 'sk'),
        # 油合羽の帽子: 丸い山・まわりの鍔・後ろへ垂れる長い鍔
        Box('hat', 'head', [-4.5, 28.4, -4.5], [4.5, 30.8, 4.5], 'oi'),
        Box('hat_top', 'head', [-3.6, 30.6, -3.6], [3.6, 31.6, 3.6], 'oi'),
        Box('brim', 'head', [-5.6, 28.0, -5.6], [5.6, 28.8, 4.6], 'oi'),
        Box('brim_back', 'head', [-5.6, 27.9, 4.2], [5.6, 28.7, 9.0], 'oi', rot=[-40, 0, 0], pivot=[0, 28.3, 4.4]),
        Box('hat_band', 'head', [-4.6, 28.8, -4.6], [4.6, 29.6, 4.6], 'rp'),
        # 胴: 編み物・巻いた襟・油合羽の胸当てと肩の吊り紐・縄の帯
        Box('torso', 'body', [-4.4, 11.8, -2.2], [4.4, 21.6, 2.2], 'sw'),
        Box('collar', 'body', [-3.4, 20.6, -2.7], [3.4, 22.4, 2.7], 'sw'),
        Box('bib', 'body', [-3.4, 12.8, -2.75], [3.4, 19.6, -2.15], 'oi'),
        Box('strap_l', 'body', [1.6, 19.2, -2.75], [2.8, 21.8, 2.6], 'oi'),
        Box('belt', 'body', [-4.6, 12.0, -2.6], [4.6, 13.2, 2.6], 'rp'),
        # 前掛け（hem で揺れる）
        Box('apron', 'hem', [-3.6, 3.6, -2.95], [3.6, 12.6, -2.25], 'oi'),
        # 腕: まくった袖・袖口の巻き・素肌の前腕と手
        Box('sleeve_l', 'armL', [4.4, 16.4, -1.6], [7.6, 21.6, 1.6], 'sw'),
        Box('cuff_l', 'armL', [4.25, 15.2, -1.75], [7.75, 16.8, 1.75], 'sw'),
        Box('fore_l', 'foreL', [4.6, 10.3, -1.4], [7.4, 15.6, 1.4], 'sk'),
        # 脚: ズボンと長い長靴（上の折り返し）
        Box('leg_l', 'legL', [0, 6.5, -2], [3.9, 11.8, 2], 'pn'),
        Box('boot_l', 'legL', [-0.2, 0, -2.4], [4.1, 7.4, 2.3], 'bt'),
        Box('bootcuff_l', 'legL', [-0.35, 6.4, -2.55], [4.25, 7.8, 2.45], 'bt'),
        Box('toe_l', 'legL', [-0.1, 0, -3.0], [4.0, 1.8, -2.2], 'bt'),
    ]
    by = {x.name: x for x in b}
    draw(by['torso'], 'north', rib_fn, RP)
    draw(by['torso'], 'south', rib_fn, RP)
    # 前掛けの縁の縫い目
    draw(by['apron'], 'north', lambda x, y, w, h: 'k' if x in (1, w - 2) and y % 2 == 0 else '.', {'k': '#6a4c10'})
    b = pair(b)
    # 背の網袋（破れた網を詰めた袋）と口の結び、浮き（脇に左右 2 つずつ・背に 2 つ）
    sack = Box('sack', 'prop_back', [-3.6, 10.6, 2.1], [3.4, 20.8, 5.8], 'rp')
    sack2 = Box('sack_lo', 'prop_back', [-3.0, 8.6, 2.3], [2.8, 11.0, 5.2], 'rp')
    for s in (sack, sack2):
        for f in ('north', 'south', 'east', 'west'):
            draw(s, f, net_fn, NP)
    b += pair([sack, sack2,
          Box('sack_tie', 'prop_back', [-1.6, 20.4, 2.6], [1.6, 22.0, 5.0], 'rp'),
          Box('float_a_l', 'prop_back', [3.2, 16.4, 3.0], [4.4, 17.8, 4.6], 'fl'),
          Box('float_b_l', 'prop_back', [3.0, 12.0, 3.4], [4.2, 13.4, 5.0], 'fl'),
          Box('float_c', 'prop_back', [-1.0, 17.2, 5.6], [0.6, 18.6, 6.6], 'fl'),
          Box('float_d', 'prop_back', [0.4, 12.2, 5.6], [2.0, 13.6, 6.6], 'fl')])
    # 右手の竿（前へ上がる）・糸と浮き
    a, m, t = (-5.6, 8.2, -1.0), (-5.6, 18.6, -4.9), (-5.6, 28.4, -8.6)
    b += [
        rod_x('rod_butt', 'prop_r', a, m, 1.1, 1.1, 'wd'),
        rod_x('rod_grip', 'prop_r', (-5.6, 9.4, -1.5), (-5.6, 12.6, -2.7), 1.4, 1.4, 'fl'),
        rod_x('rod_tip', 'prop_r', (-5.6, 18.2, -4.75), t, 0.7, 0.7, 'wd'),
        Box('reel', 'prop_r', [-4.8, 12.6, -3.6], [-3.8, 14.4, -2.0], 'rp'),
        Box('line', 'prop_r', [-5.7, 21.0, -8.7], [-5.5, 28.4, -8.5], 'ln'),
        Box('bob', 'prop_r', [-6.1, 19.6, -9.1], [-5.1, 21.2, -8.1], 'fl'),
    ]
    return b


if __name__ == '__main__':
    write('npc_guest_fisher', model(), MATS, sys.argv)
