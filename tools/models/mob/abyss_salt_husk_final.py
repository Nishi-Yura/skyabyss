# -*- coding: utf-8 -*-
"""塩の抜け殻（abyss_salt_husk）の箱の模型（12/03、abyss_* の 6 体目）。
  python -I tools/models/mob/abyss_salt_husk_final.py <作業フォルダ>
  → <作業フォルダ>/abyss_salt_husk_s{1,2,3}/abyss_salt_husk_s{n}_F.{geo.json,png}・_glow.png
塩の層の人型。ひび割れた塩の人形が伏せて待ち、近づくと起きる（ラフ A「割れた人形」）。前は -Z、左は -X、1 単位 = 1 画素。骨は今の geo のまま
（root > body > head / arm_l / arm_r / leg_l / leg_r）。
形 1（s1）: 少し猫背の塩の人形・胸と顔に走る黒い割れ目・肩と背に生える塩の結晶・長い腕。
形 2（s2・歪み）: 暗く・割れ目が増える・結晶が増える・眼の奥が冷たく光る。
形 3（s3・崩れ）: 胴が二つに割れてずれ、頭の上が浮き、右腕の先が欠けて浮く。割れ目が光る。
色: 塩（青みの白）/ 結晶（淡い水色）/ 割れ目と眼窩は洞の黒 / 光るのは眼の奥と割れ目だけ（冷たい白）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, darken  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/abyss_salt_husk_s1_lowpoly.geo.json'

MATS = {
    'sl': {'ramp': ['#7a8190', '#8d95a4', '#a1a9b7', '#b6bdc9', '#c9cfd9', '#dadfe6', '#e8ebf0', '#f6f7fa'], 'pat': 'plain', 'noise': 0.3},
    'sc': {'ramp': ['#6f98ac', '#82aabd', '#95bccd', '#a8cddc', '#bbdce9', '#cce8f2', '#dcf1f8', '#ecf9fc'], 'pat': 'plain', 'noise': 0.2},
    'hl': {'ramp': ['#05060a', '#080a10', '#0b0e15', '#0f121a', '#141822', '#1a1f2b', '#222836', '#2b3242'], 'pat': 'plain', 'noise': 0.1},
    'gl': {'ramp': ['#8fb0c8', '#a4c2d6', '#b8d3e4', '#cce2f0', '#ddedf8', '#eaf5fc', '#f5fbff', '#ffffff'], 'pat': 'plain', 'noise': 0.1, 'glow': True},
}
P = {'k': '#0f121a'}

# 胸の北の面（9 x 11）の割れ目。段が進むと枝分かれが増える
CRK = [(4, 0), (4, 1), (3, 2), (3, 3), (4, 4), (5, 5), (4, 6), (4, 7), (3, 8), (3, 9)]
CRK2 = CRK + [(5, 2), (6, 3), (2, 5), (1, 6), (5, 8), (6, 9)]
CRK3 = CRK2 + [(7, 4), (1, 3), (6, 6), (2, 9)]


def husk(stage=0):
    crk = (CRK, CRK2, CRK3)[stage]
    glowc = [] if stage == 0 else [(x, y, 'gl', 4) for x, y in crk[::3]]
    cd = [(x, y, 'hl', 1) for x, y in crk if (x, y, 'gl', 4) not in glowc] + glowc
    face = [(0, 2, 'hl', 0), (1, 2, 'hl', 0), (0, 3, 'hl', 0), (4, 2, 'hl', 0), (5, 2, 'hl', 0), (5, 3, 'hl', 0),
            (3, 0, 'hl', 1), (3, 1, 'hl', 1), (1, 5, 'hl', 0), (2, 5, 'hl', 0), (3, 5, 'hl', 0), (4, 5, 'hl', 0)]
    if stage >= 1:
        face += [(1, 3, 'gl', 5), (4, 3, 'gl', 5)]
    b = [
        Box('leg_l', 'leg_l', [-3.8, 0, -2], [-0.4, 12, 2], 'sl'),
        Box('foot_l', 'leg_l', [-4.2, 0, -3.2], [-0.2, 1.8, 2.2], 'sl'),
        Box('torso', 'body', [-4.4, 12, -2.6], [4.4, 23, 2.6], 'sl', decals={'north': cd}),
        Box('arm_l', 'arm_l', [-7.8, 11, -1.8], [-4.4, 22.4, 1.8], 'sl'),
        Box('hand_l', 'arm_l', [-8.4, 8.6, -2.4], [-4, 11.4, 2.4], 'sl'),
        Box('shoulder_l', 'arm_l', [-7.4, 22, -2], [-4.2, 23.6, 2], 'sc'),
        Box('head', 'head', [-3.2, 23.6, -3.2], [3.2, 29.6, 3.2], 'sl', decals={'north': face}),
        Box('cryst_back', 'body', [-1.4, 21, 2.6], [1.4, 26.4, 4.2], 'sc', rot=[14, 0, 0], pivot=[0, 21, 2.6]),
        Box('cryst_l', 'body', [-6.2, 23, -1], [-4.6, 28, 0.6], 'sc', rot=[0, 0, 24], pivot=[-4.6, 23, 0]),
    ]
    if stage >= 1:
        b += [Box('cryst_back2', 'body', [-3.2, 18, 2.6], [-1.8, 22.4, 4], 'sc', rot=[18, 0, -10], pivot=[-2.5, 18, 2.6]),
              Box('cryst_head_l', 'head', [-3.4, 28, -1.2], [-2, 32, 0.4], 'sc', rot=[0, 0, 18], pivot=[-2.7, 28, -0.4])]
    if stage >= 2:
        b = [x for x in b if x.name not in ('torso', 'head', 'cryst_head_l')]
        b += [Box('torso_low', 'body', [-4.4, 12, -2.6], [4.4, 17, 2.6], 'sl', decals={'north': [(x, y, 'hl', 1) for x, y in CRK3 if y < 5]}),
              Box('torso_up', 'body', [-3.6, 18, -2.2], [5.4, 23, 3.0], 'sl', rot=[0, 14, 0], pivot=[0, 17.5, 0],
                  decals={'north': [(x, y, 'gl', 4) for x, y in ((3, 0), (4, 1), (4, 2), (5, 3), (4, 4))]}),
              Box('head', 'head', [-3.2, 23.6, -3.2], [3.2, 26.6, 3.2], 'sl', decals={'north': [(0, 0, 'hl', 0), (1, 0, 'hl', 0), (0, 1, 'gl', 5), (4, 0, 'hl', 0), (5, 0, 'hl', 0), (5, 1, 'gl', 5)]}),
              Box('head_top', 'head', [-3.2, 29, -3.2], [2.6, 32.6, 3.2], 'sl', rot=[10, 0, 16], pivot=[0, 26.6, 0], decals={'down': [(x, 3, 'gl', 4) for x in (1, 2, 3)]}),
              Box('cryst_head_l', 'head', [-6.4, 30, -1.2], [-5, 34, 0.4], 'sc', rot=[0, 0, 30], pivot=[-2.7, 28, -0.4])]
    by = {x.name: x for x in b}
    for src, nm, bone in (('leg_l', 'leg_r', 'leg_r'), ('foot_l', 'foot_r', 'leg_r'), ('arm_l', 'arm_r', 'arm_r'),
                          ('shoulder_l', 'shoulder_r', 'arm_r')):
        b.append(mirror(by[src], nm, bone))
    if stage >= 2:
        r = [x for x in b if x.name == 'arm_r'][0]
        r.frm[1] = 17
        b.append(Box('hand_r', 'arm_r', [4.4, 6, -2.4], [8.4, 10.6, 2.4], 'sl', rot=[0, 0, 14], pivot=[6, 17, 0]))
    else:
        b.append(mirror(by['hand_l'], 'hand_r', 'arm_r'))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    for st, k in ((0, 1.0), (1, 0.82), (2, 0.66)):
        nm = f'abyss_salt_husk_s{st + 1}'
        d = out / nm
        d.mkdir(parents=True, exist_ok=True)
        mats, pal = darken(MATS, P, k)
        r = build(husk(st), mats, BONES, d / f'{nm}_F.geo.json', d / f'{nm}_F.png', 1,
                  f'geometry.{nm}_lowpoly', glow_png=d / f'{nm}_glow.png')
        print(nm, r)
