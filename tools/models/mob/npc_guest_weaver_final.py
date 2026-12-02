# -*- coding: utf-8 -*-
"""機織り（npc_guest_weaver）の箱の模型（12/02、手順 1 のラフ。組 npc13）。
  python -I tools/models/mob/npc_guest_weaver_final.py <出力フォルダ>
雷の地（三章）の織り手の女。雷が窓から入って織り機の鉄の針だけを溶かした（台詞 guest_weaver・クエスト ch3_weaver）。
形: 茜の頭巾（後ろで結んで短い端 2 本）/ 黄土の肩掛け / 藍のふくらはぎ丈の長衣、裾に「翼の形」の織り模様の帯 /
背に横へはみ出す織った布の巻き（茜に黄土の山形）/ 左手で溶けた鉄の針を掲げて見せ、右手に木の杼（ひ）。
色: 藍・黄土・茜。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box  # noqa: E402
from npc13_kit import M, pair, arm, legs, head, run, pivots, draw, rod3, sym, mir  # noqa: E402

NAME = 'npc_guest_weaver'
PV = pivots(NAME)

MATS = {
    'dr': M('#141a38', '#5e6eaa', 'cloth'),
    'wv': M('#5a4418', '#ecd28a', 'cloth', 0.2),
    'sh': M('#5a3a10', '#d8a848', 'cloth'),
    'hs': M('#3a0e0c', '#c4523e', 'cloth'),
    'sk': M('#6a4030', '#e0aa88', 'plain', 0.2),
    'hr': M('#120a08', '#4a3020', 'hair'),
    'lg': M('#14121a', '#3e3a48', 'cloth'),
    'bt': M('#100a06', '#4e3826', 'leather', 0.5),
    'lt': M('#1e120a', '#7a5434', 'leather', 0.5),
    'wd': M('#2a1a0e', '#a07444', 'wood', 0.5),
    'ir': M('#1e2228', '#b4bcc8', 'metal', 0.4),
    'sl': M('#1a0e0a', '#7a5444', 'metal', 0.4),
}

P = {'h': '#3a2416', 's': '#d8a284', 'b': '#4a2c1a', 'k': '#1a1010', 'K': '#34466a', 'w': '#f4f0e8',
     'd': '#b07a5c', 'c': '#d88a74', 'l': '#8a4e40', 'm': '#a0504a', 'r': '#b8806a'}

FACE = sym([
    'hhhhhhhh',
    'hhhhhhhh',
    'hhhhhhhh',
    'hhhhhhhh',
    'hhhhhsss',
    'hssbbbss',
    'hsssssss',
    'hsskkkss',
    'hssKwKss',
    'hssrssss',
    'hssssssd',
    'hscsssss',
    'hsssssss',
    'hssssslm',
    'ssssssss',
    'ssssssss',
])

# 翼の山形（雷の晩に勝手に出る模様）
def wing(x, y, w, h, period=6):
    k = (x + y) % period == 0 or (x - y) % period == 0
    return 'a' if k else '.'


def model():
    b = legs('lg', 'bt', boot_top=3.0)
    torso = Box('torso', 'body', [-4.2, 11.6, -2.2], [4.2, 21.8, 2.2], 'dr')
    # 胸の前の合わせ: 黄土の縁 2 本
    draw(torso, 'north', lambda x, y, w, h: 'e' if x in (w // 2 - 2, w // 2 + 1) and y > 4 else '.', {'e': '#c89a40'})
    b += [torso,
          Box('sash', 'body', [-4.4, 12.0, -2.5], [4.4, 13.8, 2.5], 'hs'),
          Box('sash_knot', 'body', [1.6, 11.0, -2.9], [3.4, 13.4, -2.3], 'hs')]
    # 長衣の裾: 上の段は hem、下の広がる段は左右の脚の骨に半分ずつ（歩きの ±22° で脚が裾を突き抜けないように）
    b += [Box('skirt', 'hem', [-4.6, 8.2, -3.0], [4.6, 12.0, 3.0], 'dr')]
    lo = [Box('skirt_lo_l', 'legL', [0.0, 4.0, -3.7], [5.0, 8.8, 3.7], 'dr')]
    band = Box('skirt_band_l', 'legL', [-0.05, 2.8, -3.8], [5.1, 4.6, 3.8], 'wv')
    for f in ('north', 'south', 'east', 'west'):
        draw(band, f, lambda x, y, w, h: wing(x, y, w, h, 4), {'a': '#2a3468'})
    lo.append(band)
    b += lo + [mir(x) for x in lo]
    # 肩掛け（黄土）: 肩の輪・背の三角・前の垂れ 2 本
    shawl = Box('shawl', 'body', [-4.8, 18.8, -2.8], [4.8, 22.0, 2.8], 'sh')
    for f in ('north', 'south', 'east', 'west'):
        draw(shawl, f, lambda x, y, w, h: 'r' if y == h - 2 and x % 2 == 0 else '.', {'r': '#8a2e20'})
    b += [shawl,
          Box('shawl_back', 'body', [-3.6, 15.0, 2.2], [3.6, 19.0, 2.9], 'sh'),
          Box('shawl_back2', 'body', [-1.8, 13.4, 2.2], [1.8, 15.2, 2.8], 'sh'),
          Box('shawl_f_l', 'body', [1.0, 15.2, -2.9], [2.8, 19.0, -2.3], 'sh')]
    # 腕: 左は胸の前へ上げて針を見せる、右は脇で杼
    b += arm(PV, 'L', 'dr', 'sh', 'sk', w=2.8, ux=5.4)
    b += arm(PV, 'R', 'dr', 'sh', 'sk', w=2.8, ux=-5.5)
    # 溶けた鉄の針（受け口 prop_l）: 細く長い軸。先は溶けて外へ折れ、焼けた色で垂れる（塊の頭は付けない＝槌に見えないように）
    hx, hy, hz = PV['prop_l']
    top = (hx + 0.9, hy + 8.6, hz - 1.4)
    bend = (hx + 2.6, hy + 7.6, hz - 1.6)
    b += [rod3('needle', 'prop_l', (hx, hy - 0.6, hz - 0.4), top, 0.7, 0.7, 'ir'),
          rod3('needle_bend', 'prop_l', (top[0] - 0.2, top[1] - 0.2, top[2]), bend, 0.7, 0.7, 'sl'),
          rod3('needle_drip', 'prop_l', (bend[0] - 0.1, bend[1] + 0.2, bend[2]), (bend[0] + 0.2, bend[1] - 1.6, bend[2]), 0.6, 0.6, 'sl')]
    # 木の杼（受け口 prop_r）: 舟の形、中に黄土の糸の管
    rx, ry, rz = PV['prop_r']
    b += [Box('shuttle', 'prop_r', [rx - 0.9, ry - 1.4, rz - 3.8], [rx + 0.9, ry + 0.0, rz + 2.2], 'wd'),
          Box('shuttle_tip_f', 'prop_r', [rx - 0.5, ry - 1.1, rz - 5.0], [rx + 0.5, ry - 0.3, rz - 3.6], 'wd'),
          Box('shuttle_tip_b', 'prop_r', [rx - 0.5, ry - 1.1, rz + 2.0], [rx + 0.5, ry - 0.3, rz + 3.2], 'wd'),
          Box('bobbin', 'prop_r', [rx - 0.6, ry - 0.3, rz - 2.2], [rx + 0.6, ry + 0.4, rz + 0.6], 'sh')]
    # 背の布の巻き（茜に黄土の山形）と負い紐
    bolt = Box('bolt', 'prop_back', [-6.6, 17.4, 2.4], [6.6, 20.8, 5.8], 'hs')
    for f in ('north', 'south', 'up', 'down'):
        draw(bolt, f, lambda x, y, w, h: 'a' if (x % 8 in (0, 7) or (x + y) % 8 == 4 or (x - y) % 8 == 4) else '.', {'a': '#d8a848'})
    for f in ('east', 'west'):
        draw(bolt, f, lambda x, y, w, h: 'a' if max(abs(2 * x - w + 1), abs(2 * y - h + 1)) in (1, 5) else '.', {'a': '#6a1a14'})
    b += [bolt,
          Box('bolt_tie_l', 'prop_back', [3.0, 17.2, 2.2], [4.0, 21.0, 6.0], 'lt'),
          Box('strap_l', 'body', [1.6, 13.0, -2.6], [2.6, 21.9, 2.6], 'lt')]
    # 頭: 顔・前髪・茜の頭巾（後ろで結ぶ）
    b.append(head(FACE, P))
    b += [Box('scarf', 'head', [-4.4, 27.4, -4.4], [4.4, 29.8, 4.4], 'hs'),
          Box('scarf_top', 'head', [-3.4, 29.6, -3.2], [3.4, 30.5, 3.9], 'hs'),
          Box('scarf_back', 'head', [-4.4, 22.6, 0.6], [4.4, 27.6, 4.4], 'hs'),
          Box('scarf_side_l', 'head', [3.9, 23.6, -2.4], [4.4, 27.6, 0.8], 'hs'),
          Box('scarf_rim', 'head', [-4.5, 27.2, -4.6], [4.5, 27.9, -4.2], 'sh'),
          Box('knot', 'hairB', [-1.3, 25.6, 4.2], [1.3, 27.6, 5.6], 'hs'),
          rod3('tail_a', 'hairB', (0.6, 26.2, 5.0), (1.8, 23.0, 6.6), 1.4, 0.5, 'hs'),
          rod3('tail_b', 'hairB', (-0.6, 26.2, 5.0), (-1.6, 23.6, 6.2), 1.2, 0.5, 'hs')]
    return b + [mir(x) for x in b if x.name in ('shawl_f_l', 'strap_l', 'scarf_side_l', 'bolt_tie_l')]


if __name__ == '__main__':
    run(NAME, model(), MATS)
