# -*- coding: utf-8 -*-
"""山小屋の番（npc_guest_storm_hutkeeper）の箱の模型（12/02、手順 1 のラフ。組 npc11）。
  python -I tools/models/mob/npc_guest_storm_hutkeeper_final.py <出力フォルダ>
風待の峰の道の山小屋を守る、肩の広い若い男（台詞 guest_storm_hutkeeper。「薪は使った分だけ、次の人のために割っておいてくれ」）。前は -Z。肩の骨が広い（5.4）。
形: 頭の上に高く積んだ薪の背負子（肩より上へ出る、遠目の影の主役）/ 赤い房の付いた毛糸の帽子（折り返し）/
生成りの厚い毛糸の上着（太い縦の編み目）に赤茶の格子の胴着 / 膝で締めた半ズボンと赤い長靴下・山靴 / 右手に手斧、左の腰に鉄の湯沸かし。
顔は丸い目・太い眉・にかっと笑う口・無精ひげ・赤い頬。
色: 生成りの毛糸・赤茶の格子・焦げ茶の革・薪の明るい木口。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, seg  # noqa: E402
from ash_kit import draw  # noqa: E402
from npc_ember_kit import M, arm, legs, face_box, pair, pivots, run  # noqa: E402

NAME = 'npc_guest_storm_hutkeeper'
PV = pivots(NAME)

MATS = {
    'wl': M('#6a5e48', '#ece2c8', 'cloth', 0.3),     # 生成りの毛糸
    'pl': M('#3a120c', '#b0503a', 'cloth', 0.3),     # 赤茶の格子の胴着
    'kn': M('#2a2a2a', '#7a7468', 'cloth', 0.3),     # 半ズボン
    'sx': M('#4a0e0c', '#c8443a', 'cloth', 0.3),     # 赤い長靴下・帽子の房
    'bt': M('#140c08', '#5a3e28', 'leather', 0.5),
    'lt': M('#1e120a', '#80583a', 'leather', 0.5),
    'sk': M('#6a3a26', '#d89a74', 'plain', 0.2),
    'hr': M('#1a100a', '#5a3e28', 'hair', 0.4),
    'wd': M('#2a1a0e', '#8a6038', 'wood', 0.5),
    'lg': M('#2a1a0c', '#9a7448', 'wood', 0.6),      # 薪の皮
    'ir': M('#101214', '#6a7278', 'metal', 0.4),
}

P = {'h': '#2a1a10', 's': '#d09a74', 'd': '#9a6448', 'b': '#2a1a10', 'w': '#f0ece0', 'k': '#141010',
     'r': '#d87060', 'm': '#5a2018', 't': '#f0ece0', 'g': '#7a5640'}
FACE = [
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hhsssssssssssshh',
    'hsbbbbssssbbbbsh',
    'ssssssssssssssss',
    'sswkksssssskkwss',
    'ssdkksssssskkdss',
    'sssssssddsssssss',
    'srrsssddddsssrrs',
    'srrssssssssssrrs',
    'ssmmmmmmmmmmmmss',
    'ssmttttttttttmss',
    'sssmmmmmmmmmmsss',
    'sgsgsgsgsgsgsgss',
    'gsgsgsgsgsgsgsgs',
    'sgsgsgsgsgsgsgsg',
]


def check_pat(x, y, w, h):
    """格子: 4 画素ごとの濃い縦横の線と、交わりのさらに濃い点"""
    a, b = x % 6 in (0, 1), y % 6 in (0, 1)
    return 'X' if a and b else ('x' if a or b else '.')


def model():
    b = legs('kn', 'bt', boot_top=3.4, pants_bot=6.8)
    b += [Box('sock_l', 'legL', [0.1, 3.0, -2.15], [3.8, 7.2, 2.15], 'sx'),
          Box('knee_tie_l', 'legL', [-0.2, 6.6, -2.3], [4.1, 7.6, 2.3], 'lt'),
          Box('boot_toe_l', 'legL', [0.0, 0, -3.0], [3.9, 1.6, -2.2], 'bt')]
    sweater = Box('sweater', 'body', [-4.4, 10.6, -2.4], [4.4, 21.6, 2.4], 'wl')
    for f in ('north', 'south', 'east', 'west'):
        draw(sweater, f, lambda x, y, w, h: 'c' if x % 4 == 1 or (x % 4 == 2 and y % 2 == 0) else '.', {'c': '#a89c80'})
    vest = Box('vest', 'body', [-4.6, 12.0, -2.6], [4.6, 20.6, 2.6], 'pl')
    for f in ('north', 'south', 'east', 'west'):
        draw(vest, f, lambda x, y, w, h: ('o' if f == 'north' and x in (w // 2 - 2, w // 2 - 1, w // 2, w // 2 + 1) else check_pat(x, y, w, h)),
             {'x': '#6a2418', 'X': '#2a0c08', 'o': '#ece2c8'})
    b += [sweater, vest,
          Box('roll_neck', 'body', [-3.4, 20.6, -2.9], [3.4, 22.8, 2.9], 'wl'),
          Box('belt', 'body', [-4.8, 10.6, -2.7], [4.8, 11.8, 2.7], 'lt'),
          Box('buckle', 'body', [-0.9, 10.7, -2.95], [0.9, 11.7, -2.6], 'ir'),
          # 左の腰の湯沸かし
          Box('kettle', 'body', [4.6, 8.4, -1.6], [7.0, 11.0, 1.6], 'ir'),
          Box('kettle_lid', 'body', [5.0, 10.8, -1.1], [6.6, 11.6, 1.1], 'ir'),
          Box('kettle_spout', 'body', [5.4, 9.6, -2.8], [6.2, 10.4, -1.4], 'ir')]
    b += arm(PV, 'R', 'wl', 'sk', w=3.4, cuff='pl')
    b += arm(PV, 'L', 'wl', 'sk', w=3.4, cuff='pl')
    # 背負子: 2 本の柱・横木・肩の帯、薪を 3 段（木口に年輪）
    b += [Box('frame_post_l', 'prop_back', [4.2, 7.0, 3.0], [5.2, 33.4, 4.2], 'wd'),
          Box('frame_rung0', 'prop_back', [-5.2, 9.0, 3.0], [5.2, 10.2, 4.2], 'wd'),
          Box('frame_rung1', 'prop_back', [-5.2, 31.6, 3.0], [5.2, 32.8, 4.2], 'wd'),
          Box('frame_shelf', 'prop_back', [-5.6, 10.0, 3.6], [5.6, 11.0, 10.4], 'wd'),
          Box('strap_l', 'prop_back', [2.0, 12.0, 2.3], [3.2, 21.8, 3.2], 'lt'),
          Box('strap_front_l', 'body', [2.0, 15.6, -2.9], [3.2, 21.8, -2.5], 'lt')]
    ring = lambda x, y, w, h: ('r' if (x in (0, w - 1) or y in (0, h - 1)) else
                               ('c' if abs(x - (w - 1) / 2) <= 0.6 and abs(y - (h - 1) / 2) <= 0.6 else
                                ('a' if (x in (1, w - 2) or y in (1, h - 2)) else '.')))
    rows = ((10.8, 2.6, (0.0, 2.8)), (13.2, 2.6, (1.4, 4.2)), (15.6, 2.6, (0.0, 2.8)), (18.0, 2.6, (1.4, 4.2)),
            (20.4, 2.6, (0.0, 2.8)), (22.8, 2.6, (1.4, 4.2)), (25.2, 2.6, (0.0, 2.8)), (27.6, 2.6, (1.4, 4.2)), (30.0, 2.4, (0.6, 3.2)))
    k = 0
    for y0, d, zs in rows:
        for z0 in zs:
            off = 0.4 if k % 2 else -0.3
            lg = Box(f'log{k}', 'prop_back', [-5.8 + off, y0, 3.8 + z0], [5.8 + off, y0 + d, 3.8 + z0 + d], 'lg')
            for f in ('east', 'west'):
                draw(lg, f, ring, {'r': '#5a3e22', 'a': '#e8c890', 'c': '#a07848'})
            b.append(lg)
            k += 1
    b += [Box('tie_rope_l', 'prop_back', [3.4, 10.8, 3.6], [4.0, 32.6, 10.4], 'lt')]
    # 手斧（右手。柄を下へ、頭は下の端）
    hx, hy, hz = PV['prop_r']
    cx = (PV['foreR'][0] + hx) / 2 - 0.6
    b += [Box('axe_haft', 'prop_r', [cx - 0.5, hy - 9.0, hz - 0.5], [cx + 0.5, hy + 1.8, hz + 0.5], 'wd'),
          Box('axe_head', 'prop_r', [cx - 0.7, hy - 9.4, hz - 3.6], [cx + 0.7, hy - 6.6, hz + 0.9], 'ir'),
          Box('axe_edge', 'prop_r', [cx - 0.5, hy - 10.2, hz - 4.4], [cx + 0.5, hy - 5.8, hz - 3.4], 'ir')]
    # 頭: 顔・横髪・毛糸の帽子と房
    b.append(face_box(FACE, P))
    b += [Box('hair_back', 'hairB', [-4.3, 23.0, 3.7], [4.3, 28.6, 4.4], 'hr'),
          Box('hair_side_l', 'head', [3.8, 24.0, -2.6], [4.4, 28.6, 4.3], 'hr'),
          Box('cap', 'head', [-4.4, 28.0, -4.4], [4.4, 32.4, 4.4], 'sx'),
          Box('cap_top', 'head', [-3.4, 32.2, -3.4], [3.4, 33.2, 3.4], 'sx'),
          Box('cap_cuff', 'head', [-4.7, 27.6, -4.7], [4.7, 29.6, 4.7], 'wl'),
          Box('pompom', 'head', [-1.6, 33.0, -1.6], [1.6, 35.6, 1.6], 'wl')]
    cap = b[-4]
    for f in ('north', 'south', 'east', 'west'):
        draw(cap, f, lambda x, y, w, h: 'c' if x % 3 == 0 else '.', {'c': '#7a1c16'})
    # 背負子を背から 3 離す（頭を回しても帽子の角が薪に当たらないように）。帯は横木までつなぐ
    for x in b:
        if x.bone == 'prop_back' and not x.name.startswith('strap'):
            x.frm[2] += 3.0
            x.to[2] += 3.0
    b += [Box('strap_link_l', 'prop_back', [2.0, 20.8, 2.3], [3.2, 21.8, 6.4], 'lt'),
          Box('strap_link_low_l', 'prop_back', [2.0, 11.6, 2.3], [3.2, 12.6, 6.4], 'lt')]
    return pair(b, ('strap_link_l', 'strap_link_low_l', 'sock_l', 'knee_tie_l', 'boot_toe_l', 'frame_post_l', 'strap_l', 'strap_front_l', 'tie_rope_l', 'hair_side_l'))


if __name__ == '__main__':
    run(NAME, model(), MATS)
