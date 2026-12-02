# -*- coding: utf-8 -*-
"""灯り番のミオ（npc_survivor_bone）の箱の模型（12/02、手順 1 のラフ。組 npc16）。
  python -I tools/models/mob/npc_survivor_bone_final.py <出力フォルダ>
淵の骨の層の野営に残った探掘隊の灯り番の若い女（doc 36。「灯してるよ。消したら、誰かが帰り道をなくすから」）。
形: 栗色の短い切り揃えの髪（肩に届かない）・不安げな眉・頬の煤 / 足首までの青緑の長衣（足は靴先だけ）/
両手で前に提げる角灯 / 背に自分の背丈より高い灯り竿（右の背に縦に負い、先が鉤に曲がる）/ 腰の左に油の瓶、右に火口の袋。
色: 青緑の長衣・生成りの襟と袖口・茶の革・鉄の灯り具。光る所は角灯の火だけ（隊の灯り）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, seg  # noqa: E402
from ash_kit import draw  # noqa: E402
from npc_ember_kit import M, face_box, pair, pivots, rod_x, run  # noqa: E402

NAME = 'npc_survivor_bone'
PV = pivots(NAME)

MATS = {
    'sk': M('#7a4a34', '#f0c8a8', 'plain', 0.2),
    'hr': M('#2a140c', '#9a5a32', 'hair', 0.3),
    'rb': M('#0e2624', '#5e9a90'),
    'cw': M('#7a7058', '#f0e6cc', 'cloth', 0.3),
    'lt': M('#22160e', '#8a6440', 'leather', 0.5),
    'bt': M('#120c08', '#5a3e28', 'leather', 0.5),
    'ir': M('#121418', '#7a828e', 'metal', 0.4),
    'br': M('#4a3008', '#e0b858', 'metal', 0.4),
    'wd': M('#2a1a0e', '#9a6c40', 'wood', 0.5),
    'fl': M('#c04808', '#fff0a0', 'plain', 0.2, glow=True),
    'gs': M('#3a4a48', '#a8c8c0', 'plain', 0.2),
}

P = {'s': '#ecc0a0', 'S': '#f6d2b6', 'd': '#c8987a', 'h': '#7a4426', 'H': '#a8683e', 'k': '#3a2016', 'w': '#f8f4ec',
     'e': '#4a3020', 'E': '#c89a50', 'c': '#f0a094', 'm': '#a85a50', 'g': '#8a8078'}

FACE = [
    'hhhhhhhhhhhhhhhh',
    'hhHhhhhhhhhhhHhh',
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hhhhHhhhhhhHhhhh',
    'hssssssssssssssh',
    'hssssksssskssssh',
    'hskkksssssskkksh',
    'hskkkksssskkkksh',
    'hswEeksssskeEwsh',
    'hssssssssssssssh',
        'hsccsssddssgcgsh',
    'hssssssssssssssh',
    'hssssssmmssssssh',
    'hssssssssssssssh',
    'hdssssssssssssdh',
]


def hold_arm(side):
    """縦の上腕・肘から受け口の手へ斜めの前腕（seg。x も寄る）・袖口・手"""
    s = 1 if side == 'L' else -1
    ex, ey, ez = PV['fore' + side]
    hx, hy, hz = PV['prop_' + side.lower()]
    b = [Box(f'upper_{side.lower()}', 'arm' + side, [min(4.0 * s, 7.0 * s), ey - 1.0, -1.6], [max(4.0 * s, 7.0 * s), 21.8, 1.8], 'rb'),
         seg(f'fore_{side.lower()}', 'fore' + side, (5.5 * s, ey + 1.0, ez + 0.6), (hx + 0.8 * s, hy + 0.4, hz + 0.8), 2.8, 2.8, 'rb'),
         seg(f'cuff_{side.lower()}', 'fore' + side, (hx + 1.8 * s, hy + 0.9, hz + 2.0), (hx + 1.0 * s, hy + 0.5, hz + 1.0), 3.1, 3.1, 'cw'),
         Box(f'hand_{side.lower()}', 'prop_' + side.lower(), [hx - 1.1, hy - 1.2, hz - 1.2], [hx + 1.1, hy + 1.0, hz + 1.2], 'sk')]
    return b


def glass(x, y, w, h):
    """角灯の窓: 鉄の格子の縦 1 本と、炎の芯の明るい所"""
    if x == w // 2 and 1 < y < h - 1:
        return 'k'
    if abs(x - w // 2 + 0.5) <= 1.5 and h // 2 <= y <= h - 3:
        return 'F'
    return '.'


def model():
    # 足首までの長衣: 脚の箱は無く、靴先だけ
    b = [Box('shoe_l', 'legL', [0.1, 0, -2.8], [3.8, 1.6, 1.4], 'bt'),
         Box('shoe_r', 'legR', [-3.8, 0, -2.8], [-0.1, 1.6, 1.4], 'bt')]
    torso = Box('torso', 'body', [-4.0, 11.8, -2.2], [4.0, 21.6, 2.2], 'rb')
    draw(torso, 'north', lambda x, y, w, h: 'c' if y < 3 and abs(x - w / 2 + 0.5) < 3 - y * 0.6 + 1.6 else ('k' if x == w // 2 and y > 2 else '.'),
         {'c': '#f0e6cc', 'k': '#0e2624'})
    b += [torso,
          Box('collar', 'body', [-3.4, 20.6, -2.6], [3.4, 21.8, 2.6], 'cw'),
          Box('belt', 'body', [-4.2, 11.6, -2.5], [4.2, 13.0, 2.5], 'lt'),
          Box('buckle', 'body', [-0.8, 11.4, -2.8], [0.8, 13.2, -2.3], 'br')]
    up = Box('robe_up', 'hem', [-4.2, 5.6, -2.6], [4.2, 11.9, 2.6], 'rb')
    lo = Box('robe_lo', 'hem', [-4.6, 1.2, -3.0], [4.6, 6.0, 3.0], 'rb')
    draw(up, 'north', lambda x, y, w, h: 'k' if x == w // 2 else '.', {'k': '#0e2624'})
    draw(lo, 'north', lambda x, y, w, h: 'c' if y >= h - 2 else ('k' if x == w // 2 else '.'), {'k': '#0e2624', 'c': '#f0e6cc'})
    for f in ('south', 'east', 'west'):
        draw(lo, f, lambda x, y, w, h: 'c' if y >= h - 2 else '.', {'c': '#f0e6cc'})
    b += [up, lo]
    # 腰の左に油の瓶、右に火口の袋
    b += [Box('flask', 'body', [4.1, 8.4, -1.4], [5.5, 11.8, 1.0], 'gs'),
          Box('flask_cap', 'body', [4.4, 11.6, -0.9], [5.2, 12.6, 0.5], 'br'),
          Box('pouch', 'body', [-5.6, 8.8, -1.6], [-4.1, 11.8, 1.4], 'lt'),
          Box('pouch_flap', 'body', [-5.8, 10.8, -1.8], [-4.0, 12.0, 1.6], 'lt')]
    # 腕: 両手で前に角灯を提げる
    b += hold_arm('L') + hold_arm('R')
    # 角灯（右手の受け口。両手は輪を握る）
    hx, hy, hz = PV['prop_r']
    cx, cz = 0.0, hz
    lamp = Box('lamp_glass', 'prop_r', [cx - 1.8, hy - 6.4, cz - 1.8], [cx + 1.8, hy - 2.4, cz + 1.8], 'fl')
    for f in ('north', 'south', 'east', 'west'):
        draw(lamp, f, glass, {'k': '#2a2420', 'F': '#fffce0'}, 'F')
    b += [lamp,
          Box('lamp_cap', 'prop_r', [cx - 2.2, hy - 2.6, cz - 2.2], [cx + 2.2, hy - 1.6, cz + 2.2], 'ir'),
          Box('lamp_top', 'prop_r', [cx - 1.0, hy - 1.8, cz - 1.0], [cx + 1.0, hy - 1.0, cz + 1.0], 'ir'),
          Box('lamp_ring', 'prop_r', [cx - 2.4, hy - 1.2, cz - 0.3], [cx + 2.4, hy + 0.2, cz + 0.3], 'br'),
          Box('lamp_base', 'prop_r', [cx - 2.2, hy - 7.2, cz - 2.2], [cx + 2.2, hy - 6.2, cz + 2.2], 'ir'),
          Box('lamp_drop', 'prop_r', [cx - 0.6, hy - 8.0, cz - 0.6], [cx + 0.6, hy - 7.0, cz + 0.6], 'br')]
    for k, (dx, dz) in enumerate(((-2.0, -2.0), (2.0, -2.0), (-2.0, 2.0), (2.0, 2.0))):
        b.append(Box(f'lamp_post{k}', 'prop_r', [cx + dx - 0.3, hy - 6.4, cz + dz - 0.3], [cx + dx + 0.3, hy - 2.4, cz + dz + 0.3], 'ir'))
    # 背の灯り竿（右の背に縦。頭が回っても当たらない所）
    px, pz = -6.4, 3.8
    b += [Box('pole', 'prop_back', [px - 0.5, 4.0, pz - 0.5], [px + 0.5, 33.0, pz + 0.5], 'wd'),
          seg('pole_hook', 'prop_back', (px, 32.6, pz), (px - 2.6, 34.4, pz), 0.9, 0.9, 'ir'),
          seg('pole_hook2', 'prop_back', (px - 2.4, 34.6, pz), (px - 3.2, 32.4, pz), 0.8, 0.8, 'ir'),
          Box('pole_band', 'prop_back', [px - 0.7, 18.8, pz - 0.7], [px + 0.7, 19.8, pz + 0.7], 'lt'),
          seg('pole_strap', 'prop_back', (px + 0.2, 19.3, pz - 0.6), (4.2, 12.6, 2.6), 0.9, 0.6, 'lt')]
    # 頭: 切り揃えの短い髪（顎の高さで止め、肩に当てない）
    b.append(face_box(FACE, P))
    fr = Box('fringe', 'head', [-4.3, 26.8, -4.5], [4.3, 28.8, -3.9], 'hr')
    draw(fr, 'north', lambda x, y, w, h: 'k' if x % 4 == 1 and y >= 1 else ('H' if y == 0 else '.'), {'k': '#4a2414', 'H': '#b87848'})
    b += [fr, Box('hair_top', 'head', [-4.3, 28.6, -4.3], [4.3, 30.0, 4.3], 'hr'),
          Box('hair_side_l', 'head', [3.8, 22.6, -3.4], [4.6, 28.8, 4.3], 'hr'),
          Box('hair_back', 'hairB', [-4.5, 22.8, 3.8], [4.5, 28.8, 4.6], 'hr'),
          Box('pin_l', 'head', [4.4, 26.4, -2.4], [4.8, 27.6, -0.8], 'br')]
    return pair(b, ('hair_side_l', 'pin_l'))


if __name__ == '__main__':
    run(NAME, model(), MATS)
