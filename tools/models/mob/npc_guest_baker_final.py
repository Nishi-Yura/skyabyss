# -*- coding: utf-8 -*-
"""パン焼き（npc_guest_baker）の箱の模型（12/02、手順 1 のラフ。組 npc03）。
  python -I tools/models/mob/npc_guest_baker_final.py <出力フォルダ>
町のクエスト「灰焼きのパン」（doc 35 §3.5、家 6）の限定の人。灰で眠る窯に困る、ふくよかで面倒見のよい女のパン焼き（「〜のよ」）。前は -Z、骨は今の geo のまま。
形: 頭に大きくふくらんだ白い帽子（縁の帯より笠が張り出す）、赤茶の髪とうなじの小さなまとめ髪 / 肩のふくらんだ短い袖と腕まくり /
胸当て付きの白い前掛け（粉の汚れ、後ろに大きな結び目）/ 足首まで広がる茜の長いスカート / 左腕を前へ曲げてパンを盛った平たい籠（掛け布は前後へ垂らす）。
色: 帽子と前掛けは粉の白 / 上着は生成り / スカートは茜 / 籠は麦わらの黄 / パンは焼き色の茶。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box  # noqa: E402
from ash_kit import draw, rod_x  # noqa: E402
from npc03_kit import pair, head_art, run  # noqa: E402

MATS = {
    'bl': {'ramp': ['#6e6450', '#857a62', '#9c9076', '#b2a68a', '#c6bb9e', '#d6cdb2', '#e4dcc6', '#f0eada'], 'pat': 'cloth', 'noise': 0.3},
    'ap': {'ramp': ['#8c8a84', '#a2a09a', '#b6b4ae', '#c8c6c0', '#d8d6d0', '#e6e4de', '#f0eeea', '#fafaf6'], 'pat': 'cloth', 'noise': 0.2},
    'sr': {'ramp': ['#2c0e0c', '#3e1410', '#521c16', '#66241c', '#7a2e22', '#8e3a2a', '#a24834', '#b6583e'], 'pat': 'cloth', 'noise': 0.3},
    'sn': {'ramp': ['#7a4a34', '#8e5a40', '#a26a4c', '#b47a58', '#c48a66', '#d29a74', '#deaa84', '#e8ba96'], 'pat': 'plain', 'noise': 0.2},
    'hr': {'ramp': ['#2a120a', '#3a1a0e', '#4c2412', '#5e2e18', '#70381e', '#844426', '#98502e', '#ac5e38'], 'pat': 'hair', 'noise': 0.3},
    'wk': {'ramp': ['#4a3010', '#5e3e16', '#74501e', '#8a6228', '#a07634', '#b48a42', '#c69e54', '#d6b268'], 'pat': 'wood', 'noise': 0.4},
    'brd': {'ramp': ['#4a220a', '#5e2e0e', '#743c14', '#8a4c1c', '#a05e26', '#b47032', '#c48440', '#d29a54'], 'pat': 'plain', 'noise': 0.3},
    'bt': {'ramp': ['#120c08', '#1a120c', '#231910', '#2d2015', '#37281b', '#423021', '#4e3928', '#5b4330'], 'pat': 'leather', 'noise': 0.5},
}

P = {
    'h': '#5e2e18', 'H': '#844426', 's': '#c48a66', 'd': '#a26a4c', 'p': '#d0705c', 'n': '#a26a4c',
    'W': '#f4f0e8', 'k': '#2a1610', 'b': '#4c2412', 'm': '#7a3028',
    'a': '#fafaf6', 'A': '#c8c6c0', 'f': '#e6e4de', 'c': '#b02a22', 'C': '#f0eada', 'y': '#e8c07a', 'Y': '#6e3410',
}

FACE = [
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hHhhhhhhhhhhhhHh',
    'hhhhhhsssshhhhhh',
    'hhsssssssssssshh',
    'hsbbbssssssbbbsh',
    'hsWkkWssssWkkWsh',
    'hssddssssssddssh',
    'hpppsssnnssspppH',
    'hsppssssssssppsh',
    'hssssmssssmssssh',
    'hsssssmmmmsssssh',
    'hhsssssssssssshh',
    'hhhsssssssssshhh',
]


def side(zf, y):
    if zf <= 1 and y >= 6:
        return 'h'
    return 'H' if zf % 4 == 1 and y > 1 else 'h'


BACK = ['hHhh' * 4 if y > 1 else 'h' * 16 for y in range(16)]


def head():
    hd = Box('head', 'head', [-4, 21.6, -4], [4, 29.6, 4], 'sn')
    head_art(hd, P, FACE, side, BACK, 'h')
    b = [hd]
    # ふくらんだ帽子: 縁の帯 + 張り出す笠 + 上の丸み（ひだの線は前後左右とも）
    band = Box('cap_band', 'head', [-4.3, 27.2, -4.3], [4.3, 28.8, 4.3], 'ap')
    puff = Box('cap_puff', 'head', [-5.2, 28.6, -5.2], [5.2, 32.2, 5.2], 'ap')
    top = Box('cap_top', 'head', [-4.4, 32.0, -4.4], [4.4, 33.2, 4.4], 'ap')
    for f in ('north', 'south', 'east', 'west'):
        draw(puff, f, lambda x, y, w, h: 'A' if x % 5 == 2 and y > 0 else '.', P)
    b += [band, puff, top]
    # 耳の前に垂れる髪とうなじのまとめ髪（hairB）
    b += pair([Box('lock_l', 'head', [3.7, 22.6, -3.8], [4.5, 27.4, -1.8], 'hr')], ('lock_l',))
    b += [
        Box('bun', 'hairB', [-2.0, 22.8, 3.6], [2.0, 26.4, 6.0], 'hr'),
        Box('bun_tie', 'hairB', [-2.1, 25.0, 3.6], [2.1, 25.8, 5.4], 'sr'),
    ]
    return b


def body():
    tor = Box('torso', 'body', [-4.6, 11.8, -2.6], [4.6, 21.6, 2.6], 'bl')
    bib = Box('bib', 'body', [-3.0, 13.8, -3.0], [3.0, 19.8, -2.5], 'ap')
    strap = Box('strap_l', 'body', [2.0, 19.2, -3.0], [3.0, 22.0, 3.0], 'ap')
    tie = Box('apron_tie', 'body', [-4.8, 13.0, -2.9], [4.8, 14.2, 2.9], 'ap')
    bow = Box('bow', 'body', [-2.0, 12.4, 2.8], [2.0, 15.0, 3.8], 'ap')
    tails = Box('bow_tails', 'body', [-1.2, 8.8, 2.9], [1.2, 12.6, 3.5], 'ap')
    collar = Box('collar', 'body', [-3.0, 20.8, -2.9], [3.0, 21.9, 2.9], 'bl')
    # 胸当ての粉の汚れ
    draw(bib, 'north', lambda x, y, w, h: 'A' if y == 0 or (x, y) in ((3, 6), (4, 6), (8, 3), (9, 4)) else '.', P)
    b = [tor, bib, tie, bow, tails, collar] + pair([strap], ('strap_l',))
    # スカート（hem）: 上は腰回り、下は足首まで広がる
    su = Box('skirt_up', 'hem', [-4.9, 6.8, -3.1], [4.9, 12.2, 3.1], 'sr')
    sl = Box('skirt_lo', 'hem', [-5.5, 1.2, -3.7], [5.5, 7.2, 3.7], 'sr')
    trim = Box('skirt_trim', 'hem', [-5.6, 1.0, -3.8], [5.6, 2.0, 3.8], 'hr')
    apr = Box('apron', 'hem', [-3.6, 3.0, -4.1], [3.6, 12.0, -3.2], 'ap')
    pocket = Box('pocket', 'hem', [-2.4, 6.4, -4.4], [2.4, 9.0, -4.0], 'ap')
    draw(apr, 'north', lambda x, y, w, h: 'A' if y == h - 1 else ('f' if (x * 7 + y * 3) % 23 == 0 else '.'), P)
    b += [su, sl, trim, apr, pocket]
    b += pair([Box('shoe_l', 'legL', [0.5, 0.0, -3.0], [3.4, 1.8, 1.4], 'bt')], ('shoe_l',))
    return b


def arms():
    b = []
    # ふくらんだ短い袖（左右とも）
    b += pair([Box('puff_l', 'armL', [4.3, 16.8, -2.3], [7.9, 21.8, 2.3], 'bl'),
               Box('puff_rim_l', 'armL', [4.5, 16.4, -2.1], [7.7, 17.2, 2.1], 'ap')], ('puff_l', 'puff_rim_l'))
    # 右: 下ろした腕（腕まくりの肌と粉の付いた手）
    b += [
        Box('upper_r', 'armR', [-7.4, 15.4, -1.4], [-4.8, 17.2, 1.4], 'sn'),
        Box('fore_r', 'foreR', [-7.5, 10.2, -1.4], [-4.7, 15.8, 1.4], 'sn'),
        Box('roll_r', 'foreR', [-7.7, 14.6, -1.6], [-4.5, 15.8, 1.6], 'bl'),
    ]
    # 左: 肘を曲げて前へ（foreL の支点から prop_l の支点へ）、腕に籠を載せる
    b += [
        Box('upper_l', 'armL', [4.6, 15.4, -1.4], [7.2, 17.2, 1.4], 'sn'),
        rod_x('fore_l', 'foreL', (5.4, 16.6, -0.8), (5.4, 14.6, -6.6), 2.6, 2.6, 'sn'),
        Box('roll_l', 'foreL', [3.9, 14.9, -2.4], [6.9, 17.2, -0.4], 'bl'),
        Box('hand_l', 'foreL', [2.6, 14.0, -7.8], [5.0, 15.8, -5.4], 'sn'),
    ]
    # 平たい籠と 3 つのパン、前後へ垂れる掛け布
    bask = Box('basket', 'prop_l', [-1.2, 15.2, -8.8], [6.8, 17.8, -3.6], 'wk')
    rim = Box('basket_rim', 'prop_l', [-1.4, 17.4, -9.0], [7.0, 18.2, -3.4], 'wk')
    for f in ('north', 'south'):
        draw(bask, f, lambda x, y, w, h: 'Y' if (x + y) % 3 == 0 else '.', P)
    b += [bask, rim]
    for k, (x0, x1, y1, z0, z1) in enumerate(((-0.6, 1.9, 19.2, -8.0, -4.6), (2.1, 4.7, 19.8, -8.2, -4.2), (4.9, 6.4, 19.0, -7.6, -4.8))):
        loaf = Box(f'loaf{k}', 'prop_l', [x0, 17.6, z0], [x1, y1, z1], 'brd')
        draw(loaf, 'up', lambda x, y, w, h: 'y' if (x + y) % 4 == 0 else '.', P)
        b.append(loaf)
    cloth = Box('cloth_f', 'prop_l', [-1.6, 15.6, -9.3], [1.2, 18.4, -8.9], 'ap')
    draw(cloth, 'north', lambda x, y, w, h: 'c' if (x // 2 + y // 2) % 2 == 0 else 'C', P)
    draw(cloth, 'south', lambda x, y, w, h: 'c' if (x // 2 + y // 2) % 2 == 0 else 'C', P)
    cloth_b = Box('cloth_b', 'prop_l', [4.6, 15.6, -3.5], [7.4, 18.4, -3.1], 'ap')
    draw(cloth_b, 'north', lambda x, y, w, h: 'c' if (x // 2 + y // 2) % 2 == 0 else 'C', P)
    draw(cloth_b, 'south', lambda x, y, w, h: 'c' if (x // 2 + y // 2) % 2 == 0 else 'C', P)
    b += [cloth, cloth_b]
    return b


def model():
    return head() + body() + arms()


if __name__ == '__main__':
    run('guest_baker', model(), MATS)
