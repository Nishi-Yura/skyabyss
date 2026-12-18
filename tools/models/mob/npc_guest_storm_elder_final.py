# -*- coding: utf-8 -*-
"""風待の里の長（npc_guest_storm_elder）の箱の模型（12/02、手順 1 のラフ。組 npc11）。
  python -I tools/models/mob/npc_guest_storm_elder_final.py <出力フォルダ>
雷の峰のふもと、風待の里をまとめる年寄りの女（台詞 guest_storm_elder。祖先の風の民は銅の柱で雷を地へ逃がした）。前は -Z。
形: 背より高い杖の先に、銅の針金を巻いた避雷の穂（祖先の柱の小さな写し）と空色の吹き流し / 白髪を頭の上で高く結い、銅の輪で留める /
結い髪から腰まで垂れる空色の風の紐 2 本 / 足首までの紫の長衣、裾と肩掛けの縁に稲妻の折れ線 / 生成りの広い肩掛けと太い帯。
顔は細い笑い目・白い眉・目尻と口元の皺・赤い頬。
色: 紫の長衣・生成りの肩掛け・銅・空色。光る所はない（銅の明るい縁で読ませる）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box  # noqa: E402
from ash_kit import draw  # noqa: E402
from npc_ember_kit import M, arm, legs, face_box, pair, pivots, run  # noqa: E402

NAME = 'npc_guest_storm_elder'
PV = pivots(NAME)

MATS = {
    'rb': M('#1e0e22', '#8a5a8e', 'cloth', 0.3),     # 紫の長衣
    'cr': M('#5e5440', '#eee4c8', 'cloth', 0.3),     # 生成りの肩掛け・帯
    'cu': M('#3a1408', '#f0a060', 'metal', 0.4),     # 銅
    'sb': M('#2a4a6a', '#c8e8f8', 'cloth', 0.3),     # 空色の紐
    'sk': M('#6a4434', '#dcae8c', 'plain', 0.2),
    'hr': M('#8a8886', '#f8f6f2', 'hair', 0.4),
    'wd': M('#1e140c', '#7a5a38', 'wood', 0.5),
    'bt': M('#140c08', '#4a3626', 'leather', 0.5),
}

P = {'h': '#e8e6e2', 'H': '#bcbab6', 's': '#d4a684', 'd': '#a87458', 'k': '#3a2418', 'r': '#e08a7a', 'm': '#7a3a30', 'W': '#f8f6f2'}
FACE = [
    'hhhhhhhhhhhhhhhh',
    'hhhhhHhhhhHhhhhh',
    'hhhHhhhhhhhhHhhh',
    'hHssssssssssssHh',
    'hsWWWssssssWWWsh',
    'hssssssssssssssh',
    'hdkkksssssskkkdh',
    'hssdsssssssssdsh',
    'hssssssddssssssh',
    'hrrssssddssssrrh',
    'hrrsdssssssdsrrh',
    'hssssdmmmmdssssh',
    'hssssssssssssssh',
    'sssssdsddsdsssss',
    'ssssssssssssssss',
    'ssssssssssssssss',
]
ZIG = {'z': '#f0a060', 'Z': '#5a2a10'}


def zig(band_y0):
    """稲妻の折れ線（帯の上端 band_y0 からの 4 画素の高さ、下の端から数える）"""
    def fn(x, y, w, h):
        yy = y - (h - band_y0)
        if 0 <= yy < 4:
            t = x % 6
            peak = t if t < 3 else 6 - t
            return 'z' if yy == peak else ('Z' if yy == peak + 1 else '.')
        return '.'
    return fn


def model():
    b = legs('rb', 'bt', boot_top=2.0)
    robe = Box('robe', 'body', [-4.4, 11.4, -2.4], [4.4, 21.6, 2.4], 'rb')
    draw(robe, 'north', lambda x, y, w, h: 'k' if x == w // 2 + 2 - (y // 4) % 2 else '.', {'k': '#3a1a3e'})
    skirt = Box('robe_skirt', 'hem', [-4.9, 0.6, -2.9], [4.9, 12.0, 2.9], 'rb')
    for f in ('north', 'south', 'east', 'west'):
        draw(skirt, f, zig(6), ZIG)
    shawl = Box('shawl', 'body', [-5.4, 16.6, -3.1], [5.4, 21.8, 3.1], 'cr')
    for f in ('north', 'south', 'east', 'west'):
        draw(shawl, f, zig(5), {'z': '#8a5a8e', 'Z': '#4a2a4e'})
    b += [robe, skirt, shawl,
          Box('shawl_collar', 'body', [-3.6, 21.0, -3.3], [3.6, 22.6, 3.3], 'cr'),
          Box('obi', 'body', [-4.7, 11.0, -2.7], [4.7, 13.8, 2.7], 'cr'),
          Box('obi_cord', 'body', [-4.8, 12.0, -2.9], [4.8, 12.6, 2.9], 'cu'),
          Box('obi_knot', 'body', [-1.2, 11.2, -3.4], [1.2, 13.6, -2.7], 'cu')]
    b += arm(PV, 'R', 'rb', 'sk', w=3.2, cuff='cr')
    b += arm(PV, 'L', 'rb', 'sk', w=3.2, cuff='cr')
    # 杖（右手。先に銅の避雷の穂）
    hx, hy, hz = PV['prop_r']
    cx = (PV['foreR'][0] + hx) / 2 - 0.6
    b += [Box('staff', 'prop_r', [cx - 0.55, hy - 11.4, hz - 0.55], [cx + 0.55, hy + 13.0, hz + 0.55], 'wd')]
    for i in range(5):
        w = 2.2 if i % 2 == 0 else 1.5
        y0 = hy + 12.4 + i * 1.0
        b.append(Box(f'coil{i}', 'prop_r', [cx - w / 2, y0, hz - w / 2], [cx + w / 2, y0 + 1.0, hz + w / 2], 'cu'))
    b += [Box('rod', 'prop_r', [cx - 0.4, hy + 17.0, hz - 0.4], [cx + 0.4, hy + 21.0, hz + 0.4], 'cu'),
          Box('rod_ring', 'prop_r', [cx - 1.0, hy + 18.6, hz - 1.0], [cx + 1.0, hy + 19.2, hz + 1.0], 'cu'),
          Box('rod_tip', 'prop_r', [cx - 0.2, hy + 20.8, hz - 0.2], [cx + 0.2, hy + 22.2, hz + 0.2], 'cu')]
    st = Box('staff_streamer', 'prop_r', [cx + 0.2, hy + 6.0, hz - 0.05], [cx + 2.2, hy + 12.4, hz + 0.05], 'sb', rim=False,
             rot=[0, 0, -10], pivot=[cx, hy + 12.4, hz])
    b.append(st)
    # 頭: 顔・白髪・高い結い髪と銅の輪・風の紐
    b.append(face_box(FACE, P))
    b += [Box('hair_back', 'hairB', [-4.3, 22.8, 3.7], [4.3, 29.0, 4.4], 'hr'),
          Box('hair_side_l', 'head', [3.8, 23.4, -3.0], [4.4, 29.4, 4.3], 'hr'),
          Box('hair_top', 'head', [-4.3, 29.0, -4.3], [4.3, 30.2, 4.3], 'hr'),
          Box('bun', 'head', [-2.2, 30.0, -1.4], [2.2, 34.4, 2.6], 'hr'),
          Box('bun_top', 'head', [-1.4, 34.2, -0.6], [1.4, 35.6, 1.8], 'hr'),
          Box('bun_ring0', 'head', [-2.5, 31.0, -1.7], [2.5, 31.8, 2.9], 'cu'),
          Box('bun_ring1', 'head', [-2.5, 32.8, -1.7], [2.5, 33.6, 2.9], 'cu'),
          Box('pin_l', 'head', [2.2, 33.6, 0.2], [4.6, 34.2, 0.8], 'cu')]
    for side, x0 in (('l', 1.2), ('r', -2.6)):
        s = Box(f'wind_band_{side}', 'hairB', [x0, 8.0, 4.3], [x0 + 1.4, 29.2, 4.7], 'sb',
                rot=[-6, 0, 4 if side == 'l' else -4], pivot=[x0 + 0.7, 29.2, 4.5])
        for f in ('north', 'south'):
            draw(s, f, lambda x, y, w, h: 'z' if y % 6 == 3 else '.', {'z': '#f0a060'})
        b.append(s)
    return pair(b, ('hair_side_l', 'pin_l'))


if __name__ == '__main__':
    run(NAME, model(), MATS)
