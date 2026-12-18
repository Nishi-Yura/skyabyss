# -*- coding: utf-8 -*-
"""素材屋（npc_material_trader）の箱の模型（12/02、手順 1 のラフ。組 npc15）。
  python -I tools/models/mob/npc_material_trader_final.py <出力フォルダ>
都の市の売り台の女。鉄・銅・炭・共鳴の欠片を売り、巨神の素材を買い取る目利き（doc 35 の 158 行・台詞「目利きは確かだからね」）。前は -Z。骨は今の geo のまま。
形: 布を高く巻いた頭（後ろに結び目の垂れ）と左目にかけた真鍮の拡大鏡 / 左手で胸の前に欠片を掲げて見る / 右手に提げた天秤 /
胸を斜めに渡る小瓶の帯（前と後ろ）/ 膝上までの上衣と革の胴着、腰の両脇に見本の袋。
色: 上衣は藍鼠 / 巻き布は芥子色 / 胴着と袋は焦げ茶の革 / 天秤と拡大鏡は真鍮。光る所は掲げた共鳴の欠片（青緑）1 か所。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, seg  # noqa: E402
from ash_kit import draw, rod_x  # noqa: E402
from npc_ember_kit import pivots, mir, pair, M, legs, face_box, run, arm  # noqa: E402

NAME = 'npc_material_trader'
PV = pivots(NAME)

MATS = {
    'tu': M('#1c222c', '#7a8898', 'cloth', 0.3),     # 上衣（藍鼠）
    'tb': M('#4a2e0c', '#f0c45a', 'cloth', 0.3),     # 巻き布（芥子色）
    'lv': M('#1e120a', '#8a5c38', 'leather', 0.4),   # 胴着・袋・帯
    'br': M('#3a2608', '#f4d27a', 'metal', 0.4),     # 真鍮
    'gl': M('#0a2a2c', '#bff6ec', 'crystal', 0.3),   # 共鳴の欠片
    'vi': M('#1a2a30', '#a8d4dc', 'plain', 0.2),     # 小瓶の硝子
    'sk': M('#7a5040', '#f6d2b6', 'plain', 0.2),
    'hr': M('#140e0c', '#5a4436', 'hair', 0.3),      # 黒茶の髪
    'pn': M('#16161a', '#4c4e58', 'cloth', 0.3),     # 股引
    'bt': M('#120a06', '#5a3c26', 'leather', 0.5),
}

P = {'h': '#3a2a22', 's': '#f0c8aa', 'l': '#c89a7e', 'b': '#2a1c16', 'w': '#f8f4ee', 'e': '#3a5a6a',
     'n': '#d0a084', 'm': '#9a4a44', 'r': '#e8a090', 'k': '#b07a62'}

# 左の眉を上げ、口の右だけ上がる（品定めの顔）。目尻に皺
FACE = [
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hh' + 's' * 12 + 'hh',
    'h' + 's' * 14 + 'h',
    'hs' + 'bbb' + 's' * 7 + 'ss' + 'sh',
    'hs' + 'sss' + 's' * 5 + 'bbbb' + 'sh',
    'hs' + 'wee' + 's' * 6 + 'eew' + 'sh',
    'hk' + 'sss' + 's' * 6 + 'sss' + 'kh',
    's' * 16,
    's' * 7 + 'nn' + 's' * 7,
    'ss' + 'r' + 's' * 4 + 'nn' + 's' * 4 + 'r' + 'ss',
    's' * 16,
    's' * 5 + 'mmmm' + 'm' + 's' + 's' * 5,
    's' * 10 + 'l' + 's' * 5,
    's' * 16,
    's' * 6 + 'llll' + 's' * 6,
]


def head():
    b = [face_box(FACE, P)]
    # 高く巻いた布（下の輪・上の膨らみ・前の重ね・後ろの結び目と短い垂れ）
    b += [
        Box('wrap_lo', 'head', [-4.5, 26.8, -4.5], [4.5, 29.0, 4.5], 'tb'),
        Box('wrap_hi', 'head', [-3.9, 28.6, -3.7], [3.9, 31.0, 3.9], 'tb', rot=[-6, 0, 0], pivot=[0, 28.6, 0]),
        Box('wrap_top', 'head', [-2.7, 30.4, -2.2], [2.7, 32.6, 3.0], 'tb', rot=[-12, 0, 0], pivot=[0, 28.6, 0]),
        Box('hair_back', 'head', [-4.3, 22.2, 3.7], [4.3, 27.2, 4.4], 'hr'),
        Box('wrap_cross', 'head', [-2.6, 27.4, -4.9], [1.4, 30.6, -4.3], 'tb', rot=[0, 0, 24], pivot=[-0.6, 29.0, -4.6]),
        Box('wrap_knot', 'hairB', [-1.4, 26.6, 4.2], [1.4, 29.0, 5.6], 'tb'),
        Box('wrap_tail', 'hairB', [-1.0, 23.0, 4.6], [1.0, 26.8, 5.4], 'tb'),
        # こめかみの髪
        Box('hair_l', 'head', [3.8, 23.4, -2.4], [4.3, 27.0, 3.6], 'hr'),
        # 左目の拡大鏡（真鍮の筒と頭を回る帯）
        Box('loupe', 'head', [0.9, 24.6, -5.8], [3.1, 26.8, -4.0], 'br'),
        Box('loupe_band', 'head', [3.9, 25.3, -4.1], [4.4, 26.1, 3.0], 'br'),
    ]
    b = pair(b, ('hair_l',))
    b.append(mir(b[-1], 'loupe_band_r'))
    return b


def body():
    b = [
        Box('torso', 'body', [-4.1, 11.8, -2.1], [4.1, 21.7, 2.1], 'tu'),
        Box('vest', 'body', [-4.35, 13.0, -2.4], [4.35, 21.0, 2.4], 'lv'),
        Box('collar', 'body', [-2.6, 20.4, -2.7], [2.6, 21.8, 2.6], 'tu'),
        Box('belt', 'body', [-4.5, 11.6, -2.6], [4.5, 12.8, 2.6], 'lv'),
        Box('buckle', 'body', [-1.0, 11.4, -2.9], [1.0, 13.0, -2.4], 'br'),
        # 膝上までの上衣の裾（左右に割れ、脚の骨に付けて脚と一緒に振れる）
        Box('skirt_l', 'legL', [0.0, 6.2, -2.5], [4.3, 12.0, 2.5], 'tu'),
        # 腰の両脇の見本の袋
        Box('pouch_l', 'body', [4.2, 8.6, -1.6], [5.6, 12.0, 1.4], 'lv'),
        Box('pouch_flap_l', 'body', [4.1, 11.0, -1.8], [5.8, 12.4, 1.6], 'lv'),
    ]
    by = {x.name: x for x in b}
    # 胴着の前の合わせと縁、上衣の裾の明るい線
    draw(by['vest'], 'north', lambda x, y, w, h: 'd' if x in (w // 2 - 1, w // 2) and y > 1 else ('R' if y == 0 else '.'),
         {'d': '#24160e', 'R': '#b08060'})
    for f in ('north', 'south', 'east'):
        draw(by['skirt_l'], f, lambda x, y, w, h: 'T' if y >= h - 2 else '.', {'T': '#c8a050'})
    # 胸を斜めに渡る小瓶の帯（左肩から右の腰へ。前と後ろ）
    for side, z0, z1 in (('f', -2.9, -2.3), ('b', 2.3, 2.9)):
        b.append(seg(f'sash_{side}', 'body', [3.4, 21.2, (z0 + z1) / 2], [-3.6, 12.6, (z0 + z1) / 2], 1.6, z1 - z0, 'lv'))
    for i, t in enumerate((0.25, 0.45, 0.65)):
        x = 3.4 + (-7.0) * t
        y = 21.2 + (-8.6) * t
        b.append(Box(f'vial{i}', 'body', [x - 0.6, y - 1.0, -3.4], [x + 0.6, y + 0.8, -2.6], 'vi'))
        b.append(Box(f'vial{i}_b', 'body', [x - 0.6, y - 1.0, 2.6], [x + 0.6, y + 0.8, 3.4], 'vi'))
    b = pair(b, ('pouch_l', 'pouch_flap_l', 'skirt_l'))
    b += legs('pn', 'bt', boot_top=4.6)
    return b


def arms():
    # 右腕: 下ろして天秤を提げる（ember_kit の腕）
    b = arm(PV, 'R', 'tu', 'sk', cuff='lv')
    hx, hy, hz = PV['prop_r']
    cx = (PV['foreR'][0] + hx) / 2 - 0.6
    # 天秤: 握りの輪・柱・前後に渡す竿・皿を吊る紐・皿（脚に当たらないよう外へ）
    sx = cx - 0.6
    b += [
        Box('scale_ring', 'prop_r', [sx - 0.5, hy - 2.4, hz - 0.5], [sx + 0.5, hy - 1.2, hz + 0.5], 'br'),
        Box('scale_post', 'prop_r', [sx - 0.4, hy - 4.6, hz - 0.4], [sx + 0.4, hy - 2.2, hz + 0.4], 'br'),
        Box('scale_beam', 'prop_r', [sx - 0.4, hy - 4.6, hz - 4.0], [sx + 0.4, hy - 3.8, hz + 4.6], 'br'),
    ]
    for tag, zc in (('a', hz - 3.6), ('b', hz + 4.2)):
        b += [
            Box(f'scale_cord_{tag}', 'prop_r', [sx - 0.2, hy - 7.4, zc - 0.2], [sx + 0.2, hy - 4.0, zc + 0.2], 'lv'),
            Box(f'scale_pan_{tag}', 'prop_r', [sx - 1.4, hy - 8.0, zc - 1.4], [sx + 1.4, hy - 7.2, zc + 1.4], 'br'),
        ]
    b.append(Box('ore_lump', 'prop_r', [sx - 0.8, hy - 7.4, hz - 4.4], [sx + 0.8, hy - 6.2, hz - 2.8], 'pn'))
    # 左腕: 肘から胸の前へ曲げ、欠片を目の高さ近くへ掲げる（前腕は内へ向かうので seg）
    ex, ey, ez = PV['foreL']
    px, py, pz = PV['prop_l']
    b += [
        Box('upper_l', 'armL', [4.0, ey - 0.9, ez - 1.5], [7.0, 21.8, ez + 1.7], 'tu'),
        seg('fore_l', 'foreL', [5.4, ey + 0.4, ez], [px + 0.4, py + 0.2, pz + 0.6], 2.8, 2.8, 'tu'),
        seg('cuff_l', 'foreL', [px + 1.4, py + 0.3, pz + 2.2], [px + 0.6, py + 0.2, pz + 0.9], 3.1, 3.1, 'lv'),
        Box('hand_l', 'prop_l', [px - 1.2, py - 1.4, pz - 1.2], [px + 1.2, py + 1.0, pz + 1.2], 'sk'),
        # 共鳴の欠片（指の上に立てる。少し傾ける）
        Box('shard', 'prop_l', [px - 0.7, py + 0.6, pz - 0.7], [px + 0.7, py + 3.6, pz + 0.7], 'gl',
            rot=[0, 0, -14], pivot=[px, py + 0.8, pz]),
        Box('shard_tip', 'prop_l', [px - 0.4, py + 3.4, pz - 0.4], [px + 0.4, py + 4.4, pz + 0.4], 'gl',
            rot=[0, 0, -14], pivot=[px, py + 0.8, pz]),
    ]
    by = {x.name: x for x in b}
    for nm in ('shard', 'shard_tip'):
        for f in ('north', 'south', 'east', 'west'):
            draw(by[nm], f, lambda x, y, w, h: 'G', {'G': '#8ff0e0'}, 'G')
    return b


def model():
    return head() + body() + arms()


if __name__ == '__main__':
    run(NAME, model(), MATS)
