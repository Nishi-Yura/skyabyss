# -*- coding: utf-8 -*-
"""鯨追いの組合の書記（npc_guild_clerk）の箱の模型（12/02、手順 1 のラフ。組 npc14）。
  python -I tools/models/mob/npc_guild_clerk_final.py <出力フォルダ>
鯨追いの組合の受付。ギルドを作る・入る申請、言伝ての板、ギルドの倉庫の窓口（doc 35 の 153 行）。前は -Z。骨は今の geo のまま。
形: 頭の上の高い髷（簪 2 本が左右へ）と丸い眼鏡 / 高い襟の紺の燕尾の上着（裾は後ろだけ膝まで）と白い胸 / 上腕の赤い袖留め /
左手で胸に抱えた厚い台帳（表と裏に金の鯨の紋）/ 右手の羽根ペン。
色: 上着は紺 / 胸と袖口は白 / 袖留めは赤 / 台帳は焦げ茶の革に金 / 髪は青みの黒。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, seg  # noqa: E402
from ash_kit import draw  # noqa: E402
from npc_ember_kit import M, pivots, arm, legs, face_box, pair, run  # noqa: E402

NAME = 'npc_guild_clerk'

MATS = {
    'nv': M('#10141f', '#7484a6', 'cloth', 0.3),     # 紺の上着
    'wh': M('#7a7a76', '#fafaf4', 'cloth', 0.2),     # 白い胸・袖口
    'rd': M('#4a0c0c', '#e85a48', 'cloth', 0.3),     # 赤い袖留め
    'pn': M('#2a2a32', '#a0a2b0', 'cloth', 0.3),     # ズボン
    'bt': M('#0c0a0a', '#4a3a34', 'leather', 0.6),   # 磨いた靴
    'lb': M('#24120a', '#946040', 'leather', 0.4),   # 台帳の革
    'pg': M('#8a7a58', '#fbf2d8', 'plain', 0.2),     # 台帳の紙の小口
    'gd': M('#5a3a06', '#ffe080', 'metal', 0.4),     # 金
    'fe': M('#8a8a8a', '#ffffff', 'plain', 0.2),     # 羽根
    'sk': M('#7a5240', '#f4caa8', 'plain', 0.2),
    'hr': M('#08080e', '#4a4c64', 'hair', 0.4),
}

P = {'s': '#f2c8a6', 'l': '#c8987a', 'h': '#141620', 'H': '#2c3044', 'g': '#c89a3a', 'w': '#f4f4ee', 'e': '#20283a',
     'b': '#141620', 'n': '#d4a080', 'm': '#b0504a', 'r': '#eeaa98'}

FACE = [
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhHhhhhhhhh',
    'hhhhhhHhhhhhhhhh',
    'hhhhhHssshhhhhhh',
    'hhhhssssssshhhhh',
    'hhsssssssssssshh',
    'hsbbbssssssbbbsh',
    'hggggssssssggggh',
    'hgwegggssgggewgh',
    'hggggssssssggggh',
    'hssssssnssssssss',
    'hrrsssslnssssrrh',
    'hsssssssssssssss',
    'ssssssmmmmssssss',
    'ssssssssssssssss',
    'lsssssssssssssll',
]

SIDE = ('pin_l', 'garter_l', 'tail_side_l')

WHALE = [  # 金の鯨の紋（1 字 = 1 単位を dbl で 2 倍に）
    '..gg..',
    '.gggg.',
    'gggggg',
    '.g..g.',
]


def model():
    pv = pivots(NAME)
    b = [face_box(FACE, P)]
    b += [
        # 髪: 頭の上・横・後ろ、頭の上の高い髷と左右へ出る簪
        Box('hair_top', 'head', [-4.3, 28.8, -4.3], [4.3, 30.2, 4.3], 'hr'),
        Box('hair_back', 'head', [-4.3, 23.4, 3.6], [4.3, 29.0, 4.4], 'hr'),
        Box('hair_side_l', 'head', [3.6, 23.4, -2.6], [4.4, 29.0, 4.0], 'hr'),
        Box('hair_side_r', 'head', [-4.4, 23.4, -2.6], [-3.6, 29.0, 4.0], 'hr'),
        Box('bun', 'head', [-2.6, 29.8, -0.4], [2.6, 32.4, 3.8], 'hr'),
        Box('bun_top', 'head', [-1.7, 32.2, 0.3], [1.7, 33.8, 3.1], 'hr'),
        Box('pin_l', 'head', [2.4, 31.2, 1.4], [4.8, 31.8, 2.0], 'gd'),
        # 高い襟と白い胸、紺の上着
        Box('collar', 'body', [-3.0, 21.0, -2.6], [3.0, 23.0, 2.4], 'nv'),
        Box('collar_w', 'body', [-1.6, 21.2, -2.75], [1.6, 22.6, -2.55], 'wh'),
        Box('torso', 'body', [-4.1, 11.6, -2.1], [4.1, 21.6, 2.1], 'nv'),
        Box('shirt', 'body', [-1.4, 13.4, -2.35], [1.4, 21.2, -2.05], 'wh'),
        Box('waist', 'body', [-4.3, 12.0, -2.4], [4.3, 13.2, 2.4], 'nv'),
        Box('buckle', 'body', [-0.7, 11.8, -2.65], [0.7, 13.4, -2.3], 'gd'),
        # 燕尾: 後ろだけ膝まで、2 枚に割れる
        Box('tail_side_l', 'hem', [0.3, 5.4, 1.0], [4.4, 12.2, 2.7], 'nv'),
        Box('flap', 'hem', [-4.2, 10.4, -2.5], [4.2, 12.2, 1.2], 'nv'),
        # 上腕の赤い袖留め
        Box('garter_l', 'armL', [4.1, 17.6, -1.4], [7.4, 18.6, 1.6], 'rd'),
    ]
    by = {x.name: x for x in b}
    # 胸の白に小さなボタンの列
    draw(by['shirt'], 'north', lambda x, y, w, h: 'k' if x == w // 2 and y % 3 == 1 else '.', {'k': '#2a2e40'})
    # 燕尾の割れ目（後ろの真ん中の暗い線）は左右の箱の間の段で出る
    b += arm(pv, 'R', 'nv', 'sk', cuff='wh')
    # 左腕: 上腕は縦、前腕は肘から胸の前の受け口へ（内へ斜め）。手は受け口の中
    hx, hy, hz = pv['prop_l']
    ex, ey, ez = pv['foreL']
    b += [
        Box('upper_l', 'armL', [4.1, 15.0, -1.4], [7.1, 21.8, 1.6], 'nv'),
        seg('fore_l', 'foreL', [5.6, 16.0, -0.4], [hx + 0.8, hy + 0.2, hz + 1.2], 2.8, 2.8, 'nv'),
        seg('cuff2_l', 'foreL', [hx + 1.4, hy + 0.3, hz + 2.2], [hx + 0.7, hy + 0.2, hz + 1.0], 3.1, 3.1, 'wh'),
        Box('hand_l', 'prop_l', [hx - 1.2, hy - 1.2, hz - 1.1], [hx + 1.2, hy + 1.0, hz + 1.1], 'sk'),
        # 胸に抱えた台帳（縦に立て、手が下を支える）
        Box('ledger', 'prop_l', [hx - 4.0, hy - 1.0, hz - 0.2], [hx + 2.0, hy + 6.4, hz + 1.8], 'lb'),
        Box('pages', 'prop_l', [hx - 3.8, hy - 0.8, hz - 0.25], [hx + 1.85, hy + 6.2, hz + 1.85], 'pg'),
        Box('clasp', 'prop_l', [hx - 4.2, hy + 2.0, hz + 0.4], [hx - 3.8, hy + 3.4, hz + 1.2], 'gd'),
    ]
    by = {x.name: x for x in b}
    led = by['ledger']
    # 台帳の表（-Z）と裏（+Z）に金の鯨の紋と縁の金線
    from mobkit import dbl
    W = WHALE

    def cover(x, y, w, h):
        if x in (0, w - 1) or y in (0, h - 1):
            return 'g'
        ox, oy = (w - len(W[0])) // 2, (h - len(W)) // 2
        if 0 <= y - oy < len(W) and 0 <= x - ox < len(W[0]) and W[y - oy][x - ox] == 'g':
            return 'g'
        return '.'
    for f in ('north', 'south'):
        draw(led, f, cover, {'g': '#e8c050'})
    # pages は台帳とほぼ同じ箱で前後に埋もれる: 小口だけ見せるため前後の面は台帳の方が前
    by['pages'].frm[2] = hz - 0.1
    by['pages'].to[2] = hz + 1.7
    by['pages'].frm[0] = hx + 1.9 - 0.0
    by['pages'].to[0] = hx + 2.15
    tor = by['torso']

    def back(x, y, w, h):
        ox, oy = (w - 6) // 2, 3
        return 'g' if 0 <= y - oy < 4 and 0 <= x - ox < 6 and WHALE[y - oy][x - ox] == 'g' else '.'
    draw(tor, 'south', back, {'g': '#e8c050'})
    b.append(Box('badge', 'body', [-3.4, 18.0, -2.4], [-2.0, 19.4, -2.05], 'gd'))
    # 右手（低い手）の羽根ペン
    rx, ry, rz = pv['prop_r']
    sx = (pv['foreR'][0] + rx) / 2 - 0.6
    b += [
        seg('quill', 'prop_r', [sx, ry + 0.8, rz - 0.6], [sx - 1.2, ry + 7.4, rz - 0.6], 0.9, 0.3, 'fe'),
        seg('quill_vane', 'prop_r', [sx - 0.4, ry + 3.4, rz - 0.6], [sx - 1.2, ry + 7.4, rz - 0.6], 1.6, 0.25, 'fe'),
        seg('nib', 'prop_r', [sx + 0.1, ry - 1.4, rz - 0.6], [sx, ry - 0.2, rz - 0.6], 0.5, 0.4, 'gd'),
    ]
    b += legs('pn', 'bt', boot_top=2.4)
    out = pair(b, SIDE)
    for nm, pb in (('hand_l', 'prop_l'), ('hand_r', 'prop_r')):
        h = next(x for x in out if x.name == nm)
        c = [(h.frm[i] + h.to[i]) / 2 for i in range(3)]
        d = sum((c[i] - pv[pb][i]) ** 2 for i in range(3)) ** 0.5
        assert d < 1.5, (nm, c, pv[pb], d)
    return out


if __name__ == '__main__':
    run(NAME, model(), MATS)
