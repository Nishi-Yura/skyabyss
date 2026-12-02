# -*- coding: utf-8 -*-
"""武具屋（npc_outfitter）の箱の模型（12/02、手順 1 のラフ。組 npc15）。
  python -I tools/models/mob/npc_outfitter_final.py <出力フォルダ>
都の市の売り台の大男。盾・鎧・矢を売る元の兵（doc 35 の 157 行・台詞「身につけるのはお前さんだ、合うものを選べ」）。前は -Z。骨は今の geo のまま。
形: 肩幅の広い体（今の geo も肩が 1 単位広い）/ 鍔の広い鉄の笠兜と濃い髭 / 二枚重ねの大きな肩当てと鋲の胸板 /
背に丸い盾（鉄の縁と中の鋲）と右肩の上に矢筒の矢羽 / 右手に調整の小槌、左手に売り物の兜を提げる / 脛に鉄の脛当て。
色: 鉄は青みの灰 / 胴衣と袖は焦げ茶の革 / 腰の布と盾の面は牛血の赤 / 髭は濃い茶。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, seg  # noqa: E402
from ash_kit import draw  # noqa: E402
from npc_ember_kit import pivots, mir, pair, M, legs, face_box, run, arm  # noqa: E402

NAME = 'npc_outfitter'
PV = pivots(NAME)

MATS = {
    'st': M('#2a2e36', '#dfe4ec', 'metal', 0.4),     # 鉄
    'lt': M('#20140c', '#8c6a50', 'leather', 0.4),   # 革の胴衣・袖
    'rd': M('#2a0a08', '#b0402e', 'cloth', 0.3),     # 牛血の赤
    'wd': M('#2a1a0c', '#a07448', 'wood', 0.4),      # 盾の板・槌の柄・矢
    'fl': M('#6a6a66', '#f6f4ee', 'plain', 0.2),     # 矢羽
    'sk': M('#6a4028', '#e4ae80', 'plain', 0.2),
    'bd': M('#140c08', '#6a4428', 'hair', 0.3),      # 髭
    'pn': M('#18120e', '#5a4a3e', 'cloth', 0.3),
    'bt': M('#100a06', '#4a3020', 'leather', 0.5),
}

P = {'s': '#e0aa7c', 'l': '#b88056', 'b': '#3a2414', 'B': '#5e3c22', 'w': '#f4efe6', 'e': '#2a3a4a',
     'n': '#c48e62', 'x': '#a86a4c', 'm': '#2a160c'}

# 太い眉・低い鼻・頬の古傷・口元を覆う濃い髭（上の 3 行は兜の下になる）
FACE = [
    'BBBBBBBBBBBBBBBB',
    'BBBBBBBBBBBBBBBB',
    'B' + 's' * 14 + 'B',
    'B' + 's' * 14 + 'B',
    'Bs' + 'bbbbb' + 'ss' + 'bbbbb' + 'sB',
    'Bs' + 'sssss' + 'ss' + 'sssss' + 'sB',
    'Bs' + 'ssweb' + 'ss' + 'bewxs' + 'sB',
    'Bs' + 'sssss' + 'nn' + 'ssxss' + 'sB',
    'Bs' + 'sssss' + 'nn' + 'sxsss' + 'sB',
    'BB' + 'ssss' + 'nnnn' + 'ssss' + 'BB',
    'BBB' + 'b' * 10 + 'BBB',
    'BBb' + 'bbb' + 'mmmm' + 'bbb' + 'bBB',
    'BBb' + 'b' * 10 + 'bBB',
    'B' + 'b' * 14 + 'B',
    'BB' + 'b' * 12 + 'BB',
    'BBB' + 'b' * 10 + 'BBB',
]


def head():
    h = face_box(FACE, P, mat='bd')
    b = [h]
    # 鍔の広い鉄の笠兜（頭の上の椀・広い鍔・頂の突起・顎紐）
    b += [
        Box('kettle', 'head', [-4.4, 27.8, -4.4], [4.4, 31.0, 4.4], 'st'),
        Box('kettle_top', 'head', [-3.2, 30.6, -3.2], [3.2, 32.2, 3.2], 'st'),
        Box('kettle_knob', 'head', [-0.8, 31.8, -0.8], [0.8, 33.0, 0.8], 'st'),
        Box('brim', 'head', [-6.2, 27.6, -6.2], [6.2, 28.4, 6.2], 'st', rot=[4, 0, 0], pivot=[0, 28.0, 0]),
        Box('strap_l', 'head', [4.0, 22.0, -1.2], [4.5, 28.0, -0.2], 'lt'),
    ]
    by = {x.name: x for x in b}
    for f in ('north', 'south', 'east', 'west'):
        draw(by['kettle'], f, lambda x, y, w, h: 'R' if y == h - 2 else ('r' if y == h - 1 else '.'), {'R': '#f4f6fa', 'r': '#3a3e48'})
    return pair(b, ('strap_l',))


def body():
    b = [
        Box('torso', 'body', [-4.8, 11.8, -2.4], [4.8, 21.7, 2.4], 'lt'),
        Box('plate', 'body', [-4.1, 14.2, -2.9], [4.1, 21.2, -2.2], 'st'),
        Box('plate_b', 'body', [-4.1, 14.2, 2.2], [4.1, 21.2, 2.9], 'st'),
        Box('gorget', 'body', [-3.2, 20.4, -2.9], [3.2, 21.8, 2.9], 'st'),
        Box('belt', 'body', [-5.0, 11.4, -2.8], [5.0, 12.8, 2.8], 'lt'),
        Box('buckle', 'body', [-1.1, 11.2, -3.1], [1.1, 13.0, -2.6], 'st'),
        # 腰の前後の赤い垂れ布と革の草摺（左右に割れ、脚の骨に付けて脚と一緒に振れる）
        Box('tasset_f_l', 'legL', [0.1, 5.6, -3.0], [2.8, 11.8, -2.4], 'rd'),
        Box('tasset_b_l', 'legL', [0.1, 5.6, 2.4], [2.8, 11.8, 3.0], 'rd'),
        Box('skirt_l', 'legL', [0.0, 8.2, -2.6], [4.6, 11.8, 2.6], 'lt'),
        # 背の丸い盾（八角に近い重ね）と中の鋲
        Box('shield_a', 'prop_back', [-4.4, 12.4, 3.0], [4.4, 20.6, 4.0], 'rd'),
        Box('shield_b', 'prop_back', [-3.4, 11.4, 3.0], [3.4, 21.6, 4.0], 'rd'),
        Box('shield_rim', 'prop_back', [-4.6, 12.2, 3.0], [4.6, 20.8, 3.6], 'st'),
        Box('shield_rim2', 'prop_back', [-3.6, 11.2, 3.0], [3.6, 21.8, 3.6], 'st'),
        Box('shield_boss', 'prop_back', [-1.3, 14.7, 3.8], [1.3, 17.3, 4.8], 'st'),
        # 右肩の上へ出る矢筒と矢羽（頭が回っても当たらない外側）
        Box('quiver', 'prop_back', [-5.2, 13.0, 4.0], [-2.8, 22.0, 5.8], 'lt', rot=[0, 0, -18], pivot=[-4.0, 13.0, 4.9]),
    ]
    by = {x.name: x for x in b}
    # 胸板の鋲と縁、盾の面の十字の帯
    def rivets(x, y, w, h):
        if y == 0 or x in (0, w - 1):
            return 'R'
        return 'v' if (y in (2, h - 3) and x % 4 == 2) else ('d' if x == w // 2 and 2 < y < h - 3 else '.')
    draw(by['plate'], 'north', rivets, {'R': '#f4f6fa', 'v': '#ffffff', 'd': '#4a4e58'})
    draw(by['plate_b'], 'south', rivets, {'R': '#f4f6fa', 'v': '#ffffff', 'd': '#4a4e58'})
    for nm in ('shield_a', 'shield_b'):
        draw(by[nm], 'south', lambda x, y, w, h: 'c' if x in (w // 2 - 1, w // 2) or y in (h // 2 - 1, h // 2) else '.', {'c': '#e8c070'})
    for f in ('north', 'south'):
        draw(by['tasset_f_l' if f == 'north' else 'tasset_b_l'], f,
             lambda x, y, w, h: 'T' if y >= h - 2 else ('t' if x in (1, w - 2) else '.'), {'T': '#e8c070', 't': '#5a1410'})
    # 矢（3 本、高さと向きを少しずつ変える）
    for i, (dx, top, tilt) in enumerate(((-4.6, 25.4, -14), (-3.6, 26.0, -20), (-5.4, 24.8, -10))):
        b.append(Box(f'arrow{i}', 'prop_back', [dx - 0.3, 20.0, 4.6 + i * 0.3], [dx + 0.3, top - 1.2, 5.2 + i * 0.3], 'wd',
                     rot=[0, 0, tilt], pivot=[-4.0, 13.0, 4.9]))
        b.append(Box(f'fletch{i}', 'prop_back', [dx - 0.6, top - 2.4, 4.4 + i * 0.3], [dx + 0.6, top, 5.4 + i * 0.3], 'fl',
                     rot=[0, 0, tilt], pivot=[-4.0, 13.0, 4.9]))
    # 二枚重ねの肩当て（腕の骨に付けて腕と一緒に動く）
    b += [
        Box('pauldron_l', 'armL', [4.9, 19.4, -2.8], [8.6, 22.2, 2.8], 'st', rot=[0, 0, -14], pivot=[5.4, 21.0, 0]),
        Box('pauldron2_l', 'armL', [5.2, 17.6, -2.5], [8.8, 20.2, 2.5], 'st', rot=[0, 0, -22], pivot=[5.4, 21.0, 0]),
    ]
    by = {x.name: x for x in b}
    for nm in ('pauldron_l', 'pauldron2_l'):
        for f in ('north', 'south', 'east'):
            draw(by[nm], f, lambda x, y, w, h: 'R' if y == h - 1 else ('d' if y == 0 else '.'), {'R': '#f8faff', 'd': '#3a3e48'})
    b = pair(b, ('pauldron_l', 'pauldron2_l', 'tasset_f_l', 'tasset_b_l', 'skirt_l'))
    b += legs('pn', 'bt', boot_top=4.2, wide=0.1)
    greave = Box('greave_l', 'legL', [-0.3, 4.0, -2.5], [4.2, 9.8, -1.8], 'st')
    draw(greave, 'north', lambda x, y, w, h: 'R' if y == 0 else ('d' if x == w // 2 else '.'), {'R': '#f8faff', 'd': '#4a4e58'})
    b += [greave, mir(greave, 'greave_r')]
    return b


def arms():
    b = arm(PV, 'L', 'lt', 'sk', w=3.4, cuff='st') + arm(PV, 'R', 'lt', 'sk', w=3.4, cuff='st')
    # 右手: 調整の小槌（柄を前へ倒し、頭は鉄）
    hx, hy, hz = PV['prop_r']
    cx = (PV['foreR'][0] + hx) / 2 - 0.6
    b += [
        seg('mallet_haft', 'prop_r', [cx, hy, hz + 1.6], [cx, hy - 5.4, hz - 2.6], 0.8, 0.8, 'wd'),
        Box('mallet_head', 'prop_r', [cx - 0.9, hy - 6.6, hz - 4.4], [cx + 0.9, hy - 4.8, hz - 1.0], 'st'),
    ]
    # 左手: 売り物の兜を顎紐で提げる
    hx, hy, hz = PV['prop_l']
    cx = (PV['foreL'][0] + hx) / 2 + 0.6
    b += [
        Box('helm_strap', 'prop_l', [cx - 0.3, hy - 3.0, hz - 0.3], [cx + 0.3, hy - 1.0, hz + 0.3], 'lt'),
        Box('helm', 'prop_l', [cx - 1.8, hy - 6.4, hz - 1.8], [cx + 1.8, hy - 2.8, hz + 1.8], 'st'),
        Box('helm_crest', 'prop_l', [cx - 0.4, hy - 2.9, hz - 1.6], [cx + 0.4, hy - 2.2, hz + 1.6], 'rd'),
    ]
    helm = b[-2]
    draw(helm, 'north', lambda x, y, w, h: 'k' if y in (2, 3) and 1 <= x <= w - 2 else ('R' if y == 0 else '.'),
         {'k': '#14161a', 'R': '#f8faff'})
    draw(helm, 'south', lambda x, y, w, h: 'R' if y == 0 else '.', {'R': '#f8faff'})
    return b


def model():
    return head() + body() + arms()


if __name__ == '__main__':
    run(NAME, model(), MATS)
