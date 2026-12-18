# -*- coding: utf-8 -*-
"""肋の番（abyss_rib_guard）の箱の模型（12/03、abyss_* の 5 体目）。
  python -I tools/models/mob/abyss_rib_guard_final.py <作業フォルダ>
  → <作業フォルダ>/abyss_rib_guard_s{1,2,3}/abyss_rib_guard_s{n}_F.{geo.json,png}・_glow.png
骨の層の人型。肋骨の檻を着て、盾で道を塞ぐ（ラフ A「肋の檻」）。前は -Z、左は -X、1 単位 = 1 画素。骨は今の geo のまま
（root > body > head / arm_l / arm_r / leg_l / leg_r。盾は arm_l）。
形 1（s1）: 細い骨の脚と腕・背骨・胴の前を回る四段の肋（中は黒い洞）・左腕に大きな板の盾（中心に骨の瘤）・頭蓋（眼窩の奥に熾）。
形 2（s2・歪み）: 暗く・肋と盾に光る割れ目・肋が一段増える・眼窩が大きな穴。
形 3（s3・崩れ）: 肋が二段欠け、盾が割れて半分が浮き、頭蓋の上が割れて浮く。背骨が光る。
色: 骨（温かい象牙）と方解石（冷たい灰白）/ 胸の洞と眼窩は洞の黒 / 光るのは眼の奥と割れ目だけ。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, darken  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/abyss_rib_guard_s1_lowpoly.geo.json'

MATS = {
    'bn': {'ramp': ['#6b5f4c', '#7f725d', '#948670', '#a99a82', '#bdae96', '#cfc2ab', '#ded3bf', '#ece3d2'], 'pat': 'plain', 'noise': 0.3},
    'cl': {'ramp': ['#6d7078', '#82868e', '#979ba3', '#acb0b8', '#c0c4cb', '#d2d5db', '#e1e3e8', '#eef0f3'], 'pat': 'plain', 'noise': 0.25},
    'hl': {'ramp': ['#05060a', '#080a10', '#0b0e15', '#0f121a', '#141822', '#1a1f2b', '#222836', '#2b3242'], 'pat': 'plain', 'noise': 0.1},
    'gl': {'ramp': ['#96300f', '#b8441a', '#d85a22', '#ee7a2c', '#fb9a3c', '#ffb85a', '#ffd47e', '#ffeaa8'], 'pat': 'plain', 'noise': 0.1, 'glow': True},
}
P = {'k': '#0f121a'}


def rib(y, stage, mat='cl', nm=None):
    """胴の前を回る肋の一段（前の帯＋左右の側帯。右は鏡）"""
    n = nm or f'rib{int(y)}'
    return [Box(f'{n}_f', 'body', [-3.6, y, -2.8], [3.6, y + 1, -1.9], mat),
            Box(f'{n}_l', 'body', [-4.5, y, -2.8], [-3.6, y + 1, 1.4], mat)]


def guard(stage=0):
    eyes = [(1, 3, 'gl', 4), (4, 3, 'gl', 4), (0, 2, 'hl', 0), (0, 3, 'hl', 0), (1, 2, 'hl', 0), (4, 2, 'hl', 0), (5, 2, 'hl', 0), (5, 3, 'hl', 0)]
    if stage >= 1:
        eyes += [(0, 4, 'hl', 0), (1, 4, 'hl', 0), (4, 4, 'hl', 0), (5, 4, 'hl', 0), (0, 1, 'hl', 0), (1, 1, 'hl', 0), (4, 1, 'hl', 0), (5, 1, 'hl', 0)]
    b = [
        Box('pelvis', 'body', [-4, 10.6, -2], [4, 13, 2], 'cl'),
        Box('leg_l', 'leg_l', [-3.4, 1.2, -1.4], [-0.6, 10.6, 1.4], 'bn'),
        Box('knee_l', 'leg_l', [-3.7, 5.4, -1.8], [-0.4, 7, 1.8], 'cl'),
        Box('foot_l', 'leg_l', [-3.8, 0, -3], [-0.4, 1.4, 1.6], 'cl'),
        Box('spine', 'body', [-0.8, 12.6, 0.6], [0.8, 23, 2.2], 'bn'),
        Box('hollow', 'body', [-3.3, 13.4, -1.7], [3.3, 21.2, 0.6], 'hl'),
        Box('arm_r', 'arm_r', [4.4, 13, -1.4], [7, 22, 1.4], 'bn'),
        Box('hand_r', 'arm_r', [4.2, 11.4, -1.8], [7.2, 13.4, 1.8], 'cl'),
        Box('arm_l', 'arm_l', [-7, 13, -1.4], [-4.4, 22, 1.4], 'bn'),
        Box('shoulder_l', 'arm_l', [-7.6, 21, -2], [-4, 23, 2], 'cl'),
        Box('shoulder_r', 'arm_r', [4, 21, -2], [7.6, 23, 2], 'cl'),
        Box('skull', 'head', [-3, 23.6, -3.4], [3, 29.6, 2.6], 'bn', decals={'north': eyes}),
        Box('jaw', 'head', [-2.4, 22.6, -3.6], [2.4, 24.2, -0.6], 'cl',
            decals={'north': [(x, 0, 'cl', 7) if x % 2 == 0 else (x, 0, 'hl', 1) for x in range(5)]}),
    ]
    ys = (13.8, 15.8, 17.8, 19.8) if stage < 1 else (13.8, 15.8, 17.8, 19.8, 21.6)
    if stage >= 2:
        ys = (13.8, 17.8)
    for y in ys:
        b += rib(y, stage)
    # 盾（左腕。大きな板と縁、中心の骨の瘤）
    shield = [Box('shield', 'arm_l', [-11, 9, -3.6], [-6, 20, -2.4], 'cl'),
              Box('shield_top', 'arm_l', [-11.4, 19.6, -3.9], [-5.6, 20.8, -2.1], 'bn'),
              Box('shield_bot', 'arm_l', [-11.4, 8.2, -3.9], [-5.6, 9.4, -2.1], 'bn'),
              Box('boss', 'arm_l', [-9.2, 13.2, -4.8], [-7.6, 15.6, -3.6], 'bn')]
    if stage >= 1:
        shield[0].decals = {'north': [(x, y, 'gl', 3) for x, y in ((2, 1), (2, 2), (3, 3), (3, 4), (2, 5), (1, 6), (1, 7))]}
        b += [Box('spine_crack', 'body', [-0.4, 14, 2.2], [0.4, 21, 2.6], 'gl')]
    b += shield
    if stage >= 2:
        # 盾の下半分が割れて浮く
        b = [x for x in b if x.name not in ('shield', 'shield_bot', 'boss', 'skull', 'spine')]
        b += [Box('shield', 'arm_l', [-11, 14, -3.6], [-6, 20, -2.4], 'cl', decals={'north': [(x, y, 'gl', 3) for x, y in ((2, 3), (3, 4), (2, 5))]}),
              Box('shield_bot', 'arm_l', [-12.6, 6, -4.6], [-7.6, 12.4, -3.4], 'cl', rot=[0, 0, 18], pivot=[-9, 12, -3.5]),
              Box('boss', 'arm_l', [-9.2, 14.4, -4.8], [-7.6, 16.8, -3.6], 'bn'),
              Box('skull', 'head', [-3, 23.6, -3.4], [3, 26.6, 2.6], 'bn', decals={'north': [(0, 0, 'hl', 0), (0, 1, 'gl', 4), (5, 0, 'hl', 0), (5, 1, 'gl', 4), (1, 0, 'hl', 0), (4, 0, 'hl', 0)]}),
              Box('skull_top', 'head', [-3, 29.6, -3.4], [2.4, 32.6, 2.6], 'bn', rot=[8, 0, 16], pivot=[0, 27, 0], decals={'down': [(x, 2, 'gl', 3) for x in (1, 2, 3)]}),
              Box('spine', 'body', [-0.8, 12.6, 0.6], [0.8, 23, 2.2], 'bn', decals={'north': [(0, y, 'gl', 3) for y in (1, 4, 7)]})]
    by = {x.name: x for x in b}
    for src, nm, bone in (('leg_l', 'leg_r', 'leg_r'), ('knee_l', 'knee_r', 'leg_r'), ('foot_l', 'foot_r', 'leg_r')):
        m = mirror(by[src], nm, bone)
        b.append(m)
    for y in ys:
        k = f'rib{int(y)}_l'
        b.append(mirror(by[k], f'rib{int(y)}_r', 'body'))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    for st, k in ((0, 1.0), (1, 0.82), (2, 0.66)):
        nm = f'abyss_rib_guard_s{st + 1}'
        d = out / nm
        d.mkdir(parents=True, exist_ok=True)
        mats, pal = darken(MATS, P, k)
        r = build(guard(st), mats, BONES, d / f'{nm}_F.geo.json', d / f'{nm}_F.png', 1,
                  f'geometry.{nm}_lowpoly', glow_png=d / f'{nm}_glow.png')
        print(nm, r)
