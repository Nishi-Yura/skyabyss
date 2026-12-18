# -*- coding: utf-8 -*-
"""荷運びのロク（npc_abyss_porter）の箱の模型（12/02、手順 1 のラフ。組 npc01）。
  python -I tools/models/mob/npc_abyss_porter_final.py <出力フォルダ>
深淵の塩の野営で素材と食べ物・灯りを取り替える荷運び（doc 36・03）。測量士ハヤセの縄を主の間の前まで張る、気のいい力持ち。
形: 頭より高く積んだ大きな麻袋を背負う（影で一目の大きな塊）/ 太い胴と肩、砂色の肩掛けと真鍮の留め金 / 鉢巻の結び目と 2 本の垂れ /
袖をまくった太い腕 / 後ろへ垂れる上着の裾 / 袋の右に吊った灯り、左に巻いた縄。
色: 上着はくすんだ緑茶、肩掛けと鉢巻は砂色、袋は塩のこびりついた麻、縄は明るい麻色、肌は日焼けの茶。
光る所は袋に吊った灯り 1 つ（灯りを取り替える人なので）。顔は太い眉・にかっと笑う口・無精ひげ。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, build  # noqa: E402
from ash_kit import check, rod_x  # noqa: E402
from npc01_kit import PPU, bones, mat, pair, mir, legs, arm_up, arm_down, head  # noqa: E402

NAME = 'npc_abyss_porter'
MATS = {
    'sk': mat((150, 102, 70), noise=0.2, bias=0.4),
    'hr': mat((104, 74, 48), 'hair'),
    'ct': mat((98, 90, 66), 'cloth', 0.3),
    'mt': mat((168, 148, 108), 'cloth', 0.3),
    'tr': mat((92, 64, 40), 'leather', 0.5),
    'lt': mat((110, 82, 54), 'leather', 0.6),
    'br': mat((178, 142, 70), 'metal', 0.3),
    'pn': mat((70, 60, 46), 'cloth', 0.3),
    'bt': mat((56, 42, 30), 'leather', 0.5),
    'sa': mat((132, 116, 90), 'cloth', 0.6),
    'rp': mat((196, 166, 116), 'wood', 0.3),
    'ir': mat((62, 62, 68), 'metal', 0.3),
    'gl': {'ramp': ['#c86a1a', '#e08a2a', '#f0a63c', '#f8bc52', '#fcd06c', '#ffe08a', '#fff0b0', '#fffad8'], 'pat': 'plain', 'noise': 0.3, 'glow': True},
}
P = {'h': '#68482c', 's': '#bf8a5c', 'B': '#3a2818', 'W': '#f0e8d8', 'k': '#3c2a1a', 'd': '#9a6a44', 'm': '#4a2418',
     'T': '#f4ecdc', 'u': '#7a5a40', 'S': '#f2f0ea', 'w': '#d8d2c2', 'K': '#2a2a30', 'Y': '#ffe8a0', 'r': '#e6c890'}

FACE = [
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'hhhhhhhhhhhhhhhh',
    'ssssssssssssssss',
    'ssssssssssssssss',
    'ssssssssssssssss',
    'sBBBBBssssBBBBBs',
    'ssWWksssssskWWss',
    'ssddssssssssddss',
    'sssssssddsssssss',
    'ssssssdssdssssss',
    'ssssssssssssssss',
    'sssdmmmmmmmmdsss',
    'ssssmTTTTTTmssss',
    'usususmmmmsususu',
    'suusuusuusuusuus',
]


def body():
    tw = 4.6
    b = legs('pn', 'bt', 4.6, 'lt')
    b += [
        Box('torso', 'body', [-tw, 11.8, -2.4], [tw, 21.6, 2.4], 'ct'),
        Box('belt', 'body', [-4.8, 11.5, -2.7], [4.8, 13.1, 2.7], 'lt'),
        Box('buckle', 'body', [-1.1, 11.6, -3.0], [1.1, 13.0, -2.7], 'br'),
        Box('collar', 'body', [-3.6, 20.6, -2.8], [3.6, 22.2, 2.8], 'mt'),
        Box('clasp', 'body', [-1.0, 19.4, -3.1], [1.0, 21.2, -2.7], 'br'),
        # 背の肩掛け（袋の下になる分）
        Box('cape', 'body', [-4.9, 15.2, 1.6], [4.9, 21.9, 3.0], 'mt'),
    ]
    b += pair(
        # 前の袋 2 つ（左右）
        Box('pouch_l', 'body', [1.6, 9.8, -3.5], [4.0, 12.9, -2.2], 'lt'),
        # 背負い紐（前を下りる）
        Box('strap_l', 'body', [2.6, 13.0, -2.75], [3.8, 21.7, -2.3], 'rp'),
        Box('strapt_l', 'body', [2.6, 21.3, -2.75], [3.8, 22.0, 3.2], 'rp'),
        # 前の短い裾と、後ろへ長く垂れる裾（hem）
        Box('flap_l', 'hem', [0.3, 8.8, -2.7], [4.7, 12.0, -1.4], 'ct'),
        Box('tail_l', 'hem', [0.1, 4.2, 1.5], [4.7, 12.0, 2.9], 'ct'),
        # 肩: 砂色の肩当てと革の縁
        Box('pad_l', 'armL', [4.3, 19.4, -2.1], [8.3, 22.3, 2.1], 'mt'),
        Box('padrim_l', 'armL', [4.2, 18.9, -2.2], [8.4, 19.6, 2.2], 'tr'),
        arm_up(tw, 'ct', 3.2),
        # まくった袖の折り返し・太い前腕・手首の巻き革
        Box('roll_l', 'armL', [tw - 0.2, 15.0, -1.85], [tw + 3.4, 16.6, 1.85], 'mt'),
        *arm_down(tw, 'sk', 3.2, 'sk'),
        Box('wrap_l', 'foreL', [tw - 0.05, 11.6, -1.75], [tw + 3.35, 13.0, 1.75], 'lt'),
    )
    # 裾の縁の線
    for x in b:
        if x.name in ('tail_l', 'tail_r'):
            x.tiles.append((('north', 'south', 'east', 'west'), ['r'], P, '', -1))
    return b


def head_parts():
    b = [head('sk', FACE, P)]
    b += [
        Box('hair_top', 'head', [-4.25, 28.5, -4.25], [4.25, 30.0, 4.25], 'hr'),
        Box('hair_back', 'hairB', [-4.25, 23.2, 3.75], [4.25, 28.6, 4.45], 'hr'),
        Box('band', 'head', [-4.35, 27.0, -4.35], [4.35, 28.5, 4.35], 'mt'),
        Box('knot', 'hairB', [-1.1, 26.6, 4.2], [1.1, 28.8, 5.4], 'mt'),
    ]
    b += pair(
        Box('hside_l', 'head', [3.75, 25.4, -1.2], [4.25, 28.5, 4.2], 'hr'),
        Box('ear_l', 'head', [3.9, 24.4, -0.6], [4.7, 26.2, 0.9], 'sk'),
        rod_x('tie_l', 'hairB', (0.7, 27.4, 4.9), (0.7, 23.4, 5.7), 1.0, 0.5, 'mt'),
    )
    return b


def sack():
    b = [
        Box('sack_lo', 'prop_back', [-5.6, 8.4, 3.6], [5.6, 10.4, 12.4], 'sa'),
        Box('sack_mid', 'prop_back', [-6.6, 10.0, 3.0], [6.6, 22.0, 13.2], 'sa'),
        Box('sack_up', 'prop_back', [-6.6, 21.6, 6.2], [6.6, 26.6, 13.2], 'sa'),
        Box('sack_hi', 'prop_back', [-5.6, 26.2, 6.6], [5.6, 29.4, 12.6], 'sa'),
        Box('sack_top', 'prop_back', [-3.4, 29.0, 7.4], [3.4, 30.8, 11.8], 'sa'),
        Box('sack_neck', 'prop_back', [-2.2, 30.2, 7.8], [2.2, 32.4, 11.0], 'sa'),
        Box('sack_tie', 'prop_back', [-2.6, 30.6, 7.4], [2.6, 31.6, 11.4], 'rp'),
        Box('sack_mouth', 'prop_back', [-3.0, 32.0, 7.0], [3.0, 33.2, 11.8], 'sa'),
        # 袋を締める縄（横 1 本・縦 1 本）
        Box('rope_h', 'prop_back', [-6.8, 17.0, 2.8], [6.8, 18.2, 13.4], 'rp'),
        Box('rope_v', 'prop_back', [-0.6, 8.2, 12.2], [0.6, 29.6, 13.4], 'rp'),
        Box('patch_b', 'prop_back', [2.2, 12.6, 13.1], [4.8, 15.4, 13.5], 'mt'),
        Box('patch_b2', 'prop_back', [-4.8, 20.0, 13.1], [-2.4, 22.6, 13.5], 'mt'),
        # 右（-X）に吊った灯り: 鉄の蓋と底・光る芯・吊り金
        Box('lamp_hook', 'prop_back', [-8.4, 16.8, 7.4], [-6.4, 17.6, 8.2], 'ir'),
        Box('lamp_ring', 'prop_back', [-8.9, 16.6, 7.4], [-8.1, 18.8, 8.2], 'ir'),
        Box('lamp_top', 'prop_back', [-10.4, 15.6, 6.0], [-6.6, 16.8, 9.8], 'ir'),
        Box('lamp_cap', 'prop_back', [-9.4, 16.6, 7.0], [-7.6, 17.4, 8.8], 'ir'),
        Box('lamp_glass', 'prop_back', [-10.0, 11.0, 6.4], [-7.0, 15.8, 9.4], 'gl'),
        Box('lamp_bot', 'prop_back', [-10.4, 10.2, 6.0], [-6.6, 11.2, 9.8], 'ir'),
        # 左（+X）に巻いた縄の束
        Box('coil', 'prop_back', [6.2, 11.8, 4.8], [8.2, 17.4, 10.6], 'rp'),
    ]
    # 塩のこびりつき（袋の下の縁）と、縄の巻きの筋
    salt = [('north', 'south', 'east', 'west'), ['SwSS.wS.', '.S..w..S', '..w....S'], P, '', -3]
    for x in b:
        if x.name in ('sack_lo', 'sack_mid'):
            x.tiles.append(tuple(salt) if x.name == 'sack_lo' else (salt[0], ['w...S...'], P, '', -1))
    lamp = next(x for x in b if x.name == 'lamp_glass')
    cage = ['K....K', 'K....K', 'K.rr.K', 'KKKKKK', 'K.rr.K', 'K....K', 'K....K', 'K....K', 'K....K', 'K....K']
    for f in ('north', 'south', 'east', 'west'):
        lamp.art[f] = (cage, P, 'Yr')
    coil = next(x for x in b if x.name == 'coil')
    ring = ['rrrrrrrrrrrr', 'r..........r', 'r.rrrrrrrr.r', 'r.r......r.r', 'r.r.KKKK.r.r', 'r.r.KKKK.r.r', 'r.r......r.r', 'r.rrrrrrrr.r', 'r..........r', 'rrrrrrrrrrrr']
    coil.art['east'] = (ring_fit(ring, 12, 11), {**P, 'r': '#8a6a3e', 'K': '#3a2a18'}, '')
    return b


def ring_fit(lines, w, h):
    return [''.join(lines[int(y * len(lines) / h)][int(x * len(lines[0]) / w)] for x in range(w)) for y in range(h)]


def model():
    return body() + head_parts() + sack()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    boxes = model()
    check(boxes, MATS)
    r = build(boxes, MATS, bones(NAME), out / f'{NAME}_F.geo.json', out / f'{NAME}_F.png', PPU,
              f'geometry.{NAME}_lowpoly', glow_png=out / f'{NAME}_glow.png')
    print(r)
