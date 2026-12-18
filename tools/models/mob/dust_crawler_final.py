# -*- coding: utf-8 -*-
"""砂這い（dust_crawler）の箱の模型のラフ（12/02、手順 1）。
  python -I tools/models/mob/dust_crawler_final.py <出力フォルダ>
新月の谷の敵（doc 46 の 4.3「甲殻の掘り手」）。月の砂に潜って甲羅だけ出して進み、足もとから跳び出して噛む。前は -Z、左は -X。
形: 兜蟹のような平たく広い玄武岩の甲羅（前は体より広い半月の頭の盾・後ろは節の腹）・頭の盾の左右から前へ突き出た
平たい鋤の大鋏（砂をかく。脚の 1 対目 leg_l1/r1）・甲の下に隠れた短い 2 対の脚・後ろへ長く伸びる剣の尾（tail）・頭の下の牙のあご（jaw）。
遠目の影は「低い平たい半月 + 前の 2 本の鋏 + 後ろの剣」。崖這い（丸い殻に岩）・砂潜り（鋤の頭の魚）と分ける。
色: 甲羅は黒に近い玄武岩（縁に月の砂の明るい線、上に砂の吹きだまりの帯）/ 鋏の刃・牙は骨の白 / 腹は暗い灰。
光る所: 甲羅の背の板の継ぎ目だけ（新月の暗がりで星明かりのように淡い青白。潜って甲羅だけ出たときに見える）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box as L, mirror_lr as mirror, build, seg, rod_up, rod_fwd, darken  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/dust_crawler_lowpoly.geo.json'

MATS = {
    'sh': {'ramp': ['#0c0d12', '#121419', '#181b22', '#1f232c', '#272c37', '#303643', '#3a4150', '#454d5e'], 'noise': 0.3},
    'sd': {'ramp': ['#4a4841', '#5b5850', '#6c6960', '#7e7a70', '#908c81', '#a29e92', '#b4b0a4', '#c6c2b6'], 'noise': 0.3},
    'bn': {'ramp': ['#8a8780', '#9c9991', '#adaaa2', '#bebbb3', '#cdcac2', '#dad8d0', '#e6e4dd', '#f2f0ea'], 'noise': 0.2},
    'dk': {'ramp': ['#05060a', '#08090e', '#0c0e13', '#101218', '#14171e', '#191c24', '#1e222b', '#232832'], 'noise': 0.2},
    'mo': {'ramp': ['#1e0f18', '#28131f', '#321827', '#3c1d2f', '#462337', '#50293f', '#5a2f47', '#64364f'], 'noise': 0.2},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#05060a', 'd': '#181b22', 'D': '#0c0d12', 's': '#303643', 'S': '#5d6577',
    'y': '#908c81', 'Y': '#c6c2b6', 'w': '#f2f0ea', 'W': '#bebbb3',
    'g': '#a9c4ff', 'G': '#eef4ff', 'm': '#3c1d2f',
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


# 甲羅の上（13 x 8.5 単位 → 26 x 17 画素）: 真ん中の竜骨の左右に光る継ぎ目の溝（前後に走る 2 本 + 横の節 3 本）、外は砂の帯
CARA_UP = [
    'YyyyyyyyyyyyyyyyyyyyyyyyyY',
    'y..gd................dg..y',
    'y..gd................dg..y',
    'y..gd................dg..y',
    'y..gd................dg..y',
    'yddgddddddddddddddddddgddy',
    'y..gd................dg..y',
    'y..gd................dg..y',
    'y..gd................dg..y',
    'y..gd................dg..y',
    'y..gd................dg..y',
    'yddgddddddddddddddddddgddy',
    'y..gd................dg..y',
    'y..gd................dg..y',
    'y..gd................dg..y',
    'y..gd................dg..y',
    'YyyyyyyyyyyyyyyyyyyyyyyyyY',
]
# 甲羅の脇: 節の暗い溝と砂の縁
SIDE_BAND = ['YYYYYyYYYYYy', '.....d.....d', '.....d.....d', '...........d']
# 頭の盾の上（15 x 6 → 30 x 12 画素）: 半月の縁の明るい線と、複眼の間の溝
HEAD_UP = [
    'YYYYYYYYYYYYYYYYYYYYYYYYYYYYYY',
    'Yyyyyyyyyyyyyyyyyyyyyyyyyyyyyy',
    'y............................y',
    'y.......d....d..d....d.......y',
    'y........d...d..d...d........y',
    'y.........d..d..d..d.........y',
    'y..........d.d..d.d..........y',
    'y............dddd............y',
    'y............................y',
    'y..yY....................Yy..y',
    'y............................y',
    'dddddddddddddddddddddddddddddd',
]
FANGS = ['w.w.w.w.w', 'wWwWwWwWw']


def carapace():
    b = [
        tl(L('cara', 'body', [-6.5, 1.0, -4.0], [6.5, 4.2, 4.6], 'sh', rot=[-6, 0, 0], pivot=[0, 1.0, 4.6], art={'up': (CARA_UP, P, 'gG')}),
           (('east', 'west', 'south'), SIDE_BAND, P, '', 0)),
        # 背の竜骨（低い峰）
        # 甲の 2 段目（丸み）と背の竜骨（低い峰）
        L('cara_top', 'body', [-4.6, 4.2, -3.6], [4.6, 5.0, 4.2], 'sh', rot=[-6, 0, 0], pivot=[0, 1.0, 4.6], art={'up': (dbl(['y.d.....d.y'[:9]] * 7), P, '')}),
        L('keel', 'body', [-1.6, 5.0, -3.4], [1.6, 6.0, 4.0], 'sh', rot=[-6, 0, 0], pivot=[0, 1.0, 4.6], art={'up': (dbl(['SsS'] * 8), P, '')}),
        L('belly', 'body', [-5.0, 0.4, -3.6], [5.0, 1.0, 4.2], 'dk'),
    ]
    # 脇の張り出し: 甲の縁から外へ下りる板（上が砂の縁）。左右の対
    flare = seg('flare_l', 'body', (-6.2, 3.8, 0.3), (-9.0, 1.4, 0.3), 1.0, 8.2, 'sh')
    flare.tiles = [(('up',), ['Y' + '.' * 10 + 'Y'], P, '', 0)]
    b += [flare, mirror(flare, 'flare_r')]
    return b


def head():
    bone = 'head'
    b = [
        # 半月の頭の盾: 体より広い平たい板。前の角は斜めの板で丸める
        L('shield', bone, [-7.5, 1.2, -10.0], [7.5, 4.0, -4.0], 'sh', rot=[-8, 0, 0], pivot=[0, 1.2, -4.0], art={'up': (HEAD_UP, P, 'gG')},
          ),
        # 下あご（動かない）: 前の縁に白い下の牙、上は口の中の暗い赤
        L('mandible', bone, [-3.0, 0.4, -11.2], [3.0, 1.6, -9.6], 'sh', art={'up': (['m' * 12] * 3, P, '')}),
        L('fangs_lo', bone, [-2.8, 1.4, -11.4], [2.8, 2.6, -11.4], 'cl', rim=False,
          art={'north': (FANGS[::-1][::-1], P, ''), 'south': (FANGS, P, '')}),
        L('dome', bone, [-4.4, 4.0, -9.2], [4.4, 5.2, -4.2], 'sh', rot=[-8, 0, 0], pivot=[0, 1.2, -4.0]),
        L('dome2', bone, [-2.2, 5.2, -8.4], [2.2, 5.8, -4.4], 'sh', rot=[-8, 0, 0], pivot=[0, 1.2, -4.0]),
        # 複眼: 盾の上の小さな黒い瘤（左右）
        L('eye_l', bone, [-4.4, 4.0, -8.2], [-2.6, 5.4, -6.4], 'dk', rot=[-8, 0, 0], pivot=[0, 1.2, -4.0],
          art={'north': (['....', '.YY.', '.Yk.', '....'], P, ''), 'west': (['....', '.YY.', '.Yk.', '....'], P, ''),
               'south': (['....', '.YY.', '.kY.', '....'], P, ''), 'east': (['....', '.YY.', '.kY.', '....'], P, '')}),
    ]
    for nm, sgn in (('corner_l', -1), ):
        c = L(nm, bone, [sgn * 8.6, 1.4, -10.4], [sgn * 5.6, 3.6, -7.0], 'sh', rot=[0, 35, 0], pivot=[sgn * 7.0, 2.5, -8.6])
        b += [c, mirror(c, 'corner_r')]
    b.append(mirror(b[3], 'eye_r'))
    return b


def jaw():
    """骨 jaw は上あご（技で上へ開く。アニメの x -35）: 盾の前の縁の板と、下へ向く白い上の牙。下は口の中の暗い赤"""
    bone = 'jaw'
    return [
        L('upper_lip', bone, [-5.5, 1.6, -11.8], [5.5, 3.6, -9.6], 'sh', rot=[-8, 0, 0], pivot=[0, 1.2, -4.0],
          art={'north': (dbl(['YYYYYYYYYYY', 'yyyyyyyyyyy']), P, ''), 'down': (['m' * 22] * 4, P, '')}),
        L('fangs_up', bone, [-3.0, 0.6, -12.0], [3.0, 1.8, -12.0], 'cl', rim=False,
          art={'north': (FANGS[::-1], P, ''), 'south': (FANGS[::-1], P, '')}),
    ]


def claws():
    bone = 'leg_l1'
    b = [
        # 腕: 頭の盾の下の脇から前へ 2 節
        rod_fwd('c_arm_u_l', bone, (-4.8, 2.0, -2.6), (-7.8, 2.6, -5.6), 1.8, 1.8, 'sh', ext1=0.4),
        rod_fwd('c_arm_f_l', bone, (-7.6, 2.6, -5.2), (-8.6, 2.4, -8.0), 2.0, 2.0, 'sh', ext1=0.6),
        # 鋤の掌: 平たく広い。上に砂の縁の線
        L('c_palm_l', bone, [-11.0, 0.6, -12.2], [-6.2, 4.0, -7.6], 'sh',
          art={'up': (dbl(['YYYYY', 'ysssy'[:5], 'ysssy', 'ysssy', 'yyyyy']), P, '')}),
        # 鋤の刃（下の動かない指）: 平たく前へ。縁は骨の白
        L('c_fix_l', bone, [-10.6, 0.6, -15.6], [-7.2, 1.8, -12.0], 'sh', art={'up': (dbl(['wwww', 'WssW', 'WssW', 'WssW']), P, '')}),
        L('c_fix_tip_l', bone, [-10.2, 0.6, -17.0], [-7.8, 1.6, -15.4], 'bn', rot=[0, 18, 0], pivot=[-9.0, 1.1, -15.6]),
        # 上の指: 内へ曲がる
        L('c_dact_l', bone, [-8.4, 2.2, -15.2], [-6.4, 3.8, -12.0], 'sh', rot=[0, -20, 0], pivot=[-7.4, 3.0, -12.0]),
        L('c_dact_tip_l', bone, [-7.0, 2.4, -16.6], [-5.4, 3.6, -14.8], 'bn', rot=[0, -40, 0], pivot=[-6.2, 3.0, -14.8]),
    ]
    out = []
    for x in b:
        out.append(x)
        out.append(mirror(x, x.name[:-2] + '_r', 'leg_r1'))
    return out


def legs():
    out = []
    # 2・3 対目: 甲の張り出しの下から外へ低く出る短い脚。節ごとに角度を変える
    for bone, tag, z0, fz, kx, ky, fx in (('leg_l2', 'b', 0.2, -0.8, -9.6, 3.0, -11.4), ('leg_l3', 'c', 2.8, 6.0, -9.0, 2.6, -10.2)):
        root = (-5.0, 1.6, z0)
        knee = (kx, ky, (z0 + fz) / 2)
        foot = (fx, 0.0, fz)
        up = rod_up(f'leg{tag}_u_l', bone, root, knee, 1.4, 1.5, 'sh', ext1=0.3)
        lo = rod_up(f'leg{tag}_l_l', bone, foot, (knee[0] + 0.3, knee[1] + 0.2, knee[2]), 1.1, 1.1, 'sd', ext1=0.3)
        for x in (up, lo):
            out.append(x)
            out.append(mirror(x, x.name[:-2] + '_r', bone.replace('_l', '_r')))
    return out


def tail():
    bone = 'tail'
    b = [
        # 節の腹（2 枚。後ろほど狭い）
        tl(L('abd_a', bone, [-4.6, 1.0, 4.2], [4.6, 3.6, 8.0], 'sh', art={'up': (dbl(['YyyyyyyyY', 'y..g.g..y', 'y..g.g..y']), P, 'gG')}),
           (('east', 'west'), SIDE_BAND, P, '', 0)),
        L('abd_b', bone, [-3.2, 1.2, 7.6], [3.2, 3.0, 10.8], 'sh', art={'up': (dbl(['YyyyyY', 'y.dd.y', 'yyyyyy']), P, 'gG')}),  # 12/02 Blockbench: 後ろから目に見える光の点をやめて溝に
        # 剣の尾: 後ろへ長く、先が少し上がる。背に棘の板の列、先は骨の白
        rod_fwd('telson', bone, (0, 2.2, 10.4), (0, 1.6, 15.4), 1.6, 1.4, 'sh', ext1=0.3),
        rod_fwd('telson_tip', bone, (0, 1.6, 15.0), (0, 2.4, 17.6), 1.0, 0.9, 'bn'),
        L('tail_spines', bone, [0, 2.6, 10.6], [0, 4.0, 15.2], 'cl', rim=False, rot=[6, 0, 0], pivot=[0, 2.6, 10.6],
          art={'east': (['Y...Y...Y...Y...', 'sY..sY..sY..sY..', 'ssssssssssssssss'], P, ''),
               'west': (['...Y...Y...Y...Y', '..Ys..Ys..Ys..Ys', 'ssssssssssssssss'], P, '')}),
    ]
    # 腹の脇の小さな棘（左右）
    sp = L('abd_spine_l', bone, [-6.0, 1.6, 5.0], [-4.4, 2.4, 7.0], 'sd', rot=[0, -32, 0], pivot=[-4.6, 2.0, 6.0])  # 12/02 Blockbench: 棘を後ろへ寝かせる
    b += [sp, mirror(sp, 'abd_spine_r')]
    return b


def model():
    return carapace() + head() + jaw() + claws() + legs() + tail()



def glow_marks(rows, pts, ch='g'):
    r = [list(x) for x in rows]
    for x, y in pts:
        if 0 <= y < len(r) and 0 <= x < len(r[y]):
            r[y][x] = ch
    return [''.join(x) for x in r]


def lift(bx, dx=0.0, dy=0.0, dz=0.0, rot=None):
    """部品を割って浮かせる: 箱と支点をずらし、回しを変える"""
    bx.frm = [bx.frm[0] + dx, bx.frm[1] + dy, bx.frm[2] + dz]
    bx.to = [bx.to[0] + dx, bx.to[1] + dy, bx.to[2] + dz]
    if bx.pivot:
        bx.pivot = [bx.pivot[0] + dx, bx.pivot[1] + dy, bx.pivot[2] + dz]
    if rot is not None:
        bx.rot = rot


def staged(stage=0):
    """stage 0〜2 = 形 1 元・2 歪み・3 崩れ（doc 36 §4.2。12/02 手順 2）。
    歪み: 暗く、頭の盾の溝の半分が光る割れ目に。崩れ: さらに暗く、溝が全部光り、剣の尾の先が割れて浮き、右の甲の張り出しが外へずれる"""
    b = model()
    if stage == 0:
        return b
    by = {x.name: x for x in b}
    rows = HEAD_UP
    pts = [(x, y) for y, ln in enumerate(rows) for x, c in enumerate(ln) if c == 'd' and y < 11]
    pts = [p for p in pts if p[0] < 15] if stage == 1 else pts
    by['shield'].art['up'] = (glow_marks(rows, pts), P, 'gG')
    if stage >= 2:
        lift(by['telson_tip'], dy=1.0, dz=1.4)
        lift(by['flare_r'], dx=1.2, dy=0.8)
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    P0 = dict(P)
    for st, sfx in ((0, ''), (1, '_s1'), (2, '_s2')):
        mats, pal = darken(MATS, P0, (1.0, 0.82, 0.66)[st], keep='gGwk')
        P.clear(); P.update(pal)
        r = build(staged(st), mats, BONES, out / f'dust_crawler{sfx}_F.geo.json', out / f'dust_crawler{sfx}_F.png', 2,
                  f'geometry.dust_crawler{sfx}_lowpoly', glow_png=out / f'dust_crawler{sfx}_glow.png')
        print(sfx or 'base', r)
