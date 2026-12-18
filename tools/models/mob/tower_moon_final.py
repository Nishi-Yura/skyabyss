# -*- coding: utf-8 -*-
"""落ちる月（tower_moon）の箱のラフ（12/02、手順 1 の組 moon05）。
  python -I tools/models/mob/tower_moon_final.py <出力フォルダ>
あいだの塔の主が体力 50% と 20% で呼ぶ月（doc 54 の 2.5、形は巡礼者の月を借りる）。橋を北から南へ進みながら大きくなり、渡りきれば巻き戻る。
形: 角を落とした箱の球（白い月の岩、丸い窪み）。塔の主題に合わせて割れていて、紫の力の継ぎ目が月を留め、
割れた欠片が二つ外へ浮く（右下と左上）。前に浮く金の時計（三本の針）、上へ伸びる二本の金の鎖（引き寄せられる月）。
色: 月は生成りの白（窪みは灰）/ 差し色は時計と鎖の古い金 / 光る所は割れ目の紫の線だけ（欠片の縁も同じ線）。
前は -Z、1 単位 = 2 画素。骨は今の geo のまま（moon・chains・clock）。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, build  # noqa: E402
from ash_kit import draw, check, ramp  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/tower_moon_lowpoly.geo.json'

MATS = {
    'mn': {'ramp': ramp('#6a665e', '#f6f3e8'), 'noise': 0.15},
    'gd': {'ramp': ramp('#3e2e18', '#f0d89a'), 'pat': 'metal', 'noise': 0.2},
    'dk': {'ramp': ramp('#0c0a14', '#3a3448'), 'noise': 0.15},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}
P = {
    'k': '#1a1424', 'c': '#8e897e', 'r': '#b4afa2', 'R': '#d8d4c6', 'L': '#fbf8ee',
    'p': '#c67cff', 'P': '#f2dcff', 'q': '#5a2a8a',
    'y': '#8a6a34', 'Y': '#e8cc88', 'Z': '#fff2c8', 'n': '#2a2018',
}
CEN = (0.0, 36.0, 0.0)


def moon_face(seed, cracks):
    """月の面: 丸い窪み（上が暗い弧・下が明るい弧）と、紫に光る割れ目の折れ線。cracks = [(x0,y0,x1,y1,…) 0〜1]"""
    cs = [(0.22, 0.3, 3.2), (0.65, 0.22, 2.2), (0.45, 0.62, 4.2), (0.82, 0.7, 2.6), (0.15, 0.78, 1.8)]

    def fn(x, y, w, h):
        for poly in cracks:
            for i in range(0, len(poly) - 2, 2):
                ax, ay, bx, by = poly[i] * w, poly[i + 1] * h, poly[i + 2] * w, poly[i + 3] * h
                dx, dy = bx - ax, by - ay
                L2 = dx * dx + dy * dy or 1
                t = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / L2))
                d = math.hypot(x - ax - t * dx, y - ay - t * dy)
                if d < 0.75:
                    return 'P' if d < 0.3 else 'p'
                if d < 1.5:
                    return 'k'
        for i, (u, v, r) in enumerate(cs):
            cx, cy = ((u + seed * 0.37) % 1) * w, ((v + seed * 0.23) % 1) * h
            d = (x - cx) ** 2 + (y - cy) ** 2
            if d <= r * r:
                if d > (r - 1) ** 2:
                    return 'c' if y < cy else 'R'
                return 'r'
        return '.'
    return fn


def chunk_fn(x, y, w, h):
    """割れた欠片: 割れた縁が紫に光る"""
    if x in (0, w - 1) or y in (0, h - 1):
        return 'p'
    if x in (1, w - 2) or y in (1, h - 2):
        return 'k'
    return '.'


def model():
    b = []
    cx, cy, cz = CEN
    # ---- 月（角を落とした箱の球）
    import itertools
    parts = [('moon_c', (12.6, 12.6, 12.6))]
    for i, ax in enumerate(('x', 'y', 'z')):
        d = [8.4, 8.4, 8.4]
        d[i] = 16.0
        parts.append((f'moon_{ax}', tuple(d)))
    for j, pm in enumerate(sorted(set(itertools.permutations((14.6, 11.4, 7.6))))):
        parts.append((f'moon_p{j}', pm))
    # 割れ目（面ごと）: 前で斜めに大きく走る線と、右下の欠けた所
    crack_front = [(0.0, 0.35, 0.3, 0.42, 0.48, 0.3, 0.62, 0.55, 1.0, 0.6), (0.48, 0.3, 0.55, 0.0), (0.62, 0.55, 0.7, 1.0)]
    crack_side = [(0.0, 0.5, 0.4, 0.45, 0.6, 0.7, 1.0, 0.65)]
    crack_top = [(0.0, 0.4, 0.5, 0.55, 1.0, 0.45)]
    for k, (nm, (hx, hy, hz)) in enumerate(parts):
        m = Box(nm, 'moon', [cx - hx, cy - hy, cz - hz], [cx + hx, cy + hy, cz + hz], 'mn', rim=False)
        for f in ('north', 'south'):
            draw(m, f, moon_face(k + (3 if f == 'south' else 0), crack_front if f == 'north' else [tuple(1 - v if i % 2 == 0 else v for i, v in enumerate(c)) for c in crack_front]), P, 'pP')
        for f in ('east', 'west'):
            draw(m, f, moon_face(k + 1 + len(f), crack_side), P, 'pP')
        for f in ('up', 'down'):
            draw(m, f, moon_face(k + 2, crack_top), P, 'pP')
        b.append(m)
    # 割れて外へ浮く欠片（右下の前・左上の後ろ）。欠けた所には紫の窪み
    for nm, c, s, r in (('chip_a', [14.5, 21.5, -11.5], (4.0, 3.2, 3.4), [18, -24, 30]),
                        ('chip_b', [-13.5, 51.0, 9.5], (3.0, 2.6, 2.8), [-22, 30, -15]),
                        ('chip_c', [17.8, 21.0, 3.0], (1.6, 1.4, 1.6), [30, 12, 40])):
        ch = Box(nm, 'moon', [c[0] - s[0], c[1] - s[1], c[2] - s[2]], [c[0] + s[0], c[1] + s[1], c[2] + s[2]], 'mn', rot=r, pivot=c)
        for f in ('north', 'south', 'east', 'west', 'up', 'down'):
            draw(ch, f, chunk_fn, P, 'pP')
        b.append(ch)
    scar = Box('scar', 'moon', [5.0, 22.6, -14.1], [11.0, 27.0, -13.5], 'dk', rim=False)
    draw(scar, 'north', lambda x, y, w, h: 'p' if x in (0, w - 1) or y in (0, h - 1) else 'q' if (x + y) % 3 == 0 else 'k', P, 'p')
    b.append(scar)
    # ---- 時計（clock の骨。月の前に浮く。裏も金）
    zc = -20.2
    for nm, (hx, hy) in (('clock_a', (9.2, 4.6)), ('clock_b', (7.6, 7.6)), ('clock_c', (4.6, 9.2))):
        ck = Box(nm, 'clock', [-hx, cy - hy, zc - 0.8], [hx, cy + hy, zc + 0.8], 'gd')
        draw(ck, 'south', lambda x, y, w, h: 'y' if (x + y) % 6 == 0 else '.', P)
        b.append(ck)

    def dial(x, y, w, h):
        u, v = (x - w / 2 + 0.5) / (w / 2), (y - h / 2 + 0.5) / (h / 2)
        r = math.hypot(u, v)
        a = math.degrees(math.atan2(v, u))
        if r > 0.98:
            return ' '
        if r > 0.86:
            return 'Y' if r > 0.92 else 'y'
        if r > 0.72 and abs(((a + 360) % 30) - 15) > 12.5:
            return 'n'
        for ang, ln, wd in ((-90, 0.62, 0.07), (20, 0.48, 0.09), (140, 0.36, 0.11)):
            ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            t = u * ca + v * sa
            d = abs(-u * sa + v * ca)
            if 0 <= t <= ln and d < wd:
                return 'n'
        if r < 0.1:
            return 'Y'
        return 'L' if r < 0.7 else 'R'
    face = Box('dial', 'clock', [-9.0, cy - 9.0, zc - 1.2], [9.0, cy + 9.0, zc - 0.9], 'gd', rim=False)
    draw(face, 'north', dial, P)
    for f in ('east', 'west', 'up', 'down'):
        draw(face, f, lambda x, y, w, h: ' ', P)
    b.append(face)
    # ---- 鎖（chains の骨）: 月の上から空へ。輪を互い違いに（前後に向く輪・左右に向く輪）
    for side, x in (('l', -2.6), ('r', 2.6)):
        y = 50.6
        i = 0
        while y < 78.0:
            zc2 = -4.4 - (y - 50.6) * 0.03
            if i % 2 == 0:
                lk = Box(f'link_{side}{i}', 'chains', [x - 1.2, y, zc2 - 0.35], [x + 1.2, y + 3.4, zc2 + 0.35], 'gd')
                for f in ('north', 'south'):
                    draw(lk, f, lambda xx, yy, w, h: ' ' if 0 < xx < w - 1 and 1 < yy < h - 2 and xx in (2, 3) else '.', P)
            else:
                lk = Box(f'link_{side}{i}', 'chains', [x - 0.35, y, zc2 - 1.2], [x + 0.35, y + 3.4, zc2 + 1.2], 'gd')
                for f in ('east', 'west'):
                    draw(lk, f, lambda xx, yy, w, h: ' ' if 0 < xx < w - 1 and 1 < yy < h - 2 and xx in (2, 3) else '.', P)
            b.append(lk)
            y += 2.7
            i += 1
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    m = model()
    check(m, MATS)
    r = build(m, MATS, BONES, out / 'tower_moon_F.geo.json', out / 'tower_moon_F.png', 2,
              'geometry.tower_moon_lowpoly', glow_png=out / 'tower_moon_glow.png')
    print(r)
