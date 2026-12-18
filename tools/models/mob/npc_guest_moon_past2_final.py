# -*- coding: utf-8 -*-
"""前のループの自分・二人目「面頬の登り手」（npc_guest_moon_past2）の箱の模型（12/02、手順 1 のラフ。組 npc09）。
  python -I tools/models/mob/npc_guest_moon_past2_final.py <出力フォルダ>
月の上弦の崖の野営に立つ、一人目より前の巻き戻りの主人公（doc 46 の 175・178 行）。鉄張りの旅装が月の砂で色あせた姿。
形: 丸い鉄の兜と、横一本の覗き穴・縦の筋・息の穴の面頬で顔は見えない（顔は描かない）/ 重ねた大きな肩当てで肩が広い（肩の支点が ±4.7）/
鎖帷子の胴と袖（鉄張りの旅装 = 鎖帷子、doc 40 の 41 行）・鋲の革の草摺（hem。今のメッシュでは hem・hairB は空） / 胸に斜めに掛けた綱と、左の腰に巻いた登りの綱の束 / 背に頭より高い背負子の枠と荷、下に寝具、枠に登りの鶴嘴。
色: 褪せた鉄の灰青（兜・肩当て・籠手・脛当て）と鎖の暗い灰・錆の革・麻の綱・褪せた緑灰の下着・荷の上に銀の月の砂。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box  # noqa: E402
from ash_kit import draw, rod_x, rod_z  # noqa: E402
from npc09_kit import M, mir, pair, arms, legs, run  # noqa: E402

NAME = 'npc_guest_moon_past2'

MATS = {
    'sk': M('#5e3a28', '#d8a684', 'plain', 0.2),
    'ir': M('#262c36', '#b4bcc8', 'metal', 0.3),
    'lt': M('#22140e', '#8a5a3c', 'leather', 0.4),
    'cl': M('#22261e', '#7e8670', 'cloth', 0.3),
    'ch': M('#1a1e24', '#8a94a2', 'plain', 0.2),
    'rp': M('#4a3c22', '#d8c28e', 'plain', 0.3),
    'wd': M('#24180e', '#8a6a46', 'wood', 0.3),
    'bd': M('#1e2428', '#6a7a84', 'cloth', 0.3),
    'ms': M('#6a6a88', '#f2f0fc', 'plain', 0.6),
}
P = {
    'f': '#0a0c10', 'o': '#2a303a', 'v': '#e6ecf4', 'r': '#e0e4ec', 'R': '#5a3a28', 'q': '#8a7448', 'M': '#e6e4f6',
    'm': '#a8a8c8', 'k': '#3a2418',
}


def rivets(x, y, w, h):
    return 'v' if (x % 4 == 1 and y % 4 == 2) and 0 < x < w - 1 and 0 < y < h - 1 else '.'


def chain(x, y, w, h):
    """鎖帷子の輪（2 画素ずつ段をずらした明るい点と暗い点）"""
    k = (x + (y // 2 % 2) * 2) % 4
    return 'v' if k == 0 and y % 2 == 0 else ('o' if k == 2 and y % 2 == 1 else '.')


def rope(x, y, w, h):
    return 'q' if (x + y) % 3 == 0 else '.'


def model():
    b = []
    # 兜: 丸い鉢・額の庇・天辺の筋・首の垂れ。面頬は横の覗き穴 2 本と息の穴
    b += [Box('helm', 'head', [-4.5, 21.6, -4.5], [4.5, 30.2, 4.5], 'ir'),
          Box('helm_cap', 'head', [-3.6, 30.0, -3.6], [3.6, 31.2, 3.6], 'ir'),
          Box('crest', 'head', [-0.7, 30.8, -4.0], [0.7, 32.0, 4.2], 'ir'),
          Box('brow', 'head', [-4.9, 27.0, -5.4], [4.9, 28.2, -4.2], 'ir'),
          Box('neck_guard', 'head', [-4.9, 21.0, -1.0], [4.9, 24.4, 4.9], 'ir', rot=[-12, 0, 0], pivot=[0, 24.4, 4.9])]
    visor = Box('visor', 'head', [-4.1, 21.4, -5.2], [4.1, 27.2, -4.4], 'ir')
    slit = ['.......vv.......', '.......oo.......', 'ffffffffffffffff', 'ffffffffffffffff', '.......oo.......',
            '.......oo.......', '.......oo.......', '..f.f.foof.f.f..', '..f.f.foof.f.f..', '..f.f.foof.f.f..',
            '.......oo.......', '................']
    draw(visor, 'north', lambda x, y, w, h: slit[y][x] if y < len(slit) and x < 16 else '.', P)
    b.append(visor)
    b += pair(Box('cheek_l', 'head', [3.9, 21.4, -5.0], [5.0, 27.4, 0.6], 'ir'))
    # 胴: 褪せた下着・鋲の胸板と背板・帯・草摺（hem）
    tor = Box('torso', 'body', [-4.2, 11.6, -2.1], [4.2, 21.8, 2.1], 'ch')
    chest = Box('chest', 'body', [-4.5, 14.2, -2.8], [4.5, 21.4, -1.9], 'ch')
    for x in (tor, chest):
        for f in ('north', 'south', 'east', 'west'):
            draw(x, f, chain, P)
    backp = Box('backplate', 'body', [-4.4, 14.6, 1.9], [4.4, 21.2, 2.6], 'ch')
    for f in ('south', 'east', 'west'):
        draw(backp, f, chain, P)
    belt = Box('belt', 'body', [-4.6, 11.6, -2.7], [4.6, 13.2, 2.7], 'lt')
    b += [tor, chest, backp, belt, Box('gorget', 'body', [-3.6, 20.8, -2.9], [3.6, 22.4, 2.9], 'ir')]
    tas = Box('tasset_l', 'hem', [0.2, 7.6, -2.9], [4.7, 12.0, -2.1], 'lt')
    draw(tas, 'north', lambda x, y, w, h: 'k' if y % 3 == 2 else rivets(x, y, w, h), P)
    tas_s = Box('tasset_side_l', 'hem', [4.2, 8.0, -2.4], [4.9, 12.0, 2.4], 'lt')
    b += pair(tas, tas_s)
    # 肩当て（2 枚重ね、外へ少し開く）
    pa = Box('pauldron_l', 'armL', [3.6, 19.8, -2.8], [8.8, 23.0, 2.8], 'ir', rot=[0, 0, -10], pivot=[4.7, 21.4, 0])
    pb = Box('pauldron2_l', 'armL', [5.4, 17.8, -2.6], [9.2, 20.2, 2.6], 'ir', rot=[0, 0, -16], pivot=[5.4, 19.8, 0])
    for x in (pa, pb):
        for f in ('north', 'south', 'east'):
            draw(x, f, lambda xx, y, w, h: 'r' if y == 0 else ('v' if y == h // 2 and xx % 5 == 2 else '.'), P)
    b += pair(pa, pb, Box('sand_sh_l', 'armL', [4.6, 22.6, -2.0], [7.6, 23.2, 2.0], 'ms', rot=[0, 0, -10], pivot=[4.7, 21.4, 0]))
    # 腕: 下着の袖・鉄の籠手・革の手
    b += arms('ch', 'ir', 'lt', fore_mat='ir', dx=0.4)
    # 脚: 下着・鉄の脛当て・革の長靴
    b += legs('cl', 'lt', boot_top=4.0)
    gr = Box('greave_l', 'legL', [0.0, 3.6, -2.4], [4.0, 7.8, -1.2], 'ir')
    knee = Box('knee_l', 'legL', [0.2, 7.4, -2.6], [3.8, 9.4, -1.4], 'ir')
    b += pair(gr, knee)
    # 綱: 胸に斜めに掛けた一本と、左の腰の束（YZ の輪を 4 本で）
    b += [rod_z('sling_f', 'body', (-4.2, 12.6, -3.0), (4.0, 21.6, -3.0), 1.2, 1.2, 'rp'),
          rod_z('sling_b', 'body', (-4.2, 12.6, 2.8), (4.0, 21.6, 2.8), 1.2, 1.2, 'rp')]
    cx, cy, r = 5.2, 9.6, 2.6
    coil = [Box('coil_t', 'body', [cx - 0.8, cy + r - 1.2, -r], [cx + 0.8, cy + r, r], 'rp'),
            Box('coil_b', 'body', [cx - 0.8, cy - r, -r], [cx + 0.8, cy - r + 1.2, r], 'rp'),
            Box('coil_f', 'body', [cx - 0.8, cy - r, -r], [cx + 0.8, cy + r, -r + 1.2], 'rp'),
            Box('coil_k', 'body', [cx - 0.8, cy - r, r - 1.2], [cx + 0.8, cy + r, r], 'rp'),
            Box('coil_in', 'body', [cx - 0.6, cy - r + 1.0, -r + 1.0], [cx + 0.2, cy + r - 1.0, r - 1.0], 'rp')]
    for x in coil:
        for f in ('north', 'south', 'east', 'west', 'up', 'down'):
            draw(x, f, rope, P)
    b += coil + [Box('coil_hook', 'body', [4.2, 11.0, -0.6], [5.6, 12.8, 0.6], 'ir')]
    # 背負子: 頭より高い枠・荷・下の寝具・月の砂・枠に縛った鶴嘴
    pole = Box('pole_l', 'prop_back', [2.8, 8.4, 6.4], [3.7, 27.6, 7.3], 'wd')
    b += pair(pole)
    b += [Box('bar_top', 'prop_back', [-3.7, 26.0, 6.4], [3.7, 27.0, 7.3], 'wd'),
          Box('bar_low', 'prop_back', [-3.7, 8.8, 6.4], [3.7, 9.8, 7.3], 'wd')]
    pack = Box('pack', 'prop_back', [-3.4, 13.2, 2.3], [3.4, 22.6, 6.5], 'lt')
    draw(pack, 'south', lambda x, y, w, h: 'k' if y in (4, 5) or x in (2, w - 3) else '.', P)
    roll = Box('bedroll', 'prop_back', [-4.8, 9.6, 2.6], [4.8, 13.4, 6.6], 'bd')
    b += [pack, roll, Box('sand_pack', 'prop_back', [-3.2, 22.4, 2.6], [3.2, 23.0, 6.3], 'ms'),
          Box('sand_roll', 'prop_back', [-4.6, 13.2, 5.0], [4.6, 13.7, 6.4], 'ms'),
          Box('sand_bar', 'prop_back', [-3.5, 26.9, 6.5], [3.5, 27.3, 7.2], 'ms')]
    b += pair(Box('roll_tie_l', 'prop_back', [2.6, 9.4, 2.4], [3.4, 13.6, 6.8], 'lt'))
    b += [rod_z('pick_haft', 'prop_back', (-3.0, 10.6, 7.6), (2.0, 25.4, 7.6), 1.0, 1.0, 'wd'),
          rod_z('pick_head', 'prop_back', (-0.6, 26.0, 7.6), (4.6, 23.2, 7.6), 1.2, 1.2, 'ir'),
          rod_z('pick_beak', 'prop_back', (-0.6, 26.0, 7.6), (-2.6, 23.4, 7.6), 1.2, 1.0, 'ir')]
    return b


if __name__ == '__main__':
    run(NAME, model(), MATS)
