# -*- coding: utf-8 -*-
"""背晶の大蜥蜴（crystal_lizard）の 4 周目（12/02、「いろんな敵を見て頭と全身を作り直して」）。
  python -I tools/models/mob/crystal_lizard_v4.py <出力フォルダ>
参照（docs/review/mob_rebuild_plan.md の決まり 10〜13。Wynncraft の Marsh Beast・Tiontaith Beast、Zuyura の恐竜、Magma Dragon、Shadowsail）から:
  - 構え: 肩を高く、腰と尾を下げ、首を前上へ突き出す（胴・首の箱を傾ける。骨の支点は今のまま）。
  - 頭: 目の丘の頭（crystal_lizard_head.head2）に、口の縁の明るい唇の線と顎の下の明るい面を足す。
  - 模様: 脇腹の雷の帯、腹の明るい帯（下の 2 行）、尾の暗い縞。
  - 棘: 背の結晶の房 + 尾の先まで小さな結晶の板の列。
  - 爪: 足の指ごとに大きな骨の白い爪（根元と先の 2 段で前下へ曲げる）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crystal_lizard_head as H  # noqa: E402
import crystal_lizard_v3 as V3  # noqa: E402
from mobkit import Box as L, mirror, build  # noqa: E402

MATS = dict(H.MATS)
PAL = dict(H.PAL)
PAL['K'] = '#15171b'   # 縞（いちばん暗い灰）
PAL['B'] = '#7a6238'   # 腹の帯（黄土の影）
PAL['b2'] = '#937846'
GLOW = H.GLOW

BELLY = ['BBBBBBBB', 'uuuuuuuu']           # 脇の下の 2 行: 腹の明るい帯
STRIPES = ['KKK.......'] * 40              # 尾の脇の縦の縞（10 画素ごと）
TOP_STRIPES = ['..........'] * 0           # 尾の上は棘の列があるので縞を描かない


def tl(box, *tiles):
    box.tiles = list(tiles)
    return box


def side(lines, y0):
    return (('east', 'west'), lines, PAL, GLOW, y0)


def head():
    b = H.head2()
    # 口の縁の唇の線（明るい骨の色）と顎の下の明るい面
    extra = [
        L('lip_l', 'head', [3.5, 19.5, -39.2], [5.0, 20.3, -24.5], 'tw', rot=[0, 10, 0], pivot=[4.5, 22, -22.5]),
        L('jawlip_l', 'jaw', [1.7, 19.4, -40.2], [3.9, 19.9, -25], 'tw', rot=[0, 10, 0], pivot=[2.7, 18, -24.5]),
    ]
    out = []
    for x in extra:
        out.append(x)
        out.append(mirror(x, x.name.replace('_l', '_r', 1)))
    return b + out


def neck():
    b = H.neck()
    # 首を前上へ突き出す: 首の箱を前が上がるように傾ける（X の - で前が上がる）
    for x in b:
        if x.bone == 'neck' and x.mat != 'pl':
            x.rot = [-10, 0, 0]
            x.pivot = [0, 20, -14]
    return b


def body():
    b = [
        # 胸（肩）を高く、腰を低く。腰の箱は後ろが下がるように傾ける
        tl(L('chest', 'body', [-9.8, 12, -16.5], [9.8, 26, -5], 'bd'), V3.side_bolt(7), side(BELLY, -2), V3.back_plates()),
        tl(L('waist', 'body', [-8.4, 12.4, -5.5], [8.4, 23.6, 8], 'bd', rot=[4, 0, 0], pivot=[0, 18, -5.5]),
           V3.side_bolt(4), side(BELLY, -2), V3.back_plates()),
        tl(L('hips', 'body', [-9.0, 11.6, 7], [9.0, 22.0, 17], 'bd', rot=[5, 0, 0], pivot=[0, 17, 7]),
           V3.side_bolt(3), side(BELLY, -2), V3.back_plates()),
        L('belly', 'body', [-7, 10.4, -15], [7, 12.4, 15.5], 'bl'),
        L('spine0', 'body', [-1.6, 26, -15.5], [1.6, 27, -5.5], 'bd2'),
    ]
    return b


def crystals():
    b = []
    b += V3.shard_clump('k1', 'crystals', (0, 26, -10.5), 23, 10, (-8, 4))
    b += V3.shard_clump('k1s', 'crystals', (4.6, 25.4, -7.5), 11, 6, (6, -30), ry0=30)
    b += V3.shard_clump('k1t', 'crystals', (-4.2, 25.4, -13.5), 10, 5, (-12, 28), ry0=15)
    b += V3.shard_clump('k2', 'crystals', (0, 23.4, 1.5), 15, 8, (10, -6), ry0=20)
    b += V3.shard_clump('k2s', 'crystals', (-4, 23, 4.5), 8, 5, (8, 30), ry0=45)
    b += V3.shard_clump('k3', 'crystals', (0.5, 22.0, 12), 10, 6, (16, 5), ry0=10)
    for nm, (x, z, w, d, y) in (('r1', (0, -10.5, 7, 7, 26)), ('r2', (0, 1.5, 6, 6, 23.4)), ('r3', (0.5, 12, 5, 5, 22.0))):
        b.append(L(nm, 'crystals', [x - w / 2, y - 0.5, z - d / 2], [x + w / 2, y + 1.4, z + d / 2], 'bd2'))
    return b


def tail():
    b = [
        tl(L('tail1', 'tail', [-6.2, 11.8, 16], [6.2, 19.6, 26], 'bd'), side(STRIPES, 0), side(BELLY, -2)),
        tl(L('tail1b', 'tail', [-5.0, 12.0, 25.5], [5.0, 18.4, 33], 'bd'), side(STRIPES, 0)),
        tl(L('tail2', 'tail2', [-4.0, 9.8, 32], [4.0, 15.2, 39], 'bd'), side(STRIPES, 0)),
        tl(L('tail2b', 'tail2', [-3.2, 10.0, 38.5], [3.2, 14.2, 45], 'bd'), side(STRIPES, 0)),
        tl(L('tail3', 'tail3', [-2.6, 7.8, 44], [2.6, 11.6, 50], 'bd'), side(STRIPES, 0)),
        tl(L('tail3b', 'tail3', [-2.0, 8.2, 49.5], [2.0, 11.0, 54], 'bd'), side(STRIPES, 0)),
        L('tbelly', 'tail', [-4, 11.2, 17], [4, 12.0, 32], 'bl'),
    ]
    # 尾の上の棘の列（小さな結晶の板。先へ行くほど小さく）
    for i, (bone, z, y, h) in enumerate((('tail', 18.5, 19.4, 6), ('tail', 23.5, 19.4, 5.5), ('tail', 29, 18.2, 5), ('tail2', 34, 15.0, 4.5),
                                         ('tail2', 39, 14.6, 4), ('tail2', 43.5, 14.0, 3.5), ('tail3', 46.5, 11.4, 3), ('tail3', 51, 10.8, 2.5))):
        b += V3.shard_clump(f'ts{i}', bone, (0, y, z), h, 3, (18, 0), n=2, ry0=0)
    b += V3.shard_clump('tclub', 'tail3', (0, 10, 53), 12, 9, (55, 0))
    b += V3.shard_clump('tclub2', 'tail3', (0, 10, 53), 8, 6, (100, 0), ry0=30)
    return b


def leg(tag, up, lo):
    ux, uy, uz = up
    lx, ly, lz = lo
    b = [
        L(f'{tag}_sh', f'{tag}_l', [ux - 2.5, uy - 3.5, uz - 4.0], [ux + 2.8, uy + 3.4, uz + 4.0], 'bd'),
        L(f'{tag}_ua', f'{tag}_l', [ux, uy - 2.8, uz - 3.0], [ux + 10.4, uy + 2.8, uz + 3.0], 'bd', rot=[0, 0, 36], pivot=[ux, uy, uz]),
        L(f'{tag}_el', f'{tag}_l_lo', [lx - 2.5, ly - 2, lz - 2.7], [lx + 2.5, ly + 2.4, lz + 2.7], 'bd2'),
        L(f'{tag}_fa', f'{tag}_l_lo', [lx - 2.0, 2, lz - 2.3], [lx + 2.0, ly, lz + 2.3], 'bd', rot=[0, 0, -8], pivot=[lx, ly, lz]),
        L(f'{tag}_ft', f'{tag}_l_lo', [lx - 3.2, 0, lz - 4.4], [lx + 3.0, 2.4, lz + 2.4], 'bd2'),
    ]
    for i, dx in enumerate((-2.2, 0, 2.2)):
        # 爪: 根元（前へ）と先（前下へ曲げる）の 2 段、骨の白で大きく
        b.append(L(f'{tag}_cb{i}', f'{tag}_l_lo', [lx + dx - 0.7, 0.3, lz - 6.8], [lx + dx + 0.7, 1.9, lz - 4.0], 'tw'))
        b.append(L(f'{tag}_ct{i}', f'{tag}_l_lo', [lx + dx - 0.5, 0.0, lz - 8.6], [lx + dx + 0.5, 1.2, lz - 6.4], 'tw',
                   rot=[-28, 0, 0], pivot=[lx + dx, 1.0, lz - 6.6]))
    out = []
    for x in b:
        out.append(x)
        out.append(mirror(x, x.name + '_r', x.bone.replace('_l', '_r', 1)))
    return out


def model():
    return head() + neck() + body() + crystals() + tail() + leg('fore', *V3.FORE) + leg('hind', *V3.HIND)


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, H.BONES, out / 'crystal_lizard_V4.geo.json', out / 'crystal_lizard_V4.png', 2,
              'geometry.crystal_lizard_lowpoly', glow_png=out / 'crystal_lizard_V4_glowmask.png')
    print(r)
