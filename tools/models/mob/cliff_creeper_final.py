# -*- coding: utf-8 -*-
"""崖這い（cliff_creeper）の箱の模型のラフ（12/02、手順 1）。
  python -I tools/models/mob/cliff_creeper_final.py <出力フォルダ>
上弦の崖の敵（doc 46 の 4.4「岩背負いの蟹」）。崖に張り付いて登り、背の岩を外して落とす。前は -Z、左は -X（骨 arm_l・leg_l が -X）。
形: 小さく丸い玄武岩の殻の上に、殻より大きな月の岩（骨 rock。技で外れて飛ぶ）・殻の左右から高い膝で張り出す 3 対の細い登りの脚・
前へ構えた 2 つの銀の鋏・柄の上の小さな目。遠目の影は「岩の塊の下に脚の傘」。
色: 殻は暗い青灰の玄武岩（縁に銀の線、上に上弦の三日月の紋）/ 岩は明るい灰褐の月の石 / 鋏と脚の先は銀・骨の白。
光る所: 背の岩の割れ目だけ（落ちる岩を遠目で知らせる淡い月の金）。表と裏・左右に同じ割れ目。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box as L, mirror_lr as mirror, build, rod_up, rod_fwd, darken  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/cliff_creeper_lowpoly.geo.json'

MATS = {
    'sh': {'ramp': ['#12151e', '#191d28', '#212633', '#2a303f', '#343b4c', '#3f4759', '#4b5467', '#586276'], 'noise': 0.3},
    'sv': {'ramp': ['#3a3f4c', '#4d5363', '#61687a', '#767e90', '#8c94a5', '#a3aab9', '#bcc2ce', '#d6dbe3'], 'noise': 0.25},
    'rk': {'ramp': ['#4a4540', '#5a544d', '#6b645b', '#7c7569', '#8e8679', '#a09889', '#b2aa9a', '#c4bdad'], 'pat': 'plain', 'noise': 0.3},
    'bn': {'ramp': ['#8a8a86', '#9c9c97', '#adada8', '#bebeb9', '#cdcdc8', '#dadad6', '#e6e6e2', '#f2f2ee'], 'noise': 0.2},
    'dk': {'ramp': ['#06070a', '#0a0c10', '#0f1117', '#14171e', '#1a1e26', '#20252e', '#272c36', '#2e343f'], 'noise': 0.2},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#06070a', 'd': '#191d28', 'D': '#12151e', 's': '#3f4759', 'S': '#8c94a5', 'v': '#bcc2ce', 'V': '#eef1f5',
    'r': '#6b645b', 'R': '#4a4540', 'q': '#2e2a26',
    'g': '#f4cf6a', 'G': '#fff3c4', 'w': '#f2f2ee', 'W': '#bebeb9',
}


def dbl(lines):
    """1 字 = 1 単位で描いた絵を 1 単位 = 2 画素へ広げる"""
    out = []
    for ln in lines:
        w = ''.join(c * 2 for c in ln)
        out += [w, w]
    return out


def tl(box, *tiles):
    box.tiles = list(tiles)
    return box


# 殻の脇（帯）: 銀の縁の下に暗い溝の列（殻の節）
SHELL_BAND = ['SSSSSSSSSSSS']  # 12/02 手順 2: 規則の点の列をやめ、銀の縁の線だけ
# 殻の上（9 x 8 単位 → 18 x 16 画素）: 上弦の三日月の紋（銀）と真ん中の溝
SHELL_UP = dbl([
    '.........',
    '...SSS...',
    '..S...v..',
    '.......v.',
    '.......v.',
    '..S...v..',
    '...SSS...',
    '.........',
])
# 岩の割れ目（光る）: 稲妻ではなく枝の割れ目。脇の面の大きさ 14 x 14 画素ほど
CRACK = [
    '....q.........',
    '....gq........',
    '.....g........',
    '.....gq.......',
    '......G.......',
    '......gq......',
    '.....gGg......',
    '....g..Gq.....',
    '...gq...g.....',
    '..g.....gq....',
    '.q.......g....',
    '.........gq...',
    '..........g...',
    '..........q...',
]
CRACK_B = [ln[::-1] for ln in CRACK]
# 鋏の上の面: 銀の縁と白い歯の列
CLAW_UP = ['vvvvvv', 'vSSSSv', 'vSssSv', 'vSssSv', 'vSSSSv', 'vvvvvv']


def shell():
    b = [
        # 丸い殻: 下の厚い段と、ひと回り小さい上の段（丸みを段で出す）
        tl(L('shell', 'body', [-5.5, 1.2, -4.6], [5.5, 5.4, 4.4], 'sh'), (('east', 'west', 'north', 'south'), SHELL_BAND, P, '', 0)),
        L('shell_top', 'body', [-4.4, 5.4, -3.8], [4.4, 6.8, 3.6], 'sh', art={'up': (SHELL_UP, P, '')}),
        # 縁の張り出し（銀の唇）: 殻の下を一周する
        L('shell_lip', 'body', [-6.2, 1.8, -5.2], [6.2, 2.8, 5.0], 'sv'),
        L('belly', 'body', [-4.6, 0.6, -3.8], [4.6, 1.2, 3.6], 'bn'),
        # 背の受け: 岩を抱える 2 本の銀の帯（殻の上から岩の下へ）
        L('strap_f', 'body', [-3.4, 6.8, -2.6], [3.4, 7.4, -1.6], 'sv'),
        L('strap_b', 'body', [-3.4, 6.8, 1.6], [3.4, 7.4, 2.6], 'sv'),
    ]
    return b


def head():
    bone = 'head'
    b = [
        # 顔の板: 殻の前に半分沈む。下に暗い口の溝と白い小さな歯
        L('face', bone, [-3.6, 1.4, -5.6], [3.6, 4.6, -4.2], 'sh',
          art={'north': (dbl(['SSSSSSS', 'sssssss', 'kwkkkwk']), P, '')}),  # 12/02 Blockbench: 市松の歯をやめ牙 2 本
        L('mouth', bone, [-2.4, 0.8, -5.4], [2.4, 1.6, -4.4], 'dk'),
    ]
    eye = [
        L('stalk_l', bone, [-2.6, 4.2, -5.6], [-1.6, 8.4, -4.6], 'sv', rot=[-12, 0, -8], pivot=[-2.1, 4.2, -5.1]),
        L('eye_l', bone, [-3.6, 8.0, -6.8], [-1.6, 10.0, -4.8], 'dk', rot=[-12, 0, -8], pivot=[-2.1, 4.2, -5.1],
          # 12/02 手順 2: 目は前と外の脇だけ（後ろに白い点の組を出さない）
          art={'north': (['....', '.VV.', '.Vk.', '....'], P, ''), 'west': (['....', '.VV.', '.Vk.', '....'], P, '')}),
    ]
    for x in eye:
        b.append(x)
        b.append(mirror(x, x.name.replace('_l', '_r')))
    return b


def rock():
    bone = 'rock'
    art_main = {'east': (CRACK, P, 'gG'), 'west': (CRACK_B, P, 'gG'),
                'north': (CRACK_B, P, 'gG'), 'south': (CRACK, P, 'gG')}
    return [
        # 背の岩: 殻より大きい塊。少し回した大きな箱と、上と脇の欠け（不揃いの岩）
        L('boulder', bone, [-4.8, 7.0, -4.0], [4.8, 14.0, 4.2], 'rk', rot=[0, 10, 4], pivot=[0, 7, 0], art=art_main),
        L('boulder_top', bone, [-3.6, 13.4, -2.8], [2.8, 16.2, 3.0], 'rk', rot=[6, -8, 10], pivot=[0, 14, 0]),
        L('boulder_side', bone, [3.6, 8.0, -2.6], [6.6, 12.0, 2.4], 'rk', rot=[0, 6, -14], pivot=[4, 10, 0]),
        L('boulder_side2', bone, [-6.4, 8.6, -1.6], [-3.6, 11.4, 3.0], 'rk', rot=[0, -10, 12], pivot=[-4, 10, 0]),
        L('boulder_cap', bone, [-1.4, 15.6, -1.6], [1.6, 17.2, 1.4], 'rk', rot=[0, 32, 10], pivot=[0, 16, 0]),  # 12/02 Blockbench: 頂の欠けをもっと傾ける
    ]


def claw():
    bone = 'arm_l'
    return [
        # 腕: 殻の前の脇から前へ上がる 2 節
        rod_fwd('arm_u_l', bone, (-3.8, 2.6, -3.6), (-6.4, 4.6, -6.6), 1.6, 1.6, 'sv', ext1=0.4),
        rod_fwd('arm_f_l', bone, (-6.2, 4.4, -6.2), (-6.6, 5.6, -8.6), 1.8, 1.8, 'sv', ext1=0.6),
        # 掌: 太い楔。上の面に銀の縁
        L('palm_l', bone, [-8.8, 4.0, -11.4], [-4.6, 7.6, -7.6], 'sv', art={'up': (dbl(CLAW_UP[:3] + CLAW_UP[-3:])[:6], P, '')}),
        # 指: 下の動かない指と、上の少し開いた指（先は骨の白）
        L('fix_l', bone, [-8.2, 4.0, -14.6], [-5.2, 5.2, -11.0], 'sv'),
        L('fix_tip_l', bone, [-7.8, 4.2, -16.0], [-5.6, 5.8, -14.4], 'bn', rot=[-18, 0, 0], pivot=[-6.7, 4.6, -14.6]),
        L('dact_l', bone, [-8.2, 6.2, -14.0], [-5.2, 7.4, -11.0], 'sv', rot=[14, 0, 0], pivot=[-6.7, 6.8, -11.0]),
        L('dact_tip_l', bone, [-7.8, 5.2, -15.4], [-5.6, 6.6, -13.8], 'bn', rot=[30, 0, 0], pivot=[-6.7, 6.2, -13.8]),
    ]


def legs():
    out = []
    # 左（-X）の 3 本。骨 leg_l にまとめて付く。前は前へ、後ろは後ろへ扇に開き、膝の高さも少しずつ変える
    spec = (('a', -2.8, -8.0, 8.8, -10.4, -8.6), ('b', 0.4, 1.4, 9.8, -12.4, -9.8), ('c', 3.2, 9.0, 8.2, -10.8, -8.8))
    for tag, z0, fz, ky, fx, kx in spec:
        root = (-5.0, 2.6, z0)
        knee = (kx, ky, z0 + (fz - z0) * 0.5)
        shin = (fx + 0.6, 2.4, z0 + (fz - z0) * 0.9)
        foot = (fx - 0.2, 0.0, fz)
        up = rod_up(f'leg{tag}_u_l', 'leg_l', root, knee, 1.4, 1.6, 'sh', ext0=0.4, ext1=0.4)
        up.tiles = [(('north', 'south', 'east', 'west'), ['S'], P, '', 0)]  # 膝の銀の縁
        lo = rod_up(f'leg{tag}_l_l', 'leg_l', shin, (knee[0] + 0.2, knee[1] + 0.3, knee[2]), 1.2, 1.3, 'sh', ext1=0.3)
        tip = rod_up(f'leg{tag}_t_l', 'leg_l', foot, (shin[0], shin[1] + 0.5, shin[2]), 0.9, 0.9, 'sv', ext1=0.3)
        for x in (up, lo, tip):
            out.append(x)
            out.append(mirror(x, x.name[:-2] + '_r', 'leg_r'))
    return out


def model():
    b = shell() + head() + rock() + legs()
    cl = claw()
    for x in cl:
        b.append(x)
        b.append(mirror(x, x.name[:-2] + '_r', 'arm_r'))
    return b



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
    歪み: 暗く、殻の上の三日月の紋に光る割れ目。崩れ: さらに暗く、割れ目が伸び、背の岩の頂の欠けが割れて浮き、
    左の脇の岩が外へずれ、右の鋏の上の指の先が欠ける"""
    b = model()
    if stage == 0:
        return b
    by = {x.name: x for x in b}
    crack = [(8, 5), (9, 6), (9, 7), (10, 8), (11, 9)]
    if stage >= 2:
        crack += [(7, 4), (6, 3), (11, 10), (12, 11), (12, 12), (13, 13), (10, 9), (5, 3)]
    by['shell_top'].art['up'] = (glow_marks(SHELL_UP, crack), P, 'gG')
    # 岩の頂の欠けにも割れ目（殻の上は岩に隠れるので、見える所にも）
    SMALL = ['....q.g.....', '.....g......', '....gG......', '...g..gq....', '..g....g....', '.q......g...']
    faces = ('north', 'south', 'east', 'west') if stage >= 2 else ('east', 'west')
    by['boulder_top'].art = {f: (SMALL if f in ('east', 'north') else [ln[::-1] for ln in SMALL], P, 'gG') for f in faces}
    if stage >= 2:
        for nm in ('boulder_side', 'boulder_side2'):
            by[nm].art = {f: (SMALL[:5], P, 'gG') for f in ('north', 'south', 'east', 'west')}
    if stage >= 2:
        lift(by['boulder_cap'], dy=2.2, dx=0.6, rot=[14, 38, 22])
        lift(by['boulder_side2'], dx=-1.4, dy=0.6, rot=[0, -18, 26])
        b = [x for x in b if x.name != 'dact_tip_r']
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    P0 = dict(P)
    for st, sfx in ((0, ''), (1, '_s1'), (2, '_s2')):
        mats, pal = darken(MATS, P0, (1.0, 0.82, 0.66)[st], keep='gGVk')
        P.clear(); P.update(pal)
        r = build(staged(st), mats, BONES, out / f'cliff_creeper{sfx}_F.geo.json', out / f'cliff_creeper{sfx}_F.png', 2,
                  f'geometry.cliff_creeper{sfx}_lowpoly', glow_png=out / f'cliff_creeper{sfx}_glow.png')
        print(sfx or 'base', r)
