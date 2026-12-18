# -*- coding: utf-8 -*-
"""巡礼者の手（pilgrim_hand）の箱の模型のラフ（12/02、手順 1 の組 moon04）。
  python -I tools/models/mob/pilgrim_hand_final.py <出力フォルダ>
終章「雲海」のラスボス「雲上の巡礼者」の第 1 形態（doc 50 の 4.3）。輪の外の東西から二つ、雲から立ち上がる大きな手。叩きつけ・削る。
形: 雲の塊から斜め後ろへ傾いて立つ太い前腕、厚い掌（前 -Z が掌）、節ごとに少し前へ曲がった長い指 4 本と横へ開いた親指。
  甲に大きな針が刺さったまま糸を垂らす（右の甲から掌へ斜めに抜ける。片側だけの大きな部品）。人差し指にだけ金の指輪。
  手首に淡い金の腕輪。爪は金の縁の明るい板。
色: 雲の白の肌 / 雲の根元は灰の雲 / 縫い目と継ぎ当ての縁は紫黒 / 腕輪・指輪・爪は淡い金 / 針は鉄。
光る所: 縫い目の中の光の筋（甲は手首から指の付け根へ、掌は掌の皺に沿って。両面）だけ。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, seg, build  # noqa: E402
from ash_kit import rod_x, rod_z, draw, check  # noqa: E402
import cloud_kit as C  # noqa: E402

P = C.P


def wrist():
    b = [
        rod_x('fore', 'wrist', (0, 6, 12), (0, 37, 0.6), 13, 10, 'cw'),
        rod_x('cuff', 'wrist', (0, 27.5, 4.6), (0, 31.5, 2.8), 14.4, 11.4, 'au'),
        rod_x('cuff2', 'wrist', (0, 24.0, 6.0), (0, 25.4, 5.4), 14.0, 11.0, 'au'),
        # 雲の根元（大小の塊を不揃いに）。骨 root に置く: 叩きつけで手首が回っても、立ち上がりで沈んでも雲は床に残る
        Box('cl0', 'root', [-11, 0, 2], [10, 9, 19], 'cw'),
        Box('cl1', 'root', [-15, 0, 6], [-6, 6, 16], 'cw'),
        Box('cl2', 'root', [6, 0, 0], [16, 7, 11], 'cw'),
        Box('cl3', 'root', [-8, 8, 6], [5, 15, 17], 'cw'),
        Box('cl4', 'root', [-4, 0, 16], [9, 6, 23], 'cw'),
        Box('cl5', 'root', [-13, 0, -3], [-3, 4, 6], 'cw'),
        Box('cl6', 'root', [4, 6, 8], [11, 12, 15], 'cw'),
    ]
    by = {x.name: x for x in b}
    # 前腕の甲の側（背 +Z = south）と前（north）に縫い目の光の筋
    def seam(x, y, w, h):
        c = w // 2 + (1 if y > h * 0.6 else 0)
        if x == c:
            return 'L'
        if x in (c - 1, c + 1):
            return 'k'
        if x in (c - 2, c + 2) and y % 3 == 0:
            return 'K'
        return '.'
    draw(by['fore'], 'south', seam, P, glow='L')
    draw(by['fore'], 'north', seam, P, glow='L')
    # 腕輪の刻み
    for n in ('cuff',):
        for f in ('north', 'south', 'east', 'west'):
            draw(by[n], f, lambda x, y, w, h: 'Y' if y == 0 else ('a' if x % 4 == 0 else '.'), P)
    # 雲の塊: 上の縁を明るく、下を灰に
    for x in b:
        if x.name.startswith('cl'):
            for f in ('north', 'south', 'east', 'west'):
                draw(x, f, lambda xx, y, w, h: 'W' if y == 0 else ('g' if y >= h - 2 else '.'), P)
    return b


def palm():
    b = [
        Box('palm', 'palm', [-8.2, 36.0, -5.0], [8.8, 54.6, 2.6], 'cw'),
        Box('heel', 'palm', [-6.4, 32.6, -4.2], [7.0, 37.0, 3.0], 'cw'),
        Box('pad', 'palm', [-8.6, 37.0, -5.8], [-3.4, 45.0, -4.4], 'cw'),   # 親指の付け根のふくらみ
        Box('back', 'palm', [-7.6, 40.0, 2.2], [8.2, 53.0, 3.8], 'cw'),     # 甲のふくらみ
        Box('knuck', 'palm', [-9.4, 50.6, -1.6], [9.6, 55.4, 4.2], 'cw'),
        # 甲の針（右の甲から掌へ斜めに抜ける）と糸
        seg('needle', 'palm', [5.0, 44.0, 13.0], [1.0, 49.0, -12.0], 1.5, 1.5, 'fe'),
        Box('needle_eye', 'palm', [4.4, 43.2, 11.0], [6.2, 45.4, 13.4], 'fe'),
    ]
    # 糸: 針の目から垂れる
    for i, (y0, z0, x0) in enumerate(((42.0, 12.6, 5.6), (39.0, 13.2, 6.2), (36.0, 13.4, 6.4), (33.0, 13.0, 6.0))):
        b.append(Box(f'thread{i}', 'palm', [x0 - 0.35, y0 - 3.2, z0 - 0.35], [x0 + 0.35, y0 + 0.2, z0 + 0.35], 'au'))
    by = {x.name: x for x in b}
    # 掌の皺（光る）
    def lines(x, y, w, h):
        hx = lambda yy: int(w * 0.15 + (yy - h * 0.25) * 0.6)
        if y == int(h * 0.3) and w * 0.1 < x < w * 0.85:
            return 'L'
        if y == int(h * 0.3) + 1 and w * 0.1 < x < w * 0.85:
            return 'k'
        if y == int(h * 0.5) and w * 0.3 < x < w * 0.95:
            return 'L'
        if y == int(h * 0.5) + 1 and w * 0.3 < x < w * 0.95:
            return 'k'
        if h * 0.3 < y < h * 0.95 and x == int(w * 0.35 - (y - h * 0.3) * 0.25):
            return 'L'
        return '.'
    draw(by['palm'], 'north', lines, P, glow='L')
    # 甲: 手首から指の付け根へ 4 本の光の筋 + 左に継ぎ当て
    def backart(x, y, w, h):
        for cx in (int(w * 0.18), int(w * 0.42), int(w * 0.64), int(w * 0.86)):
            if x == cx and y > 1:
                return 'L'
            if x in (cx - 1, cx + 1) and y > 1:
                return 'k'
        if 3 <= x <= 11 and 3 <= y <= 11:
            return 'k' if x in (3, 11) or y in (3, 11) else 'G'
        return '.'
    draw(by['back'], 'south', backart, P, glow='L')
    def patch(x, y, w, h):
        if 3 <= x <= 12 and h - 14 <= y <= h - 3:
            if x in (3, 12) or y in (h - 14, h - 3):
                return 'k' if (x + y) % 2 == 0 else 'K'
            return 'G'
        return '.'
    return b


FINGERS = (  # 骨, 付け根 x, 付け根 y, 長さ（3 節）, 幅
    ('f1', -7.5, 52.0, (8, 7, 6), 4.2),
    ('f2', -2.5, 55.0, (10, 9, 7), 4.6),
    ('f3', 2.6, 54.0, (9, 8, 7), 4.6),
    ('f4', 7.2, 50.0, (7, 6, 5), 4.0),
)


def fingers():
    b = []
    for bone, x, y, ls, w in FINGERS:
        p0 = (x, y - 2.5, 0.0)
        p1 = (x, y + ls[0], -1.4)
        p2 = (x, y + ls[0] + ls[1], -3.6)
        p3 = (x, y + ls[0] + ls[1] + ls[2] - 1.0, -7.0)
        b.append(rod_x(f'{bone}_a', bone, p0, p1, w, w, 'cw'))
        b.append(rod_x(f'{bone}_b', bone, (x, p1[1] - 1.0, p1[2] + 0.2), p2, w * 0.92, w * 0.92, 'cw'))
        b.append(rod_x(f'{bone}_c', bone, (x, p2[1] - 1.0, p2[2] + 0.3), p3, w * 0.84, w * 0.84, 'cw'))
        # 爪（金の縁の明るい板、指先の甲の側から前へ）
        b.append(rod_x(f'{bone}_nail', bone, (x, p2[1] + ls[2] * 0.35, p2[2] - 1.6), (x, p3[1] + 1.6, p3[2] - 1.4), w * 0.7, 0.8, 'au'))
        # 節の縫い目（両面）
        for n in (f'{bone}_a', f'{bone}_b'):
            for f in ('north', 'south'):
                draw(b[-4 if n.endswith('_a') else -3], f, lambda xx, yy, ww, hh: ('k' if xx % 2 == 0 else 'K') if yy == hh - 2 else '.', P)
    # 人差し指にだけ金の指輪
    x, y = -2.5, 55.0
    b.append(rod_x('ring', 'f2', (x, y + 4.0, -0.4), (x, y + 6.4, -0.9), 4.6, 4.6, 'au'))
    # 親指（横へ開く）
    b.append(rod_z('th_a', 'thumb', (-8.0, 38.0, -2.4), (-13.4, 47.0, -2.4), 5.2, 5.0, 'cw'))
    b.append(rod_z('th_b', 'thumb', (-12.8, 46.0, -2.8), (-15.4, 54.6, -2.8), 4.4, 4.2, 'cw'))
    b.append(rod_z('th_nail', 'thumb', (-14.0, 51.0, -4.8), (-15.4, 55.6, -5.2), 2.4, 1.2, 'au'))
    return b


def model():
    return wrist() + palm() + fingers()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    boxes = model()
    check(boxes, C.MATS)
    r = build(boxes, C.MATS, C.bones('pilgrim_hand'), out / 'pilgrim_hand_F.geo.json', out / 'pilgrim_hand_F.png', 2,
              'geometry.pilgrim_hand_lowpoly', glow_png=out / 'pilgrim_hand_glow.png')
    print(r)
