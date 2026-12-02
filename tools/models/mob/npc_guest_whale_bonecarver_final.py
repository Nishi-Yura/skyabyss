# -*- coding: utf-8 -*-
"""骨削りのゴンジ（npc_guest_whale_bonecarver）の箱の模型（12/02、手順 1 のラフ。組 npc13）。
  python -I tools/models/mob/npc_guest_whale_bonecarver_final.py <出力フォルダ>
岩鯨の町の年寄りの骨削り。鳴る肋の音を聞いて削る骨を決める（台詞 guest_whale_bonecarver・クエスト whale_bone）。
形: 禿げ頭に藍の手拭いの鉢巻き、白い眉・大きな白い口髭と顎髭 / 黒い襟の茶の半纏と骨の粉の付いた革の前掛け /
脚絆と草履 / 背に大きく反った岩鯨の肋を一本、肩を越えて頭の上まで / 右手に骨削りの鑿、左手に木槌。
色: 焦茶・藍・骨の白。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box  # noqa: E402
from npc13_kit import M, arm, legs, head, run, pivots, draw, rod3, seg, sym, mir  # noqa: E402

NAME = 'npc_guest_whale_bonecarver'
PV = pivots(NAME)

MATS = {
    'jk': M('#24160c', '#8a5a36', 'cloth'),
    'cl': M('#0c0c10', '#34343e', 'cloth'),
    'ap': M('#1e120a', '#7a5434', 'leather', 0.5),
    'pn': M('#16181e', '#4a5262', 'cloth'),
    'ga': M('#4a4232', '#d2c6a6', 'cloth'),
    'zo': M('#3a2c14', '#b89a5a', 'wood', 0.6),
    'tb': M('#0e1430', '#4a62a4', 'cloth'),
    'wh': M('#7a7670', '#f2f0ea', 'hair', 0.3),
    'sk': M('#5a3424', '#d49a78', 'plain', 0.2),
    'bn': M('#5a5242', '#f2ead6', 'stone', 0.4),
    'wd': M('#2a1a0e', '#a07444', 'wood', 0.5),
    'ir': M('#1e2228', '#b4bcc8', 'metal', 0.4),
    'rp': M('#3a2a14', '#b08a50', 'cloth', 0.5),
}

P = {'s': '#cc9070', 'h': '#e8e6e0', 'W': '#f2f0ea', 'k': '#1a1010', 'l': '#9a6450', 'd': '#a86a50',
     'm': '#5a2a24', 't': '#2a3a6a'}

FACE = sym([
    'ssssssss',
    'tttttttt',
    'tttttttt',
    'tttttttt',
    'hsssssss',
    'hWWWWsss',
    'hsWkkkss',
    'hsslllss',
    'hssssssd',
    'hsssssdd',
    'hssssWWW',
    'hssWWWWW',
    'hsWWWmmm',
    'hsWWWWWW',
    'hssWWWWW',
    'sssWWWWW',
])


def model():
    b = legs('pn', 'zo', boot_top=1.2)
    b += [Box('gaiter_l', 'legL', [-0.2, 1.0, -2.2], [4.1, 7.6, 2.1], 'ga'),
          Box('gaiter_tie_l', 'legL', [-0.3, 6.6, -2.3], [4.2, 7.2, 2.2], 'cl')]
    # 半纏: 胴・黒い襟（前を縦に下りる）・帯
    torso = Box('torso', 'body', [-4.3, 11.6, -2.2], [4.3, 21.8, 2.2], 'jk')
    b += [torso,
          Box('collar_l', 'body', [0.4, 13.4, -2.6], [1.8, 21.9, -2.1], 'cl'),
          Box('collar_back', 'body', [-4.4, 20.4, -2.4], [4.4, 21.9, 2.5], 'cl'),
          Box('belt', 'body', [-4.4, 12.4, -2.5], [4.4, 13.6, 2.5], 'cl'),
          Box('coat_hem', 'hem', [-4.5, 9.2, -2.9], [4.5, 12.0, 2.9], 'jk'),
          Box('coat_hem_rim', 'hem', [-4.6, 9.0, -3.0], [4.6, 9.8, 3.0], 'cl')]
    # 革の前掛け（胸から膝）。骨の粉の白い点
    apron = Box('apron', 'body', [-3.0, 13.6, -2.8], [3.0, 19.4, -2.3], 'ap')
    apron_lo = Box('apron_lo', 'hem', [-3.2, 7.4, -3.4], [3.2, 12.0, -2.8], 'ap')
    for a in (apron, apron_lo):
        draw(a, 'north', lambda x, y, w, h: 'd' if (x * 7 + y * 3) % 17 == 0 and y > h // 3 else '.', {'d': '#e6dcc4'})
    b += [apron, apron_lo,
          Box('apron_tie', 'body', [-1.0, 19.2, -2.9], [1.0, 21.9, -2.3], 'ap'),
          Box('pouch_l', 'body', [3.6, 10.8, -1.6], [5.2, 13.6, 1.4], 'ap'),
          Box('pouch_bone_l', 'body', [3.9, 13.4, -1.0], [4.5, 14.6, -0.2], 'bn')]
    # 肋を負う縄（左肩から右の腰へ斜め）
    b.append(seg('rope_f', 'body', (3.6, 21.6, -2.6), (-3.8, 12.8, -2.6), 1.0, 0.6, 'rp'))
    b.append(seg('rope_b', 'body', (3.6, 21.6, 2.6), (-3.8, 12.8, 2.6), 1.0, 0.6, 'rp'))
    # 腕: 袖をまくった半纏（上腕は太く、前腕は肌）
    b += arm(PV, 'L', 'jk', 'cl', 'sk', w=3.2, ux=5.6, fore_mat='sk', cuff_len=0.8)
    b += arm(PV, 'R', 'jk', 'cl', 'sk', w=3.2, ux=-5.6, fore_mat='sk', cuff_len=0.8)
    b += [Box('roll_l', 'armL', [3.8, 15.2, -1.9], [7.4, 16.6, 1.9], 'jk')]
    # 右手: 骨削りの鑿（柄と刃）。左手: 木槌
    rx, ry, rz = PV['prop_r']
    b += [rod3('chisel_h', 'prop_r', (rx - 0.6, ry - 0.2, rz + 1.2), (rx - 0.6, ry - 0.6, rz - 2.4), 1.2, 1.2, 'wd'),
          rod3('chisel_b', 'prop_r', (rx - 0.6, ry - 0.6, rz - 2.2), (rx - 0.6, ry - 1.0, rz - 5.4), 1.0, 0.5, 'ir')]
    lx, ly, lz = PV['prop_l']
    b += [rod3('mallet_h', 'prop_l', (lx + 0.6, ly + 0.2, lz + 1.0), (lx + 0.6, ly - 0.6, lz - 4.6), 1.0, 1.0, 'wd'),
          Box('mallet_head', 'prop_l', [lx - 0.4, ly - 2.4, lz - 6.6], [lx + 1.6, ly + 1.4, lz - 4.0], 'wd'),
          Box('mallet_band', 'prop_l', [lx - 0.5, ly - 0.8, lz - 6.7], [lx + 1.7, ly - 0.1, lz - 3.9], 'ir')]
    # 背の岩鯨の肋（右の腰から左の肩を越えて頭の上まで反る）と刻みの輪
    pts = [(-4.6, 9.6, 3.4), (-3.0, 16.0, 4.6), (0.0, 21.4, 6.4), (3.6, 25.6, 7.4), (7.4, 28.0, 6.8), (10.4, 28.4, 5.8)]
    th = [2.6, 2.6, 2.4, 2.2, 1.9, 1.5]
    for k in range(len(pts) - 1):
        b.append(seg(f'rib{k}', 'prop_back', pts[k], pts[k + 1], th[k], th[k] + 0.4, 'bn'))
    b += [Box('rib_end', 'prop_back', [-5.8, 8.6, 2.0], [-3.4, 10.4, 4.8], 'bn'),
          seg('rib_ring0', 'prop_back', (-3.7, 13.4, 4.1), (-3.4, 14.4, 4.3), 3.0, 3.0, 'rp'),
          seg('rib_ring1', 'prop_back', (1.8, 23.0, 7.0), (2.6, 23.9, 7.1), 2.8, 2.9, 'cl')]
    # 頭: 禿げ頭・藍の鉢巻き（後ろで結ぶ）・白い横と後ろの髪・眉・口髭・顎髭
    hd = head(FACE, P)
    draw(hd, 'up', lambda x, y, w, h: 'a' if (x, y) in ((4, 5), (5, 5), (11, 8), (9, 12), (10, 12)) else ('l' if y in (2, 3) and 3 < x < 12 else '.'), {'a': '#a86a50', 'l': '#e0a888'})
    b.append(hd)
    band = Box('band', 'head', [-4.3, 27.6, -4.3], [4.3, 29.0, 4.3], 'tb')
    for f in ('north', 'south', 'east', 'west'):
        draw(band, f, lambda x, y, w, h: 'w' if (x % 4 == 1 and y == 1) else '.', {'w': '#e8ecf4'})
    b += [band,
          Box('band_knot', 'hairB', [-1.0, 27.4, 4.1], [1.0, 29.2, 5.0], 'tb'),
          rod3('band_tail', 'hairB', (0.4, 27.8, 4.7), (1.4, 25.8, 5.8), 1.0, 0.4, 'tb'),
          Box('hair_side_l', 'head', [3.8, 23.4, -1.6], [4.6, 27.6, 4.0], 'wh'),
          Box('hair_back', 'head', [-4.4, 23.2, 3.6], [4.4, 27.6, 4.5], 'wh'),
          Box('brow_l', 'head', [0.9, 26.6, -4.6], [3.6, 27.4, -3.9], 'wh'),
          Box('stache_l', 'head', [0.0, 23.6, -4.7], [3.4, 24.8, -3.9], 'wh'),
          Box('beard', 'head', [-2.4, 20.6, -4.6], [2.4, 23.0, -3.6], 'wh'),
          Box('beard_tip', 'head', [-1.4, 19.8, -4.4], [1.4, 20.8, -3.8], 'wh')]
    out = list(b)
    for x in b:
        if x.name in ('gaiter_l', 'gaiter_tie_l', 'collar_l', 'pouch_l', 'pouch_bone_l', 'roll_l', 'hair_side_l', 'brow_l', 'stache_l'):
            out.append(mir(x))
    return out


if __name__ == '__main__':
    run(NAME, model(), MATS)
