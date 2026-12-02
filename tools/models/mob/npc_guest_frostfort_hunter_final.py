# -*- coding: utf-8 -*-
"""霜垣の狩人シモ（npc_guest_frostfort_hunter）の箱の模型（12/02、手順 1 のラフ。組 npc07）。
  python -I tools/models/mob/npc_guest_frostfort_hunter_final.py <出力フォルダ>
嵐の高地の北西、霜垣の集落の狩人。帯電毛玉に眠れず、雷の落ちた石を運ばない男。前は -Z。骨は今の geo のまま。肩の広い大柄。
形: 白狼の毛皮をかぶった頭巾（耳 2 つが立ち、額の上に鼻面と黒い鼻、縁に細い狼の目、顔のまわりに厚い毛の縁）/
肩を大きく覆う白い毛皮の肩掛けと、背に垂れる灰の毛皮（裾はぎざぎざ）/
赤茶の太い髭 / 右手を前に曲げて持つ背丈より高い槍（銅の巻きと白い毛の房）/ 毛皮を巻いた長靴 / 腰の両脇に袋。
色: 毛皮は生成りの白と灰の耳先 / 上着は暗い青灰 / 革は茶 / 槍の巻きと肩掛けの留め具は銅（垣の銅の釘）。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box  # noqa: E402
from ash_kit import draw, rod_x  # noqa: E402
from npc07_kit import pair, mat, face, write  # noqa: E402

MATS = {
    'fu': mat('#6a645a', '#f6f2ea', 'hair', 0.3),       # 白狼の毛皮
    'fd': mat('#3a3632', '#a49e94', 'hair', 0.3),       # 背の灰の毛皮
    'fg': mat('#2a2826', '#8a8680', 'hair', 0.3),       # 耳先・鼻先の灰
    'co': mat('#161c24', '#5a6878', 'cloth', 0.3),      # 上着
    'lt': mat('#24160c', '#9a6c40', 'leather', 0.5),
    'cu': mat('#4a1e0c', '#f0a86a', 'metal', 0.4),      # 銅
    'ir': mat('#2a2e34', '#d0d6dc', 'metal', 0.4),
    'pn': mat('#1c1c1c', '#5c5c5c', 'cloth', 0.3),
    'sk': mat('#6a3424', '#e8a088', 'plain', 0.2),
    'hr': mat('#2a140a', '#9a5a32', 'hair', 0.3),       # 赤茶の髭
    'wd': mat('#2a1a0c', '#a07a4c', 'wood', 0.4),
}

P = {'s': '#d89478', 'd': '#a86a50', 'h': '#6a3a1e', 'H': '#4a2412', 'w': '#f0ece0', 'e': '#2a3a4a',
     'n': '#b8765a', 'r': '#d4705a', 'm': '#2a120a', 'b': '#3a1c0c'}

FACE = [
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hhhssshhhhssshhh',
    'ssssssssssssssss',
    'sbbbssssssssbbbs',
    'ssbbbssssssbbbss',
    'ssweessssssseews',
    'sddssssssssssdds',
    'sssssssnnsssssss',
    'srrrssnnnnssrrrs',
    'shHHHHHHHHHHHHhs',
    'shHHHmmmmmHHHHhs',
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
]
FACE[6] = 'ssweesssssseewss'


def fur_fn(x, y, w, h):
    """毛の房の筋（下の縁をぎざぎざに）"""
    if y >= h - 2 and (x // 2) % 2 == (y - h) % 2:
        return 'K'
    return 'k' if (x * 3 + y) % 5 == 0 else '.'


FP = {'k': '#b8b2a6', 'K': '#6a645a'}


def model():
    head = Box('head', 'head', [-4, 21.6, -4], [4, 29.6, 4], 'sk')
    head.art['north'] = face(FACE, P)
    b = [
        head,
        Box('beard', 'head', [-4.3, 20.4, -4.8], [4.3, 23.6, -3.7], 'hr'),
        Box('beard_lo', 'head', [-3.0, 19.4, -4.6], [3.0, 20.8, -3.8], 'hr'),
        Box('burn_l', 'head', [3.6, 21.4, -4.3], [4.3, 26.0, -1.0], 'hr'),
        # 白狼の頭巾: 殻・顔のまわりの厚い毛の縁・立つ耳 2 つ・背の首の垂れ
        Box('hood', 'head', [-4.7, 21.8, -3.4], [4.7, 30.6, 4.3], 'fu'),
        Box('hood_back', 'head', [-4.1, 21.8, 4.0], [4.1, 29.0, 5.4], 'fu'),
        Box('hood_rim_top', 'head', [-5.2, 29.0, -5.0], [5.2, 31.2, -3.2], 'fu'),
        Box('hood_rim_l', 'head', [3.8, 21.4, -5.0], [5.2, 29.2, -3.2], 'fu'),
        Box('snout', 'head', [-1.9, 29.4, -7.2], [1.9, 31.4, -4.6], 'fu'),
        Box('nose', 'head', [-0.9, 30.4, -7.6], [0.9, 31.4, -7.0], 'fg'),
        Box('ear_l', 'head', [1.6, 30.4, -1.0], [4.2, 33.8, 1.4], 'fu', rot=[0, 0, -14], pivot=[3.0, 30.6, 0.3]),
        Box('ear_tip_l', 'head', [2.2, 33.4, -0.6], [3.6, 35.0, 1.0], 'fg', rot=[0, 0, -14], pivot=[3.0, 30.6, 0.3]),
        Box('hood_neck', 'hairB', [-4.4, 19.6, 3.8], [4.4, 24.0, 5.6], 'fu'),
        # 毛皮の肩掛け（肩より広く）と銅の留め具、背に垂れる毛皮
        Box('mantle', 'body', [-8.8, 18.0, -2.9], [8.8, 22.0, 3.1], 'fu'),
        Box('mantle_front_l', 'body', [1.0, 15.6, -3.0], [5.2, 18.4, -2.3], 'fu'),
        Box('clasp', 'body', [-1.1, 19.6, -3.3], [1.1, 21.0, -2.8], 'cu'),
        Box('pelt_back', 'body', [-5.4, 9.6, 2.5], [5.4, 18.2, 3.5], 'fd'),
        # 胴: 上着・帯・hem の裾
        Box('torso', 'body', [-5.0, 11.8, -2.4], [5.0, 21.6, 2.4], 'co'),
        Box('belt', 'body', [-5.2, 11.8, -2.7], [5.2, 13.2, 2.7], 'lt'),
        Box('buckle', 'body', [-1.0, 11.9, -3.0], [1.0, 13.1, -2.7], 'cu'),
        Box('skirt', 'hem', [-5.2, 7.8, -2.8], [5.2, 12.0, 2.8], 'co'),
        Box('pouch_l', 'body', [4.4, 9.4, -2.0], [6.2, 12.4, 1.4], 'lt'),
        # 腕: 左はまっすぐ（毛皮の手袋）、右は前へ曲げて槍を握る
        Box('sleeve_l', 'armL', [5.0, 15.4, -1.7], [8.4, 21.6, 1.7], 'co'),
        Box('fore_arm_left', 'foreL', [5.15, 11.6, -1.55], [8.25, 15.8, 1.55], 'co'),
        Box('mitt_left', 'foreL', [5.0, 9.8, -1.7], [8.4, 12.4, 1.7], 'lt'),
        Box('cuff_left', 'foreL', [4.9, 12.0, -1.8], [8.5, 13.4, 1.8], 'fu'),
        # 脚: ズボン・毛皮を巻いた長靴
        Box('leg_l', 'legL', [0, 5.5, -2], [3.9, 11.8, 2], 'pn'),
        Box('boot_l', 'legL', [-0.2, 0, -2.5], [4.1, 4.0, 2.3], 'lt'),
        Box('bootfur_l', 'legL', [-0.4, 3.6, -2.6], [4.3, 6.4, 2.5], 'fu'),
    ]
    by = {x.name: x for x in b}
    # 頭巾の額の狼の目（細い暗い切れ目、左右）
    draw(by['hood_rim_top'], 'north', lambda x, y, w, h: 'k' if y == 1 and (3 <= x <= 6 or w - 7 <= x <= w - 4) else '.', {'k': '#2a2826'})
    for f in ('north', 'south', 'east', 'west'):
        draw(by['pelt_back'], f, lambda x, y, w, h: 'K' if y >= h - 2 and (x // 2) % 2 == (y - h) % 2 else ('k' if (x + y // 3) % 4 == 0 else '.'),
             {'k': '#5a544c', 'K': '#2a2622'})
    for n in ('mantle', 'bootfur_l'):
        for f in ('north', 'south', 'east', 'west'):
            draw(by[n], f, fur_fn, FP)
    b = pair(b)
    # 右腕: 上の袖（まっすぐ）→ 前へ曲げた前腕 → 手袋の拳
    b += [
        rod_x('fore_r', 'foreR', (-6.7, 16.4, -0.3), (-6.7, 12.4, -4.4), 3.1, 3.1, 'co'),
        rod_x('cuff_r', 'foreR', (-6.7, 14.0, -2.6), (-6.7, 13.0, -3.6), 3.5, 3.5, 'fu'),
        Box('mitt_r', 'foreR', [-8.4, 11.0, -6.2], [-5.0, 13.8, -3.4], 'lt'),
    ]
    # 槍（拳を通る縦の柄、銅の巻き、白い毛の房、葉の形の穂先）
    x0, x1, z0, z1 = -7.2, -6.2, -5.3, -4.3
    b += [
        Box('shaft', 'prop_r', [x0, 0.6, z0], [x1, 29.6, z1], 'wd'),
        Box('wrap_lo', 'prop_r', [x0 - 0.15, 14.6, z0 - 0.15], [x1 + 0.15, 16.0, z1 + 0.15], 'cu'),
        Box('tuft', 'prop_r', [x0 - 0.7, 26.8, z0 - 0.7], [x1 + 0.7, 28.6, z1 + 0.7], 'fu'),
        Box('collar_s', 'prop_r', [x0 - 0.3, 28.4, z0 - 0.3], [x1 + 0.3, 29.8, z1 + 0.3], 'cu'),
        Box('blade', 'prop_r', [-7.0, 29.6, -6.4], [-6.4, 33.6, -3.2], 'ir'),
        Box('blade_mid', 'prop_r', [-7.0, 33.4, -5.8], [-6.4, 35.0, -3.8], 'ir'),
        Box('blade_tip', 'prop_r', [-7.0, 34.8, -5.2], [-6.4, 36.2, -4.4], 'ir'),
        Box('butt', 'prop_r', [x0 - 0.2, 0.0, z0 - 0.2], [x1 + 0.2, 1.0, z1 + 0.2], 'cu'),
    ]
    return b


if __name__ == '__main__':
    write('npc_guest_frostfort_hunter', model(), MATS, sys.argv)
