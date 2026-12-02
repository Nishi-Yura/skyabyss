# -*- coding: utf-8 -*-
"""霜垣の矢羽師ハヤ（npc_guest_frostfort_fletcher）の箱の模型（12/02、手順 1 のラフ。組 npc07）。
  python -I tools/models/mob/npc_guest_frostfort_fletcher_final.py <出力フォルダ>
嵐の高地の北西、霜垣の集落で矢に羽を継ぐ女（霜の朝に羽を継ぐ。雷を浴びた羽を探す）。前は -Z。骨は今の geo のまま。細身。
形: 高く結った長い馬の尾の髪と、結び目に立てた白い羽 1 枚 / 霜色の耳当ての帯 / 口元まで巻いた厚い襟巻き /
背に斜めの矢筒と、肩の上へ突き出す白い矢羽の束 / 胸を斜めに渡る矢筒の帯 / 腰の両脇に羽の束を挿した袋 / 前の革の前掛けの物入れに継ぐ前の羽 / 両腕の革の籠手 / 脛に巻いた布。
今の模型（頭巾と肩掛け）からは離れ、頭巾の代わりに耳当てと馬の尾で影を分けた（狩人シモの頭巾・肩掛けと重ならないように）。
色: 上着は霜の朝の青灰 / 襟巻き・耳当て・矢羽は白 / 革は茶 / 帯の金具と矢筒の輪は銅。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, seg  # noqa: E402
from ash_kit import draw, rod_x  # noqa: E402
from npc07_kit import pair, mat, face, write  # noqa: E402

MATS = {
    'co': mat('#1a2432', '#6a86a2', 'cloth', 0.3),      # 上着
    'wh': mat('#6a727c', '#f4f6f8', 'cloth', 0.3),      # 襟巻き・耳当て
    'fe': mat('#8a96a2', '#ffffff', 'plain', 0.2),      # 矢羽
    'lt': mat('#24160c', '#9a6c40', 'leather', 0.5),
    'cu': mat('#4a1e0c', '#f0a86a', 'metal', 0.4),      # 銅
    'pn': mat('#1c1e24', '#5a5e6a', 'cloth', 0.3),
    'bt': mat('#140c08', '#5c4030', 'leather', 0.5),
    'sk': mat('#8a5e4a', '#f4d4bc', 'plain', 0.2),
    'hr': mat('#120c0a', '#5a4234', 'hair', 0.3),
    'wd': mat('#2a1a0c', '#a07a4c', 'wood', 0.4),
}

P = {'s': '#ecc6ac', 'd': '#c89a80', 'h': '#3a2a22', 'w': '#f4f2ec', 'e': '#3a5a7a', 'E': '#9ac0e0',
     'b': '#2a1c16', 'n': '#d0a488', 'r': '#e8a090', 'm': '#9a4a44'}

FACE = [
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhsshhhhhhh',
    'hhhhsssssssshhhh',
    'hsssssssssssssss',
    'hsbbbssssssbbbsh',
    'hssssssssssssssh',
    'hswEessssssEewsh',
    'hsseessssssseesh',
    'hssssssnnssssssh',
    'hsrrssssssssrrsh',
    'hssssssmmssssssh',
    'ssssssssssssssss',
    'ssssssssssssssss',
    'ssssssssssssssss',
    'ssssssssssssssss',
]
FACE[4] = 'hssssssssssssssh'
FACE[8] = 'hsseesssssseessh'


def fold_fn(x, y, w, h):
    return 'k' if y % 4 == 3 else '.'


WP = {'k': '#9aa4ae'}


def model():
    head = Box('head', 'head', [-4, 21.6, -4], [4, 29.6, 4], 'sk')
    head.art['north'] = face(FACE, P)
    scarf = Box('scarf', 'body', [-4.3, 20.4, -4.5], [4.3, 23.0, 3.6], 'wh')
    for f in ('north', 'south', 'east', 'west'):
        draw(scarf, f, fold_fn, WP)
    b = [
        head,
        Box('hair_top', 'head', [-4.3, 28.4, -4.3], [4.3, 30.2, 4.3], 'hr'),
        Box('hair_l', 'head', [3.7, 22.6, -3.0], [4.3, 28.4, 4.3], 'hr'),
        Box('hair_back', 'head', [-4.3, 22.6, 3.6], [4.3, 28.4, 4.3], 'hr'),
        Box('band_l', 'head', [4.2, 26.0, -0.8], [4.7, 30.4, 1.4], 'wh'),
        Box('earband_top', 'head', [-4.7, 29.9, -0.8], [4.7, 30.6, 1.4], 'wh'),
        Box('earpad_l', 'head', [4.2, 24.4, -1.8], [5.3, 27.6, 2.4], 'wh'),
        # 高い馬の尾: 結び目（銅の輪）→ 後ろへ垂れる 2 節。結び目に白い羽
        Box('tail_tie', 'hairB', [-1.2, 26.8, 3.8], [1.2, 29.0, 5.6], 'cu'),
        rod_x('tail0', 'hairB', (0, 28.2, 5.0), (0, 21.0, 7.4), 2.4, 2.0, 'hr'),
        rod_x('tail1', 'hairB', (0, 21.6, 7.2), (0, 16.6, 6.8), 1.8, 1.6, 'hr'),
        rod_x('quill', 'hairB', (0, 28.4, 5.0), (0, 32.0, 8.6), 1.4, 0.3, 'fe'),
        scarf,
        Box('scarf_end', 'body', [1.0, 15.4, -3.2], [2.8, 20.8, -2.2], 'wh'),
        # 胴: 細い上着・帯と銅の留め金・hem の短い裾（前の合わせ）
        Box('torso', 'body', [-4.0, 11.8, -2.0], [4.0, 21.6, 2.0], 'co'),
        Box('belt', 'body', [-4.2, 11.8, -2.3], [4.2, 13.0, 2.3], 'lt'),
        Box('buckle', 'body', [-0.9, 11.9, -2.6], [0.9, 12.9, -2.3], 'cu'),
        Box('skirt', 'hem', [-4.2, 8.2, -2.4], [4.2, 12.0, 2.4], 'co'),
        # 矢羽師の革の前掛け（hem）: 左右の物入れに継ぐ前の羽を挿す。上着の前の留め（白い紐の留め 3 つ）
        Box('apron', 'hem', [-3.2, 6.8, -2.8], [3.2, 12.2, -2.3], 'lt'),
        Box('apocket_l', 'hem', [0.6, 8.0, -3.1], [2.8, 10.6, -2.6], 'lt'),
        Box('afeather_l', 'hem', [1.1, 10.2, -3.0], [2.3, 13.4, -2.7], 'fe'),
        Box('toggle0', 'body', [-0.7, 19.2, -2.3], [0.7, 19.8, -1.9], 'wh'),
        Box('toggle2', 'body', [-0.7, 14.4, -2.3], [0.7, 15.0, -1.9], 'wh'),
        # 腰の袋と挿した羽の束（左右）
        Box('pouch_l', 'body', [3.4, 9.8, -1.6], [5.0, 12.8, 1.2], 'lt'),
        Box('plume_l', 'body', [3.7, 12.6, -1.2], [4.7, 15.6, 0.8], 'fe'),
        # 腕: 上着の袖・革の籠手・手
        Box('sleeve_l', 'armL', [4.0, 15.5, -1.5], [7.0, 21.6, 1.5], 'co'),
        Box('fore_l', 'foreL', [4.2, 10.3, -1.3], [6.8, 15.6, 1.3], 'sk'),
        Box('bracer_l', 'foreL', [4.05, 11.6, -1.45], [6.95, 15.0, 1.45], 'lt'),
        # 脚: ズボン・脛の巻き布・靴
        Box('leg_l', 'legL', [0.1, 3.5, -1.9], [3.8, 11.8, 1.9], 'pn'),
        Box('wrap_l', 'legL', [-0.05, 3.4, -2.05], [3.95, 7.6, 2.05], 'wh'),
        Box('boot_l', 'legL', [-0.1, 0, -2.4], [4.0, 3.6, 2.2], 'bt'),
    ]
    by = {x.name: x for x in b}
    draw(by['skirt'], 'north', lambda x, y, w, h: 'k' if x in (w // 2 - 1, w // 2) else '.', {'k': '#121a24'})
    draw(by['wrap_l'], 'north', lambda x, y, w, h: 'k' if (x + y) % 4 == 0 else '.', WP)
    draw(by['bracer_l'], 'east', lambda x, y, w, h: 'k' if y in (1, h - 2) else '.', {'k': '#f0a86a'})
    b = pair(b)
    # 背の矢筒（右の腰から左の肩へ斜め）と、上の口から出る矢 3 本と矢羽
    lo, hi = (-3.4, 8.0, 4.4), (3.0, 19.8, 4.4)
    b += [
        seg('quiver', 'prop_back', lo, hi, 3.2, 3.0, 'lt'),
        seg('quiver_ring0', 'prop_back', (-2.8, 9.2, 4.4), (-2.6, 9.7, 4.4), 3.6, 3.4, 'cu'),
        seg('quiver_ring1', 'prop_back', (2.4, 18.6, 4.4), (2.6, 19.1, 4.4), 3.6, 3.4, 'cu'),
        Box('quiver_pad', 'prop_back', [-2.2, 11.0, 2.0], [2.2, 17.8, 3.2], 'lt'),
    ]
    for k, (dx, dz) in enumerate(((-0.9, -0.7), (0.4, 0.8), (1.0, -0.4))):
        s0 = (2.8 + dx, 19.2, 4.4 + dz)
        s1 = (4.4 + dx, 23.4, 4.4 + dz)
        s2 = (5.8 + dx * 1.2, 27.0 + k * 0.4, 4.4 + dz)
        b += [seg(f'shaft{k}', 'prop_back', s0, s1, 0.5, 0.5, 'wd'),
              seg(f'fletch{k}', 'prop_back', s1, s2, 0.4, 1.6, 'fe'),
              seg(f'fletchx{k}', 'prop_back', s1, s2, 1.4, 0.4, 'fe')]
    # 胸を斜めに渡る帯（左の肩から右の腰。前と背）
    b += [seg('band_f', 'body', (3.4, 21.4, -2.15), (-3.6, 12.6, -2.15), 1.1, 0.4, 'lt'),
          seg('band_b', 'body', (3.4, 21.4, 2.15), (-3.6, 12.6, 2.15), 1.1, 0.4, 'lt'),
          Box('band_top', 'body', [2.6, 21.3, -2.45], [4.0, 21.9, 2.45], 'lt')]
    return b


if __name__ == '__main__':
    write('npc_guest_frostfort_fletcher', model(), MATS, sys.argv)
