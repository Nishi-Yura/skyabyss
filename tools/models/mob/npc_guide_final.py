# -*- coding: utf-8 -*-
"""都の案内人（npc_guide）の箱の模型（12/02、手順 1 のラフ。組 npc14）。
  python -I tools/models/mob/npc_guide_final.py <出力フォルダ>
都の門と広場に立ち、行き先を聞くと足もとから戸まで灯りをともす人（doc 35 の 6.12）。土地の町の案内人も同じ形。前は -Z。骨は今の geo のまま。
形: つばの広い旅の帽子 / 白い長上着（前が開き、裾が膝まで）と灰青の短い肩掛け / 右手に高い灯りの竿（上の腕木から角灯を前へ吊る）/
左手に巻いた地図 / 背に斜めに負った地図の筒。
色: 上着は生成りの白 / 肩掛けは灰青 / 縁と帯は琥珀 / 帽子は焦げ茶のフェルト / 光る所は角灯の窓（行き先を照らす灯）だけ。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, seg  # noqa: E402
from ash_kit import draw  # noqa: E402
from npc_ember_kit import M, pivots, arm, legs, face_box, pair, run  # noqa: E402

NAME = 'npc_guide'

MATS = {
    'ct': M('#6a665c', '#f6f2e6', 'cloth', 0.3),     # 生成りの白の上着
    'cp': M('#1c222e', '#74809a', 'cloth', 0.3),     # 灰青の肩掛け
    'am': M('#5a3408', '#f4c868', 'cloth', 0.3),     # 琥珀の縁・帯
    'ht': M('#1a120c', '#86644a', 'cloth', 0.3),     # 帽子のフェルト
    'pn': M('#1c1c22', '#6c6c78', 'cloth', 0.3),     # ズボン
    'bt': M('#140c08', '#6a4a32', 'leather', 0.5),
    'lt': M('#1e120a', '#9a6a40', 'leather', 0.4),   # 革（筒・帯）
    'pp': M('#6a5a3a', '#f8ecc8', 'plain', 0.2),     # 地図の紙
    'sk': M('#7a5240', '#f4caa8', 'plain', 0.2),
    'hr': M('#1e140c', '#7a5636', 'hair', 0.4),
    'wd': M('#24160a', '#8a6236', 'wood', 0.4),
    'ir': M('#101014', '#64646e', 'metal', 0.5),     # 角灯の鉄
    'lg': M('#f0a030', '#fffce0', 'plain', 0.1, glow=True),  # 角灯の窓
}

P = {'s': '#f0c4a2', 'l': '#c8987a', 'h': '#3a2616', 'H': '#5a3c24', 'w': '#f4f4ee', 'e': '#3a2a1a',
     'b': '#3a2616', 'n': '#d4a080', 'm': '#8a4a3a', 'u': '#4a3020', 'r': '#eaa890'}

FACE = [
    'hhhhhhhhhhhhhhhh',
    'hhHhhhhhhhhhhHhh',
    'hhhhsssssssshhhh',
    'hssssssssssssssh',
    'hssssssssssssssh',
    'ssbbbssssssbbbss',
    'ssssssssssssssss',
    'sswesssssssseess',
    'ssleesssssseelss',
    'ssssssslnsssssss',
    'srrsssnnnnsssrrs',
    'ssssuuuuuuuussss',
    'sssuussssssuusss',
    'ssssssmmmmssssss',
    'ssssssssssssssss',
    'lsssssssssssssll',
]

SIDE = ('brim_rim_l', 'hair_side_l', 'cuff_tail_l', 'panel_l', 'button_l')


def model():
    pv = pivots(NAME)
    b = [face_box(FACE, P)]
    b += [
        # つばの広い帽子: つば・山・へこんだ頂き・琥珀の帯
        Box('brim', 'head', [-6.4, 28.6, -6.6], [6.4, 29.4, 6.2], 'ht'),
        Box('crown', 'head', [-4.2, 29.2, -4.2], [4.2, 32.2, 4.2], 'ht'),
        Box('crown_top', 'head', [-3.4, 32.0, -3.2], [3.4, 33.0, 3.2], 'ht'),
        Box('band', 'head', [-4.35, 29.3, -4.35], [4.35, 30.4, 4.35], 'am'),
        Box('hair_side_l', 'head', [3.8, 23.6, -1.4], [4.4, 28.8, 4.2], 'hr'),
        Box('hair_back', 'head', [-4.2, 23.0, 3.8], [4.2, 28.8, 4.4], 'hr'),
        Box('tail', 'hairB', [-1.0, 22.4, 4.2], [1.0, 26.4, 5.4], 'hr'),
        # 灰青の短い肩掛けと琥珀の縁
        Box('capelet', 'body', [-5.6, 17.4, -2.8], [5.6, 22.0, 2.8], 'cp'),
        Box('capelet_rim', 'body', [-5.7, 16.8, -2.9], [5.7, 17.6, 2.9], 'am'),
        Box('collar', 'body', [-2.6, 21.6, -2.6], [2.6, 22.6, 2.4], 'cp'),
        # 白い長上着: 胴・帯・前が開いた裾（後ろと脇は膝まで、前は短い）
        Box('torso', 'body', [-4.2, 11.6, -2.1], [4.2, 21.6, 2.1], 'ct'),
        Box('belt', 'body', [-4.4, 11.6, -2.4], [4.4, 12.8, 2.4], 'lt'),
        Box('buckle', 'body', [-0.8, 11.4, -2.7], [0.8, 13.0, -2.3], 'am'),
        Box('coat_back', 'hem', [-4.6, 5.0, 0.2], [4.6, 12.0, 2.8], 'ct'),
        Box('panel_l', 'hem', [2.4, 8.4, -2.7], [4.6, 12.0, 0.4], 'ct'),
        Box('coat_rim', 'hem', [-4.7, 4.6, 0.1], [4.7, 5.4, 2.9], 'am'),
        Box('button_l', 'body', [1.4, 14.2, -2.5], [2.2, 15.0, -2.1], 'am'),
    ]
    b += arm(pv, 'L', 'ct', 'sk', cuff='cp')
    b += arm(pv, 'R', 'ct', 'sk', cuff='cp')
    b += legs('pn', 'bt', boot_top=5.6)
    by = {x.name: x for x in b}
    # 上着の前の縁に琥珀の線（開いた前を読ませる）
    for nm in ('torso',):
        draw(by[nm], 'north', lambda x, y, w, h: 'a' if x in (w // 2 - 1, w // 2) and y > 4 else '.', {'a': '#c8963a'})
    # 背の地図の筒（左下から右上へ斜め）と胸を渡る革帯
    b += [
        seg('tube', 'prop_back', [-3.8, 12.6, 3.6], [3.2, 21.0, 3.6], 2.4, 2.4, 'lt'),
        seg('tube_cap', 'prop_back', [2.7, 20.2, 3.6], [3.6, 21.6, 3.6], 2.9, 2.9, 'am'),
        seg('tube_cap2', 'prop_back', [-4.2, 12.4, 3.6], [-3.2, 13.8, 3.6], 2.9, 2.9, 'am'),
        seg('strap_f', 'body', [3.8, 21.6, -2.3], [-3.6, 12.6, -2.3], 1.1, 0.5, 'lt'),
    ]
    # 右手（前へ出した手）の灯りの竿: 縦の竿・上の腕木・吊った角灯
    rx, ry, rz = pv['prop_r']
    sx = (pv['foreR'][0] + rx) / 2 - 0.6
    b += [
        Box('pole', 'prop_r', [sx - 0.45, 4.0, rz - 0.45], [sx + 0.45, 23.0, rz + 0.45], 'wd'),
        Box('pole_cap', 'prop_r', [sx - 0.7, 22.6, rz - 0.7], [sx + 0.7, 23.6, rz + 0.7], 'am'),
        Box('arm_bar', 'prop_r', [sx - 0.4, 21.6, rz - 4.6], [sx + 0.4, 22.4, rz + 0.4], 'ir'),
        Box('hook', 'prop_r', [sx - 0.3, 19.4, rz - 4.4], [sx + 0.3, 21.8, rz - 3.8], 'ir'),
        Box('lamp_top', 'prop_r', [sx - 1.8, 18.6, rz - 5.9], [sx + 1.8, 19.6, rz - 2.3], 'ir'),
        Box('lamp', 'prop_r', [sx - 1.5, 14.6, rz - 5.6], [sx + 1.5, 18.8, rz - 2.6], 'lg'),
        Box('lamp_bot', 'prop_r', [sx - 1.8, 13.8, rz - 5.9], [sx + 1.8, 14.8, rz - 2.3], 'ir'),
    ]
    by = {x.name: x for x in b}
    for f in ('north', 'south', 'east', 'west'):
        draw(by['lamp'], f, lambda x, y, w, h: 'i' if x in (0, w - 1, w // 2) or y in (0, h - 1) else '.',
             {'i': '#2a2a30'})
    # 左手（低い手）の巻いた地図と赤い紐
    hx, hy, hz = pv['prop_l']
    cx = (pv['foreL'][0] + hx) / 2 + 0.6
    b += [
        Box('map', 'prop_l', [cx - 1.0, hy - 1.2, hz - 4.2], [cx + 1.0, hy + 0.8, hz + 2.4], 'pp'),
        Box('map_tie', 'prop_l', [cx - 1.15, hy - 1.35, hz - 2.6], [cx + 1.15, hy + 0.95, hz - 2.0], 'am'),
    ]
    out = pair(b, SIDE)
    for nm, pb in (('hand_l', 'prop_l'), ('hand_r', 'prop_r')):
        h = next(x for x in out if x.name == nm)
        c = [(h.frm[i] + h.to[i]) / 2 for i in range(3)]
        d = sum((c[i] - pv[pb][i]) ** 2 for i in range(3)) ** 0.5
        assert d < 1.5, (nm, c, pv[pb], d)
    return out


if __name__ == '__main__':
    run(NAME, model(), MATS)
