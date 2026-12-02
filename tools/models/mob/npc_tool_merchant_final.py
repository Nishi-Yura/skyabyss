# -*- coding: utf-8 -*-
"""道具屋（npc_tool_merchant）の箱の模型（12/02、手順 1 のラフ。組 npc17）。
  python -I tools/models/mob/npc_tool_merchant_final.py <出力フォルダ>
都の 1 列目の施設の道具屋（doc 35。舟・方位盤・海図・採集の道具）。恰幅のよい陽気な中年の男。
形: 太い胴と突き出た腹（肩の支点も広い）/ 短い庇のハンチング帽、太い八の字の口髭とにかっと笑う口 /
膝下までのオリーブの外套、前が開いて生成りのシャツ、腰の太い革帯と左右の袋 /
背の木の背負子から、肩の上へ左につるはしの頭・右にシャベルの刃・真ん中に巻いた海図の筒が突き出る（遠目の影の主役）、背の面に真鍮の方位盤 /
右手に金槌、左手に真鍮の望遠鏡。色: オリーブの外套・生成り・焦茶の革・真鍮・鉄の灰。光る所はなし。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, seg  # noqa: E402
from ash_kit import draw  # noqa: E402
from npc_ember_kit import M, arm, legs, face_box, pair, pivots, run  # noqa: E402

NAME = 'npc_tool_merchant'
PV = pivots(NAME)

MATS = {
    'co': M('#1e2410', '#7a8a4e'),                 # オリーブの外套
    'sh': M('#5a4a30', '#e0cc9c'),                 # 生成りのシャツ
    'lt': M('#20140a', '#8a5e34', 'leather', 0.5),
    'tr': M('#1a140e', '#5e4c38'),
    'bt': M('#120c08', '#4e3a28', 'leather', 0.5),
    'sk': M('#6a3e24', '#e0a880', 'plain', 0.2),
    'hr': M('#2a1a0c', '#7a5230', 'hair', 0.5),
    'ht': M('#2e2414', '#94784c'),                 # 帽子
    'wd': M('#2a1a0c', '#a07444', 'wood', 0.5),
    'br': M('#4a3010', '#f4cc74', 'metal', 0.4),
    'ir': M('#1e2024', '#a8aeb6', 'metal', 0.4),
    'pp': M('#6a6048', '#efe6cc', 'plain', 0.2),
}

P = {'h': '#4a2e16', 'H': '#6a4424', 's': '#e0a880', 'd': '#b07a58', 'k': '#1a120c', 'w': '#fafafa', 'e': '#5a4628',
     'b': '#3a2412', 'M': '#4a2e16', 'm': '#5a1e14', 't': '#fafaf4', 'p': '#e88a70', 'n': '#c88664',
     'x': '#2a1a10', 'r': '#b03020', 'g': '#4a3010', 'G': '#fff0b0', 'i': '#3a5a8a'}


def sym(left):
    assert len(left) == 8, left
    return left + left[::-1]


FACE = [
    sym('hhhhhhhh'),
    sym('hhhhhhhh'),
    sym('hhhhhhhh'),
    sym('hhhhhhhh'),
    sym('hsssssss'),
    sym('ssbbbbss'),      # 弓なりの太い眉
    sym('sbssssbs'),
    sym('sswkesss'),      # 細めた笑い目
    sym('sssssssn'),
    sym('spssssnn'),      # 赤い頬と団子鼻
    sym('sMMMMMMM'),      # 八の字の口髭
    sym('MMMsssss'),
    sym('ssmttttt'),      # にかっと笑う口
    sym('sssmmmmm'),
    sym('ssssssss'),
    sym('dsssssss'),
]


def compass(x, y, w, h):
    """方位盤: 真鍮の縁、白い盤、赤と黒の針"""
    cx, cy = (w - 1) / 2, (h - 1) / 2
    r = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
    if r > cx + 0.4:
        return 'x'
    if r > cx - 1.2:
        return 'g'
    if abs(x - cx) < 0.6 and y < cy:
        return 'r'
    if abs(x - cx) < 0.6:
        return 'x'
    return 'G'


def coat_front(x, y, w, h):
    """外套の前の合わせ: 真ん中は生成りのシャツ、ボタンの列"""
    c = (w - 1) / 2
    if abs(x - c) < 2.5:
        return 'x' if abs(x - c) < 0.6 and y % 4 == 1 else 't'
    return '.'


def model():
    b = legs('tr', 'bt', boot_top=4.2, wide=0.2)
    # 太い胴と腹
    torso = Box('torso', 'body', [-4.6, 11.8, -2.4], [4.6, 21.6, 2.4], 'co')
    draw(torso, 'north', coat_front, P)
    b += [torso,
          Box('belly', 'body', [-3.4, 12.4, -3.4], [3.4, 18.4, -2.3], 'sh'),
          Box('belt', 'body', [-4.8, 12.2, -3.6], [4.8, 13.8, 2.6], 'lt'),
          Box('buckle', 'body', [-1.0, 12.0, -3.9], [1.0, 14.0, -3.5], 'br'),
          Box('pouch_l', 'body', [3.6, 9.6, -2.4], [5.6, 12.8, 0.4], 'lt'),
          Box('lapel_l', 'body', [1.0, 15.0, -2.8], [3.4, 21.6, -2.3], 'co')]
    # 膝下までの外套（hem）: 前が開く
    b += [Box('coat_l', 'hem', [0.8, 4.6, -2.7], [4.9, 12.0, 2.7], 'co'),
          Box('coat_back', 'hem', [-4.9, 4.6, 0.6], [4.9, 12.0, 2.8], 'co'),
          Box('coat_rim_l', 'hem', [0.7, 4.2, -2.8], [5.0, 5.0, 2.8], 'lt')]
    # 腕
    b += arm(PV, 'L', 'co', 'sk', w=3.2, cuff='lt')
    b += arm(PV, 'R', 'co', 'sk', w=3.2, cuff='lt')
    # 右手: 金槌（柄を握り、頭が上）
    rx, ry, rz = PV['prop_r']
    qx = (PV['foreR'][0] + rx) / 2 - 0.6
    b += [Box('hammer_haft', 'prop_r', [qx - 0.45, ry - 3.2, rz - 0.45], [qx + 0.45, ry + 3.6, rz + 0.45], 'wd'),
          Box('hammer_head', 'prop_r', [qx - 1.1, ry + 3.2, rz - 3.0], [qx + 1.1, ry + 5.2, rz + 1.8], 'ir')]
    # 左手: 真鍮の望遠鏡（前へ向けて、太い方が手前）
    lx, ly, lz = PV['prop_l']
    cx = (PV['foreL'][0] + lx) / 2 + 0.6
    b += [Box('scope_a', 'prop_l', [cx - 0.9, ly - 0.9, lz - 1.0], [cx + 0.9, ly + 0.9, lz + 2.6], 'br'),
          Box('scope_b', 'prop_l', [cx - 0.7, ly - 0.7, lz - 3.8], [cx + 0.7, ly + 0.7, lz - 0.9], 'br'),
          Box('scope_c', 'prop_l', [cx - 0.5, ly - 0.5, lz - 5.6], [cx + 0.5, ly + 0.5, lz - 3.7], 'br'),
          Box('scope_band', 'prop_l', [cx - 1.0, ly - 1.0, lz + 1.6], [cx + 1.0, ly + 1.0, lz + 2.4], 'lt')]
    # 背負子: 木の枠と荷、肩の上へ突き出る道具（頭が回っても当たらないよう z 6 より後ろ）
    disc = Box('compass', 'prop_back', [-2.2, 12.4, 7.6], [2.2, 16.8, 8.2], 'br')
    draw(disc, 'south', compass, P)
    b += [Box('pack', 'prop_back', [-4.2, 10.0, 3.0], [4.2, 19.6, 7.6], 'lt'),
          Box('pack_flap', 'prop_back', [-4.4, 17.0, 2.9], [4.4, 20.0, 7.8], 'ht'),
          Box('frame_l', 'prop_back', [4.2, 8.6, 5.6], [5.2, 20.8, 6.6], 'wd'),
          Box('frame_bar', 'prop_back', [-5.2, 8.6, 5.6], [5.2, 9.6, 6.6], 'wd'),
          Box('strap_l', 'prop_back', [1.8, 12.0, 2.4], [3.2, 21.8, 3.1], 'lt'),
          disc,
          # 海図の筒 2 本（真ん中）
          Box('chart_a', 'prop_back', [-2.4, 18.0, 6.0], [-0.4, 25.6, 8.0], 'pp'),
          Box('chart_a_tie', 'prop_back', [-2.6, 23.4, 5.8], [-0.2, 24.2, 8.2], 'lt'),
          Box('chart_b', 'prop_back', [0.2, 18.0, 6.2], [1.8, 23.8, 7.8], 'pp')]
    # 左肩の上: つるはし（柄は斜め、頭は横へ）
    b += [seg('pick_haft', 'prop_back', [3.2, 11.0, 6.8], [5.6, 28.0, 6.8], 1.0, 1.0, 'wd'),
          seg('pick_head_a', 'prop_back', [5.4, 27.6, 6.8], [10.2, 25.2, 6.8], 1.4, 1.2, 'ir'),
          seg('pick_head_b', 'prop_back', [5.8, 27.6, 6.8], [1.6, 26.0, 6.8], 1.4, 1.2, 'ir')]
    # 右肩の上: シャベル（柄は斜め、刃が上）
    b += [seg('shovel_haft', 'prop_back', [-3.0, 11.0, 6.6], [-6.0, 25.0, 6.6], 1.0, 1.0, 'wd'),
          seg('shovel_blade', 'prop_back', [-5.8, 24.4, 6.6], [-7.0, 30.0, 6.6], 0.6, 3.4, 'ir'),
          Box('shovel_grip', 'prop_back', [-4.0, 10.0, 6.0], [-1.8, 11.2, 7.2], 'wd')]
    # 頭: 顔・ハンチング帽（短い庇）
    b.append(face_box(FACE, P, mat='hr'))
    b += [Box('cap', 'head', [-4.5, 28.0, -4.3], [4.5, 29.8, 4.5], 'ht'),
          Box('cap_top', 'head', [-4.7, 29.6, -5.6], [4.7, 30.6, 4.1], 'ht'),
          Box('cap_bill', 'head', [-4.2, 28.0, -6.4], [4.2, 28.8, -4.2], 'lt'),
          Box('cap_button', 'head', [-0.7, 31.2, -1.6], [0.7, 31.8, -0.2], 'lt')]
    return pair(b, ('pouch_l', 'lapel_l', 'coat_l', 'coat_rim_l', 'strap_l', 'frame_l'))


if __name__ == '__main__':
    run(NAME, model(), MATS)
