# -*- coding: utf-8 -*-
"""背晶の大蜥蜴（crystal_lizard）の 5 周目（12/02、「もっと作り直す」）。4 周目（crystal_lizard_v4.py）から:
  - 構え: 胴を楔にする。胸（肩）は背の上が y28 まで高く、腰は y21 まで低い。胴の箱は前が上がるように傾け、尾の付け根を低く。
  - 脚: 柱をやめる。前脚は前腕を前へ傾けて手先を肘より前に、後ろ脚は脛を後ろへ傾けて足先を膝より後ろに（Tiontaith Beast の曲がった脚）。
    上腕・太腿は太く、前腕・脛は細く。手首・足首に暗い節。
  - 首: 傾けず、胸の高さから頭の付け根へ段で下りる 2 つの箱（継ぎ目のずれをなくす）。
  python -I tools/models/mob/crystal_lizard_v5.py <出力フォルダ>
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crystal_lizard_head as H  # noqa: E402
import crystal_lizard_v3 as V3  # noqa: E402
import crystal_lizard_v4 as V4  # noqa: E402
from mobkit import Box as L, mirror, build  # noqa: E402

tl, side = V4.tl, V4.side


def neck():
    b = [
        tl(L('neck_base', 'neck', [-6.2, 15.2, -21], [6.2, 26.4, -13.5], 'bd'), side(H.NECK_SIDE, 0)),
        L('neck_front', 'neck', [-5.4, 15.4, -26], [5.4, 24.4, -20.5], 'bd'),
        L('neck_top', 'neck', [-3.6, 26.4, -21], [3.6, 27.2, -14], 'bd2'),
        L('throat', 'neck', [-3.4, 14.6, -25], [3.4, 15.4, -15], 'bl'),
    ]
    for i, (z, h, tilt, y) in enumerate(((-24.5, 9, -18, 24.4), (-20, 13, -8, 26.6), (-16, 11, 6, 26.8))):
        for sd, ry in (('a', 32), ('b', -32)):
            b.append(L(f'shard{i}{sd}', 'neck', [0, y, z - 3.4], [0, y + h, z + 3.4], 'pl', rot=[tilt, ry, 0], pivot=[0, y, z],
                       art={'east': H.art(H.SHARD), 'west': H.art(H.SHARD)}, rim=False))
    return b


def body():
    B = V4.BELLY
    return [
        # 胸（肩）: 背の上を高く
        tl(L('chest', 'body', [-9.8, 11.6, -16.5], [9.8, 27.6, -5], 'bd'), V3.side_bolt(8), side(B, -2), V3.back_plates()),
        L('hump', 'body', [-7.4, 27.6, -15], [7.4, 29.0, -6.5], 'bd2'),
        # 胴: 前が上がるように傾ける（X の - で前が上がる）
        tl(L('waist', 'body', [-8.4, 12.0, -6], [8.4, 24.4, 8], 'bd', rot=[-7, 0, 0], pivot=[0, 18, 8]),
           V3.side_bolt(4), side(B, -2), V3.back_plates()),
        # 腰: 低く、後ろへ下がる
        tl(L('hips', 'body', [-9.0, 11.4, 7], [9.0, 21.4, 17], 'bd', rot=[-4, 0, 0], pivot=[0, 16, 17]),
           V3.side_bolt(2), side(B, -2), V3.back_plates()),
        L('belly', 'body', [-7, 10.2, -15], [7, 12.2, 15.5], 'bl'),
    ]


def crystals():
    b = []
    b += V3.shard_clump('k1', 'crystals', (0, 28.6, -10.5), 24, 10, (-10, 4))
    b += V3.shard_clump('k1s', 'crystals', (4.8, 28, -8), 12, 6, (4, -30), ry0=30)
    b += V3.shard_clump('k1t', 'crystals', (-4.4, 28, -13.5), 10, 5, (-14, 28), ry0=15)
    b += V3.shard_clump('k2', 'crystals', (0, 24.8, 1.0), 15, 8, (8, -6), ry0=20)
    b += V3.shard_clump('k2s', 'crystals', (-4, 24.2, 4), 8, 5, (6, 30), ry0=45)
    b += V3.shard_clump('k3', 'crystals', (0.5, 21.4, 12), 10, 6, (16, 5), ry0=10)
    for nm, (x, z, w, d, y) in (('r1', (0, -10.5, 7, 7, 28.8)), ('r2', (0, 1.0, 6, 6, 24.8)), ('r3', (0.5, 12, 5, 5, 21.4))):
        b.append(L(nm, 'crystals', [x - w / 2, y - 0.6, z - d / 2], [x + w / 2, y + 1.2, z + d / 2], 'bd2'))
    return b


def leg(tag, up, lo, lean):
    """lean: 前腕・脛の傾き（度）。- で足先が前へ（前脚）、+ で後ろへ（後ろ脚）。足と爪は傾いた先の真下に置く"""
    ux, uy, uz = up
    lx, ly, lz = lo
    reach = ly * math.sin(math.radians(abs(lean))) * (-1 if lean < 0 else 1)   # 足先の Z のずれ
    fz = lz + reach
    b = [
        L(f'{tag}_sh', f'{tag}_l', [ux - 2.5, uy - 3.8, uz - 4.4], [ux + 3.0, uy + 3.6, uz + 4.4], 'bd'),
        L(f'{tag}_ua', f'{tag}_l', [ux, uy - 3.2, uz - 3.4], [ux + 10.6, uy + 3.2, uz + 3.4], 'bd', rot=[0, 0, 36], pivot=[ux, uy, uz]),
        L(f'{tag}_el', f'{tag}_l_lo', [lx - 2.6, ly - 2.2, lz - 2.8], [lx + 2.6, ly + 2.4, lz + 2.8], 'bd2'),
        L(f'{tag}_fa', f'{tag}_l_lo', [lx - 1.9, 1.6, lz - 2.1], [lx + 1.9, ly, lz + 2.1], 'bd', rot=[lean, 0, -6], pivot=[lx, ly, lz]),
        L(f'{tag}_an', f'{tag}_l_lo', [lx - 1.7, 1.4, fz - 1.9], [lx + 1.7, 3.2, fz + 1.9], 'bd2'),
        L(f'{tag}_ft', f'{tag}_l_lo', [lx - 3.2, 0, fz - 4.4], [lx + 3.0, 2.0, fz + 2.2], 'bd2'),
    ]
    for i, dx in enumerate((-2.2, 0, 2.2)):
        b.append(L(f'{tag}_cb{i}', f'{tag}_l_lo', [lx + dx - 0.7, 0.3, fz - 6.8], [lx + dx + 0.7, 1.9, fz - 4.0], 'tw'))
        b.append(L(f'{tag}_ct{i}', f'{tag}_l_lo', [lx + dx - 0.5, 0.0, fz - 8.6], [lx + dx + 0.5, 1.2, fz - 6.4], 'tw',
                   rot=[-28, 0, 0], pivot=[lx + dx, 1.0, fz - 6.6]))
    out = []
    for x in b:
        out.append(x)
        out.append(mirror(x, x.name + '_r', x.bone.replace('_l', '_r', 1)))
    return out


def tail():
    b = V4.tail()
    # 尾の付け根を低く: 1 節目の箱を下げる（骨の支点は今のまま）
    for x in b:
        if x.name in ('tail1', 'tail1b', 'tbelly'):
            x.frm[1] -= 1.0
            x.to[1] -= 1.0
    return b


def model():
    return V4.head() + neck() + body() + crystals() + tail() + leg('fore', *V3.FORE, lean=-16) + leg('hind', *V3.HIND, lean=18)


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), V4.MATS, H.BONES, out / 'crystal_lizard_V5.geo.json', out / 'crystal_lizard_V5.png', 2,
              'geometry.crystal_lizard_lowpoly', glow_png=out / 'crystal_lizard_V5_glowmask.png')
    print(r)
