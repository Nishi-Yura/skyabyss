# -*- coding: utf-8 -*-
"""鯨追いの見習い（npc_guest_apprentice）の箱の模型（12/02、手順 1 のラフ。組 npc02）。
  python -I tools/models/mob/npc_guest_apprentice_final.py <出力フォルダ>
都の南の通りに下宿する若い見習い（一章の頼み「見習いの鯨追い」。組合の試験が怖い。縄の結び方の練習ばかりしている）。骨は今の geo のまま。前は -Z。
形: 逆立った短い髪に青い鉢巻き（後ろの結び目から 2 本の端が垂れて揺れる）/ 綿入れの青い胴着（前が開く）/
胸から背へ斜めに掛けた縄 + 背に輪にした縄 / すねで折った脚衣 / 右手に背丈より長い練習用の銛（前へ曲げた腕で縦に持つ）/ 左手に結び目の付いた縄の切れ端。
大きな目・上がった眉・そばかす・開いた口の若い顔。色: 海の青の胴着と鉢巻き / 生成りの肌着 / 茶の脚衣 / 縄は麻の黄土 / 銛は木と鉄。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box  # noqa: E402
from npc02_kit import M, pair, legs, arm, head_box, ears, pivots, draw, rod_x, rod_z, run  # noqa: E402

NAME = 'npc_guest_apprentice'
PV = pivots(NAME)

MATS = {
    'sh': M('#4e4632', '#e8e0c4'),
    'vs': M('#0e2238', '#4a8ab8'),
    'hb': M('#10304e', '#68b0e0', noise=0.3),
    'hr': M('#1a120c', '#7a5634', 'hair'),
    'sk': M('#5e3624', '#eab490', 'plain', 0.2),
    'pn': M('#1e160e', '#6e5438'),
    'pc': M('#2a2016', '#8a6c4a'),
    'bt': M('#0e0a08', '#4e3a2a', 'leather', 0.6),
    'lt': M('#1a110a', '#6e4a2c', 'leather', 0.6),
    'rp': M('#4a3818', '#dcc08a', 'plain', 0.3),
    'wd': M('#2a1a0e', '#a07448', 'wood'),
    'ir': M('#14161a', '#9aa2ac', 'metal', 0.4),
    'br': M('#3e2a0c', '#e8c878', 'metal', 0.4),
}
SK = MATS['sk']['ramp']
HR = MATS['hr']['ramp']
RP = MATS['rp']['ramp']
P = {'s': SK[5], 'd': SK[3], 'n': SK[7], 'h': HR[4], 'b': HR[2], 'w': '#f4f2ea', 'k': '#16202c', 'f': '#b8704e',
     'm': '#5a1e1a', 'c': MATS['sh']['ramp'][5], 'Q': MATS['vs']['ramp'][2], 'r': RP[2], 'R': RP[6]}

FACE = [
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hhhshhhshhhhshhh',
    'hsssshsssssshssh',
    'sbbbssssssssbbbs',
    'ssssssssssssssss',
    'swwkksssssskkwws',
    'swkkksssssskkkws',
    'sssssssnnsssssss',
    'sfsfsssddsssfsfs',
    'ssfssssssssssfss',
    'ssssssssssssssss',
    'ssssmmmmmmmmssss',
    'sssssmwwwwmsssss',
    'ssssssmmmmssssss',
    'ssssssssssssssss',
]

TWIST = lambda x, y, w, h: 'r' if (x + y) % 3 == 0 else ('R' if (x + y) % 3 == 1 else '.')


def model():
    b = [head_box(FACE, P)] + ears()
    # 逆立った髪: 上の塊・逆毛 4 つ・脇・後ろ
    b += [Box('hair_top', 'head', [-4.3, 28.2, -4.3], [4.3, 30.2, 4.3], 'hr'),
          Box('spike0', 'head', [-3.4, 29.6, -2.7], [-1.8, 32.6, -1.1], 'hr', rot=[0, 0, 22], pivot=[-2.6, 29.6, -2.0]),
          Box('spike1', 'head', [-0.7, 29.6, -3.8], [0.9, 33.0, -2.2], 'hr', rot=[-24, 0, 0], pivot=[0.1, 29.6, -3.0]),
          Box('spike2', 'head', [1.8, 29.6, -2.4], [3.4, 32.6, -0.8], 'hr', rot=[0, 0, -22], pivot=[2.6, 29.6, -1.6]),
          Box('spike3', 'head', [-0.9, 29.6, 1.1], [0.9, 32.4, 2.9], 'hr', rot=[24, 0, 0], pivot=[0, 29.6, 2.0])]
    b += pair(Box('hair_side_l', 'head', [3.75, 24.4, -0.4], [4.4, 28.3, 4.4], 'hr'))
    b.append(Box('hair_back', 'hairB', [-4.3, 23.2, 3.7], [4.3, 28.3, 4.5], 'hr'))
    # 青い鉢巻きと後ろの結び目、揺れる 2 本の端（hairB）
    b += [Box('headband', 'head', [-4.35, 27.0, -4.35], [4.35, 28.2, 4.35], 'hb'),
          Box('band_knot', 'hairB', [-1.0, 26.7, 4.2], [1.0, 28.5, 5.2], 'hb')]
    b += pair(rod_x('band_tail_l', 'hairB', (0.8, 27.4, 4.8), (0.8, 22.2, 7.2), 1.4, 0.4, 'hb'))
    # 胴: 肌着・綿入れの胴着（前が開き、横の縫い線）・帯
    vest = Box('vest', 'body', [-4.2, 13.0, -2.5], [4.2, 21.5, 2.5], 'vs')
    draw(vest, 'north', lambda x, y, w, h: 'c' if w // 2 - 1 <= x <= w // 2 else ('Q' if y % 4 == 3 else '.'), P)
    for f in ('south', 'east', 'west'):
        draw(vest, f, lambda x, y, w, h: 'Q' if y % 4 == 3 else '.', P)
    b += [Box('torso', 'body', [-3.9, 11.8, -2.0], [3.9, 21.7, 2.0], 'sh'), vest,
          Box('collar', 'body', [-2.6, 20.8, -2.3], [2.6, 22.2, 2.3], 'sh'),
          Box('belt', 'body', [-4.1, 12.0, -2.45], [4.1, 13.2, 2.45], 'lt'),
          Box('buckle', 'body', [-0.7, 11.9, -2.65], [0.7, 13.3, -2.4], 'br')]
    # 斜めに掛けた縄（前と背）
    for nm, z in (('sash_f', -2.75), ('sash_b', 2.75)):
        s = rod_z(nm, 'body', (3.4, 21.7, z), (-3.8, 12.8, z), 0.9, 1.1, 'rp')
        b.append(s)
    # 背の輪にした縄（prop_back）
    ring = [Box('coil_top', 'prop_back', [-3.5, 18.8, 2.5], [3.5, 20.2, 4.1], 'rp'),
            Box('coil_bot', 'prop_back', [-3.5, 12.8, 2.5], [3.5, 14.2, 4.1], 'rp'),
            Box('coil_l', 'prop_back', [2.1, 14.2, 2.5], [3.5, 18.8, 4.1], 'rp')]
    ring.append(Box('coil_r', 'prop_back', [-3.5, 14.2, 2.5], [-2.1, 18.8, 4.1], 'rp'))
    for x in ring:
        for f in ('south', 'north', 'up', 'down', 'east', 'west'):
            draw(x, f, TWIST, P)
    b += ring + [Box('coil_tie', 'prop_back', [1.4, 18.4, 2.3], [2.6, 20.6, 4.3], 'lt')]
    # 脚: すねで折った脚衣と短い靴
    b += legs('pn', 'bt', boot_top=3.6, cuff='pc')
    # 腕: 肌着の袖・素肌の前腕・手首に縄。右は前へ曲げて銛
    b += arm(PV, 'r', 'sh', 'sk', fore='sk', w=3.0, bent=True, cuff='rp')
    b += arm(PV, 'l', 'sh', 'sk', fore='sk', w=3.0, cuff='rp')
    # 練習用の銛（prop_r）: 縦の柄・柄に巻いた縄・鉄の穂と返し
    x0, z0 = -5.5, -4.2
    b += [Box('harpoon_shaft', 'prop_r', [x0 - 0.45, 1.2, z0 - 0.45], [x0 + 0.45, 25.0, z0 + 0.45], 'wd'),
          Box('harpoon_wrap', 'prop_r', [x0 - 0.6, 21.4, z0 - 0.6], [x0 + 0.6, 23.0, z0 + 0.6], 'rp'),
          Box('harpoon_butt', 'prop_r', [x0 - 0.6, 0.8, z0 - 0.6], [x0 + 0.6, 1.8, z0 + 0.6], 'ir'),
          Box('harpoon_socket', 'prop_r', [x0 - 0.6, 24.6, z0 - 0.6], [x0 + 0.6, 26.2, z0 + 0.6], 'ir'),
          Box('harpoon_blade', 'prop_r', [x0 - 0.8, 26.0, z0 - 0.3], [x0 + 0.8, 28.0, z0 + 0.3], 'ir'),
          Box('harpoon_tip', 'prop_r', [x0 - 0.4, 27.8, z0 - 0.25], [x0 + 0.4, 29.6, z0 + 0.25], 'ir'),
          rod_z('barb_l', 'prop_r', (x0 + 0.5, 26.6, z0), (x0 + 1.5, 25.0, z0), 0.4, 0.5, 'ir'),
          rod_z('barb_r', 'prop_r', (x0 - 0.5, 26.6, z0), (x0 - 1.5, 25.0, z0), 0.4, 0.5, 'ir')]
    # 左手の結び目の付いた縄の切れ端（prop_l）
    x1 = 5.5
    b += [Box('knot_rope', 'prop_l', [x1 - 0.35, 5.8, -0.25], [x1 + 0.35, 10.2, 0.45], 'rp'),
          Box('knot', 'prop_l', [x1 - 0.8, 6.4, -0.7], [x1 + 0.8, 7.8, 0.9], 'rp'),
          Box('knot_end', 'prop_l', [x1 - 0.3, 4.6, -0.2], [x1 + 0.3, 6.4, 0.4], 'rp')]
    return b


if __name__ == '__main__':
    run(NAME, model, MATS)
