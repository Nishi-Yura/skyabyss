# -*- coding: utf-8 -*-
"""焼けた砦の見張り（npc_guest_ember_watch）の箱の模型（12/02、手順 1 のラフ。組 npc06）。
  python -I tools/models/mob/npc_guest_ember_watch_final.py <出力フォルダ>
焼けた砦を一人で見張り続ける無骨な男（町の客。台詞 guest_ember_watch。夜ごと南の赤い空を見ている）。
形: 鍔の広い鉄笠（遠目に平たい傘の影）/ 錆赤の刺し子の綿甲を太腿まで / 左肩だけ大きい鉄の肩当て /
右手に背より高い槍、穂の下に焼け焦げた砦の小旗 / 腰に角笛（左）と袋（右）/ 膝までの長靴。顔は太い眉・細めた目・頬の古傷・無精髭。
色: 鉄の黒灰・錆赤の綿甲・焦げ茶の革・骨色の角笛。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, seg  # noqa: E402
from ash_kit import draw  # noqa: E402
from npc_ember_kit import M, arm, legs, face_box, pair, pivots, run  # noqa: E402

NAME = 'npc_guest_ember_watch'
PV = pivots(NAME)

MATS = {
    'ir': M('#121418', '#6e7682', 'metal', 0.4),
    'gb': M('#3a1410', '#b25a3c', 'cloth', 0.3),
    'lt': M('#1e120a', '#80583a', 'leather', 0.5),
    'pn': M('#16161a', '#4a4a52'),
    'bt': M('#0e0a08', '#4a3626', 'leather', 0.5),
    'sk': M('#5e3a28', '#c89070', 'plain', 0.2),
    'sc': M('#2a2420', '#7a6e62'),
    'wd': M('#2a1a0e', '#8a6038', 'wood', 0.5),
    'bn': M('#6a5e48', '#ece2c8', 'plain', 0.4),
    'hr': M('#100c0a', '#3e3028', 'hair', 0.4),
    'fl': {'ramp': ['#2a0e08'] * 8, 'pat': 'clear'},
}

P = {'h': '#1e1814', 's': '#b07a5c', 'd': '#7e5038', 'b': '#1a1410', 'w': '#e0d8c8', 'k': '#141010',
     'c': '#d8a08a', 'm': '#4a2418', 'g': '#5a4434'}

FACE = [
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hssssssssssssssh',
    'sbbbbbssssbbbbbs',
    'ssddddssssddddss',
    'sswkkdssssdkkwss',
    'sssddssssssddsss',
    'sssssssddsssssss',
    'ssssssdssdssssss',
    'ssssssssssssssss',
    'sgsshhhhhhhhssgs',
    'sgshhssssssh hgs'.replace(' ', 's'),
    'sgssssmmmmssssgs',
    'sggsgssssssgsggs',
    'gsggggsggsggggsg',
]
# 頬の古傷（見て右の頬、斜め）
for y, x in ((5, 11), (6, 12), (7, 12), (8, 13), (9, 13)):
    FACE[y] = FACE[y][:x] + 'c' + FACE[y][x + 1:]

FLAG = [  # 焦げた小旗（下が破れる。' ' は透明）
    'rrrrrrrrrr',
    'rRRRRRRRRr',
    'rRyyRRyyRr',
    'rRRyyyyRRr',
    'rRRRyyRRRr',
    'rRRRRRRRRr',
    'rRRRRRR Rr',
    'kRRR RR  k',
    'kkR   R   ',
    ' k        ',
]
FP = {'r': '#3a1208', 'R': '#8a2a16', 'y': '#c88a3a', 'k': '#141010'}


def model():
    b = legs('pn', 'bt', boot_top=6.2)
    b += [Box('boot_cuff_l', 'legL', [-0.4, 5.6, -2.6], [4.3, 6.8, 2.5], 'lt')]
    torso = Box('torso', 'body', [-4.4, 11.8, -2.3], [4.4, 21.6, 2.3], 'gb')
    quilt = lambda x, y, w, h: 'q' if (y % 5 == 4 and x % 2 == 0) or (x % 6 == 2 and y % 5 == 1) else '.'
    for f in ('north', 'south', 'east', 'west'):
        draw(torso, f, quilt, {'q': '#5a2016'})
    skirt = Box('skirt', 'hem', [-4.7, 7.2, -2.6], [4.7, 12.2, 2.6], 'gb')
    for f in ('north', 'south', 'east', 'west'):
        draw(skirt, f, lambda x, y, w, h: 'q' if x % 4 == 1 and y > 1 else '.', {'q': '#5a2016'})
    b += [torso, skirt,
          Box('belt', 'body', [-4.7, 11.6, -2.6], [4.7, 13.0, 2.6], 'lt'),
          Box('buckle', 'body', [-1.0, 11.7, -2.9], [1.0, 12.9, -2.5], 'ir'),
          Box('scarf', 'body', [-3.8, 20.6, -2.7], [3.8, 22.8, 2.7], 'sc'),
          Box('scarf_end', 'body', [-2.8, 17.2, -3.0], [-0.8, 20.8, -2.4], 'sc')]
    # 腕: 右は前へ槍を握る、左は脇に
    b += arm(PV, 'R', 'gb', 'sk', w=3.0, cuff='lt')
    b += arm(PV, 'L', 'gb', 'sk', w=3.0, cuff='lt')
    # 左だけ大きな肩当て（2 枚重ね）と右の小さな肩当て
    b += [Box('pauldron_l0', 'armL', [3.6, 19.6, -2.6], [8.6, 22.8, 2.8], 'ir', rot=[0, 0, 12], pivot=[5.8, 21.4, 0]),
          Box('pauldron_l1', 'armL', [5.0, 17.6, -2.3], [8.4, 19.9, 2.5], 'ir', rot=[0, 0, 12], pivot=[5.8, 21.4, 0]),
          Box('pauldron_r', 'armR', [-7.4, 20.0, -2.0], [-4.0, 22.2, 2.2], 'lt')]
    # 槍（右手の受け口。穂は上、石突は足もと）
    hx, hy, hz = PV['prop_r']
    cx = (PV['foreR'][0] + hx) / 2 - 0.6
    b += [Box('shaft', 'prop_r', [cx - 0.5, hy - 12.0, hz - 0.5], [cx + 0.5, hy + 22.0, hz + 0.5], 'wd'),
          Box('butt', 'prop_r', [cx - 0.7, hy - 13.0, hz - 0.7], [cx + 0.7, hy - 11.6, hz + 0.7], 'ir'),
          Box('socket', 'prop_r', [cx - 0.8, hy + 21.4, hz - 0.8], [cx + 0.8, hy + 23.4, hz + 0.8], 'ir'),
          Box('blade', 'prop_r', [cx - 1.4, hy + 23.2, hz - 0.4], [cx + 1.4, hy + 27.4, hz + 0.4], 'ir'),
          Box('blade_tip', 'prop_r', [cx - 0.8, hy + 27.2, hz - 0.3], [cx + 0.8, hy + 29.0, hz + 0.3], 'ir'),
          Box('wings', 'prop_r', [cx - 2.4, hy + 21.0, hz - 0.4], [cx + 2.4, hy + 21.8, hz + 0.4], 'ir')]
    fl = Box('flag', 'prop_r', [cx - 5.4, hy + 15.4, hz - 0.05], [cx - 0.5, hy + 20.4, hz + 0.05], 'fl', rim=False)
    fl.art['north'] = (FLAG, FP, '')
    fl.art['south'] = ([ln[::-1] for ln in FLAG], FP, '')
    b.append(fl)
    # 腰: 角笛（左）と袋（右）
    b += [seg('horn0', 'body', [4.6, 12.4, 1.0], [5.6, 10.6, -1.6], 1.6, 1.6, 'bn'),
          seg('horn1', 'body', [5.6, 10.8, -1.4], [5.2, 11.6, -3.6], 1.1, 1.1, 'bn'),
          Box('horn_rim', 'body', [4.0, 11.8, 0.2], [5.2, 13.4, 1.8], 'ir'),
          Box('pouch', 'body', [-5.2, 10.2, -1.6], [-4.2, 12.8, 1.4], 'lt')]
    # 頭: 顔・後ろ髪・鉄笠
    b.append(face_box(FACE, P))
    b += [Box('hair_back', 'hairB', [-4.3, 23.6, 3.7], [4.3, 28.4, 4.4], 'hr'),
          Box('hair_side_l', 'head', [3.8, 24.6, -2.0], [4.3, 28.4, 4.3], 'hr'),
          Box('hat_crown', 'head', [-4.5, 28.2, -4.5], [4.5, 31.0, 4.5], 'ir'),
          Box('hat_top', 'head', [-3.2, 30.8, -3.2], [3.2, 32.2, 3.2], 'ir'),
          Box('hat_brim', 'head', [-6.8, 27.8, -6.8], [6.8, 28.7, 6.8], 'ir'),
          Box('hat_band', 'head', [-4.6, 28.6, -4.6], [4.6, 29.4, 4.6], 'lt'),
          Box('chin_strap_l', 'head', [3.9, 21.8, -0.8], [4.4, 28.0, 0.4], 'lt')]
    return pair(b, ('boot_cuff_l', 'hair_side_l', 'chin_strap_l'))


if __name__ == '__main__':
    run(NAME, model(), MATS)
