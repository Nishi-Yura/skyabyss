# -*- coding: utf-8 -*-
"""骨の砲手（bone_mortar）の箱の模型（12/02、手順 1 のラフ。組 whale02）。
  python -I tools/models/mob/bone_mortar_final.py <出力フォルダ>
岩鯨の背の奥から骨の塊を落とす砲台（案 A「臼砲の籠」。BoneMortar.java・doc 02 の 5.1）。前は -Z、左は +X。骨は今の geo のまま。
形: 岩の板の台に、鯨の肋を左右から組んだ籠。籠は短い骨の脚 4 本で踏ん張る（歩くと揺れる）。籠の真ん中の二股の受けに太い骨の砲身が
前上へ斜めに乗る（腱の縛り 3 か所、口は開いた輪）。前に縦の骨の板を並べた盾（上は不揃い、腱で横に縛る）。
右（-X）の盾の陰から砲手の小さな頭骨が覗く（腱の鉢巻き）。左（+X）に骨の塊を積んだ籠（右の頭骨と釣り合う非対称）。
色: 生成りの骨 / 岩鯨の石の灰（台）/ 腱の焦げ茶 / 光る所は砲口の中の装薬の橙。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror_lr, build, rod_up, rod_fwd  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/bone_mortar_lowpoly.geo.json'

MATS = {
    'bn': {'ramp': ['#4f4d47', '#66635a', '#7e7a6e', '#979283', '#afaa98', '#c5c0ac', '#d8d4c1', '#e9e6d6'], 'pat': 'plain', 'noise': 0.3, 'grad': 1.3},
    'sl': {'ramp': ['#1f2226', '#282c31', '#32373d', '#3d434a', '#495058', '#555d66', '#626b75', '#707a85'], 'pat': 'plain', 'noise': 0.3},
    'sn': {'ramp': ['#1e120d', '#2a1912', '#372117', '#442a1c', '#523322', '#603d28', '#6e472f', '#7c5236'], 'pat': 'plain', 'noise': 0.3},
    'dk': {'ramp': ['#121110', '#181715', '#1e1d1a', '#252320', '#2c2a26', '#34312c', '#3c3933', '#45413a'], 'pat': 'plain', 'noise': 0.3},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#121110', 'K': '#2c2a26', 'b': '#979283', 'B': '#c5c0ac', 'w': '#e9e6d6', 'W': '#d8d4c1', 'd': '#66635a',
    's': '#372117', 'S': '#603d28', 'l': '#32373d', 'L': '#626b75',
    'o': '#c4501a', 'O': '#f08a2a', 'y': '#ffd27a',
}
GLOW = 'oOy'


def A(lines):
    return (lines, P, GLOW)


def dbl(lines):
    out = []
    for ln in lines:
        r = ''.join(c * 2 for c in ln)
        out += [r, r]
    return out


# 砲口（12 x 12）: 骨の輪の縁と、奥の装薬の橙（真ん中ほど明るい）
MUZZLE = [
    '..wwwwwwww..',
    '.wBBBBBBBBw.',
    'wBbkkkkkkbBd',
    'wBkkoooookBd',
    'wBkoOOOOokBd',
    'wBkoOyyOokBd',
    'wBkoOyyOokBd',
    'wBkoOOOOokBd',
    'wBkkoooookBd',
    'wBbkkkkkkbBd',
    '.dBBBBBBBBd.',
    '..dddddddd..',
]
BALL = ['.BBwB.', 'BbbbBw', 'bbdbbB', 'bbbbbb', 'dbbbdb', '.dddd.']


def base():
    b = [
        # 岩の板の台（前が少し反る）
        Box('slab', 'body', [-7.0, 1.6, -8.0], [7.0, 3.0, 7.0], 'sl',
            art={'north': A(['L' * 28, 'l' * 28])}),
        Box('slab_lip', 'body', [-6.2, 2.2, -9.0], [6.2, 3.4, -7.8], 'sl', rot=[-14, 0, 0], pivot=[0, 2.6, -8.0]),
        # 籠の床の骨の板（台の上）
        Box('floor', 'body', [-6.0, 3.0, -6.8], [6.0, 3.6, 6.0], 'bn',
            art={'up': A(dbl(['bdbbdbbdbbdb'] * 13)[:26])}),
        # 二股の受け（砲身の耳を挟む）と横の軸
        Box('fork_l', 'body', [3.0, 3.4, -2.2], [4.4, 8.6, 1.2], 'bn', art={'east': A(dbl(['wBw', 'bbb', 'bbb', 'bbb', 'bbb']))}),
        Box('fork_lash_l', 'body', [2.8, 4.4, -2.4], [4.6, 5.4, 1.4], 'sn'),
        Box('axle', 'body', [-4.6, 6.4, -1.2], [4.6, 7.6, 0.2], 'dk'),
        # 後ろの重し（石の塊を腱で縛る）
        Box('weight', 'body', [-3.4, 3.4, 3.6], [3.4, 6.6, 7.2], 'sl'),
        Box('weight_band', 'body', [-3.6, 4.6, 3.4], [3.6, 5.4, 7.4], 'sn'),
    ]
    # 籠の肋（左右から内へ反って立つ。前・中・後ろの 3 本。左右で高さを少し変えない＝対）
    for i, (z, top) in enumerate(((-5.6, 9.8), (-1.0, 11.2), (3.6, 10.4))):
        b.append(rod_up(f'rib{i}a_l', 'body', (6.4, 3.0, z), (7.4, 7.4, z + 0.4), 1.6, 1.4, 'bn', ext1=0.4))
        b.append(rod_up(f'rib{i}b_l', 'body', (7.3, 7.0, z + 0.4), (5.0, top, z + 0.6), 1.4, 1.3, 'bn', ext0=0.4))
    # 籠を巡る腱の帯（肋の真ん中を横に結ぶ）
    b.append(Box('cage_band_l', 'body', [6.6, 6.0, -6.4], [7.6, 6.8, 4.4], 'sn'))
    # 骨の脚（台の角から斜め外へ踏ん張る。前脚は前へ、後ろ脚は後ろへ）
    for nm, a, k, f in (('legf', (5.0, 2.0, -5.4), (8.2, 1.8, -8.0), (9.2, 0.0, -9.4)),
                        ('legh', (5.0, 2.0, 4.6), (8.4, 1.8, 7.0), (9.6, 0.0, 8.6))):
        b.append(rod_fwd(f'{nm}_u_l', 'body', a, k, 1.8, 1.8, 'bn', ext1=0.6))
        b.append(rod_up(f'{nm}_l_l', 'body', f, k, 1.6, 1.6, 'bn', ext1=0.5))
        b.append(Box(f'{nm}_toe_l', 'body', [f[0] - 1.2, 0.0, f[2] - 1.2], [f[0] + 1.2, 0.8, f[2] + 1.2], 'bn',
                     art={'north': A(['wWwW', 'BBBB']), 'up': A(['wwww', 'wBBw', 'wBBw', 'wwww'])}))
    return b


def ammo():
    """左（+X）の骨の塊の籠: 塊 3 つと、腱で編んだ低い籠"""
    b = [
        Box('basket', 'body', [7.0, 0.0, -3.6], [12.4, 2.8, 3.8], 'sn',
            art={f: A(['SSSSSSSSSSSSSSSS', 'sssKsssssKsssssK', 'SSSSSSSSSSSSSSSS', 'sssKsssssKsssssK', 'ssssssssssssssss'])
                 for f in ('north', 'south', 'east', 'west')}),
        Box('basket_post', 'body', [6.4, 0.0, -1.0], [7.6, 4.0, 1.0], 'bn'),
    ]
    for i, (x, y, z, s) in enumerate(((10.8, 2.0, -1.8, 3.0), (8.8, 2.0, 1.4, 2.8), (10.2, 4.4, 0.6, 2.6))):
        # 12/02 Blockbench: 下の塊と上の塊を回して、積んだ山に見せる
        rp = {0: ([0, -15, 0], [10.8, 3.5, -1.8]), 2: ([0, 22.5, 10], [10.2, 5.7, 0.6])}.get(i, (None, None))
        b.append(Box(f'ball{i}', 'body', [x - s / 2, y, z - s / 2], [x + s / 2, y + s, z + s / 2], 'bn', rot=rp[0], pivot=rp[1],
                     art={f: A(BALL) for f in ('north', 'south', 'east', 'west', 'up')}))
    return b


def shield():
    """前の盾: 縦の骨の板を 5 枚（上は不揃い）、腱の横の縛り 2 本、真ん中に覗き穴"""
    b = []
    for i, (x0, x1, top, tilt) in enumerate(((-6.9, -4.3, 9.4, 4), (-4.3, -1.5, 11.2, 0), (-1.5, 1.5, 10.2, 0),
                                              (1.5, 4.3, 11.0, 0), (4.3, 6.9, 8.8, -5))):
        b.append(Box(f'plank{i}', 'shield', [x0, 0.4, -10.6], [x1, top, -9.0], 'bn', rot=[0, 0, tilt] if tilt else None,
                     pivot=[(x0 + x1) / 2, 0.4, -9.8],
                     art={'north': A(dbl(['wwwww', 'BbbbB', 'bbbbb', 'bbbbb', 'bdbbb', 'bbbbb', 'bbbdb', 'bbbbb', 'bbbbb',
                                          'bbbbb', 'dbbbd'])),
                          'south': A(dbl(['wwwww'] + ['bbbbb'] * 10))}))
        # 板の頭（尖った骨の端）
        b.append(Box(f'plank_tip{i}', 'shield', [x0 + 0.5, top - 0.2, -10.4], [x1 - 0.5, top + 1.0, -9.2], 'bn',
                     rot=[0, 0, tilt] if tilt else None, pivot=[(x0 + x1) / 2, 0.4, -9.8]))
    b += [
        # 砲手の骨の手（盾の縁に指を掛ける。12/02 Blockbench: 目に見えたので指の縦線に）
        Box('g_hand_a', 'shield', [-6.6, 8.4, -11.0], [-4.6, 10.0, -8.6], 'bn', art={'north': A(['BdBd', 'BdBd', 'bbbb'])}),
        Box('g_hand_b', 'shield', [-0.9, 9.2, -11.0], [1.1, 10.8, -8.6], 'bn', art={'north': A(['BdBd', 'BdBd', 'bbbb'])}),
        Box('sh_lash_t', 'shield', [-7.1, 6.4, -10.9], [7.1, 7.4, -8.7], 'sn'),
        Box('sh_lash_b', 'shield', [-7.1, 2.0, -10.9], [7.1, 3.0, -8.7], 'sn'),
        Box('sh_brace_l', 'shield', [5.4, 2.4, -9.2], [6.4, 3.4, -6.4], 'bn'),
        Box('sh_brace_r', 'shield', [-6.4, 2.4, -9.2], [-5.4, 3.4, -6.4], 'bn'),
    ]
    return b


def cannon():
    """砲身: 二股の軸（支点 0, 7, -0.5）から前上へ。尾は籠の中へ沈める。太い元・細い先・開いた口の輪"""
    br, mz = (0, 6.4, 2.6), (0, 19.6, -12.0)
    bre = rod_fwd('breech', 'cannon', (0, 11.6, -3.0), br, 5.6, 5.6, 'bn')
    bar = rod_fwd('barrel', 'cannon', (0, 18.0, -10.2), (0, 11.0, -2.4), 4.6, 4.6, 'bn')
    # 椎骨を重ねた砲身: 長さ（Z）に沿って暗い継ぎ目と明るい縁を繰り返す（横の面は列、上下の面は行）
    ring = 'bbbbbbBdk'
    for x in (bre, bar):
        w2, n2 = int(round(x.size()[0] * 2)), int(round(x.size()[2] * 2))
        x.tiles = [(('east', 'west'), [ring] * 12, P, '', 0)]
        x.art = {f: A([ring[i % len(ring)] * w2 for i in range(n2)]) for f in ('up', 'down')}
    return [
        bre, bar,
        rod_fwd('muzzle', 'cannon', mz, (0, 17.6, -9.8), 6.6, 6.6, 'bn',
                # 12/02 Blockbench: 砲口の上の縁に煤
                art={'north': A(MUZZLE), 'up': A(['.............', '...KK.KK.K...', '....K..K.....', '.....K.......'])}),
        rod_fwd('band1', 'cannon', (0, 10.4, -1.9), (0, 9.2, -0.6), 6.0, 6.0, 'sn'),
        rod_fwd('band2', 'cannon', (0, 14.4, -6.1), (0, 13.4, -5.0), 5.0, 5.0, 'sn'),
        Box('trunnion', 'cannon', [-3.2, 6.2, -1.6], [3.2, 8.2, 0.6], 'bn'),
        # 照準の骨の棘（砲身の上、前後の 2 本）
        rod_up('sight', 'cannon', (0, 14.2, -5.0), (0, 16.6, -4.2), 0.8, 0.8, 'bn', ext0=0.6),
    ]


def gunner():
    """砲手の頭骨（支点 -3.5, 7.2, -1.5）: 盾の陰から覗く。腱の鉢巻き・暗い目・白い歯"""
    return [
        Box('g_neck', 'head', [-4.2, 3.6, -3.6], [-2.8, 10.4, -2.0], 'bn'),
        Box('g_skull', 'head', [-6.0, 10.0, -7.2], [-1.6, 14.2, -2.8], 'bn',
            art={'north': A(['BBBBBBBB', 'BbbbbbbB', 'bkkbbkkb', 'bkKbbKkb', 'bkkbbkkb', 'bbbkkbbb', 'bbbbbbbb', 'dddddddd'])}),
        Box('g_band', 'head', [-6.2, 12.6, -7.4], [-1.4, 13.5, -2.6], 'sn'),
        Box('g_band_tail', 'head', [-2.0, 11.0, -3.0], [-1.2, 13.0, -1.6], 'sn', rot=[-20, 0, 0], pivot=[-1.6, 13.0, -3.0]),
        Box('g_jaw', 'head', [-5.6, 9.2, -7.0], [-2.0, 10.2, -3.6], 'bn', art={'north': A(['wkwkwkw', 'bbbbbbb'])}),
    ]


def model():
    b = base()
    by = {x.name: x for x in b}
    for x in list(b):
        if x.name.endswith('_l') and x.name not in ('fork_l',):
            b.append(mirror_lr(x, x.name[:-2] + '_r', x.bone))
    b.append(mirror_lr(by['fork_l'], 'fork_r', 'body'))
    return b + ammo() + shield() + cannon() + gunner()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'bone_mortar_F.geo.json', out / 'bone_mortar_F.png', 2,
              'geometry.bone_mortar_lowpoly', glow_png=out / 'bone_mortar_glow.png')
    print(r)
