# -*- coding: utf-8 -*-
"""苔守のミドリ（npc_guest_windmill_mossguard）の箱の模型（12/02、手順 1 のラフ。組 npc14）。
  python -I tools/models/mob/npc_guest_windmill_mossguard_final.py <出力フォルダ>
南西の風車の里の娘。雷を吸って青く光る南の苔祠の苔を守る（町の頼み「晴れた日の雷鳴」）。前は -Z。骨は今の geo のまま。
形: 先の尖った頭巾（先が後ろへ垂れ、上に苔の房）/ 肩を覆う苔の段の肩掛け（裾がぎざぎざ）と背の長い暗い外套 /
ふくらはぎまでの裾 / 背に斜めに負った避雷の杖（頂きに銅の輪と針）/ 左手に提げた苔の瓶。
色: 衣は灰緑 / 肩掛けは黄緑の苔 / 外套は暗い深緑 / 杖は木と銅 / 光る所は瓶の中の苔（雷を吸った青）だけ。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, seg  # noqa: E402
from ash_kit import draw, rod_x  # noqa: E402
from npc_ember_kit import M, pivots, arm, legs, face_box, pair, run  # noqa: E402

NAME = 'npc_guest_windmill_mossguard'

MATS = {
    'dr': M('#242c2c', '#a0aca4', 'cloth', 0.3),     # 灰緑の衣
    'mo': M('#22401a', '#b8d870', 'hair', 0.5),      # 苔の肩掛け
    'cl': M('#0e1a14', '#4c6a50', 'cloth', 0.3),     # 暗い深緑の外套・頭巾
    'rp': M('#3a2a14', '#c8a868', 'cloth', 0.3),     # 縄の帯
    'pn': M('#16201a', '#56685a', 'cloth', 0.3),     # 脚
    'bt': M('#140c08', '#6a4a32', 'leather', 0.5),   # 巻いた靴
    'sk': M('#7a5240', '#f4caa8', 'plain', 0.2),
    'wd': M('#24160a', '#8a6236', 'wood', 0.4),
    'cu': M('#4a2010', '#f0a868', 'metal', 0.5),     # 銅
    'gs': M('#10282e', '#5a8a92', 'plain', 0.3),     # 瓶の硝子の縁
    'gm': M('#0a3a6a', '#a8f4ff', 'plain', 0.3, glow=True),  # 雷を吸った苔
}

P = {'s': '#f0c4a2', 'l': '#c8987a', 'h': '#1c3020', 'H': '#2e4a30', 'w': '#f4f4ee', 'e': '#2a7a5a',
     'b': '#24361e', 'n': '#d4a080', 'm': '#a85a4a', 'r': '#eea898'}

FACE = [
    'hhhhhhhhhhhhhhhh',
    'hhHhhhHhhhhHhhhh',
    'hhhhHhhhhhhhHhhh',
    'shhhhssshhhhhhhs',
    'ssshssssssshhsss',
    'ssssssssssssssss',
    'ssbbbssssssbbbss',
    'ssssssssssssssss',
    'sswessssssssewss',
    'sseesssssssseess',
    'ssssssslnsssssss',
    'srrssssnnssssrrs',
    'ssssssssssssssss',
    'ssssssmmmmssssss',
    'sssssssssssssssl',
    'lsssssssssssssll',
]

SIDE = ('hood_cheek_l', 'wrap_l', 'tuft_l', 'mantle_side_l')


def fringe(dark):
    """下の縁に苔の垂れ（歯の形）を描く"""
    def fn(x, y, w, h):
        k = (x // 2) % 3
        if y >= h - 1 - k:
            return 'd'
        return '.'
    return fn, {'d': dark}


def model():
    pv = pivots(NAME)
    b = [face_box(FACE, P)]
    b += [
        # 頭巾: 両脇・後ろ・上、額の上の縁、後ろへ垂れる尖った先、上の苔の房
        Box('hood', 'head', [-4.6, 21.8, -3.6], [4.6, 30.4, 4.6], 'cl'),
        Box('hood_rim', 'head', [-4.8, 29.0, -4.6], [4.8, 30.8, -3.4], 'cl'),
        Box('hood_cheek_l', 'head', [3.8, 21.8, -4.5], [4.8, 29.2, -3.4], 'cl'),
        rod_x('hood_tip', 'hairB', (0, 28.8, 3.4), (0, 24.0, 6.6), 3.8, 2.6, 'cl'),
        rod_x('hood_tip2', 'hairB', (0, 24.8, 6.2), (0, 21.8, 6.8), 2.2, 1.8, 'cl'),
        Box('tuft_l', 'head', [0.4, 30.2, -2.6], [3.6, 31.4, 1.6], 'mo'),
        Box('tuft_c', 'head', [-2.2, 30.2, -0.8], [1.2, 31.8, 3.2], 'mo'),
        # 苔の肩掛け（2 段）と前の留め
        Box('mantle', 'body', [-5.4, 17.6, -2.9], [5.4, 22.0, 2.9], 'mo'),
        Box('mantle_lo', 'body', [-4.6, 15.4, -2.6], [4.6, 18.2, 2.6], 'mo'),
        Box('clasp', 'body', [-0.9, 19.0, -3.2], [0.9, 20.6, -2.8], 'cu'),
        # 背の長い暗い外套（ふくらはぎまで、hem で揺れる）
        Box('cloak', 'body', [-4.6, 11.0, 2.2], [4.6, 18.4, 3.4], 'cl'),
        Box('cloak_lo', 'hem', [-4.8, 4.6, 2.6], [4.8, 11.4, 3.8], 'cl'),
        # 胴・縄の帯・裾（広がる）
        Box('torso', 'body', [-4.1, 11.6, -2.1], [4.1, 21.6, 2.1], 'dr'),
        Box('belt', 'body', [-4.3, 11.4, -2.4], [4.3, 12.6, 2.4], 'rp'),
        Box('belt_knot', 'body', [-2.4, 9.0, -2.7], [-1.4, 12.2, -2.3], 'rp'),
        Box('skirt', 'hem', [-4.4, 6.6, -2.6], [4.4, 11.8, 2.6], 'dr'),
        Box('skirt_lo', 'hem', [-4.8, 5.0, -3.0], [4.8, 7.2, 3.0], 'dr'),
    ]
    b += arm(pv, 'L', 'dr', 'sk', cuff='mo')
    b += arm(pv, 'R', 'dr', 'sk', cuff='mo')
    b += legs('pn', 'bt', boot_top=5.0)
    b += [Box('wrap_l', 'legL', [-0.3, 2.6, -2.5], [4.2, 3.4, 2.4], 'rp')]
    by = {x.name: x for x in b}
    for nm in ('mantle', 'mantle_lo'):
        fn, pal = fringe('#2a4a1c')
        for f in ('north', 'south', 'east', 'west'):
            draw(by[nm], f, fn, pal)
    fn, pal = fringe('#16241a')
    for f in ('north', 'south', 'east', 'west'):
        draw(by['skirt_lo'], f, fn, {'d': '#2a4632'})
        draw(by['cloak_lo'], f, fn, pal)
    # 左手（前へ出した手）に提げた苔の瓶: 取っ手が手の中、銅の蓋、硝子の縁の中で苔が光る
    hx, hy, hz = pv['prop_l']
    cx = (pv['foreL'][0] + hx) / 2 + 0.6
    b += [
        Box('jar_handle', 'prop_l', [cx - 0.3, hy - 2.6, hz - 0.3], [cx + 0.3, hy + 0.2, hz + 0.3], 'cu'),
        Box('jar_lid', 'prop_l', [cx - 2.0, hy - 3.2, hz - 2.0], [cx + 2.0, hy - 2.4, hz + 2.0], 'cu'),
        Box('jar', 'prop_l', [cx - 1.8, hy - 7.6, hz - 1.8], [cx + 1.8, hy - 3.0, hz + 1.8], 'gm'),
        Box('jar_base', 'prop_l', [cx - 2.0, hy - 8.0, hz - 2.0], [cx + 2.0, hy - 7.2, hz + 2.0], 'gs'),
    ]
    by = {x.name: x for x in b}
    for f in ('north', 'south', 'east', 'west'):
        draw(by['jar'], f, lambda x, y, w, h: 'g' if x in (0, w - 1) or y == 0 else ('k' if (x + y) % 5 == 0 else '.'),
             {'g': '#3a6a74', 'k': '#e8ffff'}, 'k')
    # 避雷の杖は背に斜めに負う（右手は話すとき大きく上がるので持たせない）。頂きに銅の輪と細い針
    top = (3.0, 31.0, 3.9)
    tx, ty, tz = top
    b += [
        seg('staff', 'prop_back', [-2.6, 7.4, tz], [tx, ty, tz], 1.0, 1.0, 'wd'),
        seg('staff_moss', 'prop_back', [0.9, 21.0, tz], [1.5, 23.8, tz], 1.6, 1.6, 'mo'),
        Box('ring_l', 'prop_back', [tx + 1.0, ty, tz - 0.4], [tx + 1.8, ty + 3.2, tz + 0.4], 'cu'),
        Box('ring_r', 'prop_back', [tx - 1.8, ty, tz - 0.4], [tx - 1.0, ty + 3.2, tz + 0.4], 'cu'),
        Box('ring_top', 'prop_back', [tx - 1.8, ty + 2.6, tz - 0.4], [tx + 1.8, ty + 3.4, tz + 0.4], 'cu'),
        Box('ring_bot', 'prop_back', [tx - 1.8, ty - 0.2, tz - 0.4], [tx + 1.8, ty + 0.6, tz + 0.4], 'cu'),
        Box('spike', 'prop_back', [tx - 0.3, ty + 3.0, tz - 0.3], [tx + 0.3, ty + 6.2, tz + 0.3], 'cu'),
        Box('strap_ring', 'body', [-1.2, 11.2, 3.3], [1.2, 12.8, 4.5], 'rp'),
    ]
    out = pair(b, SIDE)
    # 手が受け口に合うかの確かめ
    for nm, pb in (('hand_l', 'prop_l'), ('hand_r', 'prop_r')):
        h = next(x for x in out if x.name == nm)
        c = [(h.frm[i] + h.to[i]) / 2 for i in range(3)]
        d = sum((c[i] - pv[pb][i]) ** 2 for i in range(3)) ** 0.5
        assert d < 1.5, (nm, c, pv[pb], d)
    return out


if __name__ == '__main__':
    run(NAME, model(), MATS)
