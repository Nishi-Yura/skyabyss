# -*- coding: utf-8 -*-
"""熔背の土竜（ember_mole）の箱の模型のラフ（12/02、手順 1）。
  python -I tools/models/mob/ember_mole_final.py <出力フォルダ>
灰炉の土地の逃げる獣（RareBeast。doc 44 の 7 章）。見つかると逃げ、時々潜って離れた所から出る。前は -Z、1 単位 = 2 画素。骨は今の geo のまま。
形: 丸く低い胴の背に、少しずつ回した玄武岩の板を 3 枚重ねた甲（板の継ぎ目から熔けた熾が見える）・細く尖った桃色の鼻・
体の横へ張り出した大きな鋤の手（掌は外向き、白い大きな爪 4 本）・小さな後ろ足・短い尾。
色: 毛は煤の灰黒 / 甲は青みの玄武岩（明るい縁）/ 鼻・掌・足裏は灰がかった桃色 / 爪は骨の白。
光る所は甲の板の継ぎ目（下の熔けた層）だけ。目は小さな暗い点。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, dbl  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/ember_mole_lowpoly.geo.json'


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
    'fu': {'ramp': ['#1a1716', '#221e1c', '#2b2624', '#342e2b', '#3e3733', '#48403b', '#534a44', '#5e544d'], 'pat': 'plain', 'noise': 0.3},
    'ba': {'ramp': ['#16191e', '#1e2228', '#272c33', '#30363e', '#3a4149', '#454d56', '#535c66', '#646e79'], 'pat': 'plain', 'noise': 0.3},
    'em': {'ramp': ['#7a1e06', '#9a2e08', '#b8420c', '#d45a10', '#ec7a1a', '#f89a2a', '#ffbe48', '#ffe08a'], 'pat': 'plain', 'noise': 0.3, 'glow': True},
    'pk': {'ramp': ['#5e3c3a', '#6e4744', '#7e534f', '#8e605a', '#9d6d66', '#ab7a72', '#b8877e', '#c5958b'], 'pat': 'plain', 'noise': 0.3},
    'bn': {'ramp': ['#6e6450', '#837861', '#988d74', '#aca288', '#bfb69c', '#d0c8b0', '#dfd8c3', '#ece7d5'], 'pat': 'plain', 'noise': 0.2},
}

P = {
    'k': '#0a0808', 'd': '#221e1c', 'f': '#3a332f', 'F': '#5a504a',
    'b': '#272c33', 'B': '#3a4149', 'L': '#7b8692',
    'o': '#d45a10', 'O': '#f89a2a', 'Y': '#ffe08a',
    'p': '#8e605a', 'P': '#c5958b', 'n': '#3a2220', 'e': '#e88a3a',
    'w': '#ece7d5', 'W': '#bfb69c',
}
G = 'oOY'


def plate(name, x, y0, z0, z1, h, rx, ry):
    """甲の板 1 枚: 明るい縁と、割れ目の線"""
    w = int(round(x * 2 * 2))
    d = int(round((z1 - z0) * 2))
    # 木箱に見えないよう、縁の線は前の端だけ。後ろの端は暗い継ぎ目（四方の枠と点は置かない）
    up = ['L' * w] + ['B' * w] * (d - 2) + ['b' * w]
    # 割れ目: 板の真ん中を斜めに走る熾の線（光る）
    cx = w // 2
    for r in range(1, d - 1):
        c = cx - d // 4 + r // 2  # 1 行に 1 列ずつ斜めに進む、つながった線
        row = list(up[r])
        row[c] = 'O'
        up[r] = ''.join(row)
    hp = int(round(h * 2))
    side = ['L' * d] + ['B' * d] * (hp - 2) + ['b' * d]
    front = ['L' * w] + ['B' * w] * (hp - 2) + ['b' * w]
    return Box(name, 'body', [-x, y0, z0], [x, y0 + h, z1], 'ba', rot=[rx, ry, 0], pivot=[0, y0, (z0 + z1) / 2],
               art={'up': (up, P, G), 'east': (side, P, G), 'west': (side, P, G), 'north': (front, P, ''), 'south': (front, P, '')})


def body():
    b = [
        Box('torso', 'body', [-3.5, 2.5, -5.0], [3.5, 8.0, 5.5], 'fu',
            art={f: (['F' * 21] + ['f' * 21] * 10, P, '') for f in ('east', 'west')}),
        Box('rump', 'body', [-3.0, 2.0, 4.0], [3.0, 7.0, 7.0], 'fu', rot=[-8, 0, 0], pivot=[0, 4.5, 4.0]),
        Box('chest', 'body', [-3.0, 2.0, -6.0], [3.0, 6.5, -4.0], 'fu'),
        # 熔けた層（板の継ぎ目から見える。光る所）
        Box('magma', 'body', [-3.0, 7.5, -4.5], [3.0, 9.25, 4.0], 'em'),
        plate('plate0', 3.25, 8.25, -5.25, -2.25, 1.5, 8, 3),
        plate('plate1', 4.0, 8.5, -1.5, 2.5, 2.0, -3, -9),
        plate('plate2', 3.0, 8.0, 3.25, 6.0, 1.5, -12, 5),
        # 脇の小さな板（腰の左右。継ぎ目は下の熾の縁）
        Box('flank_em_l', 'body', [3.25, 5.5, -2.5], [3.75, 7.5, 3.5], 'em'),
        Box('flank_l', 'body', [3.5, 6.0, -3.0], [4.5, 8.0, 0.25], 'ba', rot=[0, 0, -18], pivot=[3.5, 8.0, -1.5],
            art={'west': (['LLLLLL', 'BBBBBB', 'BBBBBB', 'bbbbbb'], P, ''), 'east': (['LLLLLL', 'BBBBBB', 'BBBBBB', 'bbbbbb'], P, '')}),
        Box('flank2_l', 'body', [3.5, 6.0, 0.75], [4.5, 8.0, 4.0], 'ba', rot=[0, 0, -14], pivot=[3.5, 8.0, 2.0],
            art={'west': (['LLLLLL', 'BBBBBB', 'BBBBBB', 'bbbbbb'], P, ''), 'east': (['LLLLLL', 'BBBBBB', 'BBBBBB', 'bbbbbb'], P, '')}),
    ]
    return b


def head():
    nose = ['PPP', 'pnp', 'PpP']
    return [
        Box('skull', 'head', [-2.5, 3.0, -8.5], [2.5, 6.5, -4.0], 'fu',
            art={'north': (['FFFFFFFFFF', 'ffffffffff', 'fkkfffffkk'[:10], 'ffffffffff', 'ffffffffff', 'ffffffffff', 'dddddddddd'], P, '')}),
        Box('brow_plate', 'head', [-2.0, 6.25, -8.0], [2.0, 7.25, -4.75], 'ba', rot=[-8, 0, 0], pivot=[0, 6.25, -4.75],
            art={'up': (['LLLLLLLL', 'LBBBBBBL', 'LBBbBBBL', 'LBBBBBBL', 'LBbBBBBL', 'LLLLLLLL'], P, '')}),
        Box('cheek_l', 'head', [2.0, 3.0, -7.5], [3.0, 5.5, -4.5], 'fu', rot=[0, -12, 0], pivot=[2.5, 4, -6]),
        Box('snout', 'head', [-1.25, 3.25, -10.75], [1.25, 5.25, -8.0], 'pk',
            art={'up': (['PPPPP', 'ppppp', 'ppppp', 'PpppP', 'ppppp', 'pPppp'], P, '')}),
        Box('nose', 'head', [-1.0, 3.5, -11.5], [1.0, 5.25, -10.5], 'pk',
            art={'north': (['PPPP', 'pnnp', 'ppPp'[:4], 'pnnp'[:0] or 'pppp'], P, '')}),
        Box('whisk_l', 'head', [1.25, 3.75, -10.25], [3.25, 4.0, -9.75], 'bn'),
        Box('eye_l', 'head', [2.25, 5.0, -7.75], [2.75, 5.5, -7.25], 'em'),
    ]


def legs():
    b = [
        # 前脚: 太い短い腕と、横へ張り出した鋤の手（掌は外向き）
        ybeam('arm_l', 'leg_fl', [2.5, 4.75, -3.5], [3.75, 2.25, -4.75], 2.5, 2.5, 'fu'),
        Box('palm_l', 'leg_fl_lo', [3.0, 0.5, -7.25], [4.5, 4.0, -3.5], 'pk', rot=[0, 0, -28], pivot=[3.5, 2.5, -5]),
        Box('wrist_l', 'leg_fl_lo', [2.75, 1.25, -6.0], [4.75, 3.25, -3.75], 'fu'),
        # 後ろ脚: 小さな腿と足
        ybeam('thigh_l', 'leg_bl', [2.0, 4.0, 3.5], [2.5, 1.25, 4.0], 1.75, 2.0, 'fu'),
        Box('foot_l', 'leg_bl_lo', [1.5, 0.0, 2.25], [3.25, 1.0, 5.25], 'pk',
            art={'up': (['PPPP', 'pppp', 'pppp', 'pppp', 'pppp', 'pppp'], P, '')}),
    ]
    by = {x.name: x for x in b}
    by['palm_l'].art = {'west': (dbl(['PpPpPPp', 'pnppppp', 'pppnppp', 'ppppppp', 'pppppnp', 'ppppppp', 'PPPPPPP'])[:7], P, ''),
                        'east': (dbl(['PpPpPPp', 'pnppppp', 'pppnppp', 'ppppppp', 'pppppnp', 'ppppppp', 'PPPPPPP'])[:7], P, '')}
    # 大きな白い爪（手の前の縁から前へ、少し下向き）
    for i, (y, z) in enumerate(((3.25, -7.0), (2.5, -7.25), (1.75, -7.25), (1.0, -7.0))):
        b.append(zbeam(f'claw{i}_l', 'leg_fl_lo', [4.25 - i * 0.15, y, z + 0.5], [4.9 - i * 0.15, y - 0.75, z - 2.25], 0.75, 0.75, 'bn'))
    for i, x in enumerate((1.75, 2.75)):
        b.append(Box(f'toe{i}_l', 'leg_bl_lo', [x - 0.25, 0.0, 1.5], [x + 0.5, 0.5, 2.5], 'bn'))
    return b


def tail():
    return [zbeam('tail0', 'tail', [0, 4.5, 6.0], [0, 3.75, 9.0], 1.5, 1.5, 'pk'),
            Box('tailtip', 'tail', [-0.5, 3.0, 8.75], [0.5, 4.0, 9.75], 'ba')]


def model():
    out = []
    side_bone = {'leg_fl': 'leg_fr', 'leg_fl_lo': 'leg_fr_lo', 'leg_bl': 'leg_br', 'leg_bl_lo': 'leg_br_lo'}
    for x in body() + head() + legs() + tail():
        out.append(x)
        if x.name.endswith('_l'):
            out.append(mirror(x, x.name[:-2] + '_r', side_bone.get(x.bone, x.bone)))
    return out


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'ember_mole_F.geo.json', out / 'ember_mole_F.png', 2,
              'geometry.ember_mole_lowpoly', glow_png=out / 'ember_mole_glow.png')
    print(r)
