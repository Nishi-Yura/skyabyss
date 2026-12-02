# -*- coding: utf-8 -*-
"""残り鎧（rift_armor）の箱の模型のラフ（12/02、手順 1。組 storm04）。
  python -I tools/models/mob/rift_armor_final.py <出力フォルダ>
月の世界・区画 4「下弦の淵」の敵（doc 46 の 4.6）。前の巡礼の空の鎧に月の砂が詰まったもの。前 120 度の大振り、前からの傷は半分。
形: 背を丸めた重い鎧。桶の大兜に折れた三日月の前立て（左の角だけ残る）、左の肩当てだけ大きな二枚重ね（右は小さい）。
胸は継ぎ目で割れた板、腰は横の板の草摺。背と脇に色あせた巡礼の陣羽織（裾は破れ）。右手に三日月の刃の長柄を斜めに構える。
色: 暗い青灰の鉄 / 色あせた生成りの布 / 刃と前立ては銀 / 中は闇 / 光る所は胸の板の継ぎ目と首の隙間からこぼれる月の砂（淡い青白。前の絵の色）。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, face_wh  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/rift_armor_lowpoly.geo.json'
PPU = 2

MATS = {
    'ir': {'ramp': ['#16181e', '#1d2028', '#252933', '#2e333e', '#383e4b', '#434a59', '#505868', '#5e6778'], 'pat': 'metal', 'noise': 0.4},
    'cl': {'ramp': ['#3f382c', '#4f4636', '#605541', '#72664d', '#85785b', '#988a6b', '#ab9d7d', '#bdb090'], 'pat': 'cloth', 'noise': 0.4},
    'sv': {'ramp': ['#4c525e', '#5f6672', '#747b87', '#8a919c', '#a1a7b1', '#b8bdc5', '#cfd3d9', '#e7eaee'], 'pat': 'metal', 'noise': 0.25},
    'dk': {'ramp': ['#06060a', '#09090f', '#0c0c14', '#101019', '#14141e', '#181823', '#1c1c28', '#20202d'], 'pat': 'plain', 'noise': 0.2},
    'gl': {'ramp': ['#7fb0ec', '#8fbcf0', '#a0c8f3', '#b2d4f6', '#c4dff9', '#d6e9fb', '#e8f3fd', '#f8fcff'], 'pat': 'plain', 'noise': 0.2, 'glow': True},
    'cc': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#06060a', 'i': '#2e333e', 'I': '#5e6778', 'j': '#1d2028', 'J': '#7c8597',
    'c': '#72664d', 'C': '#ab9d7d', 'x': '#3f382c', 'u': '#5a6a8a',
    's': '#a1a7b1', 'S': '#e7eaee', 'e': '#a0c8f3', 'E': '#eef7ff', 'p': '#5f553f',
}


def rody(name, bone, a, b, wx, wz, mat, **kw):
    """a から b へ伸びる角材。X と Z だけで回す（断面は転がらない）"""
    dx, dy, dz = (b[i] - a[i] for i in range(3))
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    ax = math.degrees(math.asin(max(-1, min(1, -dz / ln))))
    az = math.degrees(math.atan2(dx, dy))
    return Box(name, bone, [a[0] - wx / 2, a[1], a[2] - wz / 2], [a[0] + wx / 2, a[1] + ln, a[2] + wz / 2], mat,
               rot=[round(ax, 3), 0, round(az, 3)], pivot=list(a), **kw)


def px(b, face):
    return dict(zip(('north', 'south', 'east', 'west', 'up', 'down'), face_wh(b, PPU)))[face]


def canvas(w, h, ch='.'):
    return [[ch] * w for _ in range(h)]


def lines(c):
    return [''.join(r) for r in c]


def plate_seams(w, h, seed=0):
    """胸の板: 縁の線・横の継ぎ目 2 本と、そこから走る割れ目（光る月の砂）。割れ目は決まった折れ線"""
    c = canvas(w, h)
    for x in range(w):
        c[0][x] = 'J'
    for y in range(h):
        c[y][0] = 'I'
        c[y][w - 1] = 'j'
    for yy in (h // 3, (2 * h) // 3):
        for x in range(1, w - 1):
            c[yy][x] = 'e'
            c[yy - 1][x] = 'J' if c[yy - 1][x] == '.' else c[yy - 1][x]
            if yy + 1 < h:
                c[yy + 1][x] = 'j'
    # 割れ目: 右上から左下へ折れる 1 本と、左の短い 1 本
    pts = [(w - 4 - seed, 1), (w - 7 - seed, h // 3), (w // 2, h // 2), (w // 2 - 3, (2 * h) // 3), (w // 2 - 1, h - 2)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(abs(x1 - x0), abs(y1 - y0)) + 1
        for i in range(n + 1):
            x = int(round(x0 + (x1 - x0) * i / n))
            y = int(round(y0 + (y1 - y0) * i / n))
            if 0 < x < w - 1 and 0 < y < h - 1:
                c[y][x] = 'E'
    for i in range(5):
        x, y = 3 + i // 2, h // 3 + 1 + i
        if y < h - 1:
            c[y][x] = 'e'
    return lines(c)


def lames(w, h, step=3):
    """横の板の重ね（草摺・腕）: 板ごとに上の縁が明るく下が暗い"""
    c = canvas(w, h)
    for y in range(h):
        k = y % step
        for x in range(w):
            c[y][x] = 'J' if k == 0 else ('j' if k == step - 1 else '.')
    return lines(c)


def torn_hem(w, h):
    """破れた裾（透ける板）: 不揃いに垂れる布の帯と、ほつれ"""
    c = canvas(w, h)
    pattern = [h, h - 2, h - 1, h - 4, h, h - 3, h - 1, h - 2, h - 5, h - 1]
    for x in range(w):
        d = pattern[x % len(pattern)]
        for y in range(d):
            c[y][x] = 'c' if y < d - 1 else 'x'
    return lines(c)


def cloth_art(w, h):
    """陣羽織の背: 色あせた布の縦の襞（暗い線）と、背の上の大きな巡礼の三日月（藍）"""
    c = canvas(w, h)
    for y in range(h):
        c[y][0] = c[y][w - 1] = 'x'
        for x in range(3, w - 2, 5):
            c[y][x] = 'p'
            if x + 1 < w - 1:
                c[y][x + 1] = 'C'
    mid, cy, R = w // 2, h // 4 + 1, 5
    for dy in range(-R, R + 1):
        for dx in range(-R, R + 1):
            r = dx * dx + dy * dy
            r2 = (dx - 2.5) ** 2 + (dy + 0.5) ** 2
            if r <= R * R and r2 > (R - 1) ** 2 * 0.8 and 0 <= cy + dy < h and 0 <= mid + dx < w:
                c[cy + dy][mid + dx] = 'u'
    return lines(c)


def model():
    b = []
    # ---- 脚（左。右は鏡）
    leg = [
        Box('cuisse_l', 'leg_l', [-4.8, 8.8, -2.6], [-0.4, 17.4, 2.4], 'ir'),
        Box('poleyn_l', 'leg_l', [-5.1, 7.6, -3.6], [-0.1, 10.8, 1.6], 'ir'),
        Box('greave_l', 'shin_l', [-4.6, 1.8, -2.6], [-0.8, 9.0, 1.8], 'ir'),
        Box('sabaton_l', 'shin_l', [-5.0, 0.0, -4.8], [-0.4, 2.2, 2.0], 'ir'),
    ]
    w, h = px(leg[0], 'north')
    leg[0].tiles = [(('north', 'south', 'east', 'west'), ['J', 'j'], P, '', 6)]
    leg[1].art = {'north': (['JJJJJJJJJJ', 'IiiikkiiiI', 'IiikkkkiiI', 'IiiikkiiiI', 'jjjjjjjjjj', 'jjjjjjjjjj'], P, '')}
    w, h = px(leg[3], 'up')
    leg[3].art = {'up': (lames(w, h, 3), P, '')}
    for x in leg:
        b += [x, mirror(x, x.name[:-2] + '_r', x.bone.replace('_l', '_r'))]

    # ---- 腰: 横の板の草摺（前は少し開く）と脇の陣羽織
    fa = Box('faulds', 'body', [-5.8, 12.4, -3.6], [5.8, 18.8, 3.4], 'ir')
    w, h = px(fa, 'north')
    fa.art = {f: (lames(*px(fa, f), 3), P, '') for f in ('north', 'south', 'east', 'west')}
    tf = Box('fauld_f', 'body', [-4.6, 9.4, -4.4], [4.6, 13.0, -3.6], 'ir', rot=[-12, 0, 0], pivot=[0, 13, -3.8])
    tf.art = {'north': (lames(*px(tf, 'north'), 3), P, '')}
    side = Box('surcoat_l', 'body', [-6.6, 6.0, -2.6], [-6.0, 18.6, 3.0], 'cl', rot=[0, 0, -6], pivot=[-6.2, 18.6, 0])
    side.art = {f: (['x' * px(side, f)[0]] + ['.' * px(side, f)[0]] * (px(side, f)[1] - 1), P, '') for f in ('east', 'west')}
    sh = Box('surcoat_l_hem', 'body', [-6.65, 2.6, -2.6], [-6.65, 6.2, 3.0], 'cc', rot=[0, 0, -6], pivot=[-6.2, 18.6, 0], rim=False,
             art={'west': (torn_hem(11, 7), P, ''), 'east': (torn_hem(11, 7), P, '')})
    b += [fa, tf, side, mirror(side, 'surcoat_r'), sh, mirror(sh, 'surcoat_r_hem')]

    # ---- 胸: 割れた板（継ぎ目が光る）・首の闇の隙間・背の陣羽織
    bp = Box('breast', 'chest', [-6.6, 18.4, -4.4], [6.6, 30.4, 3.8], 'ir')
    w, h = px(bp, 'north')
    bp.art = {'north': (plate_seams(w, h), P, 'eE'), 'south': (plate_seams(w, h, 3), P, 'eE')}
    pl = Box('plastron', 'chest', [-4.0, 22.0, -5.2], [4.0, 29.6, -4.2], 'ir', rot=[-6, 0, 0], pivot=[0, 29.6, -4.4])
    pl.art = {'north': (['JJJJJJJJJJJJJJJJ', 'IJ............jI', 'I..............j', 'I......JJ......j', 'I......Ij......j',
                         'I......Ij......j', 'I......Ij......j', 'I......Ij......j', 'I......Ij......j', 'I......Ij......j',
                         'I..............j', 'I..............j', 'jjjjjjjjjjjjjjjj', 'jjjjjjjjjjjjjjjj', 'jjjjjjjjjjjjjjjj'], P, '')}
    neck = Box('neck_void', 'chest', [-3.0, 29.8, -2.6], [3.0, 31.6, 2.6], 'dk',
               art={f: (['kkkkkkkkkkkk', 'kEkkkekkkEkk', 'kkekkkkEkkek'], P, 'eE') for f in ('north', 'south', 'east', 'west', 'up')})
    gorget = Box('gorget', 'chest', [-4.2, 28.8, -3.6], [4.2, 30.4, 3.2], 'ir')
    back = Box('surcoat_back', 'chest', [-5.6, 8.0, 3.8], [5.6, 29.6, 4.6], 'cl', rot=[8, 0, 0], pivot=[0, 29.6, 4.0])
    w, h = px(back, 'south')
    back.art = {'south': (cloth_art(w, h), P, ''), 'north': (cloth_art(w, h), P, '')}
    hem = Box('surcoat_back_hem', 'chest', [-5.6, 4.0, 4.65], [5.6, 8.2, 4.65], 'cc', rot=[8, 0, 0], pivot=[0, 29.6, 4.0], rim=False,
              art={'south': (torn_hem(22, 8), P, ''), 'north': (torn_hem(22, 8), P, '')})
    for x in (bp, neck, gorget):
        x.rot, x.pivot = [8, 0, 0], [0, 21, 0]
    pl.rot, pl.pivot = [14, 0, 0], [0, 21, 0]
    for x in (back, hem):
        x.rot, x.pivot = [9, 0, 0], [0, 29.6, 4.0]
    b += [bp, pl, neck, gorget, back, hem]

    # ---- 頭: 桶の大兜・目の横の隙間（暗い）・息の穴・折れた三日月の前立て（左の角だけ長い）
    helm = Box('helm', 'head', [-3.4, 30.8, -3.6], [3.4, 38.8, 3.6], 'ir')
    w, h = px(helm, 'north')
    hn = canvas(w, h)
    for x in range(w):
        hn[0][x] = 'J'
    for x in range(1, w - 1):
        if x != w // 2 and x != w // 2 - 1:
            hn[6][x] = 'k'
            hn[7][x] = 'k'
            hn[5][x] = 'J'
    for y in range(1, h):
        hn[y][w // 2 - 1] = 'J'
        hn[y][w // 2] = 'j'
    for y in (10, 12):
        for x in (3, 5, w - 4, w - 6):
            hn[y][x] = 'k'
    helm.art = {'north': (lines(hn), P, '')}
    b += [
        helm,
        Box('helm_cap', 'head', [-3.0, 38.8, -3.2], [3.0, 40.0, 3.2], 'ir'),
        Box('helm_band', 'head', [-3.6, 35.0, -3.8], [3.6, 35.8, 3.8], 'ir'),
    ]
    base = (0.0, 38.4, -4.0)
    crest = [
        Box('crest_base', 'head', [-1.2, 37.6, -4.4], [1.2, 39.4, -3.4], 'sv'),
        rody('crest_l1', 'head', [-0.6, 38.6, -3.9], [-3.6, 41.8, -3.9], 1.6, 1.0, 'sv'),
        rody('crest_l2', 'head', [-3.4, 41.4, -3.9], [-4.4, 45.6, -3.9], 1.4, 1.0, 'sv'),
        rody('crest_l3', 'head', [-4.3, 45.2, -3.9], [-3.4, 48.2, -3.9], 1.0, 1.0, 'sv'),
        rody('crest_r1', 'head', [0.6, 38.6, -3.9], [3.0, 41.2, -3.9], 1.6, 1.0, 'sv'),
        Box('crest_r_break', 'head', [2.4, 40.6, -4.4], [3.8, 41.8, -3.4], 'sv', rot=[0, 0, 30], pivot=[3.0, 41.2, -3.9],
            art={'up': (['ss.', 'sSs'], P, '')}),
    ]
    b += crest

    # ---- 腕: 左の肩当ては大きな二枚重ね、右は小さい（非対称）
    b += [
        Box('paul_l0', 'arm_l', [-11.4, 26.2, -4.8], [-5.0, 31.8, 4.4], 'ir', rot=[0, 0, -12], pivot=[-5.6, 30.4, 0]),
        Box('paul_l1', 'arm_l', [-11.8, 23.6, -4.2], [-6.0, 27.0, 3.8], 'ir', rot=[0, 0, -20], pivot=[-6.2, 27.0, 0]),
        Box('paul_l_rim', 'arm_l', [-11.6, 31.2, -4.9], [-5.2, 32.2, 4.5], 'sv', rot=[0, 0, -12], pivot=[-5.6, 30.4, 0]),
        Box('paul_r0', 'arm_r', [5.4, 26.8, -3.6], [9.8, 30.8, 3.4], 'ir', rot=[0, 0, 10], pivot=[5.8, 30.0, 0]),
    ]
    for nm in ('paul_l0', 'paul_l1', 'paul_r0'):
        x = [q for q in b if q.name == nm][0]
        x.art = {f: (lames(*px(x, f), 3), P, '') for f in ('north', 'south')}
    for s_, bone, fb in ((-1, 'arm_l', 'fore_l'), (1, 'arm_r', 'fore_r')):
        tag = 'l' if s_ < 0 else 'r'
        ua = Box(f'rerebrace_{tag}', bone, [-8.6, 21.6, -2.0], [-5.0, 28.8, 1.8], 'ir')
        if s_ > 0:
            ua = mirror(ua, f'rerebrace_{tag}', bone)
        ua.tiles = [(('north', 'south', 'east', 'west'), ['J', 'j'], P, '', 5)]
        b.append(ua)
    # 前腕: 左は前へ内へ（柄に添える）、右は下へ前へ（柄を握る）
    b += [
        Box('couter_l', 'fore_l', [-9.0, 20.6, -2.6], [-5.6, 24.0, 1.2], 'ir'),
        rody('vambrace_l', 'fore_l', [-7.2, 22.6, -1.0], [-2.4, 16.8, -5.4], 3.4, 3.4, 'ir'),
        Box('gaunt_l', 'fore_l', [-3.6, 15.2, -7.0], [-0.6, 18.4, -4.0], 'ir'),
        Box('couter_r', 'fore_r', [5.6, 20.6, -2.6], [9.0, 24.0, 1.2], 'ir'),
        rody('vambrace_r', 'fore_r', [7.2, 22.6, -1.0], [5.6, 16.6, -4.4], 3.4, 3.4, 'ir'),
        Box('gaunt_r', 'fore_r', [3.8, 14.4, -6.4], [7.2, 18.0, -2.8], 'ir'),
    ]

    # ---- 三日月の刃の長柄（右手で斜めに構える）。縦に組み、全部を同じ回しで柄の向きへ倒す
    G = (5.4, 16.2, -4.6)
    d = (-11.2, 37.0, -15.2)
    ln = math.sqrt(sum(v * v for v in d))
    ax = round(math.degrees(math.asin(-d[2] / ln)), 3)
    az = round(math.degrees(math.atan2(d[0], d[1])), 3)

    def g(name, x0, y0, z0, x1, y1, z1, mat, **kw):
        return Box(name, 'glaive', [G[0] + x0, G[1] + y0, G[2] + z0], [G[0] + x1, G[1] + y1, G[2] + z1], mat,
                   rot=[ax, 0, az], pivot=list(G), **kw)
    b += [
        g('shaft', -0.6, -11.0, -0.6, 0.6, 20.0, 0.6, 'ir',
          art={f: (['ij'] * 62, P, '') for f in ('north', 'south', 'east', 'west')}),
        g('pommel', -0.9, -12.6, -0.9, 0.9, -10.8, 0.9, 'sv'),
        g('wrap', -0.75, -2.0, -0.75, 0.75, 3.0, 0.75, 'cl'),
        g('collar', -1.0, 19.0, -1.0, 1.0, 20.8, 1.0, 'sv'),
        g('socket', -0.6, 20.8, -2.2, 0.6, 23.4, 0.7, 'sv'),
        g('spike', -0.4, 23.4, -0.5, 0.4, 26.4, 0.5, 'sv'),
    ]
    # 刃: 柄の頭に膨らみを付け、上と下の角が前（-Z）へ反る三日月。厚さ 0 の板に描く（東の面は左が後ろ +Z。絵の左 = 柄の側）
    W_, H_ = 20, 40
    cres = canvas(W_, H_)
    cx, cy = 22.0, 20.0            # 外の円の中心（後ろ寄り）
    for y in range(H_):
        for x in range(W_):
            u = x                     # 後ろ（柄）からの距離: 膨らみが柄に付き、角が前へ反る
            ro = ((u - 2 - 7.5) / 9.5) ** 2 + ((y - cy) / 19.5) ** 2
            ri = ((u - 6 - 9.0) / 9.0) ** 2 + ((y - cy) / 15.0) ** 2
            if ro <= 1.0 and ri > 1.0:
                edge = ro > 0.82
                cres[y][x] = 'S' if edge else 's'
    cw = lines(cres)
    b.append(g('blade', 0, 10.0, -10.4, 0, 30.0, -0.4, 'cc', rim=False,
               art={'east': (cw, P, ''), 'west': ([ln[::-1] for ln in cw], P, '')}))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'rift_armor_F.geo.json', out / 'rift_armor_F.png', PPU,
              'geometry.rift_armor_lowpoly', glow_png=out / 'rift_armor_glow.png')
    print(r)
