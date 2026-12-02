# -*- coding: utf-8 -*-
"""鐘守（npc_guest_bellkeeper）の箱の模型（12/02、手順 1 のラフ。組 npc03）。
  python -I tools/models/mob/npc_guest_bellkeeper_final.py <出力フォルダ>
町のクエスト「鐘守の頼み」（doc 35 §3.5）の限定の人。膝が悪く塔の階段を上れなくなった元の鐘守の老人（「わし」）。前は -Z、骨は今の geo のまま。
形: 背を丸めた前かがみ（背のこぶ・頭を前へ）/ 禿げた頭に小さな丸帽、耳の上に白い髪の房、胸まで届く白い長い髭 /
足首までの石板色の長衣と肩の短い外套、胸から垂れる青銅色の襟帯（両端に鐘の紋）/ 左手を前に出して小さな手鐘を提げる / 右手に杖 / 腰の紐に塔の鍵の輪。
色: 長衣と外套は青みの石板色 / 鐘・襟帯・帽子の縁は鐘の青銅 / 髪と髭は白 / 杖は古い木。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box  # noqa: E402
from ash_kit import draw, rod_x, rod_z, ramp  # noqa: E402
from npc03_kit import pair, head_art, run  # noqa: E402

MATS = {
    'rb': {'ramp': ['#1a1f2a', '#222936', '#2b3342', '#353e4f', '#40495c', '#4c566a', '#596479', '#677388'], 'pat': 'cloth', 'noise': 0.3},
    'mt': {'ramp': ['#12151c', '#191d26', '#212631', '#2a303c', '#333a48', '#3d4554', '#485061', '#545d6e'], 'pat': 'cloth', 'noise': 0.3},
    'bz': {'ramp': ['#3a240c', '#523414', '#6c461c', '#865a26', '#a07032', '#b88840', '#cca054', '#dcb86c'], 'pat': 'metal', 'noise': 0.4},
    'sk': {'ramp': ['#7a5040', '#8e604c', '#a27058', '#b48066', '#c49274', '#d2a284', '#deb294', '#e8c2a6'], 'pat': 'plain', 'noise': 0.2},
    'wh': {'ramp': ['#8a8a8c', '#9e9ea0', '#b0b0b2', '#c2c2c4', '#d2d2d4', '#e0e0e2', '#ececee', '#f8f8f8'], 'pat': 'hair', 'noise': 0.3},
    'wd': {'ramp': ['#24160c', '#321f12', '#412918', '#50331e', '#603e25', '#71492d', '#835536', '#966240'], 'pat': 'wood'},
    'bt': {'ramp': ['#120c08', '#1a120c', '#231910', '#2d2015', '#37281b', '#423021', '#4e3928', '#5b4330'], 'pat': 'leather', 'noise': 0.5},
    'cd': {'ramp': ['#3c2a12', '#4e3818', '#62461e', '#765626', '#8a662e', '#9c7838', '#ae8a44', '#c09c52'], 'pat': 'plain', 'noise': 0.4},
    'ir': {'ramp': ramp('#1c1e22', '#8a9098'), 'pat': 'metal', 'noise': 0.4},
}

P = {
    's': '#c49274', 'd': '#a27058', 'D': '#8e604c', 'w': '#e0e0e2', 'W': '#f8f8f8', 'g': '#b0b0b2',
    'k': '#1a1410', 'm': '#5a3a30', 'b': '#a07032', 'B': '#dcb86c', 'n': '#6c461c', 'r': '#40495c', 'R': '#677388', 'e': '#8e604c',
}

FACE = [
    'ssssssssssssssss',
    'ssssssssssssssss',
    'ssssssssssssssss',
    'sssddddddddddsss',
    'ssssssssssssssss',
    'swwwwwsssswwwwws',
    'swdkkdssssdkkdws',
    'sssddsssssssddss',
    'ssssssddddssssss',
    'ssssssdDDdssssss',
    'sswwwwwwwwwwwwss',
    'swwWwwwmmwwwWwws',
    'swwwwwwwwwwwwwws',
    'wwwwwwwwwwwwwwww',
    'wwwwwwwwwwwwwwww',
    'wwwwwwwwwwwwwwww',
]


def side(zf, y):
    """頭の脇（zf = 前からの列）: 禿げ・耳の上の白い房・耳・前の下は髭"""
    if y >= 10 and zf <= 4:
        return 'w'
    if 4 <= y <= 11 and 6 <= zf <= 14:
        if 7 <= y <= 9 and 6 <= zf <= 7:
            return 'e'
        return 'g' if (zf + y) % 3 == 0 else 'w'
    if y >= 12:
        return 'd'
    return 's'


BACK = ['s' * 16] * 4 + ['wwssssssssssssww', 'wwwwsssssssswwww'] + ['wgwwwgwwwgwwwgww'] * 5 + ['wswwgswwswgwwsww', 'dddddddddddddddd'] + ['d' * 16] * 3


def head():
    hd = Box('head', 'head', [-4, 20.6, -5.4], [4, 28.6, 2.6], 'sk')
    head_art(hd, P, FACE, side, BACK, 's')
    b = [hd]
    # 丸帽と青銅の縁
    b += [
        Box('cap', 'head', [-4.2, 27.9, -5.6], [4.2, 29.0, 2.8], 'mt'),
        Box('cap_top', 'head', [-3.0, 28.8, -4.4], [3.0, 29.7, 1.6], 'mt'),
        Box('cap_band', 'head', [-4.3, 27.6, -5.7], [4.3, 28.1, 2.9], 'bz'),
    ]
    # 耳の上の白い房（はみ出して横へ張る）
    b += pair([Box('tuft_l', 'head', [3.8, 23.0, -2.2], [5.0, 27.4, 2.2], 'wh')], ('tuft_l',))
    # 長い髭（顔の前から胸へ。先を細く）
    beard = Box('beard', 'head', [-3.4, 18.2, -6.0], [3.4, 23.0, -3.4], 'wh')
    beard2 = Box('beard_tip', 'head', [-2.2, 16.2, -5.8], [2.2, 18.6, -3.6], 'wh')
    draw(beard, 'north', lambda x, y, w, h: 'W' if (x + y // 2) % 4 == 0 else ('g' if (x + 2) % 4 == 0 else '.'), P)
    draw(beard2, 'north', lambda x, y, w, h: 'W' if x % 3 == 0 else '.', P)
    b += [beard, beard2]
    return b


def body():
    b = [
        Box('torso', 'body', [-4.2, 11.8, -2.4], [4.2, 21.4, 2.4], 'rb'),
        Box('hump', 'body', [-3.9, 14.8, 1.8], [3.9, 21.2, 4.6], 'rb'),
        Box('mantle', 'body', [-4.8, 17.6, -2.8], [4.8, 21.8, 5.2], 'mt'),
        Box('mantle_rim', 'body', [-4.9, 17.2, -2.9], [4.9, 17.9, 5.3], 'bz'),
        Box('cord', 'body', [-4.4, 13.0, -2.7], [4.4, 13.9, 2.7], 'cd'),
        # 塔の鍵の輪（右の腰）
        Box('key_ring', 'body', [-4.9, 11.6, -1.4], [-4.3, 13.4, 0.6], 'ir'),
        Box('key_a', 'body', [-5.0, 9.6, -1.0], [-4.4, 11.8, -0.4], 'ir'),
        Box('key_b', 'body', [-5.0, 10.2, 0.0], [-4.4, 11.8, 0.6], 'bz'),
    ]
    # 胸から垂れる襟帯（両端に鐘の紋）
    stole = Box('stole_l', 'body', [0.9, 10.2, -3.3], [2.9, 18.4, -2.5], 'bz')

    def bell_mark(x, y, w, h):
        if y < h - 9:
            return '.'
        yy = y - (h - 9)
        if yy == 0:
            return 'n' if x in (1, 2) else '.'
        if yy <= 5:
            return 'n' if 0 < x < w - 1 or yy >= 4 else '.'
        if yy == 6:
            return 'n'
        return 'B' if yy == 8 else '.'
    draw(stole, 'north', bell_mark, P)
    draw(stole, 'south', bell_mark, P)
    b += pair([stole], ('stole_l',))
    # 足首までの長衣（裾が広がる。裾は hem に付く）
    lo = Box('robe_lo', 'hem', [-4.8, 1.2, -3.6], [4.8, 6.0, 3.6], 'rb')
    mid = Box('robe_mid', 'hem', [-4.4, 5.6, -3.1], [4.4, 12.2, 3.1], 'rb')
    b += [lo, mid, Box('robe_trim', 'hem', [-4.9, 1.0, -3.7], [4.9, 1.9, 3.7], 'bz')]
    draw(lo, 'north', lambda x, y, w, h: 'r' if x == w // 2 else '.', P)
    draw(mid, 'north', lambda x, y, w, h: 'r' if x == w // 2 else '.', P)
    # 靴先
    b += pair([Box('shoe_l', 'legL', [0.5, 0.0, -3.0], [3.4, 2.4, 1.4], 'bt')], ('shoe_l',))
    return b


def arms():
    b = []
    # 上腕は広い袖（左右）
    b += pair([Box('sleeve_l', 'armL', [4.0, 15.0, -2.0], [7.0, 21.6, 2.0], 'rb')], ('sleeve_l',))
    # 左: 肘から前へ曲げて手鐘を提げる（foreL の支点から prop_l の支点へ）
    b += [
        rod_x('fore_l', 'foreL', (5.4, 16.6, -0.4), (5.4, 13.0, -4.0), 3.0, 3.0, 'rb'),
        Box('cuff_l', 'foreL', [3.8, 12.6, -4.6], [7.0, 14.6, -2.2], 'mt'),
        Box('hand_l', 'foreL', [4.2, 11.2, -5.4], [6.2, 13.2, -3.4], 'sk'),
        Box('bell_grip', 'prop_l', [4.7, 9.8, -4.9], [5.7, 11.6, -3.9], 'wd'),
        Box('bell_top', 'prop_l', [4.4, 9.4, -5.2], [6.0, 10.2, -3.6], 'bz'),
        Box('bell_mid', 'prop_l', [3.8, 7.0, -5.8], [6.6, 9.6, -3.0], 'bz'),
        Box('bell_lip', 'prop_l', [3.2, 6.2, -6.4], [7.2, 7.2, -2.4], 'bz'),
        Box('bell_tongue', 'prop_l', [4.9, 5.8, -4.7], [5.5, 6.6, -4.1], 'ir'),
    ]
    # 右: 腕は下ろして杖をつく
    b += [
        Box('cuff_r', 'foreR', [-7.2, 12.2, -2.2], [-3.8, 16.0, 2.0], 'rb'),
        Box('cuff_r_rim', 'foreR', [-7.3, 12.0, -2.3], [-3.7, 12.8, 2.1], 'mt'),
        Box('hand_r', 'foreR', [-6.6, 10.0, -3.4], [-4.4, 12.4, -0.8], 'sk'),
        rod_z('cane', 'prop_r', (-5.6, 13.2, -2.1), (-6.6, 0.0, -2.1), 1.2, 1.2, 'wd'),
        Box('cane_knob', 'prop_r', [-6.6, 12.6, -3.0], [-4.2, 14.0, -1.2], 'wd'),
    ]
    return b


def model():
    return head() + body() + arms()


if __name__ == '__main__':
    run('guest_bellkeeper', model(), MATS)
