# -*- coding: utf-8 -*-
"""月の核（moon_core）の箱の模型（12/02、手順 1 のラフ。組 moon02）。
  python -I tools/models/mob/moon_core_final.py <出力フォルダ>
六章の月の主。核の間の真ん中に浮き、欠片の盾・巻き戻し・満月落としを使う（doc 46 の 4.7）。背の銀の三日月と星屑は PaperCutLayer（螺鈿の月）が足すので作らない。
形: 光の珠を螺鈿の殻の板が包む（板の継ぎ目から光が漏れる）・前に三日月の目と時計の針（骨 eye は Z で回る）・
傾きの違う三つの銀の輪（水平 ring_a・縦 ring_b・横 ring_c。輪 c は欠けて破片が浮く）・上下の銀の軸・目の下から垂れる光の根 7 本。
左右非対称: 左上の殻の板が剥がれて浮く・右の板に光る裂け目・輪 c の欠け。
色: 殻は深い藍の螺鈿（桃・青緑・真珠の象嵌）/ 輪と軸と針は銀 / 目は闇。
光る所: 殻の中の珠（継ぎ目・裂け目・剥がれた所）と目の三日月、根の先（同じ淡い月の光の 1 色）。
前は -Z、左は -X、1 単位 = 2 画素。骨は今の geo のまま。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box as L, build, seg  # noqa: E402
from ash_kit import draw, check, rod_z, ramp  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/moon_core_lowpoly.geo.json'

MATS = {
    'nc': {'ramp': ramp('#100e22', '#4a4874'), 'noise': 0.25},
    'nd': {'ramp': ramp('#08070f', '#2a2846'), 'noise': 0.2},
    'sv': {'ramp': ramp('#4a5066', '#eef1f8'), 'pat': 'metal', 'noise': 0.15},
    'lt': {'ramp': ramp('#86aee8', '#f4fbff'), 'noise': 0.1, 'glow': True},
    'ey': {'ramp': ramp('#04040a', '#1a1830'), 'noise': 0.1},
}
P = {'k': '#04040a', 'd': '#1c1a34', 'v': '#aab2c8', 'V': '#eef1f8',
     'p': '#e8a8d0', 't': '#8ee0d8', 'w': '#f4f0ff', 'y': '#a8c8f4', 'Y': '#f4fbff'}
C = (0.0, 40.0, 0.0)
R = 7.0      # 光の珠の半分の幅


def inlay(x, y, w, h):
    """螺鈿の象嵌: 6 画素ごとの菱形の花（桃・青緑・真珠を順に）と、細い銀の縁"""
    if x in (0, w - 1) or y in (0, h - 1):
        return 'v'
    cx, cy = x % 6, y % 6
    k = ((x // 6) + (y // 6)) % 3
    col = 'ptw'[k]
    if (cx, cy) in ((3, 1), (2, 2), (4, 2), (3, 3)):
        return col
    if (cx, cy) == (3, 2):
        return 'w'
    return '.'


def crack(x, y, w, h):
    """右の板の光る裂け目（ジグザグ）"""
    zz = int(w * 0.5 + 2.5 * math.sin(y * 0.9))
    if abs(x - zz) <= 0 or (y % 4 == 0 and abs(x - zz - 1) <= 1):
        return 'Y'
    return inlay(x, y, w, h)


def shell():
    cy = C[1]
    o, q = R - 0.4, R - 2.6   # 珠は 3 つの箱で角を落とす（角の光が継ぎ目に見える）
    b = [L('orb_x', 'core', [-o, cy - q, -q], [o, cy + q, q], 'lt'),
         L('orb_y', 'core', [-q, cy - o, -q], [q, cy + o, q], 'lt'),
         L('orb_z', 'core', [-q, cy - q, -o], [q, cy + q, o], 'lt')]
    t, inset = 1.6, 2.0     # 板の厚さ・継ぎ目の幅
    lo, hi = -R + inset, R - inset
    # 6 面の板（右 +X は裂け目、左 -X は上半分が剥がれて浮く）
    plates = {
        'px': ([R - 0.4, cy + lo, lo], [R + t, cy + hi, hi], 'east'),
        'nx_lo': ([-R - t, cy + lo, lo], [-R + 0.4, cy - 0.6, hi], 'west'),
        'py': ([lo, cy + R - 0.4, lo], [hi, cy + R + t, hi], 'up'),
        'ny': ([lo, cy - R - t, lo], [hi, cy - R + 0.4, hi], 'down'),
        'pz': ([lo, cy + lo, R - 0.4], [hi, cy + hi, R + t], 'south'),
        'nz': ([lo, cy + lo, -R - t], [hi, cy + hi, -R + 0.4], 'north'),
    }
    for nm, (f, to, face) in plates.items():
        p = L('pl_' + nm, 'core', f, to, 'nc')
        draw(p, face, crack if nm == 'px' else inlay, P, 'Y')
        b.append(p)
    # 剥がれて浮く左上の板（外へ 3、少し回る）
    fl = L('pl_float', 'core', [-R - t - 3.2, cy + 0.6, lo], [-R - 3.2, cy + hi + 1.2, hi], 'nc', rot=[0, 8, -16], pivot=[-R - 3.0, cy + 3, 0])
    draw(fl, 'west', inlay, P)
    draw(fl, 'east', lambda x, y, w, h: 'v' if x in (0, w - 1) or y in (0, h - 1) else '.', P)
    b.append(fl)
    # 板の上の盛り上がり（丸みを出す 2 段目。前は目が載るので無し）
    t2, s2 = 1.2, 3.6
    bumps = {
        'px': ([R + t - 0.2, cy - s2, -s2], [R + t + t2, cy + s2, s2], 'east'),
        'nx': ([-R - t - t2, cy - s2 - 1.6, -s2], [-R - t + 0.2, cy - 0.6, s2], 'west'),
        'py': ([-s2, cy + R + t - 0.2, -s2], [s2, cy + R + t + t2, s2], 'up'),
        'ny': ([-s2, cy - R - t - t2, -s2], [s2, cy - R - t + 0.2, s2], 'down'),
        'pz': ([-s2, cy - s2, R + t - 0.2], [s2, cy + s2, R + t + t2], 'south'),
    }
    for nm, (f, to, face) in bumps.items():
        p = L('bp_' + nm, 'core', f, to, 'nd')
        draw(p, face, lambda x, y, w, h: 'V' if x in (0, w - 1) or y in (0, h - 1) else ('t' if (x + y) % 5 == 0 else '.'), P)
        b.append(p)
    return b


def eye():
    b = []
    cy, z = C[1], -R - 1.6
    # 闇の円盤（段の円）
    for nm, hx, hy, dz in (('iris_w', 5.0, 2.6, 0.0), ('iris_m', 4.0, 4.0, 0.1), ('iris_t', 2.6, 5.0, 0.2)):
        d = L(nm, 'eye', [-hx, cy - hy, z - 1.4 - dz], [hx, cy + hy, z + 0.2], 'ey')

        def face(x, y, w, h, hx=hx, hy=hy):
            wx, wy = -hx + (x + 0.5) / 2, hy - (y + 0.5) / 2
            r = math.hypot(wx, wy)
            if r > 4.6:
                return 'v'
            # 三日月（右上が明るい弧）
            if r < 3.9 and math.hypot(wx - 1.3, wy + 0.9) > 3.1:
                return 'Y' if r < 3.4 else 'y'
            return '.'
        draw(d, 'north', face, P, 'Yy')
        b.append(d)
    # 時計の針（長針・短針。目と一緒に回る）と真ん中の鋲
    zf = z - 1.8
    b.append(L('hand_long', 'eye', [-0.5, cy - 0.4, zf - 0.6], [0.5, cy + 4.4, zf], 'sv'))
    b.append(rod_z('hand_short', 'eye', [0, cy, zf - 0.3], [2.6, cy - 1.6, zf - 0.3], 0.6, 1.0, 'sv'))
    b.append(L('pin', 'eye', [-0.8, cy - 0.8, zf - 1.0], [0.8, cy + 0.8, zf + 0.2], 'sv'))
    # 目の縁の銀の環（上下左右の 4 つの短い板）
    for nm, f, to in (('rim_u', [-3.0, cy + 4.6, z - 0.8], [3.0, cy + 5.6, z + 0.4]),
                      ('rim_d', [-3.0, cy - 5.6, z - 0.8], [3.0, cy - 4.6, z + 0.4]),
                      ('rim_l', [-5.6, cy - 3.0, z - 0.8], [-4.6, cy + 3.0, z + 0.4]),
                      ('rim_r', [4.6, cy - 3.0, z - 0.8], [5.6, cy + 3.0, z + 0.4])):
        b.append(L(nm, 'eye', f, to, 'sv'))
    return b


def ring(tag, bone, r, axes, skip=(), n=16, s=1.4):
    """中心 C、半径 r、面の軸 axes = (u, v) の輪を弦で組む（断面は正方形なので斜めでも転がらない）"""
    u, v = axes
    b = []
    for i in range(n):
        if i in skip:
            continue
        pts = []
        for a in (360 * i / n - 3, 360 * (i + 1) / n + 3):
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            pts.append([C[k] + r * (ca * u[k] + sa * v[k]) for k in range(3)])
        x = seg(f'{tag}{i}', bone, pts[0], pts[1], s, s, 'sv')
        for f in ('up', 'down'):
            draw(x, f, ring_marks, P)
        b.append(x)
    return b


def ring_marks(x, y, w, h):
    # 輪の星の刻み
    if x % 12 == 5 and 0 < y < h - 1:
        return 'V'
    return '.'


def rot_y(p, deg):
    c, s_ = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return (p[0] * c + p[2] * s_, p[1], -p[0] * s_ + p[2] * c)


def rot_x(p, deg):
    c, s_ = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return (p[0], p[1] * c - p[2] * s_, p[1] * s_ + p[2] * c)


def rings():
    b = []
    # ring_a: ほぼ水平（X のまわりに 12 度）。ring_b・ring_c: 縦の輪を Y のまわりに ±35 度ずらして互いに直角
    b += ring('ra', 'ring_a', 14.2, (rot_x((1, 0, 0), 12), rot_x((0, 0, 1), 12)), s=1.6)
    b += ring('rb', 'ring_b', 16.0, (rot_y((1, 0, 0), 35), (0, 1, 0)))
    b += ring('rc', 'ring_c', 15.0, (rot_y((0, 0, 1), 35), (0, 1, 0)), skip=(3, 4))
    # 輪 c の欠けた所の外に浮く破片 2 つ
    u, v = rot_y((0, 0, 1), 35), (0, 1, 0)
    for k, a in enumerate((70, 92)):
        r = 17.4 + k * 1.2
        pts = [[C[j] + r * (math.cos(math.radians(t)) * u[j] + math.sin(math.radians(t)) * v[j]) for j in range(3)] for t in (a, a + 13)]
        b.append(seg(f'rc_bit{k}', 'ring_c', pts[0], pts[1], 1.2, 1.2, 'sv'))
    return b


def spires():
    b = []
    top = C[1] + R + 1.6
    b.append(L('st_collar', 'spire_t', [-2.6, top - 0.6, -2.6], [2.6, top + 1.2, 2.6], 'sv'))
    b.append(L('st_shaft', 'spire_t', [-1.0, top + 1.0, -1.0], [1.0, top + 8.0, 1.0], 'sv'))
    b.append(L('st_knot', 'spire_t', [-1.8, top + 4.0, -1.8], [1.8, top + 5.2, 1.8], 'sv'))
    b.append(L('st_tip', 'spire_t', [-0.5, top + 7.8, -0.5], [0.5, top + 10.6, 0.5], 'sv'))
    bot = C[1] - R - 1.6
    b.append(L('sb_collar', 'spire_b', [-2.6, bot - 1.2, -2.6], [2.6, bot + 0.6, 2.6], 'sv'))
    b.append(L('sb_shaft', 'spire_b', [-1.2, bot - 9.0, -1.2], [1.2, bot - 1.0, 1.2], 'sv'))
    b.append(L('sb_knot', 'spire_b', [-2.0, bot - 6.0, -2.0], [2.0, bot - 4.8, 2.0], 'sv'))
    b.append(L('sb_tip', 'spire_b', [-0.6, bot - 13.4, -0.6], [0.6, bot - 8.8, 0.6], 'sv'))
    return b


# 根の先（x, y, z）: 前のメッシュの範囲に合わせ、目の下から下へ広がって垂れる
ROOT_ENDS = [(4.2, 19.4, 1.4), (2.2, 19.0, 2.6), (-2.6, 19.2, 2.0), (-3.8, 20.2, -0.4),
             (-2.4, 21.4, -4.6), (0.4, 20.0, -6.0), (3.4, 21.0, -3.6)]


def nerves():
    import json
    bones = {x['name']: x for x in json.loads(BONES.read_text(encoding='utf-8'))['minecraft:geometry'][0]['bones']}
    b = []
    for i, end in enumerate(ROOT_ENDS):
        nm = f'sw_nerve{i}'
        pv = bones[nm]['pivot']
        a = [pv[0], C[1] - R - 0.4, pv[2] * 0.6]     # 珠の下の殻から出る
        mid = [(a[0] + end[0]) / 2 * 1.2, (a[1] + end[1]) / 2 + 1.0, (a[2] + end[2]) / 2]
        b.append(seg(f'n{i}a', nm, a, mid, 1.0, 1.0, 'nd'))
        b.append(seg(f'n{i}b', nm, mid, list(end), 0.8, 0.8, 'nd'))
        b.append(L(f'n{i}t', nm, [end[0] - 0.7, end[1] - 0.9, end[2] - 0.7], [end[0] + 0.7, end[1] + 0.5, end[2] + 0.7], 'lt'))
    return b


def model():
    return shell() + eye() + rings() + spires() + nerves()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    bx = model()
    check(bx, MATS)
    r = build(bx, MATS, BONES, out / 'moon_core_F.geo.json', out / 'moon_core_F.png', 2,
              'geometry.moon_core_lowpoly', glow_png=out / 'moon_core_glow.png')
    print(r)
