# -*- coding: utf-8 -*-
"""旅の吟遊詩人（npc_guest_bard）の箱の模型（12/02、手順 1 のラフ。組 npc03）。
  python -I tools/models/mob/npc_guest_bard_final.py <出力フォルダ>
町のクエスト「旅の吟遊詩人」（doc 35 §3.5、家 10）の限定の人。海の歌の続きを探して歌を拾い歩く細身の男（「わたし」）。前は -Z、骨は今の geo のまま。
形: 少し傾けたつば広の帽子と、右の脇から後ろへなびく大きな羽根（透ける板）/ 肩まで届く栗色の長い髪、細い口ひげと顎ひげ /
紫の上着と腿までの裾、肩を覆う紅の短い肩掛けと高い襟 / 袖は切れ込みのふくらみ / 膝までの折り返しの長靴 / 背に斜めに負った琵琶型の弦楽器（胴は右の腰、棹と糸倉は左の肩の上へ）と胸を斜めに渡る負い紐。
色: 上着と帽子は深い紫 / 肩掛け・帽子の帯は紅 / 縁・ボタンは金 / 楽器は明るい木と黒い棹 / 羽根は生成りで先が紅。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box  # noqa: E402
from ash_kit import draw, rod_z  # noqa: E402
from npc03_kit import pair, head_art, side_lines, run  # noqa: E402

MATS = {
    'pu': {'ramp': ['#1a0e24', '#24132f', '#2f193c', '#3b2049', '#482858', '#563167', '#653b77', '#754688'], 'pat': 'cloth', 'noise': 0.3},
    'ht': {'ramp': ['#120a18', '#1a0f22', '#23152c', '#2d1b37', '#382243', '#442a50', '#51335d', '#5e3c6b'], 'pat': 'cloth', 'noise': 0.3},
    'cr': {'ramp': ['#3a0a12', '#4e0e18', '#64141e', '#7a1a26', '#90222e', '#a42c38', '#b83844', '#c84650'], 'pat': 'cloth', 'noise': 0.3},
    'au': {'ramp': ['#4a3008', '#664410', '#865c18', '#a47622', '#c09030', '#d6aa44', '#e6c25c', '#f2d87c'], 'pat': 'metal', 'noise': 0.3},
    'sk': {'ramp': ['#6e4632', '#82553e', '#96654a', '#a87657', '#b98764', '#c89873', '#d6a983', '#e2b995'], 'pat': 'plain', 'noise': 0.2},
    'hr': {'ramp': ['#22120a', '#2e180e', '#3c2012', '#4a2a18', '#58341e', '#683e24', '#78482c', '#885434'], 'pat': 'hair', 'noise': 0.3},
    'pn': {'ramp': ['#140c14', '#1c121c', '#251825', '#2e1f2e', '#382638', '#422e42', '#4d364d', '#583f58'], 'pat': 'cloth'},
    'bt': {'ramp': ['#1a100a', '#24160e', '#301d12', '#3c2517', '#492e1c', '#563722', '#644129', '#734b30'], 'pat': 'leather', 'noise': 0.5},
    'bl': {'ramp': ['#3a2414', '#4e321c', '#644226', '#7a5230', '#8e623a', '#a07246', '#b08254', '#c09262'], 'pat': 'leather', 'noise': 0.4},
    'lw': {'ramp': ['#5a3010', '#703e16', '#884e1e', '#9e6028', '#b27234', '#c48442', '#d49652', '#e2a864'], 'pat': 'wood'},
    'eb': {'ramp': ['#0e0a08', '#16100c', '#1e1610', '#271d15', '#30241a', '#3a2b20', '#443326', '#4f3b2c'], 'pat': 'wood'},
    'lc': {'ramp': ['#9a9488', '#aea89c', '#c0bbb0', '#d0ccc2', '#dedad2', '#e8e6e0', '#f2f0ec', '#fafaf8'], 'pat': 'cloth', 'noise': 0.2},
    'fe': {'ramp': ['#d8ccb0'] * 8, 'pat': 'clear'},
}

P = {
    'h': '#4a2a18', 'H': '#78482c', 's': '#b98764', 'd': '#96654a', 'n': '#96654a', 'k': '#1a1010', 'W': '#f0ece0',
    'b': '#3c2012', 'm': '#7a3a30', 'a': '#e6c25c', 'A': '#865c18', 'c': '#a42c38', 'C': '#4e0e18', 'o': '#0e0a08',
    'F': '#efe6cc', 'f': '#c8b890', 'r': '#b83844',
}

FACE = [
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhHhhh',
    'hhhhhsssssssshhh',
    'hhsssssssssssshh',
    'hsbbbbssssbbbbsh',
    'hsdkkdssssdkkdsh',
    'hsssssssnssssssh',
    'hsssssssnnsssssh',
    'hsssbbbbbbbbsssh',
    'hsssbsmmmmsbsssh',
    'hssssssbbssssssh',
    'hhssssbbbbsssshh',
    'hhhssssbbsssshhh',
    'hhhhssssssssshhh',
]


def side(zf, y):
    return 'H' if zf % 4 == 2 and y > 2 else 'h'


BACK = ['hhHh' * 4 if y > 2 else 'h' * 16 for y in range(16)]


def plume(zf, y):
    """羽根の板（22 列 × 16 行、zf は前から）: 前の下の軸から後ろの上へ反って広がる"""
    c = 3 + (15 - y) * 1.05 + (0.04 * (15 - y) ** 2)
    half = 0.6 if y >= 14 else (1.6 if y <= 2 else 3.2)
    d = zf - c
    if abs(d) <= half:
        if y <= 3:
            return 'r'
        if abs(d) < 0.6:
            return 'f'
        return 'f' if (zf + y) % 3 == 0 else 'F'
    return '.'


def head():
    hd = Box('head', 'head', [-4, 21.6, -4], [4, 29.6, 4], 'sk')
    head_art(hd, P, FACE, side, BACK, 'h')
    b = [hd]
    # 肩まで届く長い髪（後ろは hairB、脇の房は左右）
    b += [Box('hair_back', 'hairB', [-4.3, 20.2, 2.4], [4.3, 27.8, 4.7], 'hr')]
    b += pair([Box('lock_l', 'head', [3.7, 20.0, -1.2], [4.6, 27.6, 3.0], 'hr')], ('lock_l',))
    # つば広の帽子（少し右へ傾ける）
    tilt = dict(rot=[0, 0, -7], pivot=[0, 28.8, 0])
    b += [
        Box('hat_brim', 'head', [-6.8, 28.4, -6.6], [6.8, 29.2, 6.6], 'ht', **tilt),
        Box('hat_crown', 'head', [-4.3, 28.8, -4.3], [4.3, 32.0, 4.3], 'ht', **tilt),
        Box('hat_top', 'head', [-3.4, 31.8, -3.4], [3.4, 32.8, 3.4], 'ht', **tilt),
        Box('hat_band', 'head', [-4.4, 29.1, -4.4], [4.4, 30.1, 4.4], 'cr', **tilt),
    ]
    # 右の脇から後ろへなびく羽根（厚さ 0 の透ける板。両面に同じ羽根）
    fe = Box('plume', 'head', [-5.0, 29.4, -2.0], [-5.0, 37.4, 9.0], 'fe', rot=[-12, -30, -7], pivot=[-5.0, 29.6, 0.0])
    for f in ('east', 'west'):
        fe.art[f] = (side_lines(plume, 22, 16, f), P, '')
    b.append(fe)
    return b


def body():
    tor = Box('torso', 'body', [-4.2, 11.8, -2.2], [4.2, 21.6, 2.2], 'pu')
    # 上着の前の合わせと金のボタン（前）
    draw(tor, 'north', lambda x, y, w, h: 'a' if x in (w // 2 - 1, w // 2) and y % 4 == 1 else ('C' if x == w // 2 else '.'), P)
    b = [
        tor,
        Box('collar', 'body', [-3.4, 20.6, -2.7], [3.4, 22.6, 2.7], 'cr'),
        Box('capelet', 'body', [-5.0, 17.2, -2.6], [5.0, 21.8, 3.2], 'cr'),
        Box('capelet_rim', 'body', [-5.1, 16.8, -2.7], [5.1, 17.5, 3.3], 'au'),
        Box('belt', 'body', [-4.4, 11.6, -2.5], [4.4, 12.8, 2.5], 'bl'),
        Box('buckle', 'body', [-0.9, 11.5, -2.8], [0.9, 12.9, -2.5], 'au'),
        # 負い紐（左の肩から右の腰へ、前を斜めに）
        rod_z('strap', 'body', (3.6, 21.0, -2.6), (-3.9, 12.6, -2.6), 0.5, 1.0, 'bl'),
    ]
    b += pair([Box('pouch_l', 'body', [3.0, 9.8, -2.9], [4.8, 12.2, -1.0], 'bl')], ('pouch_l',))
    # 腿までの裾（hem、ぐるりと一周）と金の縁
    b += [
        Box('skirt', 'hem', [-4.6, 7.6, -2.8], [4.6, 12.2, 2.8], 'pu'),
        Box('skirt_rim', 'hem', [-4.7, 7.2, -2.9], [4.7, 8.0, 2.9], 'au'),
    ]
    # 脚: 細い脚衣と、膝までの折り返しの長靴
    b += pair([
        Box('leg_l', 'legL', [0.2, 6.0, -1.8], [3.8, 11.8, 1.8], 'pn'),
        Box('boot_l', 'legL', [0.2, 0.0, -2.5], [3.8, 6.0, 2.0], 'bt'),
        Box('boot_cuff_l', 'legL', [0.0, 5.6, -2.2], [4.0, 6.8, 2.2], 'bl'),
    ], ('leg_l', 'boot_l', 'boot_cuff_l'))
    return b


def arms():
    sl = Box('sleeve_l', 'armL', [4.2, 15.6, -1.8], [7.4, 21.6, 1.8], 'pu')
    for f in ('north', 'south', 'east', 'west'):
        draw(sl, f, lambda x, y, w, h: 'c' if x % 3 == 1 and 2 < y < h - 2 else '.', P)
    return pair([
        sl,
        Box('fore_l', 'foreL', [4.4, 11.6, -1.4], [7.2, 15.8, 1.4], 'pu'),
        Box('cuff_l', 'foreL', [4.2, 11.0, -1.6], [7.4, 12.2, 1.6], 'lc'),
        Box('hand_l', 'foreL', [4.6, 9.6, -1.2], [7.0, 11.4, 1.2], 'sk'),
    ], ('sleeve_l', 'fore_l', 'cuff_l', 'hand_l'))


def lute():
    """背の弦楽器（prop_back）: 胴は右の腰、棹は左の肩の上へ。背から見える面に響き穴と糸"""
    a = Box('lute_body', 'prop_back', [-6.0, 8.6, 3.8], [0.6, 14.4, 6.6], 'lw')
    bb = Box('lute_body2', 'prop_back', [-5.0, 7.4, 3.6], [-0.4, 15.4, 6.8], 'lw')
    oc = Box('lute_body3', 'prop_back', [-5.6, 8.4, 3.9], [0.2, 14.2, 6.5], 'lw', rot=[0, 0, 45], pivot=[-2.7, 11.3, 5.2])

    def hole(x, y, w, h):
        cx, cy = w / 2 - 0.5, h / 2 - 0.5
        r = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
        return 'o' if r < 2.2 else ('a' if r < 3.0 else '.')
    draw(bb, 'south', hole, P)
    return [
        a, bb, oc,
        Box('lute_bridge', 'prop_back', [-4.4, 8.4, 6.7], [-1.0, 9.2, 7.2], 'eb'),
        rod_z('lute_neck', 'prop_back', (-1.6, 13.8, 5.2), (3.6, 24.4, 5.2), 1.2, 1.8, 'eb'),
        rod_z('lute_head', 'prop_back', (3.3, 23.8, 5.2), (5.8, 27.6, 5.2), 1.4, 2.0, 'eb'),
        Box('lute_peg_l', 'prop_back', [3.9, 25.0, 4.0], [4.7, 25.8, 6.4], 'au'),
        Box('lute_peg_r', 'prop_back', [4.7, 26.4, 4.0], [5.5, 27.2, 6.4], 'au'),
    ]


def model():
    return head() + body() + arms() + lute()


if __name__ == '__main__':
    run('guest_bard', model(), MATS)
