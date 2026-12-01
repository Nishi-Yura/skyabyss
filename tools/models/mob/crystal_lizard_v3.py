# -*- coding: utf-8 -*-
"""背晶の大蜥蜴（crystal_lizard）の 3 周目・全身（12/02、頭の試作の方向をユーザーが選んだ）。
  python -I tools/models/mob/crystal_lizard_v3.py <出力フォルダ>
頭と首は crystal_lizard_head.py。体・脚・尾も同じ決まり（docs/review/mob_rebuild_plan.md の 7〜9）:
  - 炭の灰の広い面にゆるい陰。細かさは手で描いた模様: 脇腹の雷の帯（光る）と背の鱗の板（小さな模様を面の幅に繰り返す）。
  - 背の結晶の房（A 背の房）は、透ける板を 3 枚ずつ交差させた束。首寄りが大きく、尾へ小さく。尾の先も板の束。
  - 脚は回した箱で関節を曲げる: 上腕は肩から肘へ下がり、前腕は少し外へ開いて立つ。爪は骨の白。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crystal_lizard_head as H  # noqa: E402
from mobkit import Box as L, mirror, build  # noqa: E402

MATS = H.MATS
PAL = H.PAL
GLOW = H.GLOW

# 脇腹の雷の帯（12 画素ごとに繰り返す V の連なり。光る）
BOLT = [
    'Yy........yY',
    '.Yy......yY.',
    '..Yy....yY..',
    '...Yy..yY...',
    '....YyyY....',
    '.....YY.....',
]
# 背の鱗の板（8×6 を繰り返す。板の上の縁が明るく、下に影）
PLATES = [
    '..oooo..',
    '.O....O.',
    '........',
    'oo....oo',
    '..O..O..',
    '........',
]


def tiled(box, *tiles):
    box.tiles = list(tiles)
    return box


def side_bolt(y0):
    return (('east', 'west'), BOLT, PAL, GLOW, y0)


def back_plates():
    return (('up',), PLATES, PAL, GLOW, 0)


def body():
    b = [
        tiled(L('chest', 'body', [-9.6, 12, -16], [9.6, 24, -5], 'bd'), side_bolt(6), back_plates()),
        tiled(L('waist', 'body', [-8.2, 12.6, -5.5], [8.2, 22.2, 8], 'bd'), side_bolt(4), back_plates()),
        tiled(L('hips', 'body', [-9.2, 12.4, 7.5], [9.2, 22.8, 17], 'bd'), side_bolt(5), back_plates()),
        L('belly', 'body', [-7, 10.6, -14.5], [7, 12.6, 15.5], 'bl'),
        L('spine0', 'body', [-1.6, 24, -15], [1.6, 25, -5.5], 'bd2'),
        L('spine1', 'body', [-1.4, 22.2, -5.5], [1.4, 23.2, 8], 'bd2'),
        L('spine2', 'body', [-1.6, 22.8, 7.5], [1.6, 23.8, 16.5], 'bd2'),
    ]
    return b


def shard_clump(name, bone, base, h, w, tilt=(0, 0), n=3, ry0=0):
    """透ける板を n 枚、縦の軸のまわりに交差させた結晶の束"""
    x, y, z = base
    out = []
    for i in range(n):
        ry = ry0 + i * 180 / n
        out.append(L(f'{name}_{i}', bone, [x, y, z - w / 2], [x, y + h, z + w / 2], 'pl',
                     rot=[tilt[0], ry, tilt[1]], pivot=[x, y, z], art={'east': H.art(H.SHARD), 'west': H.art(H.SHARD)}, rim=False))
    return out


def crystals():
    b = []
    # 房 1（肩の上、いちばん大きい）+ 脇の小さな束
    b += shard_clump('k1', 'crystals', (0, 24, -10), 22, 10, (-6, 4))
    b += shard_clump('k1s', 'crystals', (4.5, 23.5, -7), 11, 6, (8, -28), ry0=30)
    b += shard_clump('k1t', 'crystals', (-4, 23.5, -13), 9, 5, (-12, 26), ry0=15)
    # 房 2（背の真ん中）
    b += shard_clump('k2', 'crystals', (0, 22, 2), 16, 8, (8, -6), ry0=20)
    b += shard_clump('k2s', 'crystals', (-4, 21.5, 5), 8, 5, (6, 30), ry0=45)
    # 房 3（腰）
    b += shard_clump('k3', 'crystals', (0.5, 22.6, 12.5), 11, 6, (14, 5), ry0=10)
    b += shard_clump('k3s', 'crystals', (4, 22.2, 14.5), 6, 4, (10, -30), ry0=50)
    # 岩の根（房の足もと）
    for nm, (x, z, w, d) in (('r1', (0, -10, 7, 7)), ('r2', (0, 2, 6, 6)), ('r3', (0.5, 12.5, 5, 5))):
        y = {'r1': 24, 'r2': 22.2, 'r3': 22.8}[nm]
        b.append(L(nm, 'crystals', [x - w / 2, y - 0.5, z - d / 2], [x + w / 2, y + 1.4, z + d / 2], 'bd2'))
    return b


def tail():
    b = [
        tiled(L('tail1', 'tail', [-6.2, 12.4, 16], [6.2, 20.4, 26], 'bd'), side_bolt(2), back_plates()),
        tiled(L('tail1b', 'tail', [-5.0, 12.8, 25.5], [5.0, 19.2, 33], 'bd'), side_bolt(2), back_plates()),
        tiled(L('tail2', 'tail2', [-4.0, 10.2, 32], [4.0, 15.6, 39], 'bd'), back_plates()),
        tiled(L('tail2b', 'tail2', [-3.2, 10.4, 38.5], [3.2, 14.6, 45], 'bd'), back_plates()),
        L('tail3', 'tail3', [-2.6, 8.2, 44], [2.6, 11.8, 50], 'bd'),
        L('tail3b', 'tail3', [-2.0, 8.5, 49.5], [2.0, 11.1, 54], 'bd'),
        L('tbelly', 'tail', [-4, 11.8, 17], [4, 12.6, 32], 'bl'),
    ]
    b += shard_clump('t1', 'tail', (0, 20.2, 22), 7, 5, (12, 0))
    b += shard_clump('t2', 'tail2', (0, 15.4, 36), 5, 4, (16, 0), ry0=30)
    b += shard_clump('tclub', 'tail3', (0, 10, 53), 12, 9, (55, 0))
    b += shard_clump('tclub2', 'tail3', (0, 10, 53), 8, 6, (100, 0), ry0=30)
    return b


def leg(tag, up, lo):
    """回した箱で曲げた脚。上腕は肩から肘へ下がり（Z の回転 36°）、前腕は少し外へ開いて立つ"""
    ux, uy, uz = up
    lx, ly, lz = lo
    b = [
        L(f'{tag}_sh', f'{tag}_l', [ux - 2.5, uy - 3.5, uz - 3.8], [ux + 2.5, uy + 3, uz + 3.8], 'bd'),
        L(f'{tag}_ua', f'{tag}_l', [ux, uy - 2.6, uz - 2.8], [ux + 10.2, uy + 2.6, uz + 2.8], 'bd', rot=[0, 0, 36], pivot=[ux, uy, uz]),
        L(f'{tag}_el', f'{tag}_l_lo', [lx - 2.4, ly - 2, lz - 2.6], [lx + 2.4, ly + 2.4, lz + 2.6], 'bd2'),
        L(f'{tag}_fa', f'{tag}_l_lo', [lx - 1.9, 2, lz - 2.2], [lx + 1.9, ly, lz + 2.2], 'bd', rot=[0, 0, -8], pivot=[lx, ly, lz]),
        L(f'{tag}_ft', f'{tag}_l_lo', [lx - 2.8, 0, lz - 4], [lx + 2.6, 2.2, lz + 2.4], 'bd2'),
    ]
    for i, dx in enumerate((-1.9, 0, 1.9)):
        b.append(L(f'{tag}_cl{i}', f'{tag}_l_lo', [lx + dx - 0.55, 0, lz - 6.6], [lx + dx + 0.55, 1.3, lz - 3.8], 'tw', rot=[-12, 0, 0], pivot=[lx + dx, 0.6, lz - 4]))
    out = []
    for x in b:
        out.append(x)
        out.append(mirror(x, x.name + '_r', x.bone.replace('_l', '_r', 1)))
    return out


FORE = ((8.05, 15, -11.8), (15.525, 9.5, -9.8))
HIND = ((8.05, 15, 13.8), (15.525, 9.5, 11.3))


def model():
    return H.head2() + H.neck() + body() + crystals() + tail() + leg('fore', *FORE) + leg('hind', *HIND)


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, H.BONES, out / 'crystal_lizard_V3.geo.json', out / 'crystal_lizard_V3.png', 2,
              'geometry.crystal_lizard_lowpoly', glow_png=out / 'crystal_lizard_V3_glowmask.png')
    print(r)
