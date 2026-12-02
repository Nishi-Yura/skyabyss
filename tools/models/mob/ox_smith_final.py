# -*- coding: utf-8 -*-
"""牛頭の鍛冶番（ox_smith、熔けた坑道の中ボス）の箱の模型のラフ（12/02、手順 1・組 ember07）。
  python -I tools/models/mob/ox_smith_final.py <出力フォルダ>
燠の土地（EMBER）の坑「熔けた坑道」の中ボス（doc 55 の 4、OxSmith.java）。火ばさみで掴んで後ろへ投げ、焼けた鉄の板の盾で打つ。
前は -Z、arm_l・leg_l は +X（盾の腕）、arm_r は -X（火ばさみの腕）。1 単位 = 2 画素。骨は今の geo のまま。
形: 背の大きな肉の瘤から低く前へ突き出た牛の頭（左右へ張って前へ反る白い角。右の角は折れて鉄の箍）・厚い胸と太い腕・
  胸から膝までの革の前掛け・獣の脚に割れた蹄。左手に焼けた鉄の板の大盾、右手に長い火ばさみ。炉・鞴・兜は持たない（ash_smith と分ける）。
色: 皮は赤茶（鼻づらは明るい黄土）/ 毛・蹄は焦げ茶 / 前掛けは煤けた革 / 鉄は黒鉄 / 鼻輪と帯の金具は真鍮 / 角は骨の白。
光る所は盾の焼けた板の真ん中だけ（表は橙〜黄、裏は鈍い赤）。大胆な所: 大きな角と瘤・左右で違う腕（盾と火ばさみ）・折れた片角。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402
from ember07_kit import zseg, fit, both  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/ox_smith_lowpoly.geo.json'

MATS = {
    'hd': {'ramp': ['#2e1610', '#3e1f16', '#50291c', '#633322', '#763e28', '#8a4b31', '#9d5a3d', '#b06c4b'], 'pat': 'plain', 'noise': 0.4},
    'fu': {'ramp': ['#170d09', '#1f130d', '#281912', '#321f17', '#3c261c', '#472e22', '#523628', '#5e3f2f'], 'pat': 'hair', 'noise': 0.4},
    'mz': {'ramp': ['#4e3022', '#5e3b2a', '#6e4733', '#7e543d', '#8e6248', '#9e7054', '#ad7f60', '#bc8f6e'], 'pat': 'plain', 'noise': 0.3},
    'lt': {'ramp': ['#1c1612', '#251d17', '#2e251d', '#382d23', '#42362a', '#4d4031', '#584a38', '#645540'], 'pat': 'leather', 'noise': 0.4},
    'ir': {'ramp': ['#141418', '#1c1c21', '#25252b', '#2f2f36', '#3a3a42', '#46464f', '#53535d', '#62626d'], 'pat': 'metal', 'noise': 0.3},
    'br': {'ramp': ['#4a3210', '#5e4116', '#73521e', '#886428', '#9d7733', '#b38b40', '#c8a050', '#dcb662'], 'pat': 'metal', 'noise': 0.2},
    'bn': {'ramp': ['#6e6450', '#837861', '#988d74', '#aca288', '#bfb69c', '#d0c8b0', '#dfd8c3', '#ece7d5'], 'pat': 'plain', 'noise': 0.3},
    'hot': {'ramp': ['#8c2a10', '#b8401a', '#e46c20', '#fc9c38', '#ffc060', '#ffd678', '#ffe9a8', '#fff4c8'], 'pat': 'plain', 'noise': 0.3,
            'glow': True},
}

P = {
    'k': '#120b08', 'd': '#2e1610', 'h': '#763e28', 'H': '#b06c4b', 'f': '#281912', 'F': '#472e22',
    'm': '#8e6248', 'M': '#c49a74', 'n': '#1a0e0a',
    'l': '#382d23', 'L': '#584a38', 'c': '#15100c', 'C': '#6b3a1c',
    'i': '#25252b', 'I': '#53535d', 'j': '#141418',
    'b': '#9d7733', 'B': '#dcb662',
    'w': '#ece7d5', 'W': '#bfb69c', 'e': '#e8d9a0', 'E': '#1a1208',
    'r': '#8c2a10', 'R': '#b8401a', 'o': '#e46c20', 'O': '#fc9c38', 'y': '#ffd678', 'Y': '#fff4c8',
}

# 前掛け（前、10 x 14 の 1 字 = 約 1.6 単位）: 縁の縫い目・焦げ跡・裾の焼け焦げ
APRON = [
    'LlllllllllL',
    'l.........l',
    'l..C......l',
    'l.CcC.....l',
    'l..C......l',
    'l.........l',
    'l.....C...l',
    'l....CcC..l',
    'l.....C...l',
    'l.........l',
    'l..C......l',
    'l.........l',
    'lc.l.cl.c.l',
    'c.c.c..c.cc',
]
# 盾の表（14 x 18）: 黒鉄の縁と鋲・真ん中が焼けて橙〜黄
SHIELD_F = [
    'jjjjjjjjjjjjjj',
    'jIiiiiiiiiiiIj',
    'jiiirrrrrrriij',
    'jiirRRRRRRRrij',
    'jirRRoooooRRrj',
    'jirRoOOOOOoRrj',
    'jIrRoOyyyOoRIj',
    'jirRoOyYyOoRrj',
    'jirRoOyYYOoRrj',
    'jirRoOyYyOoRrj',
    'jirRoOyyyOoRrj',
    'jIrRoOOOOOoRIj',
    'jirRRoooooRRrj',
    'jiirRRRRRRRrij',
    'jiiirrrrrrriij',
    'jiiiiiiiiiiiij',
    'jIiiiiiiiiiiIj',
    'jjjjjjjjjjjjjj',
]
# 盾の裏: 黒鉄に革の握りの帯 2 本、真ん中は鈍い赤（表と同じ所が焼けている）
SHIELD_B = [
    'jjjjjjjjjjjjjj',
    'jiiiiiiiiiiiij',
    'jiiiiiiiiiiiij',
    'jiiiirrrriiiij',
    'jlllllllllllllj'[:14],
    'jLLLLLLLLLLLLj',
    'jiirRRRRRRriij',
    'jiirRoooRRriij',
    'jiirRoooRRriij',
    'jiirRRRRRRriij',
    'jiiiirrrriiiij',
    'jlllllllllllll'[:14],
    'jLLLLLLLLLLLLj',
    'jiiiiiiiiiiiij',
    'jiiiiiiiiiiiij',
    'jiiiiiiiiiiiij',
    'jiiiiiiiiiiiij',
    'jjjjjjjjjjjjjj',
]
# 顔（頭の前、12 x 10）: 眉の影・小さな目（白目と黒目）
FACE = [
    'kkkkkkkkkkkk',
    'dddddddddddd',
    'hhhhhhhhhhhh',
    'hWkhhhhhhkWh',
    'hhhhhhhhhhhh',
    'hhhhhhhhhhhh',
    'hhhhhhhhhhhh',
    'hhhhhhhhhhhh',
]
# 鼻づらの前（9 x 7）: 鼻の穴と唇の明るい線
MUZZLE = [
    'MMMMMMMMM',
    'mmmmmmmmm',
    'mnnmmmnnm',
    'mnnmmmnnm',
    'mmmmmmmmm',
    'MMMMMMMMM',
    'kkkkkkkkk',
]
# 胸の毛（前、上の 3 行）: 前掛けの胸当ての上にのぞく焦げ茶の毛
CHEST_FUR = ['FfFfFfFfFfFfFfFfFfFfFf', 'fFffFffFffFffFffFffFff', '.f..f..f..f..f..f..f..']
# 蹄（前、7 x 4）: 真ん中の割れ目
HOOF = ['FFFFFFF', 'fffkfff', 'fffkfff', 'kkkkkkk']


def legs():
    b = [
        Box('thigh_l', 'leg_l', [2.6, 9.5, -4.2], [10.4, 20.5, 4.6], 'hd', rot=[-6, 0, 0], pivot=[6, 19, 0]),
        Box('shin_l', 'leg_l', [3.6, 3.0, -2.4], [9.2, 11.0, 3.4], 'hd', rot=[10, 0, 0], pivot=[6, 10, 0]),
        Box('cuff_l', 'leg_l', [3.1, 2.4, -3.2], [9.7, 5.4, 3.8], 'fu'),
        fit(Box('hoof_l', 'leg_l', [3.0, 0.0, -5.2], [9.8, 2.8, 3.4], 'fu'), 'north', HOOF, P),
    ]
    return b + [mirror(x, x.name[:-2] + '_r', 'leg_r') for x in b]


def hips():
    return [
        Box('pelvis', 'body', [-9.6, 14.6, -6.2], [9.6, 22.4, 6.2], 'hd'),
        Box('loin_b', 'body', [-8.6, 9.0, 4.0], [8.6, 16.0, 6.6], 'lt', rot=[12, 0, 0], pivot=[0, 16, 5]),
        fit(Box('apron_lo', 'body', [-8.4, 7.0, -8.0], [8.4, 21.0, -6.6], 'lt', rot=[-6, 0, 0], pivot=[0, 21, -7.2]), 'north', APRON[6:], P),
    ]


def torso():
    belt = Box('belt', 'torso', [-10.4, 20.4, -7.6], [10.4, 23.8, 7.2], 'lt')
    belt.tiles = [(('north', 'south', 'east', 'west'), ['c'], P, '', 0), (('north', 'south', 'east', 'west'), ['c'], P, '', -1)]
    b = [
        Box('belly', 'torso', [-9.4, 21.0, -7.4], [9.4, 27.0, 6.4], 'hd', rim=False),
        Box('chest', 'torso', [-11.6, 25.0, -8.2], [11.6, 40.0, 7.4], 'hd', rot=[8, 0, 0], pivot=[0, 29, 0]),
        # 背の瘤: 肩より高く、頭の後ろに盛り上がる
        Box('hump', 'torso', [-12.8, 35.0, -3.0], [12.8, 47.0, 9.6], 'hd', rot=[16, 0, 0], pivot=[0, 36, 2]),
        Box('hump_top', 'torso', [-8.0, 46.4, -1.6], [8.0, 49.4, 7.6], 'fu', rot=[16, 0, 0], pivot=[0, 36, 2]),
        Box('mane', 'torso', [-7.6, 34.0, -10.0], [7.6, 44.0, -2.0], 'fu', rot=[8, 0, 0], pivot=[0, 29, 0]),
        belt,
        Box('buckle', 'torso', [-2.2, 20.0, -8.4], [2.2, 24.2, -7.4], 'br'),
        fit(Box('apron_hi', 'torso', [-8.2, 22.0, -9.0], [8.2, 35.0, -7.6], 'lt', rot=[8, 0, 0], pivot=[0, 29, 0]), 'north', APRON[:7], P),
        # 前掛けの肩紐（左右）
        Box('strap_l', 'torso', [5.4, 33.0, -9.2], [7.4, 43.0, 7.4], 'lt', rot=[8, 0, 0], pivot=[0, 29, 0]),
    ]
    b.append(mirror(b[-1], 'strap_r'))
    fit(b[1], 'north', CHEST_FUR, P)
    # 背: 背骨に沿った焦げ茶の毛の筋・瘤と胸の脇の斜めの縞（牛の毛の模様）・前掛けの紐が背で交わる
    brindle = [(('south', 'east', 'west'), [r], P, '', y) for y, r in
               ((3, '..d.......d.....'), (4, '...d.......d....'), (5, '....d.......d...'),
                (9, 'd.......d.......'), (10, '.d.......d......'), (11, '..d.......d.....'),
                (15, '.....d.......d..'), (16, '......d.......d.'), (17, '.......d.......d'))]
    for x in b:
        if x.name in ('hump', 'chest'):
            x.tiles = list(brindle)
    b += [
        Box('spine', 'torso', [-2.6, 30.0, 8.0], [2.6, 48.6, 10.8], 'fu', rot=[16, 0, 0], pivot=[0, 36, 2]),
        Box('xstrap_a', 'torso', [-10.0, 29.0, 7.0], [10.0, 30.8, 8.0], 'lt', rot=[8, 0, 30], pivot=[0, 30, 7.5]),
    ]
    b.append(mirror(b[-1], 'xstrap_b'))
    return b


def head():
    horn_l = [  # 左（+X）の角: 横へ張り、上へ反って前へ向く
        zseg('horn_l1', 'head', (6.0, 47.0, -8.6), (12.4, 49.0, -9.6), 4.0, 4.0, 'bn', ext0=1.0),
        zseg('horn_l2', 'head', (11.8, 48.8, -9.4), (16.0, 54.0, -12.0), 3.2, 3.2, 'bn', ext0=0.8),
        zseg('horn_l3', 'head', (15.6, 53.4, -11.8), (15.6, 57.6, -17.0), 2.2, 2.2, 'bn', ext0=0.6),
    ]
    for hb in horn_l:  # 根元の暗い輪
        hb.tiles = [(('north', 'south', 'east', 'west', 'up', 'down'), ['W'], P, '', 0)]
    b = [
        Box('skull', 'head', [-7.0, 39.0, -14.0], [7.0, 50.0, -3.0], 'hd'),
        Box('brow', 'head', [-7.6, 46.4, -15.0], [7.6, 49.4, -11.6], 'fu'),
        Box('forelock', 'head', [-3.8, 49.4, -13.0], [3.8, 52.4, -6.0], 'fu', rot=[-12, 0, 0], pivot=[0, 49.4, -9]),
        fit(Box('muzzle', 'head', [-5.0, 36.4, -21.0], [5.0, 44.0, -13.0], 'mz'), 'north', MUZZLE, P),
        Box('chin', 'head', [-4.0, 35.2, -19.6], [4.0, 36.6, -13.6], 'mz'),
        # 真鍮の鼻輪（下へ垂れる輪を 3 本の棒で）
        Box('ring_a', 'head', [-2.4, 33.4, -21.8], [2.4, 34.2, -21.2], 'br'),
        Box('ring_l', 'head', [1.6, 33.4, -21.8], [2.4, 37.0, -21.2], 'br'),
        Box('ear_l', 'head', [6.6, 43.4, -8.0], [10.6, 45.4, -4.6], 'hd', rot=[0, 0, -20], pivot=[6.6, 44.4, -6.3]),
    ] + horn_l
    fit(b[0], 'north', FACE, P)
    b.append(mirror(b[6], 'ring_r'))
    b.append(mirror(b[7], 'ear_r'))
    # 右（-X）の角: 根元だけ残して折れ、鉄の箍
    b += [
        zseg('horn_r1', 'head', (-6.0, 47.0, -8.6), (-12.0, 48.8, -9.4), 4.0, 4.0, 'bn', ext0=1.0),
        zseg('horn_r_band', 'head', (-9.4, 48.0, -9.0), (-11.0, 48.5, -9.2), 4.8, 4.8, 'ir'),
        zseg('horn_r2', 'head', (-11.6, 48.6, -9.3), (-13.8, 50.8, -10.6), 3.0, 3.0, 'bn'),
    ]
    b[-3].tiles = [(('north', 'south', 'east', 'west', 'up', 'down'), ['W'], P, '', 0)]
    return b


def arm(side):
    """side +1 = arm_l（+X、盾）、-1 = arm_r（-X、火ばさみ）"""
    s = side
    bone = 'arm_l' if s > 0 else 'arm_r'
    t = 'l' if s > 0 else 'r'

    def X(a, c):
        return [a, c] if s > 0 else [-c, -a]
    b = [
        Box(f'delt_{t}', bone, [*X(9.4, 17.4)[:1], 32.0, -5.0], [X(9.4, 17.4)[1], 41.0, 5.0], 'hd'),
        Box(f'uarm_{t}', bone, [X(10.4, 16.8)[0], 25.0, -4.0], [X(10.4, 16.8)[1], 34.0, 4.0], 'hd'),
        Box(f'farm_{t}', bone, [X(10.0, 17.2)[0], 17.0, -4.4], [X(10.0, 17.2)[1], 26.0, 4.0], 'lt'),
        Box(f'fist_{t}', bone, [X(10.4, 16.8)[0], 13.0, -4.0], [X(10.4, 16.8)[1], 17.6, 3.4], 'hd'),
    ]
    b[2].tiles = [(('north', 'south', 'east', 'west'), ['b'], P, '', 1), (('north', 'south', 'east', 'west'), ['b'], P, '', -2)]
    return b


def shield():
    # 左手の前に構えた焼けた板。上を前へ 45° 倒す（休めで面は前下、盾打ちの頂点 X -91° で前上を向く。真正面にはならない）
    plate = Box('shield', 'arm_l', [6.4, 10.0, -12.4], [20.4, 34.0, -10.0], 'ir', rot=[45, 0, 0], pivot=[13.4, 18, -11])
    fit(plate, 'north', SHIELD_F, P, 'rRoOyY')
    fit(plate, 'south', SHIELD_B, P, 'rRo')
    return [
        plate,
        Box('shield_rim_t', 'arm_l', [6.0, 33.0, -12.8], [20.8, 35.2, -9.6], 'ir', rot=[45, 0, 0], pivot=[13.4, 18, -11]),
        Box('shield_grip', 'arm_l', [11.4, 14.0, -10.4], [15.8, 18.6, -3.6], 'lt'),
    ]


def tongs():
    # 右手から前下へ伸びる長い火ばさみ（2 本の黒鉄の棒・先の爪・要の鋲）
    hand = (-13.6, 15.6, -2.0)
    tip = (-13.6, 3.6, -16.4)
    b = [
        zseg('tong_a', 'arm_r', (hand[0] + 0.9, hand[1] + 3.0, hand[2] + 6.0), (tip[0] + 0.9, tip[1], tip[2]), 1.4, 1.2, 'ir'),
        zseg('tong_b', 'arm_r', (hand[0] - 0.9, hand[1] + 3.0, hand[2] + 6.0), (tip[0] - 0.9, tip[1], tip[2]), 1.4, 1.2, 'ir'),
        zseg('tong_pin', 'arm_r', (hand[0] - 1.8, 9.6, -14.2), (hand[0] - 1.8, 9.4, -15.0), 1.8, 0.1, 'br', ext0=0.0),
        zseg('jaw_a', 'arm_r', (tip[0] + 0.9, tip[1], tip[2]), (tip[0] + 2.6, tip[1] - 2.4, tip[2] - 2.8), 2.0, 1.4, 'ir', ext0=0.6),
        zseg('jaw_b', 'arm_r', (tip[0] - 0.9, tip[1], tip[2]), (tip[0] - 2.6, tip[1] - 2.4, tip[2] - 2.8), 2.0, 1.4, 'ir', ext0=0.6),
    ]
    # 要の鋲は 2 本の棒を貫く横の箱にする
    b[2] = Box('tong_pin', 'arm_r', [hand[0] - 2.0, 9.6, -7.6], [hand[0] + 2.0, 11.0, -6.2], 'br')
    return b


def model():
    return legs() + hips() + torso() + head() + arm(1) + arm(-1) + shield() + tongs()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'ox_smith_F.geo.json', out / 'ox_smith_F.png', 2,
              'geometry.ox_smith_lowpoly', glow_png=out / 'ox_smith_glow.png')
    print(r)
