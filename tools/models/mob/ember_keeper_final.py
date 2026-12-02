# -*- coding: utf-8 -*-
"""燠の番人（ember_keeper）の箱の模型のラフ（12/02、手順 1）。
  python -I tools/models/mob/ember_keeper_final.py <出力フォルダ>
深淵の灰の層の敵（doc 36 の 4.1「灰の僧」）。熱の気配で人に近づき、胸の燠が先に見える。足もとに赤い輪を見せてから熱を出す。
前は -Z、1 単位 = 2 画素。骨は今の geo のまま（三段の姿の絵 _s1・_s2 は手順 2 で）。
形: 猫背の灰の僧。先が後ろへ長く垂れる尖り頭巾（骨 hood_t1・t2）と、顔の見えない深い頭巾の穴・肩だけを覆う暗い肩掛け・
胸の前が V に焼け開いて中の燠が見える・縄の帯と数珠・裾の広い衣・広い袖・左手から鎖で提げる鉄の香炉（骨 chain・lamp）。
色: 衣は灰の白 / 肩掛け・袖口は煤の灰黒 / 手足は焦げた黒 / 香炉と鎖は黒い鉄 / 数珠は暗い赤。
光る所は胸の燠だけ（前の V の中と、背の焼け穴の両方）。香炉の窓と頭巾の目は光らない鈍い橙。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/ember_keeper_lowpoly.geo.json'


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
    'rb': {'ramp': ['#4c4743', '#5c5650', '#6d665f', '#7f776f', '#91897f', '#a39b90', '#b4aca0', '#c4bdb1'], 'pat': 'cloth', 'noise': 0.4},
    'rd': {'ramp': ['#141211', '#1c1917', '#25211e', '#2e2925', '#38322d', '#433b35', '#4f463f', '#5b514a'], 'pat': 'cloth', 'noise': 0.4},
    'ch': {'ramp': ['#0c0a09', '#13100e', '#1a1613', '#221c18', '#2a231e', '#332a24', '#3c322a', '#463a31'], 'pat': 'plain', 'noise': 0.4},
    'ir': {'ramp': ['#121417', '#191c20', '#21252a', '#2a2f35', '#343a41', '#3f464e', '#4b535c', '#5a636d'], 'pat': 'metal', 'noise': 0.3},
    'em': {'ramp': ['#7a1e06', '#9a2e08', '#b8420c', '#d45a10', '#ec7a1a', '#f89a2a', '#ffbe48', '#ffe08a'], 'pat': 'plain', 'noise': 0.8, 'glow': True},
    'rp': {'ramp': ['#2c2118', '#37291e', '#433225', '#4f3c2c', '#5c4634', '#69503c', '#765b45', '#84674f'], 'pat': 'plain', 'noise': 0.3},
    'bd': {'ramp': ['#2e0e0b', '#3c130f', '#4a1913', '#581f17', '#66261c', '#742d21', '#823527', '#903e2d'], 'pat': 'plain', 'noise': 0.2},
}

P = {
    'k': '#060505', 'c': '#1d1917', 'C': '#2e2925', 'A': '#d6cfc2', 'r': '#6d665f', 'R': '#a39b90',
    'o': '#d45a10', 'O': '#f89a2a', 'Y': '#ffe08a', 'q': '#8a3c14', 'i': '#2a2f35', 'I': '#5a636d',
    'a': '#4f3c2c', 'b': '#84674f', 'x': '#581f17',
}
G = 'oOY'


def chest_front():
    """胴の前（16 x 20 画素）: 上が広い V の焼け開きと、中の燠の裂け目"""
    rows = ['.' * 16] * 3  # 上の 3 行は頭巾の陰に隠れるので V を下げる
    for r in range(17):
        half = int(round(5.5 - r * 0.5)) if r < 12 else 0
        line = []
        for c in range(16):
            d = abs(c - 7.5)
            if half and d < half - 0.5:
                if r in (4, 5, 6, 7, 8, 9) and d < 2.5 and (r + c) % 3 != 0:
                    line.append('O' if (r + c) % 2 else 'o')
                elif r in (3, 10) and d < 1.5:
                    line.append('o')
                else:
                    line.append('c' if (r + c) % 4 else 'k')
            elif half and d < half + 0.5:
                line.append('A')  # 焼け開きの縁の明るい線
            else:
                line.append('.')
        rows.append(''.join(line))
    return rows


BACK_HOLE = ['................'] * 10 + [
             '......AAAA......', '.....AcoOcA.....', '.....coYOoc.....', '....AcOooOcA....',
             '.....AcoOcA.....', '......AccA......', '.......AA.......']

HOOD_N = ['.............', '.............', '..ckkkkkkkc..', '..kkkkkkkkk..', '.ckkkkkkkkkc.', '.ckkqkkkqkkc.',
          '.ckkkkkkkkkc.', '.ckkkkkkkkkc.', '..ckkkkkkkc..', '..cckkkkkcc..', '...ccckccc...', '.............']


HUNCH = dict(rot=[10, 0, 0], pivot=[0, 13.0, 0])  # 猫背: 胴の上を前へ倒す（X の + で上が前へ）
FOLDS = (('east', 'west', 'south', 'north'), ['..R.....r..R......r...'], P, '', 0)


def body():
    return [
        Box('torso', 'body', [-4.0, 13.0, -2.25], [4.0, 23.0, 2.5], 'rb', art={'north': (chest_front(), P, G), 'south': (BACK_HOLE, P, G)}, **HUNCH),
        Box('core', 'body', [-1.25, 15.75, -2.5], [1.25, 18.75, -2.0], 'em',
            art={'north': (['OoYO', 'oYOo', 'OOoY', 'oYOo', 'YoOO', 'OoYo'], P, G)}, **HUNCH),
        Box('hump', 'body', [-3.5, 18.0, 1.75], [3.5, 23.0, 4.25], 'rb', **HUNCH),
        # 肩掛け: 肩の上と背だけ（前は胴より後ろに引き、胸の V を見せる）
        Box('mantle_l', 'body', [1.5, 20.75, -2.0], [5.75, 23.75, 3.5], 'rd', **HUNCH),
        Box('mantle_b', 'body', [-2.0, 18.75, 1.5], [2.0, 23.75, 4.75], 'rd', **HUNCH),
        Box('belt', 'body', [-4.25, 13.0, -2.5], [4.25, 14.25, 2.75], 'rp'),
    ]


def hem():
    burnt = [(('north', 'south', 'east', 'west'), ['C.CC.C..CCC.C.CC.C.C'], P, '', -2),
             (('north', 'south', 'east', 'west'), ['CCCCCCCCCCCCCCCCCCCC'], P, '', -1)]
    return [
        Box('skirt', 'hem', [-4.25, 4.0, -2.75], [4.25, 13.0, 3.0], 'rb',
            art={'north': (['........CC........'] * 19, P, '')}),
        Box('flare', 'hem', [-5.5, 0.0, -3.75], [5.5, 5.0, 4.25], 'rb',
            art={'north': (['..........CC..........'] * 8 + ['C.CC.C..CCCC.C.CC.C.CC', 'CCCCCCCCCCCCCCCCCCCCCC'], P, '')}),
    ]


def head():
    return [
        Box('hood', 'head', [-3.25, 22.25, -4.75], [3.25, 28.25, 1.5], 'rb', art={'north': (HOOD_N, P, '')}),
        Box('hood_peak', 'head', [-2.5, 28.0, -4.0], [2.5, 29.25, 1.75], 'rb'),
        Box('brim_top', 'head', [-3.5, 27.25, -5.5], [3.5, 28.5, -3.5], 'rb'),
        Box('brim_l', 'head', [2.25, 22.25, -5.5], [3.5, 28.0, -3.5], 'rb'),
        zbeam('hood_tail1', 'hood_t1', [0, 27.75, 0.5], [0, 29.75, 5.75], 4.5, 4.0, 'rb'),
        zbeam('hood_tail2', 'hood_t2', [0, 29.5, 5.0], [0, 27.0, 10.5], 2.75, 2.75, 'rb'),
        Box('hood_weight', 'hood_t2', [-0.75, 25.75, 10.0], [0.75, 27.25, 11.5], 'ch'),
    ]


def arms():
    b = [
        Box('sleeve_l', 'arm_l', [3.5, 17.25, -2.0], [6.5, 22.75, 2.0], 'rb'),
        ybeam('fsleeve_l', 'forearm_l', [5.1, 14.0, -3.0], [5.0, 18.25, -0.5], 3.5, 3.5, 'rb'),
        Box('cuff_l', 'forearm_l', [3.25, 13.25, -4.75], [7.0, 15.0, -1.5], 'rd'),
        Box('hand_l', 'forearm_l', [4.5, 12.5, -3.5], [5.75, 14.0, -2.0], 'ch'),
        Box('leg_foot_l', 'leg_l', [0.5, 0.0, -4.75], [3.0, 1.25, -1.0], 'ch'),
    ]
    return b


def gear():
    b = [
        # 右手の数珠（左手は香炉）
        Box('bead0', 'forearm_r', [-5.75, 11.5, -3.25], [-4.75, 12.5, -2.25], 'bd'),
        Box('bead1', 'forearm_r', [-5.75, 10.25, -3.0], [-4.75, 11.25, -2.0], 'bd'),
        Box('bead_tassel', 'forearm_r', [-5.5, 8.75, -2.75], [-5.0, 10.25, -2.25], 'rp'),
        # 帯の前に下がる数珠
        Box('bead2', 'body', [1.25, 11.75, -3.25], [2.25, 12.75, -2.5], 'bd'),
        Box('bead3', 'body', [1.5, 10.5, -3.25], [2.5, 11.5, -2.5], 'bd'),
        Box('knot', 'body', [0.5, 12.5, -3.0], [2.5, 14.0, -2.25], 'rp'),
        # 鎖（まっすぐ下へ、香炉の支点まで）
        Box('chain_links', 'chain', [4.9, 11.25, -3.0], [5.4, 14.5, -2.5], 'ir',
            art={f: (['II', 'i.', 'II', '.i', 'II', 'i.', 'II'], P, '') for f in ('north', 'south', 'east', 'west')}),
        # 香炉（lamp は Y に回るので、支点のまわりに左右前後そろえる）
        Box('lamp_cap', 'lamp', [4.4, 11.0, -3.55], [5.9, 11.75, -2.05], 'ir'),
        Box('lamp_cage', 'lamp', [3.65, 8.25, -4.3], [6.65, 11.0, -1.3], 'ir',
            art={f: (['IIIIII', 'i.qq.i', 'iqccqi', 'iq..qi', 'i.qq.i', 'iiiiii'], P, '') for f in ('north', 'south', 'east', 'west')}),
        Box('lamp_foot', 'lamp', [4.4, 7.25, -3.55], [5.9, 8.25, -2.05], 'ir'),
    ]
    return b


def model():
    out = []
    side_bone = {'arm_l': 'arm_r', 'forearm_l': 'forearm_r', 'leg_l': 'leg_r'}
    for x in body() + hem() + head() + arms() + gear():
        out.append(x)
        if x.name.endswith('_l'):
            out.append(mirror(x, x.name[:-2] + '_r', side_bone.get(x.bone, x.bone)))
    return out


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'ember_keeper_F.geo.json', out / 'ember_keeper_F.png', 2,
              'geometry.ember_keeper_lowpoly', glow_png=out / 'ember_keeper_glow.png')
    print(r)
