# -*- coding: utf-8 -*-
"""浜拾いのアオ（npc_guest_lightvillage_comber）の箱の模型（12/02、手順 1 のラフ。組 npc09）。
  python -I tools/models/mob/npc_guest_lightvillage_comber_final.py <出力フォルダ>
潮殻の地の外れの集落「光の里」の若い娘。朝の引き潮に浜で貝殻を拾う（頼み「島だと思った」）。
形: つば広の麦わら帽子（青い帯）/ 背に垂れる長いお下げ（hairB）/ 白地に藍の横縞の水夫のシャツと、背の四角い襟 /
膝までの藍の巻きスカートとはだしの脛・草履 / 背の腰の高さに貝殻が覗く編み籠（お下げが籠の上に見えるよう低く）/
左手に大きな巻き貝（尖りを外へ倒し、珊瑚色の口）、右の腰に網の袋、左の腰に瓢の水筒。
色: 白と藍・砂色の麦わら・日焼けの肌・差し色は青緑の帯と珊瑚色の貝。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, dbl  # noqa: E402
from ash_kit import draw, rod_x  # noqa: E402
from npc09_kit import M, mir, pair, arms, run, head  # noqa: E402

NAME = 'npc_guest_lightvillage_comber'

MATS = {
    'sk': M('#6e4028', '#e2a878', 'plain', 0.2),
    'hr': M('#0c1416', '#3a5658', 'hair', 0.3),
    'sh': M('#8a8a84', '#f6f4ec', 'cloth', 0.2),
    'ig': M('#121a38', '#3e5694', 'cloth', 0.3),
    'ts': M('#0c3a3a', '#4cb4a8', 'cloth', 0.3),
    'st': M('#6a4e1c', '#f0d88c', 'wood', 0.3),
    'wk': M('#3a2410', '#c8944c', 'plain', 0.3),
    'lt': M('#1e120a', '#7a5434', 'leather', 0.4),
    'sl': M('#8a4038', '#fce0d0', 'plain', 0.2),
    'cr': M('#7a2418', '#f8a088', 'plain', 0.2),
    'nt': M('#4a4030', '#c8b890', 'plain', 0.2),
}
P = {
    'h': '#1c2a2c', 'H': '#3a5658', 's': '#d8a070', 'd': '#b07a50', 'W': '#f8f4ec', 'e': '#141c24', 'b': '#2a8a90',
    'l': '#141c20', 'p': '#e08a74', 'f': '#a86c48', 'm': '#a04838', 'i': '#22305e', 'I': '#3e5694', 'w': '#f2f0e8',
    'c': '#e88a78', 'C': '#fcd8c8', 'n': '#7a6a4c', 'N': '#d8c8a0', 'k': '#5a3a18', 'K': '#e0b060', 'o': '#3a2410',
}

FACE = [
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hhhHhhhhhhhhHhhh',
    'hhsshhhhhsshhhhh',
    'hssssssshssssssh',
    'hsslllsssslllssh',
    'hssWebssssbeWssh',
    'hssWebssssbeWssh',
    'hssssssssssssssh',
    'hspfsssddsssfpsh',
    'hssssssssssssssh',
    'hssssssmmssssssh',
    'hssssssssssssssh',
    'ssssssssssssssss',
    'ssdsssssssssssds',
]


def shirt_fn(face):
    def fn(x, y, w, h):
        if face == 'north':
            c = abs(x + 0.5 - w / 2)
            if y < 7 and c < (6 - y) * 0.8:
                return 's'
            if y < 8 and c < (6 - y) * 0.8 + 1.6:
                return 'i'
        return 'i' if y % 4 == 2 and y > 1 else '.'
    return fn


def model():
    b = []
    hd = head(FACE, P)
    b.append(hd)
    # 髪: 頭の上・両脇・後ろ（帽子の下）
    b += [Box('hair_top', 'head', [-4.3, 27.4, -4.3], [4.3, 29.9, 4.3], 'hr'),
          Box('hair_back', 'head', [-4.3, 22.6, 3.7], [4.3, 28.0, 4.4], 'hr')]
    b += pair(Box('hair_side_l', 'head', [3.7, 23.6, -2.4], [4.4, 28.0, 4.3], 'hr'))
    # つば広の麦わら帽子と青緑の帯（帯は前後左右の 4 面）
    brim = Box('brim', 'head', [-7.0, 29.4, -7.0], [7.0, 30.2, 7.0], 'st')
    crown = Box('crown', 'head', [-4.4, 29.9, -4.4], [4.4, 32.8, 4.4], 'st')
    band = Box('band', 'head', [-4.5, 30.1, -4.5], [4.5, 31.1, 4.5], 'ts')
    ring = lambda x, y, w, h: 'k' if min(x, y, w - 1 - x, h - 1 - y) in (4, 9) else ('K' if (x + y) % 6 == 0 else '.')
    draw(brim, 'up', ring, P)
    draw(brim, 'down', ring, P)
    b += [brim, crown, band]
    # お下げ（hairB の支点から背へ垂れる。結び目は青緑の紐）
    b += [Box('tie', 'hairB', [-1.3, 25.6, 3.8], [1.3, 27.4, 5.6], 'ts'),
          rod_x('tail0', 'hairB', (0, 26.2, 4.9), (0, 21.0, 6.3), 2.6, 2.0, 'hr'),
          rod_x('tail1', 'hairB', (0, 21.4, 6.2), (0, 17.2, 6.6), 2.0, 1.6, 'hr'),
          Box('tail_tie', 'hairB', [-1.2, 20.4, 5.3], [1.2, 21.6, 7.2], 'ts')]
    # 水夫のシャツ（横縞）と背の四角い襟
    tor = Box('torso', 'body', [-4.2, 11.6, -2.1], [4.2, 21.8, 2.1], 'sh')
    for f in ('north', 'south', 'east', 'west'):
        draw(tor, f, shirt_fn(f), P)
    collar = Box('collar', 'body', [-3.8, 16.8, 2.0], [3.8, 21.9, 2.6], 'ig')
    draw(collar, 'south', lambda x, y, w, h: 'w' if (x in (1, w - 2) or y == h - 2) and 0 < y < h - 1 and 0 < x < w - 1 else '.', P)
    b += [tor, collar, Box('collar_top', 'body', [-3.8, 21.6, -1.0], [3.8, 22.0, 2.6], 'ig')]
    # 青緑の腰帯と前の結び目・垂れ
    b += [Box('sash', 'body', [-4.4, 11.3, -2.4], [4.4, 13.1, 2.4], 'ts'),
          Box('knot', 'body', [1.4, 11.0, -2.9], [3.2, 13.4, -2.2], 'ts'),
          rod_x('sash_end', 'hem', (2.4, 11.2, -2.6), (2.4, 7.6, -3.0), 1.2, 0.6, 'ts')]
    # 膝までの藍の巻きスカート（裾に白い線）
    sk = Box('skirt', 'hem', [-4.5, 6.6, -2.5], [4.5, 11.8, 2.5], 'ig')
    for f in ('north', 'south', 'east', 'west'):
        draw(sk, f, lambda x, y, w, h: 'w' if y == h - 3 else ('I' if f == 'north' and x == w // 2 + 3 else '.'), P)
    b.append(sk)
    # 脚: 腿（スカートの下）・はだしの脛・草履と鼻緒
    b += pair(Box('thigh_l', 'legL', [0.15, 6.0, -1.85], [3.85, 11.9, 1.85], 'ig'),
              Box('shin_l', 'legL', [0.25, 1.0, -1.75], [3.75, 6.4, 1.75], 'sk'),
              Box('sandal_l', 'legL', [0.0, 0.0, -2.6], [4.0, 1.0, 2.0], 'st'),
              Box('thong_l', 'legL', [1.6, 0.9, -2.2], [2.4, 2.2, -1.6], 'lt'))
    # 腕: 半袖（白に縞）・日焼けの腕・青緑の腕輪
    b += arms('sk', 'ts', 'sk')
    sl = Box('sleeve_l', 'armL', [4.0, 18.0, -1.8], [7.4, 22.0, 1.8], 'sh')
    for f in ('north', 'south', 'east', 'west'):
        draw(sl, f, lambda x, y, w, h: 'i' if y == h - 3 else '.', P)
    b += [sl, mir(sl)]
    # 右の腰に網の袋（貝が透ける）、左の腰に瓢の水筒
    net = Box('net', 'body', [-5.6, 7.8, -1.6], [-4.2, 12.4, 1.8], 'nt')
    netf = lambda x, y, w, h: 'n' if (x + y) % 3 == 0 or (x - y) % 3 == 0 else ('c' if (x // 2 + y // 3) % 3 == 0 else 'C')
    for f in ('east', 'west', 'north', 'south'):
        draw(net, f, netf, P)
    b += [net, Box('net_tie', 'body', [-5.0, 12.0, -0.4], [-4.0, 13.2, 0.6], 'lt'),
          Box('gourd', 'body', [4.2, 9.0, -0.8], [5.8, 11.4, 1.2], 'st'),
          Box('gourd_neck', 'body', [4.5, 11.2, -0.3], [5.5, 12.6, 0.7], 'st')]
    # 背の編み籠と肩紐
    bk = Box('basket', 'prop_back', [-3.6, 8.0, 2.3], [3.6, 16.4, 7.3], 'wk')
    weave = lambda x, y, w, h: ('o' if x % 4 == 1 else ('k' if y % 4 == 3 else '.')) if 0 < y < h - 1 else '.'
    for f in ('north', 'south', 'east', 'west'):
        draw(bk, f, weave, P)
    b += [bk, Box('basket_rim', 'prop_back', [-3.9, 16.0, 2.0], [3.9, 17.2, 7.6], 'lt'),
          Box('basket_foot', 'prop_back', [-3.2, 7.6, 2.7], [3.2, 8.2, 6.9], 'lt')]
    # 籠から覗く貝殻（大小）
    b += [Box('shell0', 'prop_back', [-3.4, 16.2, 3.0], [-0.6, 18.8, 5.6], 'sl', rot=[0, 0, 18], pivot=[-2.0, 17.0, 4.3]),
          Box('shell1', 'prop_back', [1.0, 16.4, 3.6], [3.4, 18.0, 6.4], 'sl', rot=[-14, 0, -10], pivot=[2.2, 17.0, 5.0]),
          Box('shell2', 'prop_back', [-2.4, 16.4, 5.4], [-0.8, 19.6, 6.8], 'sl', rot=[10, 0, -14], pivot=[-1.6, 17.0, 6.1])]
    strap = Box('strap_l', 'body', [1.8, 12.6, -2.35], [3.0, 21.9, -2.05], 'lt')
    top = Box('strap_top_l', 'body', [1.8, 21.6, -2.35], [3.0, 22.2, 2.4], 'lt')
    back = Box('strap_back_l', 'body', [1.8, 16.6, 2.05], [3.0, 22.2, 2.45], 'lt')
    b += pair(strap, top, back)
    # 左手の大きな巻き貝（受け口 prop_l。殻の段 3 つと、珊瑚色の口）
    b += [Box('conch0', 'prop_l', [3.4, 9.2, -7.8], [7.2, 13.0, -3.4], 'sl'),
          Box('conch1', 'prop_l', [3.9, 12.6, -7.1], [6.7, 14.8, -4.1], 'sl', rot=[0, 0, -38], pivot=[5.3, 12.8, -5.6]),
          Box('conch2', 'prop_l', [4.5, 14.6, -6.3], [6.1, 16.6, -4.9], 'sl', rot=[0, 0, -50], pivot=[5.3, 12.8, -5.6]),
          Box('conch_lip', 'prop_l', [2.4, 8.4, -8.6], [5.0, 12.6, -6.6], 'cr', rot=[0, 0, 14], pivot=[3.7, 10.5, -7.5])]
    spiral = lambda x, y, w, h: 'c' if y % 3 == 1 else '.'
    for x in b[-4:-1]:
        for f in ('north', 'south', 'east', 'west'):
            draw(x, f, spiral, P)
    return b


if __name__ == '__main__':
    run(NAME, model(), MATS)
