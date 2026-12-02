# -*- coding: utf-8 -*-
"""巡礼者の月（pilgrim_moon）の箱の模型のラフ（12/02、手順 1 の組 moon04）。
  python -I tools/models/mob/pilgrim_moon_final.py <出力フォルダ>
終章「雲海」のラスボス「雲上の巡礼者」の第 3 形態（doc 50 の 4.3）。鎖に縛られて引き寄せられる月と、逆に回る時計の輪。月の引き・巻き戻し・満ち欠けの刃・月落とし。
形: 段の板を重ねた丸い月（半径 16）。前の右が大きく欠け（かじられた穴）、穴の奥で二つの歯車が回り、欠けた岩が三つ浮く。
  腰に鉄の帯を巻き、帯の四隅から 4 本の鎖がまっすぐ上へ張る。前に浮く時計は中の空いた金の輪と 3 本の針（目に見えないよう面を埋めない）。
色: 月は灰の雲（明るい面と、暗い縁の円いくぼみ）/ 帯と鎖と歯車は灰青の鉄 / 時計の輪と針の先は淡い金 / 穴の奥は紫黒。
光る所: 欠けた穴の奥の割れ目（月の核の光）だけ。後ろの面の小さな割れ目は光らない暗い線。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, seg, build  # noqa: E402
from ash_kit import rod_z, draw, check, ramp  # noqa: E402
import cloud_kit as C  # noqa: E402
from geo_preview import euler_zyx, apply  # noqa: E402

P = C.P
MATS = dict(C.MATS)
MATS['mn'] = {'ramp': ramp('#5f6374', '#e6e7ee'), 'pat': 'plain', 'noise': 0.35, 'grad': 0.5}

R = 16.0
CY = 36.0
CUT_X, CUT_Z = -0.5, -6.0     # 前の右の欠け: x > CUT_X かつ z < CUT_Z を抜く
CUT_Y = (28.0, 48.0)
BAND_R0 = 16.6   # 腰の帯の内の半径（骨 chains。月の箱はこの内に収める）


def clear_check(boxes):
    """月（Y で回る）の箱が、止まった帯・鎖・時計に当たらないか。回した箱は半分の対角で見る"""
    bad = []
    for x in boxes:
        if x.bone not in ('moon', 'sw_cgear0', 'sw_cgear1'):
            continue
        pts = [[px, py, pz] for px in (x.frm[0], x.to[0]) for py in (x.frm[1], x.to[1]) for pz in (x.frm[2], x.to[2])]
        if x.rot:
            m = euler_zyx([-x.rot[0], -x.rot[1], x.rot[2]])
            c = [-x.pivot[0], x.pivot[1], x.pivot[2]]
            q = [apply(m, [-p[0] - c[0], p[1] - c[1], p[2] - c[2]]) for p in pts]
            pts = [[-(v[0] + c[0]), v[1] + c[1], v[2] + c[2]] for v in q]
        for px, py, pz in pts:
            rr = math.hypot(px, pz)
            if CY - 1.8 < py < CY + 1.8 and rr > BAND_R0 - 0.1:
                bad.append(f'{x.name}: 帯 {rr:.1f}')
                break
            if rr > 19.6 and 26.6 < py < 45.4:
                bad.append(f'{x.name}: 時計 {rr:.1f}')
                break
    assert not bad, '回る月が止まった部品に当たる:\n' + '\n'.join(bad)
CRATERS = [(-7, 44, 3.2), (-10, 30, 2.4), (-2, 26, 2.0), (4, 49, 1.8), (10, 24, 2.2), (-4, 37, 1.6)]


def crater_fn(b, face):
    """面の画素から月の上の座標を出し、くぼみの輪（暗い縁と明るい下の縁）を描く"""
    def fn(x, y, w, h):
        gy = b.to[1] - (y + 0.5) / 2
        if face in ('north', 'south'):
            gx = (b.to[0] - (x + 0.5) / 2) if face == 'north' else (b.frm[0] + (x + 0.5) / 2)
        else:
            gx = (b.frm[2] + (x + 0.5) / 2) if face == 'east' else (b.to[2] - (x + 0.5) / 2)
            gx = gx * (1 if face == 'east' else -1)
        for cx, cy, r in CRATERS:
            d = math.hypot(gx - cx, gy - cy)
            if d < r:
                return 'W' if (gy < cy and d > r - 0.8) else ('d' if (gy > cy and d > r - 0.8) else 'g')
        return '.'
    return fn


def cut(name, frm, to):
    """XZ の欠けを抜いた箱（0〜2 個）"""
    x0, y0, z0 = frm
    x1, y1, z1 = to
    if not (y0 < CUT_Y[1] and y1 > CUT_Y[0]) or x1 <= CUT_X or z0 >= CUT_Z:
        return [Box(name, 'moon', frm, to, 'mn')]
    out = []
    if z1 > CUT_Z:
        out.append(Box(name + 'b', 'moon', [x0, y0, CUT_Z], [x1, y1, z1], 'mn'))
    if x0 < CUT_X:
        out.append(Box(name + 'a', 'moon', [x0, y0, z0], [CUT_X, y1, min(z1, CUT_Z)], 'mn'))
    return out


def moon():
    b = []
    for i in range(16):
        yc = 21 + 2 * i
        dy = abs(yc - CY) - (0.6 if abs(yc - CY) > 1 else 0)
        r = math.sqrt(max(0.0, R * R - dy * dy))
        for k, (ax, az) in enumerate(((0.92, 0.38), (0.38, 0.92), (0.70, 0.70))):  # 角も半径 r の内（月は Y で回るので帯に当たらない）
            ex, ez = r * ax, r * az
            b += cut(f's{i}_{k}', [-ex, yc - 1, -ez], [ex, yc + 1, ez])
    for x in b:
        x.rim = False
    for x in b:
        for f in ('north', 'south', 'east', 'west'):
            draw(x, f, crater_fn(x, f), P)
    # 穴の奥（紫黒の壁と、光る割れ目）
    wall = Box('hole_back', 'moon', [CUT_X, CUT_Y[0], CUT_Z - 0.3], [11.0, CUT_Y[1], CUT_Z], 'sk')
    side = Box('hole_side', 'moon', [CUT_X, CUT_Y[0], -14.0], [CUT_X + 0.3, CUT_Y[1], CUT_Z], 'sk')
    def crack(x, y, w, h):
        # 稲妻形の割れ目を 2 本
        cx = int(w * 0.5 + abs((y % 12) - 6) * 0.8 - 2)
        if x == cx and 2 < y < h - 3:
            return 'L'
        if abs(y - h * 0.45) < 1 and abs(x - cx) < w * 0.3 and (x + y) % 3:
            return 'L'
        return 'k'
    draw(wall, 'north', crack, P, glow='L')
    draw(side, 'east', crack, P, glow='L')
    draw(side, 'west', crack, P, glow='L')
    b += [wall, side]
    # 歯車の軸
    for n, (y, r) in (('axle0', (40.0, 0.9)), ('axle1', (33.0, 0.8))):
        b.append(Box(n, 'moon', [6.5 - r, y - r, -12.6], [6.5 + r, y + r, CUT_Z], 'fe'))
    # 後ろの小さな割れ目（光らない）
    for x in b:
        if x.name.startswith('s') and x.to[2] > 10:
            draw(x, 'south', lambda xx, y, w, h: 'k' if abs(xx - w * 0.6 - (y - h / 2) * 0.8) < 0.8 else '.', P)
    # 欠けた縁のぎざぎざ（穴の縁に沈めた小さな岩）
    for i, (c, sz, rot) in enumerate((((-0.2, 31.0, -12.6), 3.0, [0, 0, 25]), ((-0.6, 38.5, -13.6), 2.6, [0, 15, -20]),
                                      ((0.0, 45.0, -12.0), 3.2, [10, 0, 35]), ((4.0, 48.2, -11.0), 3.0, [25, 10, 0]),
                                      ((9.0, 47.6, -8.4), 2.6, [-20, 0, 30]), ((6.0, 28.0, -12.0), 3.0, [-25, 20, 10]),
                                      ((11.5, 29.5, -7.0), 2.4, [0, 30, 20]))):
        b.append(Box(f'lip{i}', 'moon', [c[0] - sz / 2, c[1] - sz / 2, c[2] - sz / 2], [c[0] + sz / 2, c[1] + sz / 2, c[2] + sz / 2],
                     'mn', rot=rot, pivot=list(c)))
    # 欠けた岩（浮く）
    for i, (c, s, rot) in enumerate((((15.0, 50.5, -11.0), 4.2, [20, 30, 15]), ((12.0, 23.0, -14.0), 3.0, [-15, 40, -20]),
                                     ((15.5, 25.0, -5.0), 2.6, [35, -10, 25]))):
        b.append(Box(f'rock{i}', 'moon', [c[0] - s / 2, c[1] - s / 2, c[2] - s / 2], [c[0] + s / 2, c[1] + s / 2, c[2] + s / 2], 'mn',
                     rot=rot, pivot=list(c)))
    return b


def gears():
    b = C.gear('cg0', 'sw_cgear0', (6.5, 40.0), 2.7, -13.8, -12.4, 'fe', teeth=8, hub_mat='au')
    b += C.gear('cg1', 'sw_cgear1', (6.5, 33.0), 2.6, -13.4, -12.2, 'fe', teeth=6, hub_mat='au')
    return b


def chains():
    b = []
    # 腰の帯（Y 回りの輪。月が回っても帯は止まったまま）
    n = 16
    r0, r1 = BAND_R0, BAND_R0 + 1.4
    w = 2 * r1 * math.tan(math.pi / n) * 1.04
    for i in range(n):
        a = 360.0 * i / n
        bx = Box(f'band{i}', 'chains', [-w / 2, CY - 1.6, -r1], [w / 2, CY + 1.6, -r0], 'fe', rot=[0, a, 0], pivot=[0, CY, 0])
        if i % 2 == 0:
            draw(bx, 'north', lambda x, y, ww, h: 'A' if x in (ww // 2 - 1, ww // 2) and y in (h // 2 - 1, h // 2) else '.', P)
        b.append(bx)
    # 4 本の鎖（帯の四隅から上へ）
    for k, (sx, sz) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))):
        a = (12.4 * sx, CY + 1.0, 12.4 * sz)
        e = (12.6 * sx, 75.0, 10.0 * sz)
        L = math.dist(a, e)
        nl = int(L / 2.2)
        for i in range(nl):
            t0, t1 = i / nl, (i + 1.25) / nl
            p0 = [a[j] + (e[j] - a[j]) * t0 for j in range(3)]
            p1 = [a[j] + (e[j] - a[j]) * min(1.0, t1) for j in range(3)]
            hh, ww = (0.8, 2.0) if i % 2 == 0 else (2.0, 0.8)
            b.append(seg(f'ch{k}_{i}', 'chains', p0, p1, hh, ww, 'fe'))
        q = (12.8 * sx, 12.8 * sz)   # 帯の外に出した留め金（内の角が帯の内の半径より外）
        b.append(Box(f'clamp{k}', 'chains', [q[0] - 1.1, CY - 2.2, q[1] - 1.1], [q[0] + 1.1, CY + 3.2, q[1] + 1.1], 'au'))
    return b


CC = (0.0, 36.0)


def clock():
    b = C.ring('clk', 'clock', CC, 7.6, 9.4, -22.2, -20.8, 'au', n=16)
    for i, s in enumerate(b):
        for f in ('north', 'south'):
            draw(s, f, lambda x, y, w, h, i=i: ('Y' if x in (w // 2 - 1, w // 2) and y < (h if i % 4 == 0 else h // 2) else
                                                ('a' if y == h - 1 else '.')), P)
    # 3 本の針（長い・中・短い）
    b.append(rod_z('hand0', 'sw_hand0', (0.0, 36.0, -21.8), (1.8, 44.0, -21.8), 1.0, 1.4, 'fe'))
    b.append(Box('hand0_tip', 'sw_hand0', [1.0, 43.2, -22.5], [2.8, 45.0, -21.1], 'au'))
    b.append(rod_z('hand1', 'sw_hand1', (0.0, 36.0, -21.6), (-6.4, 34.6, -21.6), 1.0, 1.6, 'fe'))
    b.append(Box('hand1_tip', 'sw_hand1', [-7.4, 33.8, -22.3], [-5.8, 35.4, -20.9], 'au'))
    b.append(rod_z('hand2', 'sw_hand2', (0.0, 36.0, -21.4), (4.6, 31.4, -21.4), 1.0, 2.0, 'fe'))
    b.append(Box('clk_hub', 'clock', [-1.2, 34.8, -22.8], [1.2, 37.2, -20.6], 'au'))
    return b


def model():
    return moon() + gears() + chains() + clock()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    boxes = model()
    check(boxes, MATS)
    clear_check(boxes)
    r = build(boxes, MATS, C.bones('pilgrim_moon'), out / 'pilgrim_moon_F.geo.json', out / 'pilgrim_moon_F.png', 2,
              'geometry.pilgrim_moon_lowpoly', glow_png=out / 'pilgrim_moon_glow.png')
    print(r)
