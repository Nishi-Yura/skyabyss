# -*- coding: utf-8 -*-
"""黒石の甲殻（basalt_scorpion）の箱の模型（12/02、手順 1 のラフ）。
  python -I tools/models/mob/basalt_scorpion_final.py <出力フォルダ>
灰の荒野の敵。黒石の板の大きな蠍。鋏を閉じて前を塞ぎ（骨 claw_l/r が Y に 30 度）、尾の熾の針で突く（doc 44）。前は -Z、左は +X。
形: 柱状の黒石の板（上の面に六角の継ぎ目）を瓦のように重ねた胴。前（頭胸）を高く、腹の板は後ろへ段で下がる。
  盾のように厚く大きな鋏（閉じると内の縁が真ん中で合う）・高く弓なりに反った 4 節の尾・前へ垂れる毒の袋と針・膝の高い 6 本の脚。
色: 体は紫がかった黒石（六角の継ぎ目は暗く、板の縁は明るい線）/ 板の下と節の間は焦げた錆の赤（差し色）/ 鋏と脚の先・顎は灰白 /
光る所は尾の針（熾の橙）だけ。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, build, face_wh, seg  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/basalt_scorpion_lowpoly.geo.json'
PPU = 2

MATS = {
    'bs': {'ramp': ['#120e17', '#1a1520', '#221c2a', '#2b2434', '#352d40', '#40374c', '#4c4258', '#5a4f66'], 'pat': 'plain', 'noise': 0.3},
    'bt': {'ramp': ['#1e1926', '#29222f', '#342c3c', '#3f3648', '#4b4156', '#584d64', '#675b73', '#7a6e86'], 'pat': 'plain', 'noise': 0.3},
    'rs': {'ramp': ['#2a0f0a', '#3a1610', '#4a1d14', '#5a2618', '#6b301d', '#7c3a22', '#8d4628', '#9e532f'], 'pat': 'plain', 'noise': 0.3},
    'bn': {'ramp': ['#5e5a5e', '#757075', '#8c878b', '#a39ea0', '#b8b3b2', '#cbc6c2', '#dcd7d0', '#ebe6dd'], 'pat': 'plain', 'noise': 0.2},
    'em': {'ramp': ['#a1340c', '#c74a12', '#e0661a', '#f08328', '#ffa040', '#ffc262', '#ffe39a', '#fff4d0'], 'pat': 'plain', 'noise': 0.2, 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}
P = {'k': '#0c0910', 'h': '#6e6280', 'H': '#8a7e9a', 'r': '#6b301d', 'R': '#9e532f', 'w': '#ebe6dd', 'W': '#a39ea0',
     'e': '#0a070c', 'E': '#c9c2d6', 's': '#2b2434'}


# ---- 道具（この設計の中だけで使う） ----

def hexart(w, h, cell=7.0, off=0.0):
    """六角の継ぎ目（柱状の黒石の頭）: 継ぎ目 k、目の左上に明るい h"""
    return ['.' * w for _ in range(h)]  # 12/02 清書: 石の模様は置かない（無地）
    dy = cell * 0.866
    cs = []
    for j in range(-1, int(h / dy) + 3):
        for i in range(-1, int(w / cell) + 3):
            cs.append((i * cell + (j % 2) * cell / 2 + off, j * dy + off * 0.5))
    out = []
    for y in range(h):
        ln = ''
        for x in range(w):
            ds = sorted(((x + 0.5 - cx) ** 2 + (y + 0.5 - cy) ** 2, cx, cy) for cx, cy in cs)
            d1, d2 = math.sqrt(ds[0][0]), math.sqrt(ds[1][0])
            cx, cy = ds[0][1], ds[0][2]
            if d2 - d1 < 0.9:
                ln += 'k'
            elif d2 - d1 < 1.9 and (x + 0.5 < cx and y + 0.5 < cy + 1):
                ln += 'H'
            elif d2 - d1 < 1.9 and (x + 0.5 > cx and y + 0.5 > cy):
                ln += 's'
            else:
                ln += '.'
        out.append(ln)
    return out


def face(b, f):
    return dict(zip(('north', 'south', 'east', 'west', 'up', 'down'), face_wh(b, PPU)))[f]


def hexup(b, faces=('up',), off=0.0):
    for f in faces:
        w, h = face(b, f)
        b.art[f] = (hexart(w, h, off=off), P, '')
    return b


def rodx(name, bone, a, b, h, w, mat, **kw):
    """YZ 面の中の角材 a→b（X だけで回す。+Z へ伸びる箱は X の + で先が上がる）"""
    dy, dz = b[1] - a[1], b[2] - a[2]
    ln = math.hypot(dy, dz)
    if dz >= 0:
        frm, to, ang = [a[0] - w / 2, a[1] - h / 2, a[2]], [a[0] + w / 2, a[1] + h / 2, a[2] + ln], math.degrees(math.atan2(dy, dz))
    else:
        frm, to, ang = [a[0] - w / 2, a[1] - h / 2, a[2] - ln], [a[0] + w / 2, a[1] + h / 2, a[2]], -math.degrees(math.atan2(dy, -dz))
    return Box(name, bone, frm, to, mat, rot=[round(ang, 2), 0, 0], pivot=list(a), **kw)


def check(boxes):
    for b in boxes:
        for f, (lines, _p, _g) in b.art.items():
            if MATS[b.mat].get('pat') == 'clear':
                continue
            w, h = face(b, f)
            assert len(lines) == h and all(len(ln) == w for ln in lines), f'絵の大きさ違い {b.name}.{f}: {len(lines[0])}x{len(lines)} != {w}x{h}'


# ---- 部品 ----

def body():
    b = [
        # 頭胸: 前を高く（-Z へ伸びる板を X の - で前上がり）
        hexup(Box('thorax', 'body', [-5.2, 3.4, -6.8], [5.2, 8.6, 0.6], 'bs', rot=[-6, 0, 0], pivot=[0, 6, 0.6])),
        hexup(Box('thorax_cap', 'body', [-4.4, 8.4, -6.2], [4.4, 9.6, 0.0], 'bt', rot=[-6, 0, 0], pivot=[0, 6, 0.6]), off=2.0),
        # 腹の下（錆の赤。板の継ぎ目から見える）
        Box('belly', 'body', [-4.2, 2.4, -6.0], [4.2, 4.6, 10.2], 'rs'),
    ]
    # 腹の板: 後ろへ段で下がる瓦
    for i, (z0, hw, top) in enumerate(((-0.4, 5.0, 8.4), (3.0, 4.6, 7.6), (6.4, 4.0, 6.8))):
        pl = hexup(Box(f'plate{i}', 'body', [-hw, 3.0, z0], [hw, top, z0 + 4.2], 'bs', rot=[5, 0, 0], pivot=[0, top, z0]), off=i * 1.7)
        for f in ('east', 'west', 'south'):
            w, h = face(pl, f)
            pl.art[f] = (['.' * w] * (h - 2) + ['R' * w, 'r' * w], P, '')
        b.append(pl)
        b.append(Box(f'plate{i}_lip', 'body', [-hw + 0.6, top - 0.4, z0 - 0.2], [hw - 0.6, top + 0.6, z0 + 3.0], 'bt', rot=[5, 0, 0], pivot=[0, top, z0]))
    return b


FACE_N = [  # 13 x 8（頭の前）: 眉の明るい線・小さな目 2 対・口の暗い溝
    'HHHHHHHHHHHHH',
    'h...........h',
    '.ee.......ee.',
    '.eE.......Ee.',
    '...ee...ee...',
    '...eE...Ee...',
    '.....kkk.....',
    '....kk.kk....',
]


def head():
    b = [
        Box('face', 'head', [-3.2, 3.6, -9.2], [3.2, 7.4, -5.6], 'bs', art={'north': (FACE_N, P, '')}),
        hexup(Box('brow', 'head', [-3.4, 7.2, -9.8], [3.4, 8.4, -5.4], 'bt')),
        Box('eye_mound', 'head', [-1.4, 8.2, -8.2], [1.4, 9.2, -6.2], 'bs',
            art={'north': (['eE..Ee', 'ee..ee'], P, ''), 'up': (['ssssss', 'ssssss', 'eE..Ee', 'ee..ee'], P, '')}),
    ]
    for sx in (1, -1):
        b.append(Box(f'mand{"l" if sx > 0 else "r"}', 'head', [sx * 0.4, 3.4, -10.6], [sx * 1.9, 5.4, -8.8], 'bn',
                     art={'north': (['wwW', 'wWW', 'WW.', 'W..'] if sx < 0 else ['Www', 'WWw', '.WW', '..W'], P, '')}))
    return b


def claw(sx):
    bone = 'claw_l' if sx > 0 else 'claw_r'
    t = 'l' if sx > 0 else 'r'
    X = lambda v: v * sx  # noqa: E731
    def bx(nm, x0, y0, z0, x1, y1, z1, mat, ry=0, piv=None, **kw):
        xa, xb = sorted((X(x0), X(x1)))
        return Box(f'{nm}_{t}', bone, [xa, y0, z0], [xb, y1, z1], mat, rot=None if not ry else [0, ry * sx, 0],
                   pivot=None if piv is None else [X(piv[0]), piv[1], piv[2]], **kw)
    # 構え（骨が Y に 30 度）で掌の内の前の角が x≈0.8、指先の重なりは 1 以内になる寸法（12/02 計算で確かめた）
    hand = bx('hand', 4.6, 3.6, -12.6, 9.8, 9.8, -7.8, 'bt')
    hexup(hand, faces=('up', 'east' if sx > 0 else 'west', 'north'), off=1.0 if sx > 0 else 3.0)
    # 内の面: 平らな盾の裏（錆の縁）
    w, h = face(hand, 'west' if sx > 0 else 'east')
    hand.art['west' if sx > 0 else 'east'] = (['r' * w] + ['.' * w] * (h - 2) + ['r' * w], P, '')
    fo = bx('fo', 7.4, 3.8, -16.8, 9.8, 8.4, -12.2, 'bt', ry=24, piv=(8.6, 6.2, -12.4))
    fi = bx('fi', 5.2, 5.6, -15.6, 7.2, 9.6, -12.2, 'bt', ry=-20, piv=(6.2, 7.6, -12.4))
    # 指の向き合う面に灰白の歯の列（左右とも）
    for fg, fc in ((fo, 'west' if sx > 0 else 'east'), (fi, 'east' if sx > 0 else 'west')):
        w, h = face(fg, fc)
        fg.art[fc] = (['.' * w] * (h // 2 - 1) + ['w' * w] * 2 +
                      ['W' * w] + ['.' * w] * (h - h // 2 - 2), P, '')
    return [
        # 腕は回さず段で上げる（付け根 → 掌）
        bx('arm1', 3.4, 4.4, -8.4, 6.0, 7.0, -4.2, 'bs'),
        bx('arm1j', 3.8, 4.8, -8.8, 6.4, 7.6, -7.6, 'rs'),
        hand,
        # 外の指（動かない・太い）と内の指（動く・高い）。間に切れ込み。先は大きな灰白の爪で、互いに先を向け合う
        fo,
        bx('fot', 7.6, 4.2, -18.6, 9.6, 8.0, -16.4, 'bn', ry=14, piv=(8.6, 6.2, -12.4)),
        fi,
        bx('fit', 5.4, 6.0, -17.2, 7.0, 9.2, -15.2, 'bn', ry=-20, piv=(6.2, 7.6, -12.4)),
    ]


LEGS = (  # 骨, 付け根 z, 膝 (x, y, dz), 足 (x, dz)
    ('1', -2.6, (7.2, 8.6, -2.0), (9.0, -4.4)),
    ('2', 0.4, (7.8, 9.2, 0.0), (9.6, 0.6)),
    ('3', 3.4, (7.0, 8.2, 2.2), (8.8, 5.0)),
)


def ext(a, b, d=0.5):
    """a→b の先を d だけ伸ばす（次の節に沈める）"""
    v = [b[i] - a[i] for i in range(3)]
    ln = math.sqrt(sum(x * x for x in v))
    return tuple(b[i] + v[i] / ln * d for i in range(3))


def legs():
    b = []
    for sx, t in ((1, 'l'), (-1, 'r')):
        for n, z, (kx, ky, kdz), (fx, fdz) in LEGS:
            bone = f'leg_{t}{n}'
            a, k = (sx * 3.6, 5.0, z), (sx * kx, ky, z + kdz)
            f = (sx * fx, 1.4, z + fdz)
            tip = (sx * (fx + 0.6), -0.2, z + fdz * 1.15)
            b += [seg(f'{bone}_fe', bone, a, ext(a, k), 1.8, 1.8, 'bs'),
                  seg(f'{bone}_ti', bone, k, ext(k, f), 1.5, 1.5, 'bt'),
                  seg(f'{bone}_ta', bone, f, tip, 1.1, 1.1, 'bn')]
    return b


TAIL = ((0, 6.6, 7.4), (0, 9.2, 11.4), (0, 12.8, 13.0), (0, 16.2, 12.0), (0, 17.6, 9.0))
TW = (4.0, 3.5, 3.1, 2.8)


def tail():
    b = []
    for i in range(4):
        a, c = TAIL[i], TAIL[i + 1]
        # 次の節に少し沈める（継ぎ目を見せない）
        dy, dz = c[1] - a[1], c[2] - a[2]
        ln = math.hypot(dy, dz)
        c2 = (0, c[1] + dy / ln * 0.8, c[2] + dz / ln * 0.8)
        s = rodx(f'tail{i}', 'tail', a, c2, TW[i], TW[i], 'bs')
        hexup(s, faces=('up',), off=i)
        b.append(s)
        # 節の間の錆の輪
        b.append(rodx(f'tail{i}j', 'tail', c, (0, c[1] + dy / ln * 0.6, c[2] + dz / ln * 0.6), TW[i] - 0.4, TW[i] - 0.4, 'rs'))
    # 毒の袋（錆の赤、上に黒石の板）と熾の針（光る）
    b.append(rodx('vesicle', 'sting', (0, 17.8, 9.8), (0, 15.6, 5.4), 4.0, 3.6, 'rs'))
    b.append(rodx('vesicle_cap', 'sting', (0, 18.6, 9.4), (0, 16.8, 6.4), 1.2, 2.2, 'bt'))
    # 突き（尾が X に 35 度）で針の先が背の板に刺さらない高さ
    b.append(rodx('needle', 'sting', (0, 16.0, 6.4), (0, 13.4, 4.0), 1.6, 1.4, 'em'))
    b.append(rodx('needle_tip', 'sting', (0, 13.8, 4.4), (0, 12.2, 3.6), 0.9, 0.9, 'em'))
    return b


def model():
    b = body() + head() + claw(1) + claw(-1) + legs() + tail()
    check(b)
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'basalt_scorpion_F.geo.json', out / 'basalt_scorpion_F.png', PPU,
              'geometry.basalt_scorpion_lowpoly', glow_png=out / 'basalt_scorpion_glow.png')
    print(r)
