# -*- coding: utf-8 -*-
"""巡礼者の目（pilgrim_eye）の箱のラフ（12/02、手順 1 の組 moon03）。
  python -I tools/models/mob/pilgrim_eye_final.py <出力フォルダ>
終章のラスボス「雲上の巡礼者」の第 2 形態（doc 50 の 4.3・一品一案「雲の瞼の一つ目」）。座の真ん中に浮かび、光の筋・凝視の柱・光の雨。前は -Z。骨は今の geo のまま。
形: 丸く段を付けた大きな白目に金の虹彩（前に透ける板）。上下の瞼は膨らんだ雲の塊で、縁に金の睫毛の歯。半ば閉じた目。
目の左右に大きさの違う雲の岸（骨 body、左が大きい）・背に大きな金の輪と浮く菱形 8 つ（骨 halo）・下の瞼から 7 本の光る涙の連なり（骨 sw_tear0〜6、長さふぞろい）。
色: 雲と白目は生成りの白に藤色の陰（紙の白）/ 金は虹彩・睫毛・輪 / 光る所は虹彩の金と涙（doc 50 の「光る涙の滴」。虹彩は凝視の光の出る所）。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, build  # noqa: E402
from ash_kit import draw, check, rod_z  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/pilgrim_eye_lowpoly.geo.json'

MATS = {
    'cw': {'ramp': ['#8f86a6', '#a39bb8', '#b6afc8', '#c8c2d6', '#d9d4e2', '#e7e3ec', '#f3f0f2', '#fffdf6'], 'pat': 'plain', 'noise': 0.3},
    'sc': {'ramp': ['#b8a890', '#c8b9a2', '#d6c9b3', '#e2d7c3', '#ece3d2', '#f4ede0', '#faf5ec', '#fffdf8'], 'pat': 'plain', 'noise': 0.2},
    'au': {'ramp': ['#5a3a10', '#74501a', '#8e6724', '#a8802f', '#c29a3c', '#d8b452', '#ebcd6e', '#fbe597'], 'pat': 'metal', 'noise': 0.3},
    'tr': {'ramp': ['#c8a050', '#d8b464', '#e6c87c', '#f0d896', '#f8e6b2', '#fcf0cc', '#fff8e4', '#fffef6'], 'pat': 'plain', 'noise': 0.1, 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}
P = {
    'k': '#140f1a', 'K': '#2a1f30', 'o': '#6a4614', 'g': '#d8a83c', 'y': '#f4cf62', 'G': '#fff2b0',
    'l': '#b6afc8', 'L': '#9c93b2', 'a': '#c29a3c', 'A': '#8e6724', 'p': '#e8c8d0',
}


def iris(x, y, w, h):
    cx, cy = (w - 1) / 2, (h - 1) / 2
    dx, dy = x - cx, y - cy
    r = math.hypot(dx, dy) / (w / 2)
    if r > 1.0:
        return ' '
    if r > 0.88:
        return 'o'
    if math.hypot(dx * 1.9, dy) / (w / 2) < 0.42:   # 縦長の瞳
        return 'k'
    if r < 0.40:
        return 'G'
    ang = math.atan2(dy, dx)
    return 'y' if int((ang + math.pi) / (2 * math.pi) * 24) % 2 == 0 else 'g'


def swirl(seed):
    """雲の面の渦（紙を切ったような藤色の線）"""
    def fn(x, y, w, h):
        cx = (seed * 7) % max(1, w - 6) + 3
        cy = h // 2
        r = math.hypot(x - cx, (y - cy) * 1.4)
        if 2.6 < r < 3.6 and not (x > cx and y > cy):
            return 'l'
        if x == 0 or x == w - 1:
            return '.'
        return '.'
    return fn


def cloud(name, bone, cx, cy, cz, w, h, d, seed=0):
    b = Box(name, bone, [cx - w / 2, cy - h / 2, cz - d / 2], [cx + w / 2, cy + h / 2, cz + d / 2], 'cw')
    for f in ('north', 'south'):
        draw(b, f, swirl(seed + (0 if f == 'north' else 3)), P)
    return b


def lid(bone, s):
    """s = +1 で上の瞼、-1 で下の瞼（目の真ん中 y 34 で上下を返し、左右も返して同じ形にしない）"""
    Y = lambda y: 34 + s * (y - 34)
    X = lambda x: x * s
    pre = 'lt' if s > 0 else 'lb'
    b = []
    slab = Box(f'{pre}_slab', bone, [-13.5, min(Y(40.0), Y(46.0)), -12.6], [13.5, max(Y(40.0), Y(46.0)), 9.5], 'cw')
    # 前の面: 目に近い縁に金の睫毛の線（上の瞼は下の縁、下の瞼は上の縁）
    draw(slab, 'north', lambda x, y, w, h: 'a' if (y >= h - 2 if s > 0 else y <= 1) else 'A' if (y == h - 3 if s > 0 else y == 2) else
         ('l' if (x + y * 2) % 13 == 0 and 1 < y < h - 3 else '.'), P)
    b.append(slab)
    for i, (x, y, w, h, d) in enumerate(((-15.0, 41.5, 4.0, 7.0, 17), (15.0, 41.0, 4.0, 6.0, 16))):
        b.append(cloud(f'{pre}_wrap{i}', bone, X(x), Y(y), -1.5, w, h, d, i))
    for i, (x, y, w, h, d) in enumerate(((-7.0, 47.6, 9.0, 4.0, 16), (3.0, 48.6, 11.0, 5.0, 17), (10.6, 46.9, 7.0, 3.6, 14),
                                         (-12.2, 45.6, 6.0, 3.2, 12), (-1.0, 51.0, 6.0, 2.4, 10))):
        b.append(cloud(f'{pre}_puff{i}', bone, X(x), Y(y), -1.2, w, h, d, i + 2))
    # 睫毛の歯（透ける板。目の側へ尖る金の三角）
    teeth = []
    for yy in range(4):
        row = ''
        for xx in range(52):
            k = xx % 6
            on = abs(k - 2.5) <= (3 - yy) * 0.9
            row += 'a' if on and yy < 3 else ('A' if on else ' ')
        teeth.append(row)
    if s < 0:
        teeth = teeth[::-1]
    y0, y1 = (38.2, 40.2) if s > 0 else (27.8, 29.8)
    b.append(Box(f'{pre}_lash', bone, [-13.0, y0, -12.7], [13.0, y1, -12.7], 'cl', rim=False,
                 art={'north': (teeth, P, ''), 'south': (teeth, P, '')}))
    return b


def eye():
    b = []
    # 白目: 3 つの箱で XZ も YZ も丸く（call で Y に 90 度回っても角が瞼から出ない）
    for nm, (w, h, d) in (('ball_a', (22, 16, 15)), ('ball_b', (18, 20, 19)), ('ball_c', (14, 18, 22))):
        bx = Box(nm, 'eye', [-w / 2, 34 - h / 2, -d / 2], [w / 2, 34 + h / 2, d / 2], 'sc')
        b.append(bx)
    # 虹彩（透ける板。白目の前に）
    pl = Box('iris', 'eye', [-6.5, 27.5, -11.15], [6.5, 40.5, -11.15], 'cl', rim=False)
    draw(pl, 'north', iris, P, 'gyG')
    b.append(pl)
    # 白目の前の縁に淡い桃の陰（紙の重ね）
    draw(b[2], 'north', lambda x, y, w, h: 'p' if (x in (0, w - 1) or y in (0, h - 1)) else '.', P)
    return b


def body():
    b = []
    for i, (x, y, w, h, d) in enumerate(((-17.0, 34.0, 10.0, 9.0, 8.0), (-20.5, 29.0, 6.0, 5.0, 7.0), (-15.0, 40.0, 8.0, 5.0, 7.0),
                                         (-22.0, 37.0, 4.0, 4.0, 6.0), (16.0, 32.0, 8.0, 7.0, 7.0), (19.5, 36.0, 5.0, 5.0, 6.0))):
        b.append(cloud(f'bank{i}', 'body', x, y, -0.5, w, h, d, i))
    # 目の後ろを覆う雲（背から白目が見えないように。輪の内側に収める）
    for i, (x, y, w, h, d, z) in enumerate(((0.0, 34.0, 21.0, 17.0, 3.6, 9.4), (-4.0, 39.5, 12.0, 6.0, 3.0, 11.6), (5.0, 29.5, 11.0, 5.0, 3.0, 11.4),
                                            (7.5, 38.0, 6.0, 5.0, 2.4, 11.8))):
        b.append(cloud(f'back{i}', 'body', x, y, z, w, h, d, i + 6))
    return b


def halo():
    b = []
    n, R, z = 20, 23.0, 5.6
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n - 0.03, 2 * math.pi * (i + 1) / n + 0.03
        p0 = [R * math.cos(a0), 34 + R * math.sin(a0), z]
        p1 = [R * math.cos(a1), 34 + R * math.sin(a1), z]
        b.append(rod_z(f'ring{i}', 'halo', p0, p1, 1.6, 1.4, 'au'))
    for i in range(8):
        a = 2 * math.pi * i / 8 + math.pi / 2
        big = i % 2 == 0
        s = 2.8 if big else 1.8
        r = R + (3.6 if big else 2.8)
        cx, cy = r * math.cos(a), 34 + r * math.sin(a)
        b.append(Box(f'dia{i}', 'halo', [cx - s / 2, cy - s / 2, z - 0.5], [cx + s / 2, cy + s / 2, z + 0.5], 'au',
                     rot=[0, 0, 45], pivot=[cx, cy, z]))
    return b


def tears():
    b = []
    lens = (6.5, 9.5, 4.5, 11.0, 7.5, 5.0, 8.5)   # ふぞろいの長さ
    for i, L in enumerate(lens):
        x = -9.0 + 3 * i
        bone = f'sw_tear{i}'
        top = 19.4
        b.append(Box(f'tear{i}_str', bone, [x - 0.3, top - L + 1.2, -5.7], [x + 0.3, top, -5.1], 'tr', rim=False))
        y = top - 2.6
        k = 0
        while y > top - L + 1.4:
            b.append(Box(f'tear{i}_b{k}', bone, [x - 0.75, y - 0.75, -6.1], [x + 0.75, y + 0.75, -4.6], 'tr', rim=False))
            y -= 2.4
            k += 1
        yb = top - L
        b.append(Box(f'tear{i}_drop', bone, [x - 1.1, yb, -6.5], [x + 1.1, yb + 2.2, -4.3], 'tr', rim=False))
        b.append(Box(f'tear{i}_tip', bone, [x - 0.55, yb + 2.1, -5.95], [x + 0.55, yb + 3.1, -4.85], 'tr', rim=False))
    return b


def model():
    return eye() + lid('lid_top', 1) + lid('lid_bottom', -1) + body() + halo() + tears()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    m = model()
    check(m, MATS)
    r = build(m, MATS, BONES, out / 'pilgrim_eye_F.geo.json', out / 'pilgrim_eye_F.png', 2,
              'geometry.pilgrim_eye_lowpoly', glow_png=out / 'pilgrim_eye_glow.png')
    print(r)
