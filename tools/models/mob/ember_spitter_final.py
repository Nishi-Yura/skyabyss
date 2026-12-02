# -*- coding: utf-8 -*-
"""熾吐き（ember_spitter）の箱の模型のラフ（12/02、手順 1）。
  python -I tools/models/mob/ember_spitter_final.py <出力フォルダ>
灰の荒野の昼の敵（doc 44）。煤色の大きな蛙。10〜18 の距離から熾を吐き、近づかれると灰を吹いて下がる。前は -Z、1 単位 = 2 画素。骨は今の geo のまま。
形: 前が高く後ろが低い、座った蛙の楔の胴・体より広い平たい頭と横いっぱいの口（明るい唇の線）・頭の上に突き出た目の櫓・
目の後ろの灰色の耳腺の盛り上がり・畳んだ太い後ろ脚（腿は前へ、脛は後ろへ、足は地面を前へ）・突っ張った細い前脚と白い爪。
色: 体は煤の黒（灰色の斑）/ 腹と耳腺は灰の明るい色 / 唇・爪は骨の白 / 口の中は暗い赤 / 目は濁った黄。
光る所は頬の袋（骨 sac）の熾の裂け目だけ。左右の頬と喉に同じ形で。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, dbl  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/ember_spitter_lowpoly.geo.json'


def ybeam(name, bone, a, b, w, d, mat, **kw):
    """a と b を結ぶ、おもに上下の角材。X と Z だけで回す（断面が転がらない）"""
    if b[1] < a[1]:
        a, b = b, a
    dv = [b[i] - a[i] for i in range(3)]
    ln = math.sqrt(sum(v * v for v in dv))
    rot = [-math.degrees(math.asin(dv[2] / ln)), 0, math.degrees(math.atan2(dv[0], dv[1]))]
    return Box(name, bone, [a[0] - w / 2, a[1], a[2] - d / 2], [a[0] + w / 2, a[1] + ln, a[2] + d / 2], mat, rot=rot, pivot=list(a), **kw)


def zbeam(name, bone, a, b, w, h, mat, **kw):
    """a と b を結ぶ、おもに前後の角材。X と Y だけで回す（mobkit.seg は Z に沿うと断面が転がるので）"""
    if b[2] < a[2]:
        a, b = b, a
    dv = [b[i] - a[i] for i in range(3)]
    ln = math.sqrt(sum(v * v for v in dv))
    rot = [math.degrees(math.asin(dv[1] / ln)), math.degrees(math.atan2(dv[0], dv[2])), 0]
    return Box(name, bone, [a[0] - w / 2, a[1] - h / 2, a[2]], [a[0] + w / 2, a[1] + h / 2, a[2] + ln], mat, rot=rot, pivot=list(a), **kw)


MATS = {
    'sk': {'ramp': ['#120e0b', '#1b1612', '#251e18', '#30271f', '#3c3128', '#483b30', '#55463a', '#635245'], 'pat': 'plain', 'noise': 0.25},
    'as': {'ramp': ['#4e4842', '#5f5850', '#716960', '#837a70', '#958c80', '#a79d90', '#b8afa1', '#c9c0b2'], 'pat': 'plain', 'noise': 0.3},
    'bn': {'ramp': ['#6e6450', '#837861', '#988d74', '#aca288', '#bfb69c', '#d0c8b0', '#dfd8c3', '#ece7d5'], 'pat': 'plain', 'noise': 0.2},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#0b0907', 'd': '#1d1814', 's': '#2f2720', 'S': '#4f4236', 'a': '#7d756b', 'A': '#b0a798',
    'w': '#e8dfcc', 'W': '#b8ab92', 'r': '#4e150f', 'R': '#6e2418',
    'o': '#d0561a', 'O': '#f88a26', 'Y': '#ffd770',
    'y': '#c8a23e', 'p': '#110905',
}
G = 'oOY'

# 頬の袋の横（1 字 = 1 単位、4 x 3.5 → 8 x 7 画素）: 薄い煤の皮の裂け目から熾が透ける
SAC_SIDE = [
    'sSSSSSSSSs',
    'sddoosddds',
    'dsdoOodsdd',
    'dooOYOoods',
    'doOYYYOood',
    'dsoOYOooOd',
    'dsdoOodsdd',
    'ddsdodsddd',
    'kddddddddk',
]
SAC_FRONT = ['sSSSSSSs', 'sddoosds', 'dsoOOdsd', 'doOYYOod', 'doOYYOod', 'dsoOOosd', 'ddsodsdd', 'ddddoddd', 'kddddddk']
SAC_UP = ['SSSSSSSS', 'SsdoosdS', 'sdoOOods', 'soOYYOos', 'soOYYOos', 'sdoOOods', 'sdsoodss', 'ssdoodss', 'sssddsss', 'ssssssss']
# 胴の横の斑（列ごとに繰り返す。下の 2 行は灰の腹の帯）
SIDE_SPOTS = [['SSSS', 'S'], ['s.a...A..s.', None], ['.aA..s...a.', None], ['..........', None]]


def tl(box, *specs):
    box.tiles += specs
    return box


def side_tiles(h_px):
    """脇の面: 上の明るい縁・下の灰の腹の帯（斑の点は置かない）"""
    f = ('east', 'west', 'north', 'south')
    return [(f, ['S'], P, '', 0),
            (f, ['a'], P, '', h_px - 3),
            (f, ['a'], P, '', h_px - 2),
            (f, ['A'], P, '', h_px - 1)]


BACK_UP = []  # 背は無地（小さな斑の点は置かない）


def body():
    return [
        # 胸（肩）: 前が高い
        tl(Box('chest', 'body', [-5.0, 3.0, -6.0], [5.0, 10.5, -1.0], 'sk'), *side_tiles(15), *BACK_UP),
        # 胴: 前が上がるように傾ける（X の - で前が上がる）
        tl(Box('waist', 'body', [-5.5, 2.5, -2.0], [5.5, 9.5, 4.5], 'sk', rot=[-10, 0, 0], pivot=[0, 6, 4.5]), *side_tiles(14), *BACK_UP),
        tl(Box('rump', 'body', [-4.5, 2.0, 3.5], [4.5, 6.5, 7.5], 'sk', rot=[-4, 0, 0], pivot=[0, 4.5, 7.5]), *side_tiles(10), *BACK_UP),
        tl(Box('hump', 'body', [-3.5, 9.0, -3.0], [3.5, 10.5, 3.5], 'sk', rot=[-10, 0, 0], pivot=[0, 9, 3.5]), *BACK_UP),
        Box('belly', 'body', [-4.0, 1.5, -5.5], [4.0, 2.5, 6.0], 'as'),
        # 耳腺（目の後ろの灰の盛り上がり）
        tl(Box('gland_l', 'body', [1.5, 10.0, -5.0], [4.5, 11.5, 0.5], 'as', rot=[-6, 0, 0], pivot=[3, 10, 0.5]),
           ),
    ]


SKULL_N = dbl(['SSSSSSSSS', 'sssksksss', 'sssssssss', 'w' * 9]) + []
SKULL_W = dbl(['SSSSSS', 'sa.sA.', 'ssssss', 'wwwwkk']) + []


def head():
    eye = {f: (dbl(['SSS', 'yyy', 'ppy'] if f != 'up' else ['SSS', 'sAs', 'SSS'])[:5], P, '') for f in ('north', 'east', 'west', 'up')}
    eye['north'] = (['SSSSS', 'syyys', 'ypppy', 'syyys', 'sdsds'], P, '')
    eye['east'] = (['SSSSS', 'syyys', 'ypppy', 'syyys', 'sdsds'], P, '')
    eye['west'] = eye['east']
    eye['south'] = (['SSSSS', 'sssss', 'sdsds', 'sssss', 'ddddd'], P, '')
    eye['up'] = (['SSSSS', 'SsssS', 'SsAsS', 'SsssS', 'SSSSS'], P, '')
    return [
        tl(Box('skull', 'head', [-4.5, 7.0, -10.0], [4.5, 10.5, -4.5], 'sk',
               art={'north': (SKULL_N + ['w' * 18] * 0, P, ''),
                    'west': (['SSSSSSSSSSS', 'sssaAss.sss', 'ss.ssssaAss', 'sssssssssss', 'kkkkkkkkkks', 'wwwwwwwwwss', 'wwwwwwwwsss'], P, ''),
                    'east': ([ln[::-1] for ln in ['SSSSSSSSSSS', 'sssaAss.sss', 'ss.ssssaAss', 'sssssssssss', 'kkkkkkkkkks', 'wwwwwwwwwss', 'wwwwwwwwsss']], P, '')}),
           (('up',), ['s.a..A.s.aA..s.a..'], P, '', 6)),
        Box('snout', 'head', [-3.5, 7.0, -11.0], [3.5, 9.5, -9.5], 'sk',
            art={'north': (['SSSSSSS'] + ['sskssks', 'sssssss', 'wwwwwww', 'wwwwwww'][:4], P, ''),
                 'up': (['SSSSSSSSSSSSSS', 'ssssssssssssss', 'ssssssssssssss'], P, '')}),
        Box('eye_l', 'head', [1.5, 10.0, -8.5], [4.0, 12.5, -6.0], 'sk', art=eye),
        Box('brow_l', 'head', [1.0, 12.0, -8.0], [4.5, 12.5, -5.5], 'sk', rot=[0, 0, -20], pivot=[1.0, 12.0, -7]),
        # 下あご（支点は口の前の縁 z -8。開くとき前が下がる）
        Box('jaw_lo', 'jaw', [-4.5, 5.0, -10.5], [4.5, 7.0, -5.0], 'sk',
            art={'north': (['w' * 18, 'W' * 18, 's' * 18, 'd' * 18], P, ''),
                 'up': (['w' * 18] + ['r' * 18] * 3 + ['R' * 18] * 3 + ['r' * 18] * 4, P, ''),
                 'west': (['wwwwwwwwwww', 'WWWWWWWWWsd', 'ssssssssssd', 'AAaaAAaaAAd'], P, ''),
                 'east': (['wwwwwwwwwww', 'dsWWWWWWWWW', 'dssssssssss', 'dAAaaAAaaAA'], P, '')}),
        Box('tongue', 'jaw', [-1.5, 6.9, -9.5], [1.5, 7.2, -6.0], 'bn',
            art={'up': (['RRRRRR'] + ['RrrrrR'] * 6, P, '')}),
        # 頬の袋（光る所）と喉の袋
        Box('sac_l', 'sac', [3.5, 4.0, -9.0], [7.5, 8.5, -4.0], 'sk',
            art={'east': (SAC_SIDE, P, G), 'west': (SAC_SIDE, P, G), 'north': (SAC_FRONT, P, G), 'south': (SAC_FRONT, P, G), 'up': (SAC_UP, P, G)}),
        Box('throat', 'sac', [-3.0, 4.0, -9.5], [3.0, 5.5, -5.0], 'sk',
            art={'down': (['sdoossdoss', 'dsdOodsdOo', 'doOYOooOYO', 'dsooOdsooO', 'ddsodsddso', 'sdoossdoss', 'dsdOodsdOo', 'doOYOooOYO', 'dsooOdsooO'], P, G),
                 'north': (['SSSSSSSSSSSS', 'sdoOsddsOods', 'doOYOddOYOod'], P, G)}),
    ]


def legs():
    b = [
        # 前脚（突っ張る細い腕）
        ybeam('arm_l', 'leg_fl', [4.4, 6.0, -4.5], [6.0, 1.0, -7.5], 2.5, 2.5, 'sk',
              art={f: (dbl(['SS'] + ['sa', 's.', 'as', 's.', 'sa'] * 2)[:24], P, '') for f in ('east', 'west')}),
        Box('hand_l', 'leg_fl', [4.5, 0.0, -9.5], [8.0, 1.0, -6.0], 'sk',
            art={'up': (dbl(['SSSSSSS', 'sAsssAs', 'sssssss', 'ssAssss', 'sssssss', 'sssssss', 'sssssss'])[:14], P, '')}),
        # 後ろ脚（畳んだ太い腿・後ろへ戻る脛・地面の足）
        zbeam('thigh_l', 'leg_bl', [4.4, 5.6, 6.5], [6.6, 4.2, -0.5], 3.5, 4.0, 'sk'),
        zbeam('shin_l', 'leg_bl', [6.9, 3.4, -1.0], [7.2, 1.2, 6.0], 2.5, 2.5, 'sk'),
        Box('foot_l', 'leg_bl', [6.0, 0.0, -0.5], [9.5, 1.0, 6.5], 'sk',
            art={'up': (dbl(['SSSSSSS'] + ['ssAssss', 'sssssAs'] * 6)[:14], P, '')}),
    ]
    by = {x.name: x for x in b}
    by['thigh_l'].tiles = [(('east', 'west', 'up', 'north', 'south'), ['S'], P, '', 0),
                           (('east', 'west', 'up', 'north', 'south'), ['s.aA..s...a.'], P, '', 3),
                           (('east', 'west', 'up', 'north', 'south'), ['.....a..A...'], P, '', 5)]
    by['shin_l'].tiles = [(('east', 'west', 'up'), ['S'], P, '', 0), (('east', 'west', 'up'), ['.a..s.A..'], P, '', 2)]
    for i, x in enumerate((4.8, 6.0, 7.2)):
        b.append(Box(f'fclaw{i}_l', 'leg_fl', [x - 0.25, 0.0, -10.5], [x + 0.75, 0.75, -9.0], 'bn'))
    for i, x in enumerate((6.3, 7.5, 8.7)):
        b.append(Box(f'hclaw{i}_l', 'leg_bl', [x - 0.25, 0.0, -1.5], [x + 0.75, 0.75, 0.0], 'bn'))
    return b


def model():
    b = body() + head() + legs()
    out = []
    side_bone = {'leg_fl': 'leg_fr', 'leg_bl': 'leg_br'}
    for x in b:
        out.append(x)
        if x.name.endswith('_l'):
            out.append(mirror(x, x.name[:-2] + '_r', side_bone.get(x.bone, x.bone)))
    # 右の頬の袋の横は東ではなく西を向くので、鏡で返った絵をそのまま使う
    return out


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'ember_spitter_F.geo.json', out / 'ember_spitter_F.png', 2,
              'geometry.ember_spitter_lowpoly', glow_png=out / 'ember_spitter_glow.png')
    print(r)
