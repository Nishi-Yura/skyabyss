# -*- coding: utf-8 -*-
"""潮招きの大蟹（tide_crab）の箱の模型（12/02、手順 1）。
  python -I tools/models/mob/tide_crab_final.py <出力フォルダ>
潮の浜の名のある強敵（doc 44 の 5）。横歩きで寄り、大ばさみを振り上げて叩きつけ、体を前へ傾けて泡を吹く。
前は -Z、左（leg_l*・claw_small）は +X。1 単位 = 1 画素。骨は今の geo のまま（大きいはさみは -X の claw_big、動く指は pincer）。
形: 招き蟹。四角く厚い青緑の甲（上に一段高い板・前の縁に棘）・甲より高い大ばさみ（掌が箱の塊、上の指が開く）・
細い小さなはさみ・甲の前から高く立つマッチ棒の目 2 本・左右 4 本ずつの脚（外へ上がって下へ折れる）。
瓦の殻の磯走り（低く赤い）・瓦の大蟹の潮招き（帆）と違い、影は「高い目と片方だけ大きな掌」。
色: 甲と脚は暗い青緑（縁の明るい線、甲の H の溝）/ 腹は生成り / 大ばさみは珊瑚の橙で指は骨の白 / 小さなはさみは青緑に白い先。
光る所は口の鰓蓋だけ（泡を吹く所。淡い水色）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, mirror_lr, rod_fwd, rod_up, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/tide_crab_lowpoly.geo.json'

MATS = {
    'sh': {'ramp': ['#14302f', '#1b3d3c', '#234a49', '#2c5857', '#356665', '#3f7473', '#4a8281', '#56908e'], 'pat': 'plain', 'noise': 0.5},
    'bl': {'ramp': ['#8a7c62', '#9b8d71', '#ac9e80', '#bcae90', '#cabd9f', '#d6caad', '#e1d6bb', '#ebe1c8'], 'pat': 'plain', 'noise': 0.3},
    'cr': {'ramp': ['#5a2414', '#6e2e19', '#83391e', '#984524', '#ac532b', '#bf6334', '#cf7640', '#dd8a50'], 'pat': 'plain', 'noise': 0.5},
    'bn': {'ramp': ['#6e6450', '#837861', '#988d74', '#aca288', '#bfb69c', '#d0c8b0', '#dfd8c3', '#ece7d5'], 'pat': 'plain', 'noise': 0.3},
    'dk': {'ramp': ['#0c1414', '#111b1b', '#162222', '#1b2a2a', '#213232', '#273a3a', '#2d4242', '#334a4a'], 'pat': 'plain', 'noise': 0.3},
    'gl': {'ramp': ['#3fa79a', '#57bfb0', '#70d2c2', '#8ae2d2', '#a3eee0', '#bbf6ea', '#d2fbf2', '#e8fffa'], 'pat': 'plain', 'noise': 0.3, 'glow': True},
}

P = {
    'k': '#0c1414', 'd': '#1b3d3c', 'D': '#14302f', 's': '#3f7473', 'S': '#6fa8a2', 'L': '#9fd0c8',
    'b': '#e1d6bb', 'w': '#ece7d5', 'W': '#bfb69c', 'y': '#cabd9f',
    'o': '#bf6334', 'O': '#dd8a50', 'r': '#83391e', 'R': '#5a2414', 'p': '#f0b07a',
    'e': '#bbf6ea', 'E': '#e8fffa', 'a': '#57bfb0', 'x': '#050808',
}


def carapace_up(w, h):
    """甲の上（w x h、上が前）: 縁の明るい線・H の溝・左右の斑"""
    rows = []
    cx = w // 2
    for y in range(h):
        r = []
        for x in range(w):
            c = '.'
            if y == 0 or x in (0, w - 1):
                c = 'S'
            elif x in (cx - 5, cx + 4) and 3 <= y <= h - 4:
                c = 'd'  # 縦の溝
            elif y == h // 2 and cx - 5 <= x <= cx + 4:
                c = 'd'  # 横の溝
            elif (x, y) in ((3, 3), (4, 3), (3, 4), (5, 13), (6, 13), (6, 14), (cx - 2, h - 3), (cx - 1, h - 3)):
                c = 'L'  # 斑（置いた位置。左右対称にするため下で写す）
            r.append(c)
        rows.append(r)
    # 左右対称に
    for r in rows:
        for x in range(w // 2):
            r[w - 1 - x] = r[x] if r[x] != 'd' else r[w - 1 - x]
    return [''.join(r) for r in rows]


def crab():
    b = [
        # 甲: 四角く厚い。前の眉の板・上の一段高い板・腹
        Box('shell', 'body', [-12.0, 12.0, -9.0], [12.0, 23.0, 10.0], 'sh',
            art={'up': (carapace_up(24, 19), P, '')}),
        Box('shell_top', 'body', [-9.0, 23.0, -6.0], [9.0, 25.0, 7.0], 'sh',
            art={'up': (['SSSSSSSSSSSSSSSSSS'] + ['S....L......L....S'] * 2 + ['S.dddd......dddd.S'] + ['S................S'] * 8 + ['SSSSSSSSSSSSSSSSSS'], P, '')}),
        Box('brow', 'body', [-13.0, 17.0, -11.0], [13.0, 24.0, -6.0], 'sh',
            art={'north': (['SSSSSSSSSSSSSSSSSSSSSSSSSS'] + ['s' * 26] * 4 + ['dsdsdsdsdsdsdsdsdsdsdsdsds', 'kkkkkkkkkkkkkkkkkkkkkkkkkk'], P, '')}),
        Box('belly', 'body', [-9.0, 9.0, -8.0], [9.0, 12.0, 9.0], 'bl'),
        Box('back_rim', 'body', [-11.0, 13.0, 10.0], [11.0, 21.0, 11.5], 'sh'),
        # 前の縁の棘（左。右は鏡）
        Box('spine_l1', 'body', [12.0, 20.0, -10.0], [15.0, 22.0, -7.0], 'sh', rot=[0, 20, 0], pivot=[12.0, 21.0, -8.5]),
        Box('spine_l2', 'body', [12.0, 18.0, -4.0], [14.0, 20.0, -1.0], 'sh'),
        # 口の鰓蓋（泡を吹く所。光る）
        Box('mouth', 'body', [-4.0, 12.5, -10.2], [4.0, 17.0, -8.6], 'dk',
            art={'north': (['kaaaaaak', 'kaEeeEak', 'kaeEEeak', 'kaaeeaak'], P, 'aeE')}),
        # 目: 高く立つマッチ棒の柄と玉（左。右は鏡）
        Box('stalk_l', 'eye_l', [3.2, 17.0, -10.2], [4.8, 33.0, -8.6], 'sh', rot=[0, 0, 8], pivot=[4.0, 17.0, -9.4]),  # 12/02 Blockbench: 柄を外へ開く
        Box('eyeball_l', 'eye_l', [2.6, 32.4, -10.8], [5.4, 35.6, -8.0], 'dk', rot=[0, 0, 8], pivot=[4.0, 17.0, -9.4],
            art={'north': (['xxx', 'xwx', 'xxx'], P, ''), 'east': (['xxx', 'xxw', 'xxx'], P, ''),
                 'west': (['xxx', 'wxx', 'xxx'], P, ''), 'up': (['SSS', 'SkS', 'SSS'], P, '')}),
        # 小さなはさみ（左 +X）: 細い腕と小さな掌、白い先
        Box('sc_arm', 'claw_small', [8.6, 11.4, -13.0], [11.6, 14.4, -5.0], 'sh'),
        Box('sc_palm', 'claw_small', [8.2, 10.8, -18.0], [12.4, 15.2, -12.6], 'sh'),
        Box('sc_finger', 'claw_small', [8.8, 13.0, -21.0], [11.8, 14.6, -17.6], 'bn'),
        Box('sc_thumb', 'claw_small', [8.8, 10.8, -20.4], [11.8, 12.2, -17.6], 'bn'),
        # 大ばさみ（-X）: 腕・手首・甲より高い掌・下の固い指（上の動く指は pincer）
        Box('cb_arm', 'claw_big', [-15.0, 12.0, -14.0], [-9.0, 18.0, -5.0], 'sh'),
        Box('cb_wrist', 'claw_big', [-21.0, 13.0, -19.0], [-13.0, 21.0, -12.0], 'cr',
            art={'up': (['OOOOOOOO', 'o.p..p.o', 'o......o', 'op..p..o', 'o......o', 'o.p..p.o', 'OOOOOOOO'], P, '')}),
        Box('cb_palm', 'claw_big', [-27.0, 12.0, -29.0], [-15.0, 26.0, -17.0], 'cr'),
        Box('cb_palm_top', 'claw_big', [-26.0, 26.0, -28.0], [-16.0, 28.0, -18.0], 'cr'),
        Box('cb_palm_heel', 'claw_big', [-26.0, 10.6, -27.0], [-16.0, 12.0, -18.0], 'cr'),
        Box('cb_crest', 'claw_big', [-22.0, 28.0, -26.0], [-20.0, 29.0, -19.0], 'bn'),
        Box('cb_finger', 'claw_big', [-26.0, 11.0, -38.0], [-17.0, 16.0, -28.0], 'bn'),
        Box('cb_finger_tip', 'claw_big', [-24.0, 11.4, -41.0], [-19.0, 15.0, -37.0], 'bn', rot=[-14, 0, 0], pivot=[-21.5, 13.0, -37.5]),
        # 動く指（上。蝶番は z -27・y 20）
        Box('pc_finger', 'pincer', [-25.5, 18.0, -38.0], [-17.5, 24.0, -27.0], 'bn'),
        Box('pc_tip', 'pincer', [-24.0, 15.6, -41.4], [-19.0, 20.0, -36.4], 'bn', rot=[16, 0, 0], pivot=[-21.5, 19.0, -37.0]),
    ]
    by = {x.name: x for x in b}
    # 掌の模様: 粒の突起（両の脇）・上の縁の明るい線・指の付け根の暗い線
    palm = ['OOOOOOOOOOOO', 'o..........o', 'o..pp...pp.o', 'o..........o', 'o.....pp...o', 'o..........o', 'o.pp......po',
            'o..........o', 'o....pp....o', 'o..........o', 'rrrrrrrrrrrr', 'o..........o', 'o..........o', 'RRRRRRRRRRRR']
    by['cb_palm'].art = {'east': (palm, P, ''), 'west': ([ln[::-1] for ln in palm], P, ''),
                         'north': (['OOOOOOOOOOOO', 'o..........o', 'o..p....p..o', 'o..........o', 'o....pp....o'] + ['o..........o'] * 5 + ['rrrrrrrrrrrr', 'o..........o', 'o..........o', 'RRRRRRRRRRRR'], P, '')}
    # 指の歯（内の縁）
    by['cb_finger'].art = {f: (['wWwWwWwWwW', 'wwwwwwwwww', '..........', '..........', 'WWWWWWWWWW'], P, '') for f in ('east', 'west')}
    by['pc_finger'].art = {f: (['wwwwwwwwwww', '...........', '...........', '...........', 'wwwwwwwwwww', 'WwWwWwWwWwW'], P, '') for f in ('east', 'west')}
    # 脚: 左の 4 本（leg_la に前の 2 本、leg_lb に後ろの 2 本）。外へ上がる腿と、下へ折れて地に立つ脛
    # 12/02 清書: 櫛のように平行だった脚を扇に開く（前の 2 本は前へ、後ろの 2 本は後ろへ）。腿は rod_fwd、脛は rod_up で端から端へ
    legs = []
    for bone, zs in (('leg_la', ((-7.0, -6.0), (-1.5, -2.0))), ('leg_lb', ((4.0, 2.5), (9.5, 6.5)))):
        for i, (z, sp) in enumerate(zs):
            nm = f'{bone}_{i}'
            root, knee, foot = [11.0, 15.5, z], [20.0, 19.0, z + sp], [23.0, 0.0, z + sp * 1.6]
            shin = rod_up(nm + '_shin', bone, foot, knee, 2.4, 2.4, 'sh', ext1=1.0)
            n = int(round(shin.size()[1]))
            band = ['ss', 'kk'] + ['..'] * (n // 2 - 3) + ['kk'] + ['..'] * (n - n // 2 - 3) + ['yy', 'bb']
            shin.art = {f: (band, P, '') for f in ('east', 'west', 'north', 'south')}
            legs += [
                rod_fwd(nm + '_thigh', bone, root, knee, 3.0, 2.6, 'sh', ext0=1.0, ext1=1.0),
                shin,
                Box(nm + '_foot', bone, [foot[0] - 0.9, 0.0, foot[2] - 0.9], [foot[0] + 0.9, 2.0, foot[2] + 0.9], 'bn'),
            ]
    b += legs
    by = {x.name: x for x in b}
    for src, (nm, bone) in {'spine_l1': ('spine_r1', 'body'), 'spine_l2': ('spine_r2', 'body'),
                            'stalk_l': ('stalk_r', 'eye_r'), 'eyeball_l': ('eyeball_r', 'eye_r')}.items():
        b.append(mirror(by[src], nm, bone))
    for lg in legs:
        bone = lg.bone.replace('leg_l', 'leg_r')
        b.append(mirror_lr(lg, lg.name.replace('leg_l', 'leg_r'), bone))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(crab(), MATS, BONES, out / 'tide_crab_F.geo.json', out / 'tide_crab_F.png', 1,
              'geometry.tide_crab_lowpoly', glow_png=out / 'tide_crab_glow.png')
    print(r)
