# -*- coding: utf-8 -*-
"""晶洞の傀儡（geode_golem）の箱の模型のラフ（12/02、手順 1）。
  python -I tools/models/mob/geode_golem_final.py <出力フォルダ>
雷晶の空洞の中ボス（doc 55 の 4.7）。右の岩の拳で突き、両の拳で地を叩き、胸を開いて結晶を降らせる。胸の結晶が弱点。
前は -Z、骨 arm_l は +X（左）、arm_r は -X（右の拳）。
形: 前かがみの大きな岩の胴（肩が頭より高い）・肩の間に沈む小さな頭（厚い眉の庇）・地に届く長い腕・
右（arm_r）は体ほどある大きな岩の拳、左（arm_l）は小さめの拳と肩から高く伸びる結晶の房（左右非対称 2 つ）・
胸は割れた晶洞（白い晶の縁の中に青の結晶が前へ突き出る）・右肩の上に浮く岩の塊（浮く部品）・背の割れ目に小さな結晶。
色: 岩は暗い青灰の石 / 晶洞の縁は白い晶 / 結晶は淡い青緑（光らない）/ 胸の芯だけ光る青。
光る所: 胸の晶洞の芯だけ（弱点。前から当てる所を遠目で知らせる）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box as L, mirror, build, seg  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/geode_golem_lowpoly.geo.json'

MATS = {
    'st': {'ramp': ['#17181e', '#1f2028', '#282a33', '#32343f', '#3d404c', '#494c59', '#565967', '#646776'], 'noise': 0.25},
    'st2': {'ramp': ['#2a2b33', '#34363f', '#3f414c', '#4b4e5a', '#575a68', '#646877', '#727686', '#818596'], 'noise': 0.25},
    'dw': {'ramp': ['#7d8586', '#8e9697', '#a0a8a8', '#b2b9b9', '#c3caca', '#d3d9d9', '#e2e8e8', '#f0f5f5'], 'noise': 0.4},
    'cr': {'ramp': ['#1f5b78', '#266c8c', '#2f7ea0', '#3a91b3', '#48a4c4', '#5ab7d4', '#71c9e2', '#8edaee'], 'pat': 'crystal', 'noise': 0.2},
    'cg': {'ramp': ['#3fb6e6', '#52c4ee', '#66d1f4', '#7cdcf8', '#93e6fb', '#abeefd', '#c6f5fe', '#e2fbff'], 'pat': 'crystal',
           'noise': 0.15, 'glow': True},
    'dk': {'ramp': ['#06070a', '#0a0b0f', '#0e1015', '#13151b', '#181a21', '#1d2028', '#23262f', '#292c36'], 'noise': 0.2},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#06070a', 'd': '#1f2028', 'D': '#17181e', 's': '#494c59', 'S': '#7a7e8d',
    'w': '#c3caca', 'W': '#f0f5f5', 'c': '#3a91b3', 'C': '#8edaee',
    'g': '#66d1f4', 'G': '#e2fbff', 'e': '#9fc6d4',
}


def dbl(lines):
    out = []
    for ln in lines:
        w = ''.join(c * 2 for c in ln)
        out += [w, w]
    return out


def tl(box, *tiles):
    box.tiles = list(tiles)
    return box


# 岩の板の継ぎ目（脇の面に繰り返す。暗い割れ目の線）
SEAM = ['SS....SS......SS....', '..d.......d.........', '...d.......dd.......', '....dd.......d......']
# 晶洞の縁の板（前の面。12 x 12 単位 → 24 x 24 画素）: 外の白い晶の輪、内は暗い空洞に光る結晶の根
GEODE = []
for _y in range(24):
    _r = ''
    for _x in range(24):
        dx, dy = (_x - 11.5) / 11.5, (_y - 11.5) / 11.5
        d = dx * dx + dy * dy
        if d > 1.0:
            _r += 's'
        elif d > 0.62:
            _r += 'W' if (_x + _y) % 3 == 0 else 'w'
        elif d > 0.45:
            _r += 'e'
        else:
            _r += 'G' if (_x * 3 + _y) % 7 == 0 else 'g'
    GEODE.append(_r)
# 頭の前（10 x 8 単位 → 20 x 16 画素）: 眉の影の下の小さな目（青白い点。光らない）と口の割れ目
FACE = dbl([
    'SSSSSSSSSS',
    'dddddddddd',
    'dkkddddkkd',
    'dkeddddekd',
    '.s.s..s.s.',
    '..........',
    '.d..dd..d.',
    '..dd..dd..',
])


HUNCH = 18.0


def hp(p):
    """胴の前かがみ（骨 torso の箱の回し x +HUNCH、支点 (0, 23, 0)）と同じ動きを点に掛ける"""
    import math
    t = math.radians(HUNCH)
    y, z = p[1] - 23.0, p[2]
    return (p[0], 23.0 + y * math.cos(t) + z * math.sin(t), -y * math.sin(t) + z * math.cos(t))


def legs():
    bone = 'leg_l'
    b = [
        tl(L('thigh_l', bone, [2.8, 9.0, -4.6], [10.8, 20.0, 4.6], 'st'), (('east', 'west', 'north', 'south'), SEAM, P, '', 2)),
        L('shin_l', bone, [2.2, 2.0, -5.6], [11.4, 11.0, 5.0], 'st2'),
        L('foot_l', bone, [1.8, 0.0, -9.0], [11.8, 3.6, 5.4], 'st'),
        L('toe_l', bone, [2.6, 0.0, -11.0], [11.0, 2.4, -8.6], 'st2', art={'north': (dbl(['S.S.S.S.', 'dddddddd']), P, '')}),
    ]
    out = []
    for x in b:
        out.append(x)
        out.append(mirror(x, x.name[:-2] + '_r', 'leg_r'))
    return out


def hips():
    return [L('pelvis', 'body', [-9.4, 16.0, -5.6], [9.4, 24.0, 5.6], 'st2')]


def torso():
    bone = 'torso'
    hunch = dict(rot=[HUNCH, 0, 0], pivot=[0, 23, 0])
    b = [
        tl(L('belly', bone, [-11.0, 22.0, -7.4], [11.0, 33.0, 7.4], 'st', **hunch), (('east', 'west', 'south'), SEAM, P, '', 1)),
        tl(L('chest', bone, [-14.0, 31.0, -9.0], [14.0, 45.0, 9.0], 'st', **hunch), (('east', 'west', 'south'), SEAM, P, '', 3)),
        L('back_hump', bone, [-10.0, 40.0, 2.0], [10.0, 49.0, 11.0], 'st2', **hunch),
        L('shoulder_l', bone, [8.0, 38.0, -7.6], [16.4, 49.4, 7.6], 'st2', **hunch),
        L('shoulder_r', bone, [-17.4, 37.6, -8.4], [-8.0, 50.4, 8.4], 'st2', **hunch),
        # 胸の晶洞: 白い晶の縁の板と、前へ突き出る光る結晶
        L('geode', bone, [-6.0, 25.0, -9.8], [6.0, 37.0, -8.6], 'st', **hunch, art={'north': (GEODE, P, 'gG')}),
        L('geode_lip_up', bone, [-7.6, 36.4, -11.2], [7.6, 39.0, -8.6], 'st', **hunch),
        L('geode_lip_lo', bone, [-6.4, 23.4, -10.6], [6.4, 25.6, -8.6], 'st', **hunch),
    ]
    for i, (a, z, sz) in enumerate((((0, 31.0), (0.4, 33.6), 2.6), ((-2.4, 29.0), (-3.6, 30.0), 1.8), ((2.4, 29.6), (3.8, 31.6), 1.9),
                                    ((-1.6, 33.6), (-2.6, 36.0), 1.5), ((2.0, 27.4), (2.8, 27.0), 1.4))):
        # 結晶: 晶洞の奥（z -9）から前へ。点に胴の前かがみを掛けて置く
        b.append(seg(f'gcr{i}', bone, hp((a[0], a[1], -9.0)), hp((z[0], z[1], -13.8 + i * 0.6)), sz, sz, 'cg'))
    # 背の割れ目の小さな結晶（左右の対。光らない）
    for nm, a, z in (('bcr_l', (5.0, 46.0, 9.0), (7.4, 50.4, 12.6)), ('bcr2_l', (3.0, 43.0, 10.0), (4.4, 45.6, 14.0))):
        c = seg(nm, bone, hp(a), hp(z), 1.8, 1.8, 'cr')
        b += [c, mirror(c, nm[:-2] + '_r')]
    # 右肩の上に浮く岩の塊（肩から離れて浮く）
    b += [
        L('float_rock', bone, [-17.0, 54.0, -4.0], [-9.0, 59.0, 3.6], 'st2', rot=[8, 20, -10], pivot=[-13, 56.5, 0]),
        L('float_rock2', bone, [-21.0, 51.0, 2.0], [-17.4, 54.4, 5.4], 'st', rot=[-14, 30, 18], pivot=[-19, 52.7, 3.7]),
    ]
    return b


def head():
    bone = 'head'
    return [
        L('skull', bone, [-5.0, 37.0, -21.0], [5.0, 45.0, -11.6], 'st', art={'north': (FACE, P, '')}),
        # 厚い眉の庇（前へ張り出す）
        L('brow', bone, [-6.2, 43.0, -22.4], [6.2, 46.2, -13.0], 'st2', rot=[10, 0, 0], pivot=[0, 44.6, -13]),
        L('jaw', bone, [-4.4, 35.6, -21.6], [4.4, 38.2, -13.0], 'st2', art={'north': (dbl(['S.S..S.S.', 'ddddddddd'[:9]]), P, '')}),
        # 頭の上の小さな結晶（左寄り 1 本・右に低い 1 本）
        seg('hcr_l', bone, (2.0, 45.4, -16.0), (3.6, 50.4, -14.0), 1.6, 1.6, 'cr'),
        seg('hcr_r', bone, (-2.6, 45.4, -15.4), (-4.0, 48.2, -14.6), 1.2, 1.2, 'cr'),
    ]


def arm_r():
    """右（-X）: 突きの大きな岩の拳"""
    bone = 'arm_r'
    return [
        seg('uarm_r', bone, (-13.4, 41.0, 0.0), (-21.0, 30.0, 2.0), 7.4, 7.4, 'st'),
        seg('farm_r', bone, (-21.0, 31.0, 2.0), (-20.0, 18.6, -4.6), 8.6, 8.6, 'st2'),
        tl(L('fist_r', bone, [-29.4, 4.0, -14.4], [-11.6, 20.6, 3.4], 'st'), (('east', 'west', 'south'), SEAM, P, '', 2)),
        # 拳の前の指の段（4 つの節）と、節に埋まった結晶
        L('knuckle_r', bone, [-29.0, 4.4, -16.6], [-12.0, 14.0, -14.2], 'st2',
          art={'north': (dbl(['SSSSSSSSSSSSSS', 'sssdsssdsssdss', 'sssdsssdsssdss', 'ssssssssssssss']), P, '')}),
        L('wrist_r', bone, [-25.0, 17.0, -10.0], [-15.0, 22.0, 1.0], 'st2'),
        seg('kcr_r', bone, (-24.0, 16.6, -12.6), (-26.4, 22.4, -16.0), 1.8, 1.8, 'cr'),
        seg('kcr2_r', bone, (-16.4, 17.0, -13.0), (-15.4, 21.4, -16.2), 1.4, 1.4, 'cr'),
    ]


def arm_l():
    """左（+X）: 小さめの拳と、肩から高く伸びる結晶の房"""
    bone = 'arm_l'
    return [
        seg('uarm_l', bone, (13.0, 41.0, 0.0), (20.0, 30.0, 2.0), 6.2, 6.2, 'st'),
        seg('farm_l', bone, (20.0, 31.0, 2.0), (19.0, 19.0, -3.0), 7.0, 7.0, 'st2'),
        tl(L('fist_l', bone, [13.6, 9.6, -10.0], [24.0, 20.0, 1.0], 'st'), (('east', 'west', 'south'), SEAM, P, '', 2)),
        L('knuckle_l', bone, [14.0, 10.0, -11.6], [23.6, 16.2, -9.8], 'st2',
          art={'north': (dbl(['SSSSSSSSSS', 'sssdsssdss', 'sssdsssdss']), P, '')}),
        # 肩の結晶の房: 大 1・中 2（後ろへ傾く）
        seg('scr_l', bone, (15.0, 45.0, 0.6), (18.0, 60.0, 4.0), 3.6, 3.6, 'cr'),
        seg('scr2_l', bone, (12.4, 46.0, 2.6), (12.0, 55.0, 7.6), 2.4, 2.4, 'cr'),
        seg('scr3_l', bone, (17.0, 44.0, -2.6), (22.6, 52.0, -4.0), 2.2, 2.2, 'cr'),
        seg('scr4_l', bone, (16.6, 47.0, 3.0), (20.6, 54.0, 8.6), 1.6, 1.6, 'cr'),
    ]


def model():
    return legs() + hips() + torso() + head() + arm_r() + arm_l()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'geode_golem_F.geo.json', out / 'geode_golem_F.png', 2,
              'geometry.geode_golem_lowpoly', glow_png=out / 'geode_golem_glow.png')
    print(r)
