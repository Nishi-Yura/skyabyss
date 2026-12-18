# -*- coding: utf-8 -*-
"""骨拾い（abyss_bone_picker）の箱の模型（12/03、abyss_* の 2 体目）。
  python -I tools/models/mob/abyss_bone_picker_final.py <作業フォルダ>
  → <作業フォルダ>/abyss_bone_picker_s{1,2,3}/abyss_bone_picker_s{n}_F.{geo.json,png}・_glow.png
骨の層の小さな這うもの。拾った骨の束を背負い、群れで床をさらう（ラフ A「骨の山」）。前は -Z、1 単位 = 1 画素。骨は今の geo のまま
（root > body > head / leg_l1 leg_l2 leg_r1 leg_r2）。
形 1（s1）: 平たい骨の甲・背に縄で束ねた骨 3 本・小さな頭蓋と牙・短い 4 本脚。
形 2（s2・歪み）: 模様を暗く、甲に光る割れ目・束の骨が 1 本増える・眼窩が大きな穴。
形 3（s3・崩れ）: 甲の上が割れて浮き、束の骨が折れて浮き、脚が 1 本欠ける。割れ目が光る。
色: 骨（温かい象牙）と方解石（冷たい灰白）/ 縄と眼窩は洞の黒 / 光るのは眼の奥と割れ目だけ。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, darken  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/abyss_bone_picker_s1_lowpoly.geo.json'

MATS = {
    'bn': {'ramp': ['#6b5f4c', '#7f725d', '#948670', '#a99a82', '#bdae96', '#cfc2ab', '#ded3bf', '#ece3d2'], 'pat': 'plain', 'noise': 0.3},
    'cl': {'ramp': ['#6d7078', '#82868e', '#979ba3', '#acb0b8', '#c0c4cb', '#d2d5db', '#e1e3e8', '#eef0f3'], 'pat': 'plain', 'noise': 0.25},
    'hl': {'ramp': ['#05060a', '#080a10', '#0b0e15', '#0f121a', '#141822', '#1a1f2b', '#222836', '#2b3242'], 'pat': 'plain', 'noise': 0.1},
    'gl': {'ramp': ['#96300f', '#b8441a', '#d85a22', '#ee7a2c', '#fb9a3c', '#ffb85a', '#ffd47e', '#ffeaa8'], 'pat': 'plain', 'noise': 0.1, 'glow': True},
}
P = {'k': '#0f121a'}


def face(stage):
    """頭の北の面（4 x 3）。形 2 以降は眼窩が大きな穴"""
    if stage == 0:
        d = [(0, 1, 'gl', 4), (3, 1, 'gl', 4), (1, 2, 'hl', 0), (2, 2, 'hl', 0)]
    else:
        d = [(0, 0, 'hl', 0), (0, 1, 'gl', 4), (1, 1, 'hl', 0), (3, 0, 'hl', 0), (3, 1, 'gl', 4), (2, 1, 'hl', 0), (1, 2, 'hl', 0), (2, 2, 'hl', 0)]
    return {'north': d}


def picker(stage=0):
    b = [
        # 甲と腹
        Box('shell', 'body', [-3, 1.8, -2.6], [3, 5, 3.6], 'bn'),
        Box('belly', 'body', [-2.4, 1.2, -2], [2.4, 1.8, 3], 'cl'),
        Box('cord', 'body', [-3.2, 4.9, 0.2], [3.2, 5.7, 1.4], 'hl'),
        # 背負った骨の束（縄で束ねる）
        Box('b0', 'body', [-2, 5, -1.4], [-0.8, 9.4, -0.2], 'cl', rot=[0, 0, -12], pivot=[-1.4, 5, -0.8]),
        Box('b1', 'body', [0.6, 5, 0], [1.8, 10, 1.2], 'bn', rot=[0, 0, 10], pivot=[1.2, 5, 0.6]),
        Box('b2', 'body', [-0.6, 5, 1.8], [0.5, 8.4, 2.9], 'cl', rot=[14, 0, 0], pivot=[0, 5, 2.4]),
        # 頭
        Box('skull', 'head', [-2, 1.6, -6], [2, 4.6, -2.6], 'bn', decals=face(stage)),
        Box('fang_l', 'head', [-1.6, 0.6, -6.6], [-0.8, 1.8, -5.6], 'cl'),
        # 脚（左。右は鏡）
        Box('leg_l1', 'leg_l1', [-3.8, 0, -2], [-2.6, 2, -0.8], 'bn'),
        Box('foot_l1', 'leg_l1', [-4.2, 0, -2.6], [-2.6, 0.7, -0.8], 'cl'),
        Box('leg_l2', 'leg_l2', [-3.8, 0, 0.6], [-2.6, 2, 1.8], 'bn'),
        Box('foot_l2', 'leg_l2', [-4.2, 0, 0], [-2.6, 0.7, 1.8], 'cl'),
    ]
    by = {x.name: x for x in b}
    if stage >= 1:
        by['shell'].decals = {'up': [(x, y, 'gl', 3) for x, y in ((1, 1), (2, 2), (2, 3), (3, 4), (4, 4), (4, 5))]}
        b.append(Box('b3', 'body', [-2.6, 5, 2.4], [-1.6, 8, 3.4], 'bn', rot=[0, 0, -22], pivot=[-2.1, 5, 2.9]))
    if stage >= 2:
        b = [x for x in b if x.name not in ('shell', 'b1', 'b2', 'leg_l2', 'foot_l2', 'b3')]
        b += [Box('shell_low', 'body', [-3, 1.8, -2.6], [3, 3.6, 3.6], 'bn', decals={'up': [(x, y, 'gl', 3) for x, y in ((1, 1), (2, 2), (3, 2), (4, 3), (4, 4))]}),
              Box('shell_top', 'body', [-2.6, 6.4, -2], [2.4, 7.6, 3], 'cl', rot=[10, 0, 16], pivot=[0, 5, 0.5],
                  decals={'down': [(x, 2, 'gl', 3) for x in (1, 2, 3)]}),
              Box('b1_snap', 'body', [1.4, 9.4, 0.4], [2.6, 12.4, 1.6], 'bn', rot=[0, 0, 24], pivot=[1.2, 5, 0.6]),
              Box('b1_stub', 'body', [0.6, 5, 0], [1.8, 7, 1.2], 'bn', rot=[0, 0, 10], pivot=[1.2, 5, 0.6]),
              Box('b3', 'body', [-2.6, 6.2, 2.6], [-1.6, 9, 3.6], 'bn', rot=[0, 0, -34], pivot=[-2.1, 5, 3]),
              Box('leg_l2', 'leg_l2', [-3.8, 0, 0.6], [-2.6, 1, 1.8], 'bn')]
    by = {x.name: x for x in b}
    for src, nm, bone in (('fang_l', 'fang_r', 'head'), ('leg_l1', 'leg_r1', 'leg_r1'), ('foot_l1', 'foot_r1', 'leg_r1'),
                          ('leg_l2', 'leg_r2', 'leg_r2'), ('foot_l2', 'foot_r2', 'leg_r2')):
        if src in by:
            b.append(mirror(by[src], nm, bone))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    for st, k in ((0, 1.0), (1, 0.82), (2, 0.66)):
        nm = f'abyss_bone_picker_s{st + 1}'
        d = out / nm
        d.mkdir(parents=True, exist_ok=True)
        mats, pal = darken(MATS, P, k)
        r = build(picker(st), mats, BONES, d / f'{nm}_F.geo.json', d / f'{nm}_F.png', 1,
                  f'geometry.{nm}_lowpoly', glow_png=d / f'{nm}_glow.png')
        print(nm, r)
