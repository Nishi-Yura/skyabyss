# -*- coding: utf-8 -*-
"""骨笛（abyss_bone_flute）の箱の模型（12/03、abyss_* の 1 体目）。
  python -I tools/models/mob/abyss_bone_flute_final.py <作業フォルダ>
  → <作業フォルダ>/abyss_bone_flute_s{1,2,3}/abyss_bone_flute_s{n}_F.{geo.json,png}・_glow.png
骨の層の浮かぶ頭蓋。顎から骨の笛が一本斜め前へ出て、音で骨の仲間を呼ぶ（ラフ A「笛の頭蓋」）。前は -Z、1 単位 = 1 画素。骨は今の geo のまま（root > head > jaw / tail）。
形 1（s1）: 丸い頭蓋・張り出した眉・黒い眼窩（奥に熾）・歯の並ぶ顎・顎から前へ伸びる笛（穴 3 つが熾）・背へ垂れる脊椎の尾（先に熾の玉）。
形 2（s2・歪み）: 模様を暗く、頭蓋に光る割れ目・眼窩が大きな穴・頭蓋の両側に角が生える。
形 3（s3・崩れ）: 頭蓋の上半分が割れて浮く欠片になり、割れ目が光る。笛と顎と尾が残る。
色: 骨（温かい象牙）と方解石（冷たい灰白）/ 眼窩は洞の黒 / 光るのは眼窩の奥・笛の穴・尾の玉だけ。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, darken  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/abyss_bone_flute_s1_lowpoly.geo.json'

MATS = {
    'bn': {'ramp': ['#6b5f4c', '#7f725d', '#948670', '#a99a82', '#bdae96', '#cfc2ab', '#ded3bf', '#ece3d2'], 'pat': 'plain', 'noise': 0.3},
    'cl': {'ramp': ['#6d7078', '#82868e', '#979ba3', '#acb0b8', '#c0c4cb', '#d2d5db', '#e1e3e8', '#eef0f3'], 'pat': 'plain', 'noise': 0.25},
    'hl': {'ramp': ['#05060a', '#080a10', '#0b0e15', '#0f121a', '#141822', '#1a1f2b', '#222836', '#2b3242'], 'pat': 'plain', 'noise': 0.1},
    'gl': {'ramp': ['#96300f', '#b8441a', '#d85a22', '#ee7a2c', '#fb9a3c', '#ffb85a', '#ffd47e', '#ffeaa8'], 'pat': 'plain', 'noise': 0.1, 'glow': True},
}

P = {'k': '#0f121a'}


def eyes(stage):
    """顔板（6 x 4）の北の面の眼窩。形 2 以降は大きな穴"""
    if stage == 0:
        e = [(0, 0), (1, 0), (0, 1), (1, 1), (4, 0), (5, 0), (4, 1), (5, 1)]
        glow = [(1, 1), (4, 1)]
    else:
        e = [(x, y) for x in (0, 1, 2, 3, 4, 5) for y in (0, 1, 2) if x not in (2, 3) or y == 0]
        glow = [(1, 1), (1, 2), (4, 1), (4, 2)]
    d = [(x, y, 'hl', 0) for x, y in e if (x, y) not in glow] + [(x, y, 'gl', 4) for x, y in glow]
    if stage == 0:
        d += [(2, 2, 'hl', 0), (3, 2, 'hl', 0), (2, 3, 'hl', 0), (3, 3, 'hl', 0)]  # 鼻の穴
    return d


def flute(stage=0):
    b = [
        # 頭蓋
        Box('cran', 'head', [-4, 7, -3], [4, 13, 4.4], 'bn'),
        Box('cran_top', 'head', [-1, 12.6, -2.4], [1, 14, 3.4], 'bn'),
        Box('brow_l', 'head', [-4.6, 10.4, -4.2], [0, 11.2, -2.6], 'bn'),
        Box('face', 'head', [-3, 6, -4], [3, 10, -2], 'bn', decals={'north': eyes(stage)}),
        Box('cheek_l', 'head', [-4.6, 7, -2], [-3, 9.6, 1], 'bn'),
        # 顎（歯の列）
        Box('jaw', 'jaw', [-2.5, 4, -4], [2.5, 6, 0], 'bn',
            decals={'north': [(x, 0, 'cl', 7) if x % 2 == 0 else (x, 0, 'hl', 1) for x in range(5)]}),
        # 笛: 顎から斜め前下へ（穴は上の面に 3 つ、熾）
        Box('pipe', 'jaw', [-1, 3, -12], [1, 5, -3.6], 'cl', rot=[9, 0, 0], pivot=[0, 4, -3.6],
            decals={'up': [(x, y, 'gl', 4) for y in (2, 4, 6) for x in (0, 1)]}),
        Box('pipe_mouth', 'jaw', [-1.5, 2.6, -13], [1.5, 5.4, -11.4], 'bn', rot=[9, 0, 0], pivot=[0, 4, -3.6]),
        # 尾: 背へ垂れる脊椎
        Box('t1', 'tail', [-1.6, 6.4, 3.8], [1.6, 9.2, 6.4], 'bn'),
        Box('t2', 'tail', [-1.2, 3.6, 5.4], [1.2, 6.4, 7.6], 'bn'),
        Box('t3', 'tail', [-0.9, 1.4, 6], [0.9, 4, 7.6], 'cl'),
        Box('rib_l', 'tail', [-3.4, 5, 5.6], [-1.2, 5.8, 6.4], 'cl'),
        Box('bead', 'tail', [-0.6, 0.4, 6.2], [0.6, 1.6, 7.4], 'gl'),
    ]
    by = {x.name: x for x in b}
    if stage >= 1:
        by['cran'].decals = {'up': [(x, y, 'gl', 3) for x, y in ((2, 1), (3, 2), (3, 3), (4, 4), (5, 4), (5, 5))]}
        # 角: 頭蓋の左側から外へ反る
        b += [Box('horn_l', 'head', [-8.2, 10.6, 0], [-4, 12, 2], 'cl', rot=[0, 0, 22], pivot=[-4, 11.3, 1]),
              Box('horn_tip_l', 'head', [-10.6, 13.0, 0.3], [-8, 14.2, 1.7], 'bn', rot=[0, 0, 40], pivot=[-8.2, 11.3, 1])]
    if stage >= 2:
        # 崩れ: 上半分が割れて浮く
        b = [x for x in b if x.name not in ('cran', 'cran_top', 'brow_l', 'horn_l', 'horn_tip_l')]
        b += [Box('cran_low', 'head', [-4, 7, -1], [4, 10, 4.4], 'bn', decals={'up': [(x, y, 'gl', 3) for x, y in ((1, 2), (2, 2), (3, 3), (4, 3), (5, 4))]}),
              Box('brow_l', 'head', [-4.6, 10.4, -4.2], [-1, 11.2, -2.6], 'bn', rot=[0, 0, 14], pivot=[-3, 10.4, -3.4]),
              # 頭蓋の上のかけら: 平らな板 1 枚だと帽子に見えたので（12/03）、厚みのある 2 つに割り、別々に傾けて間を空ける
              Box('shard_top', 'head', [-3.6, 14.4, -1.8], [-0.2, 16.8, 3.0], 'bn', rot=[8, 0, 30], pivot=[-1.9, 14.4, 0.6],
                  decals={'down': [(x, 2, 'gl', 3) for x in (1, 2)]}),
              Box('shard_top2', 'head', [0.8, 13.8, -0.6], [3.4, 15.8, 3.4], 'bn', rot=[-14, 0, -26], pivot=[2.1, 13.8, 1.4],
                  decals={'down': [(1, x, 'gl', 3) for x in (1, 2)]}),
              Box('shard_side', 'head', [4.8, 10, 0], [6.6, 14, 3.6], 'bn', rot=[0, 0, -20], pivot=[4, 10, 1.8]),
              Box('shard_back', 'head', [-2.5, 11, 5.6], [1.5, 13.4, 7.4], 'bn', rot=[20, 0, 0], pivot=[0, 11, 4.4])]
    by = {x.name: x for x in b}
    for src, nm, bone in (('brow_l', 'brow_r', 'head'), ('cheek_l', 'cheek_r', 'head'), ('rib_l', 'rib_r', 'tail'),
                          ('horn_l', 'horn_r', 'head'), ('horn_tip_l', 'horn_tip_r', 'head')):
        if src in by:
            b.append(mirror(by[src], nm, bone))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    for st, k in ((0, 1.0), (1, 0.82), (2, 0.66)):
        nm = f'abyss_bone_flute_s{st + 1}'
        d = out / nm
        d.mkdir(parents=True, exist_ok=True)
        mats, pal = darken(MATS, P, k)
        r = build(flute(st), mats, BONES, d / f'{nm}_F.geo.json', d / f'{nm}_F.png', 1,
                  f'geometry.{nm}_lowpoly', glow_png=d / f'{nm}_glow.png')
        print(nm, r)
