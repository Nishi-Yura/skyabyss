# -*- coding: utf-8 -*-
"""羽の番人（plume_warden）の箱の模型のラフ（12/02、手順 1。組 storm04）。
  python -I tools/models/mob/plume_warden_final.py <出力フォルダ>
雲海の島（終章、doc 50）の番兵の抜け殻。槍を下げて構え、まっすぐ突っ込む。前は -Z、骨は今の geo のまま。
形: 細く背の高い騎士。鳥の嘴の面頬の兜に、左右へ畳んだ翼の飾りと後ろへ流れる羽の前立て。肩は金の板と羽の重ね。
背は肩から脛まで三段の羽の外套（高い羽の襟）。左腕に三日月の盾（弧の 5 節）、右手に長い槍（羽の鍔）。腰は羽の草摺。
色: 淡い金の鎧 / 白い羽（青みの影）/ 暗い藍の下衣と抜け殻の中の闇 / 光る所は槍の穂先だけ（淡い空色。物語の「光の矢印」の突進）。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, face_wh  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/plume_warden_lowpoly.geo.json'
PPU = 2

MATS = {
    'au': {'ramp': ['#4e3b20', '#6a5229', '#866a33', '#a2843f', '#bc9d4f', '#d2b565', '#e3ca84', '#f1dfa6'], 'pat': 'metal', 'noise': 0.35},
    'fw': {'ramp': ['#6f7689', '#8a91a3', '#a5abba', '#bcc1cd', '#cfd3dc', '#dee1e7', '#eceef2', '#f9fafb'], 'pat': 'plain', 'noise': 0.3},
    'sl': {'ramp': ['#191c2b', '#212538', '#2a2f45', '#333a53', '#3d4562', '#485171', '#545e80', '#626d91'], 'pat': 'cloth', 'noise': 0.3},
    'dk': {'ramp': ['#07080d', '#0b0c13', '#0f1119', '#14161f', '#191b26', '#1e212d', '#232734', '#292d3b'], 'pat': 'plain', 'noise': 0.2},
    'gl': {'ramp': ['#4fb4d6', '#62c2e0', '#78cfe8', '#8ddaee', '#a3e4f3', '#b9edf7', '#cff5fb', '#e8fcff'], 'pat': 'plain', 'noise': 0.2, 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#14161f', 'd': '#6a5229', 'D': '#4e3b20', 'g': '#bc9d4f', 'G': '#f1dfa6', 'h': '#e3ca84',
    'w': '#f9fafb', 'W': '#dee1e7', 'v': '#bcc1cd', 'V': '#8a91a3', 'n': '#6f7689',
    's': '#333a53', 'S': '#545e80', 'e': '#a3e4f3', 'E': '#e8fcff',
}


def rod(name, bone, a, b, wx, wz, mat, **kw):
    """a から b へ伸びる角材。X と Z だけで回す（断面が転がらない）。wx は X の幅、wz は Z の幅（回す前）"""
    dx, dy, dz = (b[i] - a[i] for i in range(3))
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    ax = math.degrees(math.asin(max(-1, min(1, -dz / ln))))
    az = math.degrees(math.atan2(dx, dy))
    return Box(name, bone, [a[0] - wx / 2, a[1], a[2] - wz / 2], [a[0] + wx / 2, a[1] + ln, a[2] + wz / 2], mat,
               rot=[round(ax, 3), 0, round(az, 3)], pivot=list(a), **kw)


def canvas(w, h, ch='.'):
    return [[ch] * w for _ in range(h)]


def lines(c):
    return [''.join(r) for r in c]


def px(b, face):
    return dict(zip(('north', 'south', 'east', 'west', 'up', 'down'), face_wh(b, PPU)))[face]


# ---- 絵 ----

def breast_art(w, h):
    """胸板の前: 縁の明るい線、真ん中の稜、胸に開いた翼の紋（金の暗い線）"""
    c = canvas(w, h)
    for x in range(w):
        c[0][x] = 'G'
    for y in range(h):
        c[y][0] = c[y][w - 1] = 'h'
    mid = w // 2
    for y in range(1, h - 1):
        c[y][mid - 1] = 'G'
        c[y][mid] = 'd'
    # 翼の紋: 胸の上 1/3 から斜め下へ伸びる羽の線 3 本ずつ
    for k, (y0, ln) in enumerate(((3, 7), (6, 6), (9, 4))):
        for i in range(ln):
            for sx in (-1, 1):
                x = mid + sx * (2 + i) - (1 if sx < 0 else 0)
                y = y0 + i // 2
                if 0 < x < w - 1 and 0 < y < h - 1:
                    c[y][x] = 'D'
                    if y - 1 > 0:
                        c[y - 1][x] = 'G' if c[y - 1][x] == '.' else c[y - 1][x]
    for x in range(w):
        c[h - 1][x] = 'D'
    return lines(c)


def chevron_art(w, h):
    """胸板: 縁の線と、胸の真ん中から左右の肩へ開く白い羽の V（2 段）"""
    c = canvas(w, h)
    for x in range(w):
        c[0][x] = 'G'
        c[h - 1][x] = 'D'
    mid = w / 2 - 0.5
    for k, y0 in enumerate((h - 4, h - 8)):
        for x in range(1, w - 1):
            y = y0 - int(abs(x - mid) * 0.6)
            if 1 <= y < h - 1:
                c[y][x] = 'w' if k == 0 else 'W'
                if y + 1 < h - 1:
                    c[y + 1][x] = 'V'
    return lines(c)


def tabard_art(w, h):
    """前垂れ: 金の縁と、真ん中の羽の軸、羽の段"""
    c = [list(r) for r in feather_rows(w, h, 4)]
    for y in range(h):
        c[y][0] = c[y][w - 1] = 'g'
        c[y][w // 2] = 'h'
    for x in range(w):
        c[0][x] = 'G'
    return lines(c)


def point_art(w, h):
    """前垂れの先の三角（透ける板）"""
    c = canvas(w, h)
    for y in range(h):
        half = (w // 2) * (h - y) // h
        for x in range(w // 2 - half, w // 2 + half):
            c[y][x] = 'g' if x in (w // 2 - half, w // 2 + half - 1) else 'W'
    return lines(c)


def feather_rows(w, h, step=4):
    """羽を重ねた外套の面: 段ごとに半分ずらした羽の先（明るい羽・影の線・軸）"""
    c = canvas(w, h, 'W')
    for y in range(h):
        row = y // step
        off = (row % 2) * 2
        for x in range(w):
            cx = (x + off) % 4
            cy = y % step
            if cy == step - 1:
                c[y][x] = 'V' if cx in (0, 3) else 'v'
            elif cy == 0:
                c[y][x] = 'w'
            elif cx == 0:
                c[y][x] = 'v'
    return lines(c)


def fringe(w, h):
    """羽の裾（透ける板）: 尖った羽の先が並ぶ"""
    c = canvas(w, h)
    for x in range(w):
        k = x % 4
        tip = {0: h, 1: h - 2, 2: h - 1, 3: h - 3}[k]
        for y in range(tip):
            c[y][x] = 'W' if k != 0 else 'v'
        if tip > 0:
            c[tip - 1][x] = 'V' if k != 0 else 'n'
    return lines(c)


def wing_art(w, h, back=True):
    """兜の脇・槍の鍔の畳んだ翼（透ける板、東の面。左が前）: 根元が前の下、先が後ろの上へ伸びる羽 4 枚"""
    c = canvas(w, h)
    for k in range(4):
        y0 = h - 1 - k * (h // 5)
        ln = w - k * (w // 6)
        for i in range(ln):
            x = i if back else w - 1 - i
            y = y0 - (i * (h // 2)) // max(1, w)
            for t in range(2):
                yy = y - t
                if 0 <= yy < h and 0 <= x < w:
                    c[yy][x] = 'w' if t == 1 else ('V' if i > ln - 3 else 'W')
    for y in range(h):
        for x in range(2):
            xx = x if back else w - 1 - x
            if c[y][xx] != '.':
                c[y][xx] = 'g'
    return lines(c)


def crest_art(w, h):
    """前立ての羽（透ける板、東の面。左が前）: 前の低い所から後ろの上へ扇に開く白い羽、軸は金"""
    c = canvas(w, h)
    for k in range(6):
        ang = math.radians(25 + k * 11)
        for r in range(int(min(w, h) * (0.55 + 0.08 * (k % 3))) + 4):
            x = int(2 + r * math.cos(ang) * w / h * 0.95)
            y = int(h - 2 - r * math.sin(ang))
            for t in (-1, 0, 1):
                yy = y + t
                if 0 <= x < w and 0 <= yy < h:
                    c[yy][x] = 'g' if t == 0 and r < 3 else ('w' if t == -1 else ('W' if t == 0 else 'v'))
    return lines(c)


def visor_art(w, h):
    """面頬の前: 目の暗い横の隙間（光らない。抜け殻の中の闇）と、嘴の稜"""
    c = canvas(w, h)
    ey = h // 3
    for x in range(1, w - 1):
        c[ey][x] = 'k'
        c[ey - 1][x] = 'G'
    mid = w // 2
    for y in range(ey + 1, h):
        c[y][mid - 1] = 'G'
        c[y][mid] = 'd'
    for y in range(ey + 2, h, 2):
        for x in (2, w - 3):
            c[y][x] = 'k'
    return lines(c)


def model():
    b = []
    # ---- 脚（左。右は鏡）
    leg = [
        Box('thigh_l', 'leg_l', [-3.6, 9.4, -1.8], [-0.5, 17.4, 1.6], 'sl'),
        Box('knee_l', 'leg_l', [-3.9, 8.2, -2.7], [-0.2, 10.8, 1.2], 'au'),
        Box('greave_l', 'leg_l', [-3.6, 1.6, -2.2], [-0.5, 8.6, 1.5], 'au'),
        Box('sabaton_l', 'leg_l', [-3.8, 0, -4.0], [-0.3, 2.0, 1.7], 'au'),
        Box('toe_l', 'leg_l', [-3.0, 0, -5.8], [-1.1, 1.2, -3.8], 'au'),
        Box('spur_l', 'leg_l', [-2.4, 0.4, 1.6], [-1.7, 1.4, 3.2], 'au'),
    ]
    leg[1].art = {'north': (['GGGGGGG', 'hddddhh', 'hdGGdhh', 'hdGGdhh', 'DDDDDDD'], P, '')}
    for x in leg:
        b += [x, mirror(x, x.name[:-2] + '_r', 'leg_r')]

    # ---- 胴
    # 胸は広く・腹は細く（逆三角）。胸に白い羽の V の紋、腹は横の板の継ぎ目
    chest = Box('chest', 'body', [-4.9, 23.6, -3.3], [4.9, 29.2, 2.6], 'au')
    cw_, ch_ = px(chest, 'north')
    chest.art = {'north': (chevron_art(cw_, ch_), P, ''), 'south': (chevron_art(cw_, ch_), P, '')}
    ab = Box('abdomen', 'body', [-3.7, 19.2, -2.7], [3.7, 23.8, 2.2], 'au')
    ab.tiles = [(('north', 'south', 'east', 'west'), ['D'], P, '', 4)]
    b += [
        Box('hips', 'body', [-3.9, 14.6, -2.3], [3.9, 19.6, 2.1], 'sl'),
        Box('belt', 'body', [-4.1, 18.2, -2.6], [4.1, 19.6, 2.4], 'au'),
        chest, ab,
        Box('gorget', 'body', [-3.0, 28.6, -2.7], [3.0, 31.0, 2.1], 'au'),
    ]
    # 前垂れ（白い羽の布に金の縁。膝まで）と、左右の羽の草摺
    tab = Box('tabard_f', 'body', [-2.5, 7.6, -3.0], [2.5, 18.6, -2.5], 'fw', rot=[-5, 0, 0], pivot=[0, 18.6, -2.7])
    tw, th_ = px(tab, 'north')
    tab.art = {'north': (tabard_art(tw, th_), P, ''), 'south': (tabard_art(tw, th_), P, '')}
    b.append(tab)
    b.append(Box('tabard_tip', 'body', [-2.5, 5.4, -3.2], [2.5, 7.8, -3.2], 'cl', rot=[-5, 0, 0], pivot=[0, 18.6, -2.7], rim=False,
                 art={'north': (point_art(10, 5), P, ''), 'south': (point_art(10, 5), P, '')}))
    ts = Box('tasset_sl', 'body', [-4.6, 11.6, -2.4], [-3.8, 16.0, 2.2], 'fw', rot=[0, 0, -12], pivot=[-4.2, 16.0, 0])
    w, h = px(ts, 'west')
    ts.art = {'west': (feather_rows(w, h, 3), P, ''), 'east': (feather_rows(w, h, 3), P, '')}
    tf = Box('tasset_fl', 'body', [-4.6, 9.6, -2.4], [-4.6, 11.8, 2.2], 'cl', rot=[0, 0, -12], pivot=[-4.2, 16.0, 0], rim=False,
             art={'west': (fringe(10, 4), P, ''), 'east': (fringe(10, 4), P, '')})
    b += [ts, mirror(ts, 'tasset_sr'), tf, mirror(tf, 'tasset_fr')]

    # ---- 頭: 兜・嘴の面頬・翼の飾り・羽の前立て
    helm = Box('helm', 'head', [-2.5, 31.0, -2.6], [2.5, 37.0, 2.8], 'au')
    visor = Box('visor', 'head', [-2.2, 31.2, -4.0], [2.2, 36.2, -2.4], 'au')
    vw, vh = px(visor, 'north')
    visor.art = {'north': (visor_art(vw, vh), P, '')}
    b += [
        helm, visor,
        # 嘴: 面頬から前の下へ垂れる長い楔
        Box('beak', 'head', [-1.0, 30.8, -7.6], [1.0, 32.8, -3.6], 'au', rot=[22, 0, 0], pivot=[0, 32.8, -3.6],
            art={'up': (['GGGG', 'hGGh', 'hGGh', 'hddh', 'hddh', 'hddh', 'hddh', 'DDDD'], P, '')}),
        Box('helm_top', 'head', [-2.1, 37.0, -2.2], [2.1, 38.4, 2.4], 'au'),
        Box('brow', 'head', [-2.7, 35.6, -3.4], [2.7, 36.6, -2.0], 'au'),
        Box('neckguard', 'head', [-2.4, 30.2, 2.2], [2.4, 32.8, 3.8], 'au', rot=[-14, 0, 0], pivot=[0, 32.8, 3.0]),
    ]
    cw = crest_art(32, 26)
    b.append(Box('crest', 'head', [0, 36.6, -2.4], [0, 49.6, 13.6], 'cl', rim=False,
                 art={'east': (cw, P, ''), 'west': ([ln[::-1] for ln in cw], P, '')}))
    hw = wing_art(16, 14)
    wing_l = Box('hwing_l', 'head', [-2.6, 32.4, -1.0], [-2.6, 42.4, 7.0], 'cl', rot=[0, -22, 0], pivot=[-2.6, 34, -1.0], rim=False,
                 art={'west': ([ln[::-1] for ln in hw], P, ''), 'east': (hw, P, '')})
    b += [wing_l, mirror(wing_l, 'hwing_r')]

    # ---- 外套（背の三段の羽と高い襟）
    m = []
    collar = Box('collar', 'mantle', [-4.8, 28.0, 1.6], [4.8, 33.6, 3.6], 'fw', rot=[-14, 0, 0], pivot=[0, 28.0, 2.4])
    m.append(collar)
    for i, (y0, y1, z0, tilt) in enumerate(((22.0, 30.0, 2.4, -2), (16.0, 23.0, 3.0, -6), (9.6, 17.0, 3.6, -9))):
        wdt = 5.4 - i * 0.2
        t = Box(f'cloak{i}', 'mantle', [-wdt, y0, z0], [wdt, y1, z0 + 1.2], 'fw', rot=[tilt, 0, 0], pivot=[0, y1, z0])
        w, h = px(t, 'south')
        t.art = {'south': (feather_rows(w, h), P, ''), 'north': (feather_rows(w, h), P, '')}
        m.append(t)
    w, h = px(collar, 'south')
    collar.art = {'south': (feather_rows(w, h, 3), P, ''), 'north': (feather_rows(w, h, 3), P, '')}
    fr2 = fringe(20, 6)
    m.append(Box('cloak_hem', 'mantle', [-4.8, 6.4, 4.2], [4.8, 9.8, 4.2], 'cl', rot=[-9, 0, 0], pivot=[0, 17.0, 3.6], rim=False,
                 art={'south': (fr2, P, ''), 'north': (fr2, P, '')}))
    # 外套の脇の垂れ（左右）
    side = Box('drape_l', 'mantle', [-5.8, 14.0, 0.6], [-5.0, 29.0, 3.8], 'fw', rot=[0, 0, 4], pivot=[-5.4, 29.0, 2.0])
    w, h = px(side, 'west')
    side.art = {'west': (feather_rows(w, h), P, ''), 'east': (feather_rows(w, h), P, '')}
    m += [side, mirror(side, 'drape_r')]
    b += m

    # ---- 腕（左。右は鏡）: 金の肩板の下に羽の重ね
    # 肩: 外へ下がる金の板 3 枚の重ね（羽の段のよう）
    arm = [
        Box('paul0_l', 'arm_l', [-8.2, 28.8, -3.0], [-4.0, 31.4, 2.8], 'au', rot=[0, 0, -14], pivot=[-4.6, 30.4, 0]),
        Box('paul1_l', 'arm_l', [-8.9, 27.0, -2.8], [-4.6, 29.4, 2.6], 'au', rot=[0, 0, -22], pivot=[-4.8, 29.0, 0]),
        Box('paul2_l', 'arm_l', [-9.4, 25.2, -2.6], [-5.2, 27.6, 2.4], 'fw', rot=[0, 0, -30], pivot=[-5.2, 27.6, 0]),
        Box('upperarm_l', 'arm_l', [-7.0, 22.0, -1.5], [-4.6, 27.4, 1.4], 'sl'),
        Box('vambrace_l', 'arm_l', [-7.4, 17.2, -1.9], [-4.3, 22.6, 1.7], 'au'),
        Box('cuff_l', 'arm_l', [-7.7, 21.6, -2.2], [-4.0, 22.8, 2.0], 'au'),
        Box('hand_l', 'arm_l', [-7.1, 15.4, -1.5], [-4.6, 17.4, 1.4], 'sl'),
    ]
    for k in (0, 1):
        w, h = px(arm[k], 'up')
        arm[k].art = {'up': (['G' * w] + ['h' + 'g' * (w - 2) + 'h'] * (h - 2) + ['D' * w], P, '')}
    w, h = px(arm[2], 'north')
    arm[2].tiles = [(('north', 'south', 'east', 'west'), ['wVWv'], P, '', -1)]
    for x in arm:
        b += [x, mirror(x, x.name[:-2] + '_r', 'arm_r')]

    # ---- 三日月の盾（左腕の外。弧の 5 節、腹が前、角が後ろの上下）
    cy, cz, R = 19.5, 3.4, 8.2
    pts = []
    for k in range(6):
        th = math.radians(-72 + k * 28.8)
        pts.append((cy + R * math.sin(th), cz - R * math.cos(th)))
    widths = (1.4, 2.4, 3.0, 3.0, 2.4, 1.4)
    for k in range(5):
        (y0, z0), (y1, z1) = pts[k], pts[k + 1]
        wz = (widths[k] + widths[k + 1]) / 2
        # 継ぎ目を沈める: 両端を少し伸ばす
        ey, ez = (y1 - y0) * 0.08, (z1 - z0) * 0.08
        r_ = rod(f'shield{k}', 'shield', [-8.3, y0 - ey, z0 - ez], [-8.3, y1 + ey, z1 + ez], 1.2, wz, 'au')
        w, h = px(r_, 'west')
        face = ['G' + 'w' * (w - 3) + 'gD' if w > 3 else 'G' * w] * h
        r_.art = {'west': (face, P, ''), 'east': (face, P, '')}
        b.append(r_)
    b += [
        Box('shield_boss', 'shield', [-9.2, 17.6, -5.6], [-8.0, 21.4, -3.0], 'au',
            art={'west': (['GGGGG', 'hDDDh', 'hDGDh', 'hDGDh', 'hDGDh', 'hDDDh', 'DDDDD', 'DDDDD'], P, '')}),
        Box('shield_strap', 'shield', [-8.2, 18.6, -3.2], [-7.0, 20.4, 0.4], 'sl'),
    ]

    # ---- 槍（右手。穂先が光る。鍔に羽）
    lx, lz = 6.6, -2.6
    b += [
        Box('shaft', 'lance', [lx - 0.55, 4.6, lz - 0.55], [lx + 0.55, 40.0, lz + 0.55], 'sl',
            art={f: (['s', 'S'] * 36, P, '') for f in ('north', 'south', 'east', 'west')}),
        Box('butt', 'lance', [lx - 0.8, 3.4, lz - 0.8], [lx + 0.8, 5.2, lz + 0.8], 'au'),
        Box('band1', 'lance', [lx - 0.8, 24.0, lz - 0.8], [lx + 0.8, 25.0, lz + 0.8], 'au'),
        Box('guard', 'lance', [lx - 0.9, 39.4, lz - 1.8], [lx + 0.9, 40.8, lz + 1.8], 'au'),
        # 穂先: 45 度に回した四角（菱形の葉）と、その上の細い針
        Box('blade_leaf', 'lance', [lx - 0.4, 40.0, lz - 1.6], [lx + 0.4, 43.2, lz + 1.6], 'gl', rot=[45, 0, 0], pivot=[lx, 41.6, lz]),
        Box('blade_spike', 'lance', [lx - 0.35, 42.0, lz - 0.6], [lx + 0.35, 50.4, lz + 0.6], 'gl'),
    ]
    gw = wing_art(14, 10)
    b.append(Box('guard_wing_f', 'lance', [lx, 36.0, lz - 7.4], [lx, 41.0, lz - 1.2], 'cl', rim=False,
                 art={'east': ([ln[::-1] for ln in gw], P, ''), 'west': (gw, P, '')}))
    b.append(Box('guard_wing_b', 'lance', [lx, 36.0, lz + 1.2], [lx, 41.0, lz + 7.4], 'cl', rim=False,
                 art={'east': (gw, P, ''), 'west': ([ln[::-1] for ln in gw], P, '')}))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'plume_warden_F.geo.json', out / 'plume_warden_F.png', PPU,
              'geometry.plume_warden_lowpoly', glow_png=out / 'plume_warden_glow.png')
    print(r)
