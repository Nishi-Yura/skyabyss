# -*- coding: utf-8 -*-
"""影抱き（shadow_embracer）の箱のラフ（12/02、手順 1 の組 moon05）。
  python -I tools/models/mob/shadow_embracer_final.py <出力フォルダ>
新月の谷の主（doc 46 の 4.3 案 B 影の母）。影に潜って床を走り、暗がりから四本の腕で掴む・影を投げる・影の波。
形: 背の高い頭巾の影。12 枚の垂れ布が円に並んで下ほど開く裾になり、床の影だまり（root）へ溶ける。
頭巾の口は左右が前へ張り出し、奥に新月の仮面（暗い月の岩に左の縁だけ細い三日月、斜めの目の切れ目。右上が欠け、欠片が浮く）。
四本の長い腕が胸の前で黒い珠（抱いた影）を上下から抱える。左肩に大きな月の岩の塊と浮く欠片、右肩は小さな塊（左右非対称）。
頭巾の先は左後ろへ折れる。背骨に沿って月の岩の板が並ぶ。
色: 体は藍の墨 / 差し色は月の岩の白灰（仮面・肩・腕の籠手・爪・背の板）/ 光る所は珠を囲む星灯りの輪だけ（淡い青白）。
前は -Z、左は -X、1 単位 = 2 画素。骨は今の geo のまま。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg  # noqa: E402
from ash_kit import draw, check, rod_x, rod_z, ramp  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/shadow_embracer_lowpoly.geo.json'

MATS = {
    'ink': {'ramp': ramp('#07081a', '#474a70'), 'noise': 0.25},
    'rb': {'ramp': ramp('#05060f', '#363a5c'), 'pat': 'cloth', 'noise': 0.2},
    'mr': {'ramp': ramp('#4e4b4c', '#ece8da'), 'noise': 0.15},
    'ob': {'ramp': ramp('#000000', '#1a1d2c'), 'noise': 0.1},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}
P = {
    'k': '#020208', 'd': '#0b0c1c', 'm': '#1c1f36', 'w': '#4c5280', 'W': '#8a92c4',
    'r': '#8c8780', 'R': '#c8c3b4', 'L': '#f4f0e4', 'c': '#5a5656',
    'g': '#9fc0ff', 'G': '#eef4ff',
}


def streaks(seed=0, rim=True):
    """裾の面: 上の縁に明るい線、下へ溶けて流れる縦の筋"""
    L = [0, 7, 0, 3, 0, 0, 11, 0, 5, 0, 0, 9, 0, 2, 0, 13, 0, 0, 6, 0]

    def fn(x, y, w, h):
        if rim and y == 0:
            return 'w'
        n = L[(x + seed) % len(L)]
        if n and h - y <= n:
            return 'k' if h - y <= n // 2 else 'd'
        return '.'
    return fn


def crater(seed=0):
    """月の岩の面: 縁の明るい線と、丸い窪み（暗い弧 + 明るい弧）"""
    cs = [(3, 3, 2), (9, 6, 3), (5, 10, 2), (13, 2, 1), (14, 11, 2)]

    def fn(x, y, w, h):
        if y == 0:
            return 'L'
        for cx, cy, r in cs:
            cx2, cy2 = (cx + seed * 5) % max(w, 1), (cy + seed * 3) % max(h, 1)
            d = (x - cx2) ** 2 + (y - cy2) ** 2
            if d <= r * r:
                return 'c' if (y - cy2) < 0 else 'r' if d < (r - 1) ** 2 else 'R'
        return '.'
    return fn


def model():
    b = []
    # ---- 裾: 12 枚の垂れ布を円に並べ、下ほど外へ開く（段の箱にしない）。中に芯
    b.append(Box('core', 'body', [-8.5, 0.5, -8.0], [8.5, 44.0, 6.0], 'rb'))
    for i in range(12):
        th = i * 30.0
        low = 0.2 if i % 2 == 0 else 2.2
        pn = Box(f'panel{i}', 'body', [-4.4, low, -9.6], [4.4, 40.0, -8.1], 'rb', rot=[-11.0 - (i % 3) * 1.5, th, 0], pivot=[0, 40.0, -0.8])
        for f in ('north', 'south'):
            draw(pn, f, streaks(i * 3), P)
        b.append(pn)
    torso = Box('torso', 'body', [-10.0, 30.5, -9.0], [10.0, 45.0, 7.0], 'ink')
    for f in ('north', 'south', 'east', 'west'):
        draw(torso, f, streaks(1, False), P)
    b.append(torso)
    # 裾の裂けた舌（四方へ垂れる透ける板。前後・左右とも）
    tongue = [
        'mmmmmmmmmmmm',
        'mmmmmmmmmmmm',
        'mmm.mmmm.mmm',
        'mm..mmm..mmm',
        'mm...mm...mm',
        'm....m....m.',
        'm.........m.',
    ]
    # 床の影だまり（裾の下に広がる薄い板。外の縁は裂けて透ける）
    pool = Box('pool', 'root', [-20.0, 0.0, -19.0], [20.0, 0.25, 17.0], 'rb', rim=False)

    def pool_fn(x, y, w, h):
        u, v = (x - w / 2 + 0.5) / (w / 2), (y - h / 2 + 0.5) / (h / 2)
        r = u * u + v * v
        ang = math.atan2(v, u)
        edge = 0.78 + 0.18 * math.sin(ang * 7) + 0.06 * math.sin(ang * 17)
        if r > edge:
            return ' '
        return 'd' if r > edge - 0.12 else 'k'
    draw(pool, 'up', pool_fn, P)
    draw(pool, 'down', lambda x, y, w, h: ' ', P)
    b.append(pool)
    # 屈んだ背の瘤と、胸の張り
    b.append(Box('chest', 'body', [-9.0, 40.0, -10.0], [9.0, 48.5, -2.0], 'ink'))
    b.append(Box('neck', 'body', [-5.0, 46.0, -9.0], [5.0, 52.5, 1.0], 'ink'))
    # 背骨に沿う月の岩の板（3 枚。下ほど小さい）
    for i, (y, s) in enumerate(((47.0, 3.2), (41.5, 2.6), (36.0, 2.0))):
        pl = Box(f'spine{i}', 'body', [-s, y - s, 6.8 + i * 0.6], [s, y + s, 9.8 + i * 0.6], 'mr', rot=[0, 0, 45], pivot=[0, y, 8.3])
        draw(pl, 'south', crater(i), P)
        b.append(pl)
    # ---- 肩の月の岩（左は大きな塊と浮く欠片、右は小さな塊）
    cragL = Box('crag_l', 'body', [-16.5, 42.0, -6.0], [-7.5, 51.0, 5.0], 'mr', rot=[8, -12, 14], pivot=[-11.0, 44.0, 0])
    cragL2 = Box('crag_l2', 'body', [-14.0, 49.0, -3.0], [-9.0, 54.0, 2.5], 'mr', rot=[-10, 20, -8], pivot=[-11.0, 50.0, 0])
    for bx, sd in ((cragL, 0), (cragL2, 2)):
        for f in ('north', 'south', 'east', 'west', 'up'):
            draw(bx, f, crater(sd + len(f)), P)
    b += [cragL, cragL2]
    for i, (c, s, r) in enumerate((([-15.5, 58.5, 0.5], 1.6, [20, 30, 10]), ([-19.0, 53.5, -2.0], 1.2, [-15, 10, 35]), ([-12.0, 61.5, 3.0], 1.0, [30, -20, 0]))):
        fl = Box(f'float{i}', 'body', [c[0] - s, c[1] - s, c[2] - s], [c[0] + s, c[1] + s, c[2] + s], 'mr', rot=r, pivot=c)
        b.append(fl)
    cragR = Box('crag_r', 'body', [7.5, 43.0, -4.5], [13.0, 48.5, 3.5], 'mr', rot=[-6, 10, -12], pivot=[10.0, 44.0, 0])
    for f in ('north', 'south', 'east', 'west', 'up'):
        draw(cragR, f, crater(3 + len(f)), P)
    b.append(cragR)
    # ---- 黒い珠（抱いた影）と、珠を囲む星灯りの輪（光る）
    oc = [0.0, 35.0, -20.5]
    for nm, d in (('orb', (4.6, 4.6, 4.6)), ('orb_y', (3.6, 5.6, 3.6)), ('orb_x', (5.6, 3.6, 3.6)), ('orb_z', (3.6, 3.6, 5.6))):
        b.append(Box(nm, 'body', [oc[0] - d[0], oc[1] - d[1], oc[2] - d[2]], [oc[0] + d[0], oc[1] + d[1], oc[2] + d[2]], 'ob', rim=False))

    def halo(x, y, w, h):
        u, v = (x - w / 2 + 0.5) / (w / 2), (y - h / 2 + 0.5) / (h / 2)
        r = math.sqrt(u * u + v * v)
        if 0.84 <= r <= 0.96:
            return 'G' if (int(math.degrees(math.atan2(v, u))) // 30) % 2 == 0 else 'g'
        if 0.72 <= r < 0.84 and (int(math.degrees(math.atan2(v, u)) + 15) // 45) % 2 == 0:
            return 'g'
        return ' '
    hb = Box('halo', 'body', [oc[0] - 8.0, oc[1] - 8.0, oc[2]], [oc[0] + 8.0, oc[1] + 8.0, oc[2]], 'cl', rim=False)
    draw(hb, 'north', halo, P, 'gG')
    draw(hb, 'south', halo, P, 'gG')
    b.append(hb)
    # ---- 頭巾（高く、先は左後ろへ折れる）と月の岩の仮面。頭巾の口の左右が前へ張り出して仮面を囲む
    b.append(Box('hood', 'head', [-6.8, 48.5, -10.0], [6.8, 59.5, 5.0], 'ink'))
    for nm, x0, x1 in (('flap_l', -7.6, -5.0), ('flap_r', 5.0, 7.6)):
        fl = Box(nm, 'head', [x0, 48.0, -13.6], [x1, 59.5, -6.0], 'ink')
        draw(fl, 'north', lambda x, y, w, h: 'W' if x in (0, w - 1) or y == 0 else '.', P)
        b.append(fl)
    b.append(Box('hood_brim', 'head', [-7.0, 58.0, -14.0], [7.0, 61.0, -6.0], 'ink', rot=[-10, 0, 0], pivot=[0, 59.5, -8.0]))
    b.append(seg('hood_tip', 'head', [0.0, 58.0, -2.0], [-2.6, 65.5, 1.5], 9.0, 9.0, 'ink'))
    b.append(seg('hood_tip2', 'head', [-2.2, 64.0, 1.0], [-5.4, 69.0, 5.0], 5.0, 5.0, 'ink'))
    b.append(seg('hood_tip3', 'head', [-5.0, 68.4, 4.6], [-8.6, 69.2, 8.6], 2.4, 2.4, 'ink'))
    b.append(Box('hood_void', 'head', [-5.2, 48.6, -10.3], [5.2, 58.4, -10.0], 'ob', rim=False))
    mask = Box('mask', 'head', [-4.6, 48.4, -12.4], [4.4, 58.6, -10.4], 'mr')

    def mask_fn(x, y, w, h):
        """新月の仮面: 暗い月の岩に、左の縁だけ細い三日月の光（の色。光らない）。目は斜めの細い切れ目"""
        u, v = (x - w / 2 + 0.5) / (w / 2), (y - h / 2 + 0.5) / (h / 2)
        out = abs(u) ** 2.6 + abs(v * 0.9) ** 2.6
        if out > 1.0:
            return 'k'
        if (x, y) in {(14, 0), (14, 1), (13, 2), (13, 3), (14, 4), (12, 5), (12, 6), (13, 7)}:
            return 'k'
        for x0, sl in ((3, 1), (10, -1)):
            if x0 <= x <= x0 + 4 and y == 8 + (sl * (x - x0 - 2) // 2):
                return 'k'
            if x0 <= x <= x0 + 4 and y == 9 + (sl * (x - x0 - 2) // 2):
                return 'm'
        cres = (u + 0.42) ** 2 + (v * 0.95) ** 2
        if out > 0.82 and u < 0.1:
            return 'L' if out > 0.92 else 'R'
        if cres > 0.85 and u < -0.15:
            return 'R'
        if (x - 11) ** 2 + (y - 14) ** 2 <= 3:
            return 'm' if y < 14 else 'r'
        if (x - 6) ** 2 + (y - 3) ** 2 <= 1:
            return 'm'
        return 'c' if out < 0.85 else 'r'
    draw(mask, 'north', mask_fn, P)
    b.append(mask)
    chip = Box('mask_chip', 'head', [5.6, 58.6, -14.2], [7.6, 60.6, -12.8], 'mr', rot=[10, -20, 25], pivot=[5.3, 57.9, -12.2])
    b.append(chip)
    # ---- 腕（左 = -X。右は鏡）。上の二本は珠の上から、下の二本は珠の下から抱える
    arms = (
        ('arm_l', [-11.0, 46.0, -4.0], [-16.0, 41.0, -12.5], [-6.0, 41.2, -20.5], 2.8),
        ('arm_l2', [-9.0, 36.0, -6.0], [-14.5, 28.5, -12.0], [-5.6, 28.6, -20.5], 2.4),
    )
    for bone, sh, el, hd, t in arms:
        k = bone[-1] if bone[-1] == '2' else ''
        up = seg(f'up{k}_l', bone, sh, el, t, t, 'ink')
        lo = seg(f'lo{k}_l', bone, el, hd, t * 0.85, t * 0.85, 'ink')
        bra = seg(f'bracer{k}_l', bone, [el[0] + (hd[0] - el[0]) * 0.3, el[1], el[2] + (hd[2] - el[2]) * 0.3],
                  [el[0] + (hd[0] - el[0]) * 0.7, el[1] + (hd[1] - el[1]) * 0.7, el[2] + (hd[2] - el[2]) * 0.7], t * 1.05, t * 1.05, 'mr')
        elb = Box(f'elbow{k}_l', bone, [el[0] - t * 0.55, el[1] - t * 0.55, el[2] - t * 0.55], [el[0] + t * 0.55, el[1] + t * 0.55, el[2] + t * 0.55], 'ink')
        palm = Box(f'palm{k}_l', bone, [hd[0] - 1.6, hd[1] - 1.0, hd[2] - 2.0], [hd[0] + 1.6, hd[1] + 1.0, hd[2] + 2.0], 'ink')
        b += [up, lo, bra, elb, palm]
        # 長い指 3 本（白い爪先）: 上の手は珠の上へ、下の手は珠の下から沿う
        sgn = -1 if k == '' else 1
        for j, dz in enumerate((-1.4, 0.0, 1.4)):
            a = [hd[0] + 1.2, hd[1], hd[2] + dz]
            c = [hd[0] + 3.4, hd[1] + sgn * 2.0, hd[2] + dz * 1.3]
            fg = seg(f'fing{k}{j}_l', bone, a, c, 0.8, 0.8, 'ink')
            cl = seg(f'claw{k}{j}_l', bone, c, [c[0] + 1.3, c[1] + sgn * 1.6, c[2]], 0.6, 0.6, 'mr')
            b += [fg, cl]
    by = {x.name: x for x in b}
    for x in list(b):
        if x.name.endswith('_l') and x.bone in ('arm_l', 'arm_l2'):
            b.append(mirror(x, x.name[:-2] + '_r', 'arm_r' if x.bone == 'arm_l' else 'arm_r2'))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    m = model()
    check(m, MATS)
    r = build(m, MATS, BONES, out / 'shadow_embracer_F.geo.json', out / 'shadow_embracer_F.png', 2,
              'geometry.shadow_embracer_lowpoly', glow_png=out / 'shadow_embracer_glow.png')
    print(r)
