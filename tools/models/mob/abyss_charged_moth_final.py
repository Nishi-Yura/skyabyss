# -*- coding: utf-8 -*-
"""帯電の羽虫（abyss_charged_moth）の箱の模型（12/03、abyss_* の 3 体目）。
  python -I tools/models/mob/abyss_charged_moth_final.py <作業フォルダ>
  → <作業フォルダ>/abyss_charged_moth_s{1,2,3}/abyss_charged_moth_s{n}_F.{geo.json,png}・_glow.png
雷の層の光る群れ。人に寄り、触れると小さく痺れる（ラフ A「細い羽虫」）。前は -Z、1 単位 = 1 画素。骨は今の geo のまま
（root > body > head / wing_l / wing_r / abd）。
形 1（s1）: 凝灰の胴・細い腹の先に白い雷の玉・薄い前翅と後翅（翅脈が光る）・銅の触角。
形 2（s2・歪み）: 暗く・翅脈の光が増える・触角が伸びる・後翅の縁が欠ける。
形 3（s3・崩れ）: 前翅が割れて片方が浮き・腹が折れて雷の玉が離れて浮く・眼が大きな穴。
色: 凝灰（くすんだ灰褐色）/ 翅は淡い灰 / 触角は錆びた銅 / 光るのは雷の玉・翅脈・眼。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, darken  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/abyss_charged_moth_s1_lowpoly.geo.json'

MATS = {
    'tf': {'ramp': ['#4a4640', '#59544c', '#696359', '#7a7367', '#8b8476', '#9b9485', '#aaa393', '#b8b2a2'], 'pat': 'plain', 'noise': 0.3},
    'wg': {'ramp': ['#7d8288', '#8d9298', '#9da2a8', '#adb2b8', '#bcc1c6', '#cbcfd3', '#d9dce0', '#e7e9ec'], 'pat': 'plain', 'noise': 0.2},
    'cu': {'ramp': ['#3d4a3a', '#4a5c45', '#5a7054', '#6c8665', '#7f9c76', '#93b289', '#a8c79d', '#bedcb3'], 'pat': 'plain', 'noise': 0.25},
    'hl': {'ramp': ['#05060a', '#080a10', '#0b0e15', '#0f121a', '#141822', '#1a1f2b', '#222836', '#2b3242'], 'pat': 'plain', 'noise': 0.1},
    'gl': {'ramp': ['#7aa0c8', '#92b8dc', '#aacce8', '#bedcf2', '#d0e8fa', '#e2f2fe', '#f0f9ff', '#ffffff'], 'pat': 'plain', 'noise': 0.1, 'glow': True},
}
P = {'k': '#0f121a'}


def vein_decals(stage, n, w, h):
    """翅の上の面（w x h）の翅脈。上が前縁。形が進むほど本数が増える"""
    d = []
    rows = [1, 3] if stage == 0 else [1, 2, 3, 4]
    for r in rows:
        if r >= h:
            continue
        for x in range(1, w - 1):
            if (x + r) % 2 == 0:
                d.append((x, r, 'gl', 4))
    return d


def moth(stage=0):
    b = [
        Box('thorax', 'body', [-1.6, 1.2, -2.4], [1.6, 4, 1.2], 'tf'),
        Box('head', 'head', [-1.5, 1.4, -4.6], [1.5, 3.6, -2.4], 'tf',
            decals={'north': [(0, 0, 'gl', 6), (2, 0, 'gl', 6)] if stage < 2 else [(0, 0, 'hl', 0), (0, 1, 'gl', 6), (1, 0, 'hl', 0), (2, 0, 'hl', 0), (2, 1, 'gl', 6)]}),
        Box('ant_l', 'head', [-2.6, 3.4, -4.6], [-1.8, 3.4 + (2.4 if stage == 0 else 3.6), -3.8], 'cu', rot=[0, 0, 14], pivot=[-1.8, 3.4, -4.2]),
        Box('abd1', 'abd', [-1.2, 1, 1.2], [1.2, 3.2, 4.4], 'tf'),
        Box('abd2', 'abd', [-0.9, 1, 4.2], [0.9, 2.8, 6.6], 'tf'),
        Box('tip', 'abd', [-0.9, 0.8, 6.4], [0.9, 2.6, 8.2], 'gl'),
        Box('fore_l', 'wing_l', [-7.4, 3.4, -2], [-1.4, 3.8, 1.8], 'wg', rot=[0, 0, 8], pivot=[-1.4, 3.6, 0],
            decals={'up': vein_decals(stage, 0, 6, 4)}),
        Box('hind_l', 'wing_l', [-5.4, 3.1, 1.2], [-1.4, 3.5, 4.6], 'wg', rot=[0, 0, 8], pivot=[-1.4, 3.3, 2.4],
            decals={'up': vein_decals(stage, 0, 4, 3)}),
    ]
    if stage >= 1:
        b = [x for x in b if x.name != 'hind_l']
        b.append(Box('hind_l', 'wing_l', [-4.4, 3.1, 1.2], [-1.4, 3.5, 4.6], 'wg', rot=[0, 0, 8], pivot=[-1.4, 3.3, 2.4],
                     decals={'up': vein_decals(stage, 0, 3, 3)}))
        b.append(Box('hind_chip_l', 'wing_l', [-6.0, 3.1, 1.2], [-4.4, 3.5, 2.6], 'wg', rot=[0, 14, 8], pivot=[-4.4, 3.3, 1.2]))
    if stage >= 2:
        b = [x for x in b if x.name not in ('fore_l', 'hind_chip_l', 'tip', 'abd2')]
        b += [Box('fore_in_l', 'wing_l', [-4.4, 3.4, -2], [-1.4, 3.8, 1.8], 'wg', rot=[0, 0, 8], pivot=[-1.4, 3.6, 0], decals={'up': vein_decals(2, 0, 3, 4)}),
              Box('fore_out_l', 'wing_l', [-8.6, 5.0, -2.4], [-5.2, 5.4, 1.0], 'wg', rot=[10, 20, 18], pivot=[-1.4, 3.6, 0], decals={'up': vein_decals(2, 0, 3, 3)}),
              Box('abd2', 'abd', [-0.9, 0.2, 4.4], [0.9, 2.0, 6.4], 'tf', rot=[-24, 0, 0], pivot=[0, 1.6, 4.2]),
              Box('tip', 'abd', [-0.9, 2.6, 8.6], [0.9, 4.4, 10.4], 'gl', rot=[-10, 0, 0], pivot=[0, 1.6, 4.2])]
    by = {x.name: x for x in b}
    for src, nm, bone in (('ant_l', 'ant_r', 'head'), ('fore_l', 'fore_r', 'wing_r'), ('hind_l', 'hind_r', 'wing_r'),
                          ('hind_chip_l', 'hind_chip_r', 'wing_r'), ('fore_in_l', 'fore_in_r', 'wing_r'), ('fore_out_l', 'fore_out_r', 'wing_r')):
        if src in by:
            b.append(mirror(by[src], nm, bone))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    for st, k in ((0, 1.0), (1, 0.82), (2, 0.66)):
        nm = f'abyss_charged_moth_s{st + 1}'
        d = out / nm
        d.mkdir(parents=True, exist_ok=True)
        mats, pal = darken(MATS, P, k)
        r = build(moth(st), mats, BONES, d / f'{nm}_F.geo.json', d / f'{nm}_F.png', 1,
                  f'geometry.{nm}_lowpoly', glow_png=d / f'{nm}_glow.png')
        print(nm, r)
