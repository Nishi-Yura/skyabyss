# -*- coding: utf-8 -*-
"""灯守見習いのミナト（npc_guest_lightvillage_apprentice）の箱の模型（12/02、手順 1 のラフ。組 npc08）。
  python -I tools/models/mob/npc_guest_lightvillage_apprentice_final.py <出力フォルダ>
潮の土地の外れの灯守の里の少年。北岬の灯守のあとを継ぎ、今夜から「九千と一」を数える（doc 40 の 3.3・頼み「九千の夜」）。前は -Z。
形: 後ろのつばが長い黄色の油布の雨帽子（前のつばは上へ反る）/ 茶色のはねた前髪・大きな目・そばかすの若い顔 /
紺の縄編みのセーター（裾はゴム編み）に橙の縞の襟巻き / 折り返したズボンと大きなゴム長 /
背に油を運ぶブリキの缶（注ぎ口と取っ手・黄色い札に灯の印）を肩の帯で / 左手に下げた角灯。
色: 紺 / 油布の黄 / 襟巻きの橙 / ブリキの灰 / 真鍮。光る所は角灯の硝子 1 か所（灯守の話なので）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, seg  # noqa: E402
from ferry_kit import pivots, pair, mat, fill, grid, forearm, save  # noqa: E402

NAME = 'npc_guest_lightvillage_apprentice'
PV = pivots(NAME)

MATS = {
    'sk': mat('#7a4a34', '#f0c4a0', noise=0.3),
    'hr': mat('#24160c', '#8a5a34', 'hair', 0.4),
    'sw': mat('#10172a', '#4a5c8c', 'cloth', 0.3),
    'yl': mat('#7a5a10', '#f8d850', 'plain', 0.3),
    'sc': mat('#5e1a0e', '#e46a3a', 'cloth', 0.3),
    'tr': mat('#3a3020', '#a8946a', 'cloth', 0.3),
    'tc': mat('#5a4a30', '#cebc92', 'cloth', 0.3),
    'bt': mat('#0e1210', '#3e4a44', 'plain', 0.4),
    'tn': mat('#262c32', '#b0bcc4', 'metal', 0.4),
    'br': mat('#4a2e0c', '#f0c870', 'metal', 0.4),
    'gl': mat('#c87818', '#fff4b0', 'plain', 0.2, glow=True),
    'lt': mat('#1c120a', '#6a4a30', 'leather', 0.5),
}

P = {
    'h': '#5a3a20', 'H': '#2e1e10', 's': '#e2ae88', 'b': '#4a2e18', 'e': '#1a1420', 'W': '#ffffff', 'f': '#b87252',
    'n': '#c88e6c', 'c': '#ec9a86', 'm': '#7a3424', 'K': '#0c1222', 'k': '#2a3658', 'o': '#f4e6c8', 'Y': '#f8d850',
    'y': '#a87a18', 'r': '#c84a20',
}

FACE = [
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hshhhshhhhshhhsh',
    'ssssssssssssssss',
    'sssbbbssssbbbsss',
    'ssseeWsssseeWsss',
    'ssseeesssseeesss',
    'ssfsfssnnssfsfss',
    'scc' + 's' * 10 + 'ccs',
    'ssssssssssssssss',
    'sssssmssssmsssss',
    'ssssssmmmmssssss',
    'ssssssssssssssss',
    'ssssssssssssssss',
    'ssssssssssssssss',
    'ssssssssssssssss',
]


def head():
    hd = Box('head', 'head', [-4, 21.6, -4], [4, 29.6, 4], 'sk')
    fill(hd, 'north', FACE, P)
    side = grid(16, 16, lambda x, y: 'h' if y < 3 or (x <= 6 and y < 12) else ('n' if (x in (8, 9) and 6 <= y <= 9) else '.'))
    fill(hd, 'east', side, P)
    fill(hd, 'west', [ln[::-1] for ln in side], P)
    fill(hd, 'south', grid(16, 16, lambda x, y: 'h' if y < 12 else ('H' if y == 12 else '.')), P)
    b = [hd]
    # 雨帽子: 丸い冠・前は上へ反るつば・脇の短いつば・後ろの長いつば（hairB で揺れる）・縫い目の線
    crown = Box('hat_crown', 'head', [-4.4, 28.0, -4.4], [4.4, 30.4, 4.4], 'yl')
    seam = grid(18, 5, lambda x, y: 'y' if y == 3 else '.')
    for f in ('north', 'south', 'east', 'west'):
        fill(crown, f, seam, P)
    b += [crown,
          Box('hat_top', 'head', [-3.0, 30.2, -3.0], [3.0, 31.2, 3.0], 'yl'),
          Box('brim_front', 'head', [-4.8, 28.3, -6.0], [4.8, 28.9, -4.2], 'yl', rot=[-20, 0, 0], pivot=[0, 28.6, -4.2]),
          Box('brim_back', 'hairB', [-5.2, 27.6, 3.8], [5.2, 28.3, 9.2], 'yl', rot=[-22, 0, 0], pivot=[0, 28.0, 4.0])]
    b += pair(Box('brim_l', 'head', [4.2, 28.0, -4.4], [5.4, 28.6, 4.4], 'yl', rot=[0, 0, -12], pivot=[4.2, 28.3, 0]))
    # 脇の髪（前髪は顔の絵の上の段）
    b += pair(Box('hair_side_l', 'head', [3.95, 24.2, -1.0], [4.45, 28.2, 4.2], 'hr'))
    return b


def body():
    b = []
    # 縄編みのセーター: 脇はゴム編みの縦線、前と後ろの中に縄の編み目
    torso = Box('torso', 'body', [-4.0, 11.8, -2.2], [4.0, 21.6, 2.2], 'sw')

    def cable(x, y):
        if x in (6, 9):
            return 'K'
        if 7 <= x <= 8:
            return 'k' if (y + (x - 7) * 2) % 4 < 2 else '.'
        return 'K' if x % 3 == 0 else '.'
    fill(torso, 'north', grid(16, 20, cable), P)
    fill(torso, 'south', grid(16, 20, cable), P)
    b.append(torso)
    hem = Box('rib', 'hem', [-4.25, 10.4, -2.45], [4.25, 12.6, 2.45], 'sw')
    rib = lambda w: grid(w, 4, lambda x, y: 'K' if x % 2 == 0 else '.')
    fill(hem, 'north', rib(17), P)
    fill(hem, 'south', rib(17), P)
    fill(hem, 'east', rib(10), P)
    fill(hem, 'west', rib(10), P)
    b.append(hem)
    # 橙の縞の襟巻きと、前に垂れる端（房）
    neck = Box('scarf', 'body', [-3.7, 20.4, -2.75], [3.7, 22.4, 2.75], 'sc')
    st = lambda w: grid(w, 4, lambda x, y: 'o' if y == 1 else '.')
    fill(neck, 'north', st(15), P)
    fill(neck, 'south', st(15), P)
    b.append(neck)
    tail = Box('scarf_tail', 'body', [-2.8, 14.4, -3.15], [-0.9, 20.6, -2.6], 'sc')
    fill(tail, 'north', grid(4, 12, lambda x, y: 'o' if y in (3, 7) else ('r' if y >= 10 and x % 2 == 0 else '.')), P)
    b.append(tail)
    # 缶の肩の帯（胴を回る）
    b += pair(Box('strap_l', 'body', [1.4, 12.0, -2.45], [2.4, 21.85, 2.45], 'lt'))
    # 脚: ズボン・折り返し・ゴム長
    b += pair(Box('leg_l', 'legL', [0.1, 4.6, -2.0], [3.9, 12.0, 2.0], 'tr'))
    b += pair(Box('cuff_l', 'legL', [-0.05, 4.0, -2.2], [4.05, 5.6, 2.2], 'tc'))
    b += pair(Box('boot_l', 'legL', [-0.15, 0.0, -3.0], [4.15, 4.4, 2.3], 'bt'))
    # 袖・前腕・手
    for side, sgn in (('l', 1), ('r', -1)):
        arm = 'armL' if sgn > 0 else 'armR'
        fore = 'foreL' if sgn > 0 else 'foreR'
        prop = PV['prop_l'] if sgn > 0 else PV['prop_r']
        x0, x1 = sorted((sgn * 3.9, sgn * 7.0))
        b.append(Box(f'sleeve_{side}', arm, [x0, 15.4, -2.0], [x1, 21.6, 2.0], 'sw'))
        b.append(forearm(f'fore_{side}', fore, PV[fore], prop, 2.6, 'sw', over=1.4))
        px, py, pz = prop
        b.append(Box(f'hand_{side}', fore, [px - 1.25, py - 1.1, pz - 1.25], [px + 1.25, py + 1.1, pz + 1.25], 'sk'))
    # 左手に下げた角灯: 取っ手・真鍮の笠と台・光る硝子（四隅に枠）
    px, py, pz = PV['prop_l']
    b += [Box('bail', 'prop_l', [px - 0.3, 9.2, pz - 0.3], [px + 0.3, py - 0.6, pz + 0.3], 'br'),
          Box('lamp_cap', 'prop_l', [px - 1.5, 8.6, pz - 1.5], [px + 1.5, 9.6, pz + 1.5], 'br'),
          Box('lamp_top', 'prop_l', [px - 0.8, 9.4, pz - 0.8], [px + 0.8, 10.0, pz + 0.8], 'br'),
          Box('lamp_base', 'prop_l', [px - 1.5, 4.8, pz - 1.5], [px + 1.5, 5.8, pz + 1.5], 'br')]
    glass = Box('lamp_glass', 'prop_l', [px - 1.15, 5.6, pz - 1.15], [px + 1.15, 8.8, pz + 1.15], 'gl')
    b.append(glass)
    for i, (sx, sz) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))):
        cx, cz = px + sx * 1.15, pz + sz * 1.15
        b.append(Box(f'lamp_post{i}', 'prop_l', [cx - 0.3, 5.6, cz - 0.3], [cx + 0.3, 8.8, cz + 0.3], 'br'))
    # 背のブリキの油の缶: 黄色い札に灯の印（後ろと両脇）・注ぎ口・取っ手
    can = Box('oil_can', 'prop_back', [-2.4, 13.4, 2.3], [2.4, 19.8, 5.5], 'tn')
    label = ['..........', 'YYYYYYYYYY', 'YYYYyYYYYY', 'YYYyyyYYYY', 'YYYyrryYYY', 'YYyrrryYYY', 'YYYyyyYYYY', 'YYYYYYYYYY', '..........']
    pad = ['.' * 10] * 2
    fill(can, 'south', pad + label + pad, P)
    side_label = [ln[2:8] for ln in label]
    fill(can, 'east', ['.' * 6] * 2 + side_label + ['.' * 6] * 2, P)
    fill(can, 'west', ['.' * 6] * 2 + side_label + ['.' * 6] * 2, P)
    b += [can,
          Box('can_cap', 'prop_back', [-1.6, 19.6, 3.0], [-0.2, 20.6, 4.4], 'br'),
          seg('can_spout', 'prop_back', [1.0, 19.4, 4.0], [2.6, 22.0, 4.0], 0.8, 0.8, 'tn'),
          Box('can_grip', 'prop_back', [-1.8, 21.4, 3.6], [1.0, 22.0, 4.2], 'lt'),
          Box('can_post_a', 'prop_back', [-1.8, 19.6, 3.6], [-1.2, 21.6, 4.2], 'lt'),
          Box('can_post_b', 'prop_back', [0.4, 19.6, 3.6], [1.0, 21.6, 4.2], 'lt')]
    return b


def model():
    return head() + body()


if __name__ == '__main__':
    print(save(NAME, model(), MATS, sys.argv[1]))
