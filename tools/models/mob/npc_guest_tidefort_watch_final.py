# -*- coding: utf-8 -*-
"""潮垣の見張りカジ（npc_guest_tidefort_watch）の箱の模型（12/02、手順 1 のラフ。組 npc12）。
  python -I tools/models/mob/npc_guest_tidefort_watch_final.py <出力フォルダ>
潮殻の地の南東の砦の見張り。潮が来るたびに石の垣を一段ずつ組み足してきた無骨な男（頼み「あと四段」）。
形: 先の尖った高い円錐の網代笠（段 5 つ・顎紐）/ 太い眉・細めた目・団子鼻・胡麻塩の短い髭 /
肩幅の広い体（腕の支点 ±5.4）に厚い刺し子の袖無し羽織と白い腹巻・腕まくりの袖 / 膝までの股引と白い脚絆・草鞋 /
背の背負子に垣の平石を 3 枚（少しずつずらして縄で縛る。背の大きな塊）/ 右手に肩より高い潮の目盛り竿（赤白の段、先に横木。笠の鍔の下で止める）/
腰の左に石を叩く木槌、右に数え札の袋。焼けた砦の見張り（鉄笠・槍・小旗）とは頭と道具の形で分ける。
色: 麦わら色の笠・海松茶の羽織・藍の袖・濡れた灰青の石・竿の赤と白。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box  # noqa: E402
from ash_kit import draw  # noqa: E402
from npc_ember_kit import M, arm, legs, face_box, pair, pivots, run  # noqa: E402

NAME = 'npc_guest_tidefort_watch'
PV = pivots(NAME)

MATS = {
    'st': M('#4a3612', '#e0c47a', 'wood', 0.3),
    'vs': M('#1c1a0e', '#6e6838', 'cloth', 0.3),
    'ai': M('#121a2c', '#4a5c84', 'cloth', 0.3),
    'wc': M('#6e6e6a', '#d8d6cc', 'cloth', 0.2),
    'pn': M('#141820', '#4a5468', 'cloth', 0.3),
    'sk': M('#4e2c1c', '#c48860', 'plain', 0.2),
    'hr': M('#1a1a1a', '#7a7a78', 'hair', 0.3),
    'wd': M('#2a1a0c', '#8a6238', 'wood', 0.4),
    'rp': M('#4a3a1c', '#c8a868', 'plain', 0.2),
    'sn': M('#1a2228', '#7e909a', 'stone', 0.5),
    'rd': M('#4a0c08', '#d84a34', 'plain', 0.2),
    'wt': M('#8a8478', '#f4f0e4', 'plain', 0.2),
    'lt': M('#1e120a', '#7a5434', 'leather', 0.4),
}
P = {
    'h': '#2a2a2a', 's': '#c48860', 'd': '#8e5a3a', 'b': '#1a1410', 'e': '#141010', 'E': '#e8e0d0',
    'g': '#5e5a54', 'G': '#9a9690', 'm': '#4a2418', 'n': '#a86a48', 'v': '#3a3418', 'V': '#867c4c',
    'k': '#6a5020', 'w': '#eeebe0', 'r': '#d84a34', 'q': '#2a3a54',
}

FACE = [
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hsssssssssssssh ',
    'sbbbbbsssssbbbbb',
    'sbbbbssssssbbbbs',
    'ssEeessddsseeEss',
    'ssddsssddssssdds',
    'ssssssnnnnssssss',
    'sgssssnnnnssssgs',
    'sgGsssssssssssGg',
    'sgggGmmmmmmGgggs',
    'sggGgggggggggGgs',
    'sgggGgggggGgggs ',
    'ssgggggggggggggs',
    'sssgggGggGgggsss',
]
FACE = [ln.replace(' ', 's') for ln in FACE]


def model():
    rx, ry, rz = PV['prop_r']
    b = legs('pn', 'wc', boot_top=5.2)
    # 脚絆の縛りと草鞋
    b += [Box('gaiter_tie_l', 'legL', [-0.3, 3.8, -2.5], [4.2, 4.4, 2.4], 'rp'),
          Box('sandal_l', 'legL', [-0.3, 0.0, -2.8], [4.2, 0.7, 2.4], 'st')]
    # 肩幅の広い胴: 藍の着物・白い腹巻・袖無しの刺し子羽織
    torso = Box('torso', 'body', [-5.0, 11.6, -2.5], [5.0, 21.7, 2.5], 'ai')
    vest = Box('vest', 'body', [-5.3, 11.0, -2.8], [5.3, 21.9, 2.8], 'vs')
    sashiko = lambda x, y, w, h: 'V' if (y % 4 == 1 and x % 4 != 3) or (x % 8 == 1 and y % 4 == 3) else '.'
    draw(vest, 'north', lambda x, y, w, h: 'q' if abs(x - w / 2 + 0.5) < 2.5 else sashiko(x, y, w, h), P)
    for f in ('south', 'east', 'west'):
        draw(vest, f, sashiko, P)
    belly = Box('belly', 'body', [-4.4, 12.6, -2.95], [4.4, 16.6, -2.7], 'wc')
    b += [torso, vest, belly,
          Box('belt', 'body', [-5.5, 11.6, -3.0], [5.5, 12.8, 3.0], 'rp'),
          Box('collar', 'body', [-3.2, 20.6, -3.0], [3.2, 22.4, 1.6], 'vs')]
    skirt = Box('skirt', 'hem', [-5.4, 8.6, -2.8], [5.4, 11.8, 2.8], 'vs')
    for f in ('north', 'south', 'east', 'west'):
        draw(skirt, f, sashiko, P)
    b.append(skirt)
    # 腕: 藍の袖（腕まくりの白い折り返し）と太い素の前腕
    b += arm(PV, 'L', 'ai', 'sk', w=3.4, fore_mat='sk', cuff='wc')
    b += arm(PV, 'R', 'ai', 'sk', w=3.4, fore_mat='sk', cuff='wc')
    # 頭: 顔・短い胡麻塩の髪・円錐の網代笠と顎紐
    b.append(face_box(FACE, P))
    b += [Box('hair_back', 'hairB', [-4.3, 22.6, 3.7], [4.3, 28.2, 4.4], 'hr'),
          Box('hair_side_l', 'head', [3.7, 24.2, 0.0], [4.4, 28.2, 4.3], 'hr'),
          Box('cord_l', 'head', [3.9, 21.8, -1.0], [4.4, 28.4, -0.2], 'rp')]
    tiers = [(6.6, 28.0, 28.8), (5.2, 28.6, 29.8), (4.0, 29.6, 30.8), (2.8, 30.6, 31.8), (1.6, 31.6, 32.8), (0.7, 32.6, 33.6)]
    weave = lambda x, y, w, h: 'k' if (x + y) % 4 == 0 else '.'
    for i, (r, y0, y1) in enumerate(tiers):
        t = Box(f'hat{i}', 'head', [-r, y0, -r], [r, y1, r], 'st')
        for f in ('north', 'south', 'east', 'west', 'up', 'down'):
            draw(t, f, weave, P)
        b.append(t)
    # 背負子と垣の平石 3 枚（受け口 prop_back。柱の先は肩の高さで止め、頭が回っても当たらない）
    b += [Box('frame_post_l', 'prop_back', [2.6, 7.6, 2.9], [3.6, 21.0, 3.9], 'wd'),
          Box('frame_bar_lo', 'prop_back', [-3.6, 9.0, 3.0], [3.6, 10.0, 3.8], 'wd'),
          Box('frame_bar_hi', 'prop_back', [-3.6, 19.2, 3.0], [3.6, 20.2, 3.8], 'wd'),
          Box('frame_shelf', 'prop_back', [-3.8, 9.6, 3.6], [3.8, 10.4, 8.4], 'wd')]
    slabs = [(-4.4, 4.6, 10.4, 13.6, 3.9, 8.6, 0), (-4.8, 4.0, 13.4, 16.4, 3.8, 8.2, 6), (-3.8, 4.6, 16.2, 19.2, 3.9, 7.8, -8)]
    for i, (x0, x1, y0, y1, z0, z1, rz_) in enumerate(slabs):
        s = Box(f'slab{i}', 'prop_back', [x0, y0, z0], [x1, y1, z1], 'sn',
                rot=[0, 0, rz_] if rz_ else None, pivot=[(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2] if rz_ else None)
        draw(s, 'south', lambda x, y, w, h: 'G' if y == 0 else ('g' if y == h - 1 else '.'), P)
        draw(s, 'east', lambda x, y, w, h: 'G' if y == 0 else ('g' if y == h - 1 else '.'), P)
        draw(s, 'west', lambda x, y, w, h: 'G' if y == 0 else ('g' if y == h - 1 else '.'), P)
        b.append(s)
    b += [Box('rope_v_l', 'prop_back', [1.4, 10.2, 3.6], [2.2, 19.6, 8.9], 'rp'),
          Box('strap_l', 'body', [2.0, 13.0, -3.1], [3.2, 21.9, -2.85], 'rp'),
          Box('strap_top_l', 'body', [2.0, 21.6, -3.1], [3.2, 22.3, 3.0], 'rp')]
    # 右手の潮の目盛り竿（赤白の段、先に横木と小さな刻みの板）
    cx = (PV['foreR'][0] + rx) / 2 - 0.6
    rod = Box('rod', 'prop_r', [cx - 0.6, ry - 11.4, rz - 0.6], [cx + 0.6, ry + 13.6, rz + 0.6], 'wt')
    for f in ('north', 'south', 'east', 'west'):
        draw(rod, f, lambda x, y, w, h: 'r' if (y // 6) % 2 == 0 else '.', P)
    b += [rod,
          Box('rod_cross', 'prop_r', [cx - 2.4, ry + 12.2, rz - 0.5], [cx + 2.4, ry + 13.0, rz + 0.5], 'wd'),
          Box('rod_cap', 'prop_r', [cx - 0.9, ry + 13.4, rz - 0.9], [cx + 0.9, ry + 14.2, rz + 0.9], 'wd'),
          Box('rod_foot', 'prop_r', [cx - 0.8, ry - 12.0, rz - 0.8], [cx + 0.8, ry - 11.0, rz + 0.8], 'lt')]
    # 腰: 左に木槌（頭を下に）、右に数え札の袋
    b += [Box('mallet_head', 'body', [5.3, 7.0, 0.6], [7.3, 9.4, 3.8], 'wd'),
          Box('mallet_ring', 'body', [5.2, 7.6, 0.5], [7.4, 8.0, 3.9], 'lt'),
          Box('mallet_handle', 'body', [5.6, 9.2, 1.8], [6.4, 13.2, 2.6], 'wd'),
          Box('pouch', 'body', [-6.1, 9.0, -1.6], [-5.2, 12.2, 1.4], 'lt'),
          Box('tally', 'body', [-6.0, 11.8, -1.0], [-5.4, 13.6, 0.6], 'wt')]
    return pair(b, ('gaiter_tie_l', 'sandal_l', 'hair_side_l', 'cord_l', 'frame_post_l', 'rope_v_l', 'strap_l', 'strap_top_l'))


if __name__ == '__main__':
    run(NAME, model(), MATS)
