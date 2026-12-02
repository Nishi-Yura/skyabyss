# -*- coding: utf-8 -*-
"""海の渡し守（npc_guest_inner_ferryman）の箱の模型（12/02、手順 1 のラフ。組 npc08）。
  python -I tools/models/mob/npc_guest_inner_ferryman_final.py <出力フォルダ>
内海（ぬるい海）の両岸の船着き場で、話すと向こう岸へ渡す中年の船頭（doc 40 の 3 章・ContinentFerries）。前は -Z。
形: 平たく広い段の笠（あご紐）/ 短い袖の茶の半纏、前は打ち合わせの紺の襟、背に白い丸の紋 / 首に手ぬぐい、うなじで結ぶ /
腰に縄の帯、前と後ろに結び目 / 膝までの紺の股引に白い脚絆と草鞋 / 左手に外へ傾けた長い竹の竿（渡し守 3 人のうち竿はこの人だけ）。
色: 緑がかった藍の半纏 / 藁の笠 / 日焼けの肌 / 縄の黄土 / 手ぬぐいと脚絆の白。光る所はない。顔は細めた笑い目・太い眉・無精ひげ・白い歯。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, seg  # noqa: E402
from ferry_kit import pivots, pair, mat, fill, grid, forearm, save  # noqa: E402

NAME = 'npc_guest_inner_ferryman'
PV = pivots(NAME)

MATS = {
    'sk': mat('#5e3420', '#dca070', noise=0.3, bias=0.2),
    'hr': mat('#121012', '#4a4440', 'hair', 0.3),
    'hp': mat('#10303a', '#4c9aa4', 'cloth', 0.3),
    'kn': mat('#121830', '#3c4c7c', 'cloth', 0.3),
    'pn': mat('#181c2a', '#4a5068', 'cloth', 0.3),
    'wr': mat('#8a8678', '#ecE8da'.lower(), 'cloth', 0.3),
    'st': mat('#5e4620', '#ead08a', 'wood', 0.4),
    'rp': mat('#4e381c', '#cca868', 'leather', 0.5),
    'tw': mat('#8e96a0', '#f4f6f8', 'cloth', 0.2),
    'bm': mat('#3e4c20', '#c2cc80', 'plain', 0.3),
}

P = {
    'h': '#1e1a1a', 'H': '#3a3430', 's': '#c88a5a', 'S': '#dca070', 'd': '#9a6038', 'b': '#161214', 'e': '#1a1210',
    'n': '#a46a42', 'N': '#7e4a2a', 'c': '#d0806a', 'm': '#4a1e14', 't': '#f4efe4', 'u': '#7a5a46',
    'k': '#26325c', 'K': '#3c4c7c', 'w': '#e8e6de', 'W': '#ffffff', 'r': '#a8864e', 'R': '#5e4424',
    'x': '#1c3e48', 'o': '#f0f0ea',
}

FACE = [
    'hhhhhhhhhhhhhhhh',
    'hhhHHHHHHHHHHhhh',
    'hssssssssssssssh',
    'ssbbbbbssbbbbbss',
    'ssssssssssssssss',
    'sssseesssseessss',
    'sssessessessesss',
    'ssccsssnnsssccss',
    'sssssssNNsssssss',
    'ssssssssssssssss',
    'susmttttttttmsus',
    'suusmmmmmmmmsuus',
    'suuuuuuuuuuuuuus',
    'suuuuuuuuuuuuuus',
    'ssuuuuuuuuuuuuss',
    'sssuuuuuuuuuusss',
]


def head():
    hd = Box('head', 'head', [-4, 21.6, -4], [4, 29.6, 4], 'sk')
    fill(hd, 'north', FACE, P)
    # 脇: 後ろ半分と上は短い髪、前寄りに耳
    side = grid(16, 16, lambda x, y: 'h' if y < 3 or (x <= 6 and y < 11) else ('d' if (x in (8, 9) and 6 <= y <= 9) else ('u' if y >= 12 and x > 6 else '.')))
    fill(hd, 'east', side, P)
    fill(hd, 'west', [ln[::-1] for ln in side], P)
    fill(hd, 'south', grid(16, 16, lambda x, y: 'h' if y < 11 else ('H' if y == 11 else '.')), P)
    b = [hd]
    # 笠: 広い縁 + 3 段。上の面に放射の筋
    def rays(w, h):
        cx, cy = (w - 1) / 2, (h - 1) / 2
        return grid(w, h, lambda x, y: 'R' if (abs(abs(x - cx) - abs(y - cy)) < 0.6 or abs(x - cx) < 0.6 or abs(y - cy) < 0.6) else '.')
    brim = Box('hat_brim', 'head', [-7.4, 28.4, -7.4], [7.4, 29.2, 7.4], 'st')
    fill(brim, 'up', rays(30, 30), P)
    t2 = Box('hat_t2', 'head', [-5.4, 29.0, -5.4], [5.4, 30.2, 5.4], 'st')
    fill(t2, 'up', rays(22, 22), P)
    t3 = Box('hat_t3', 'head', [-3.4, 30.0, -3.4], [3.4, 31.2, 3.4], 'st')
    fill(t3, 'up', rays(14, 14), P)
    b += [brim, t2, t3, Box('hat_top', 'head', [-1.4, 31.0, -1.4], [1.4, 32.0, 1.4], 'st')]
    # 笠の下の縁の暗い帯（顔に影を落とす）
    b.append(Box('hat_band', 'head', [-4.3, 27.6, -4.3], [4.3, 28.6, 4.3], 'rp'))
    # あご紐と耳
    b += pair(Box('cord_l', 'head', [3.95, 21.4, -1.8], [4.35, 27.8, -1.1], 'rp'))
    b += pair(Box('ear_l', 'head', [4.0, 24.4, -0.4], [4.6, 26.2, 0.9], 'sk'))
    b.append(Box('cord_chin', 'head', [-4.1, 21.2, -1.8], [4.1, 21.7, -1.1], 'rp'))
    # うなじの手ぬぐいの結び目と垂れ（hairB で揺れる）
    b += [
        Box('towel_knot', 'hairB', [-1.4, 21.4, 2.6], [1.4, 23.2, 4.2], 'tw'),
        seg('towel_tail_l', 'hairB', [0.6, 22.0, 3.6], [2.2, 18.4, 4.4], 1.0, 1.4, 'tw'),
        seg('towel_tail_r', 'hairB', [-0.6, 22.0, 3.6], [-2.0, 18.8, 4.6], 1.0, 1.4, 'tw'),
    ]
    return b


def body():
    b = []
    # 脚: 股引・脚絆（斜めの縞）・素足・草鞋
    b += pair(Box('leg_l', 'legL', [0.1, 6.2, -2.0], [3.9, 12.2, 2.0], 'pn'))
    wrap = Box('wrap_l', 'legL', [0.0, 1.8, -2.15], [4.0, 6.8, 2.15], 'wr')
    stripe = lambda x, y: 'K' if (x + y) % 5 == 0 else '.'
    for f in ('north', 'south'):
        fill(wrap, f, grid(8, 10, stripe), P)
    for f in ('east', 'west'):
        fill(wrap, f, grid(9, 10, stripe), P)
    b += pair(wrap)
    b += pair(Box('foot_l', 'legL', [0.3, 0.6, -3.0], [3.7, 2.0, 1.8], 'sk'))
    b += pair(Box('sandal_l', 'legL', [0.1, 0.0, -3.2], [3.9, 0.7, 2.0], 'st'))
    b += pair(Box('thong_l', 'legL', [1.6, 0.6, -3.1], [2.4, 2.1, -1.6], 'rp'))
    # 胴: 半纏。前は打ち合わせ（紺の襟の V、内に白い肌着）、背に白い丸の紋
    torso = Box('torso', 'body', [-4.0, 11.8, -2.2], [4.0, 21.6, 2.2], 'hp')

    def front(x, y):
        hw = 4.2 - y * 0.3
        d = abs(x - 7.5)
        if hw > 0 and d < hw:
            return 'w'
        if d < hw + 2.2 and y < 16:
            return 'k'
        return '.'
    fill(torso, 'north', grid(16, 20, front), P)
    crest = ['......oooo......', '....oo....oo....', '...o..xxxx..o...', '...o.x....x.o...', '..o.x..xx..x.o..',
             '..o.x.x..x.x.o..', '..o...x..x...o..', '..o....xx....o..', '...o........o...', '...o........o...',
             '....oo....oo....', '......oooo......']
    fill(torso, 'south', ['.' * 16] * 3 + crest + ['.' * 16] * 5, P)
    b.append(torso)
    # 首の手ぬぐい（白に藍の点）と縄の帯・前の結び目
    neck = Box('towel', 'body', [-3.4, 20.6, -2.6], [3.4, 22.2, 2.6], 'tw')
    dots = lambda x, y: 'K' if (x % 4 == 1 and y == 1) else '.'
    for f in ('north', 'south'):
        fill(neck, f, grid(14, 3, dots), P)
    b.append(neck)
    b.append(Box('sash', 'body', [-4.25, 12.2, -2.45], [4.25, 13.8, 2.45], 'rp'))
    b.append(Box('sash_knot', 'body', [-1.6, 11.8, -3.0], [0.6, 14.2, -2.3], 'rp'))
    b.append(Box('sash_knot_b', 'body', [-0.6, 11.8, 2.3], [1.6, 14.2, 3.0], 'rp'))
    # 裾（hem で揺れる）: 前の合わせの暗い線と、裾の白い波の帯
    hem = Box('happi_hem', 'hem', [-4.4, 8.6, -2.6], [4.4, 12.4, 2.6], 'hp')

    def wave(w, split):
        def f(x, y):
            if y >= 5:
                return 'o' if (x + (y - 5) * 2) % 4 in (0, 1) else 'x'
            if split and x in (w // 2 - 1, w // 2):
                return 'x'
            return '.'
        return grid(w, 8, f)
    fill(hem, 'north', wave(18, True), P)
    fill(hem, 'south', wave(18, False), P)
    fill(hem, 'east', wave(10, False), P)
    fill(hem, 'west', wave(10, False), P)
    b.append(hem)
    # 袖: 四角い短い袖（下に暗い縁）と、日焼けの前腕・手
    for side, sgn in (('l', 1), ('r', -1)):
        arm = 'armL' if sgn > 0 else 'armR'
        fore = 'foreL' if sgn > 0 else 'foreR'
        prop = PV['prop_l'] if sgn > 0 else PV['prop_r']
        x0, x1 = sorted((sgn * 3.9, sgn * 7.6))
        b.append(Box(f'sleeve_{side}', arm, [x0, 16.2, -2.4], [x1, 21.8, 2.4], 'hp'))
        b.append(Box(f'sleeve_rim_{side}', arm, [x0 - 0.05, 16.0, -2.45], [x1 + 0.05, 16.8, 2.45], 'kn'))
        b.append(forearm(f'fore_{side}', fore, PV[fore], prop, 2.6, 'sk', over=1.6))
        px, py, pz = prop
        b.append(Box(f'hand_{side}', fore, [px - 1.4, py - 1.2, pz - 1.3], [px + 1.4, py + 1.2, pz + 1.3], 'sk'))
    # 左手の竹の竿: 手を通って外へ傾ける（笠の縁を避ける）。節の暗い帯
    px, py, pz = PV['prop_l']
    d = (0.25, 1.0, -0.2)
    lo, hi = 4.5 - py, 34.5 - py
    a = [px + d[0] * lo, py + lo, pz + d[2] * lo]
    z = [px + d[0] * hi, py + hi, pz + d[2] * hi]
    pole = seg('pole', 'prop_l', a, z, 1.2, 1.2, 'bm')
    n = int(round(((z[0] - a[0]) ** 2 + (z[1] - a[1]) ** 2 + (z[2] - a[2]) ** 2) ** 0.5 * 2))
    node = lambda x, y: 'N' if x % 11 == 5 else '.'
    for f in ('north', 'south', 'up', 'down'):
        fill(pole, f, grid(n, 2, node), P)
    b.append(pole)
    return b


def model():
    return head() + body()


if __name__ == '__main__':
    print(save(NAME, model(), MATS, sys.argv[1]))
