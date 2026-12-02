# -*- coding: utf-8 -*-
"""あいだに座すもの（tower_master、塔の主）の箱のラフ（12/02、手順 1）。
  python -I tools/models/mob/tower_master_final.py <出力フォルダ>
塔の頂の橋の北の端に座る、淵から生えた巨人（doc 54 §2.5「門を背負う者」・見せ方 A「星の傷」）。前は -Z、床は y 0、ゲームでは 5 倍で描く。骨は今の geo のまま。
形: 目のない白い大きな面に縦に裂ける口（金の歯）・前へ反る長い角（右 金 / 左 黒）と金の棘の冠 / 前へ傾いた黒い石の厚い胸に金の肋の籠、奥に核 /
  右腕は白い衣と金の籠手（人さし指は別の骨）、左腕は黒い石と紫の筋・金の枷と垂れる鎖（左右で形も大きさも違う）/ 脚の代わりに黒い石の根と折れた白い柱 /
  背に大きな輪の門（羽 16 枚が長短交互、内に夜空）。
色: 黒い石（青みの黒）/ 白い面と衣 / 金 / 差し色の紫（淵の手だけ）。光る所は「星の傷」の青白 1 色だけ: 石の継ぎ目の割れ目・胸の核・門の内の星。
  合図の印（sigil・palm_l の骨。ふだんは scale 0）も同じ青白。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg, face_wh, FACES  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/tower_master_lowpoly.geo.json'
PPU = 2  # 指示書どおり 1 単位 = 2 画素（絵は 2048 x 1024）

MATS = {
    'bk': {'ramp': ['#0d0c14', '#14131d', '#1b1a27', '#232232', '#2c2b3d', '#363548', '#424056', '#4f4d65'], 'pat': 'plain', 'noise': 0.5},
    'bd': {'ramp': ['#07060b', '#0b0a11', '#100f18', '#15141f', '#1b1a27', '#22212f', '#2a2938', '#333142'], 'pat': 'plain', 'noise': 0.3},
    'wh': {'ramp': ['#7d776b', '#948d7f', '#aaa392', '#bdb6a4', '#cfc8b5', '#ddd6c3', '#e9e3d1', '#f4efe0'], 'pat': 'plain', 'noise': 0.3},
    'cw': {'ramp': ['#77705f', '#8d8674', '#a29b88', '#b6af9b', '#c8c1ad', '#d8d1bd', '#e5dfcc', '#f1ecdc'], 'pat': 'cloth', 'noise': 0.3},
    'gd': {'ramp': ['#4a300c', '#664312', '#835a19', '#a07323', '#bb8e30', '#d3a945', '#e8c460', '#f8e08a'], 'pat': 'metal', 'noise': 0.3},
    'ir': {'ramp': ['#121116', '#1a1920', '#23222b', '#2d2c36', '#383742', '#45434f', '#53515e', '#63616e'], 'pat': 'metal', 'noise': 0.2},
    'mo': {'ramp': ['#080306', '#0f0509', '#16070c', '#1e0a10', '#260d14', '#2f1018', '#38131c', '#421720'], 'pat': 'plain', 'noise': 0.2},
    'st': {'ramp': ['#7fa6e0', '#8fb4e8', '#a0c2ee', '#b2d0f4', '#c4ddf8', '#d6e9fb', '#e8f3fd', '#f8fcff'], 'pat': 'plain', 'noise': 0.2, 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'g': '#bcdcff', 'G': '#f4fbff', 'k': '#05040a', 'y': '#e8c460', 'Y': '#fff0a8', 'o': '#7a5216',
    'p': '#5b3690', 'q': '#8a5cc8', 'w': '#eee8d6', 'W': '#b8b09c', 'v': '#8d8674',
    'n': '#0c1230', 'N': '#16204a', 'm': '#1a0a10', 'd': '#2c2b3d', 'b': '#4f4d65',
}
GLOW = 'gG'


# ---- 面の絵を描く小道具（形を線で描く。乱数で埋めない） ----

def blank(w, h):
    return [['.'] * w for _ in range(h)]


def line(g, x0, y0, x1, y1, ch):
    h, w = len(g), len(g[0])
    n = int(math.ceil(max(abs(x1 - x0), abs(y1 - y0), 1)))
    for i in range(n + 1):
        x = int(round(x0 + (x1 - x0) * i / n))
        y = int(round(y0 + (y1 - y0) * i / n))
        if 0 <= x < w and 0 <= y < h:
            g[y][x] = ch


def crack(g, pts, core='g', edge='k'):
    """正規化した折れ線（0..1）を割れ目として描く: 真ん中が光る青白、両脇に暗い縁"""
    h, w = len(g), len(g[0])
    q = [(p[0] * (w - 1), p[1] * (h - 1)) for p in pts]
    for (ax, ay), (bx, by) in zip(q, q[1:]):
        for t in range(PPU):
            line(g, ax + t, ay, bx + t, by, core)
    for y in range(h):
        for x in range(w):
            if g[y][x] == core:
                for dx, dy in ((1, 0), (-1, 0), (0, 1)):
                    xx, yy = x + dx, y + dy
                    if 0 <= xx < w and 0 <= yy < h and g[yy][xx] == '.':
                        g[yy][xx] = edge


def stars(g, pts, big=()):
    h, w = len(g), len(g[0])
    for i, (fx, fy) in enumerate(pts):
        x, y = int(fx * (w - 1)), int(fy * (h - 1))
        g[y][x] = 'G'
        if i in big:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if 0 <= x + dx < w and 0 <= y + dy < h:
                    g[y + dy][x + dx] = 'g'


def fin(g):
    return [''.join(r) for r in g]


def fsize(b, f):
    return face_wh(b, PPU)[FACES.index(f)]


def put(b, f, g):
    b.art[f] = (fin(g), P, GLOW)


def cracked(b, plan):
    """plan = {面: [折れ線, ...]}"""
    for f, polys in plan.items():
        w, h = fsize(b, f)
        g = blank(w, h)
        for pts in polys:
            crack(g, pts)
        put(b, f, g)
    return b


# 割れ目の形（正規化した折れ線）。面ごとに向きを変えて使う
C1 = [(0.15, 0.0), (0.3, 0.25), (0.22, 0.45), (0.42, 0.7), (0.38, 1.0)]
C2 = [(0.8, 0.0), (0.66, 0.3), (0.74, 0.52), (0.58, 0.8)]
C3 = [(0.0, 0.55), (0.25, 0.48), (0.4, 0.62), (0.7, 0.5)]
C4 = [(0.55, 1.0), (0.62, 0.7), (0.5, 0.45), (0.64, 0.2)]
C5 = [(1.0, 0.3), (0.78, 0.42), (0.7, 0.66), (0.86, 0.9)]


def flipx(pts):
    return [(1 - x, y) for x, y in pts]


# ---- 脚の代わりの根（骨 legs） ----

def legs():
    b = [
        cracked(Box('hip', 'legs', [-31, 20, 16], [31, 48, 62], 'bk'),
                {'north': [C1, C5], 'east': [C2], 'west': [C3], 'south': [C4]}),
        cracked(Box('trunk', 'legs', [-25, -22, 20], [25, 24, 58], 'bk'),
                {'north': [C2, C3], 'east': [C1], 'west': [C4], 'south': [C5]}),
        cracked(Box('trunk_lo', 'legs', [-17, -64, 25], [17, -20, 52], 'bk', rot=[6, 0, 4], pivot=[0, -20, 38]),
                {'north': [C4], 'east': [C5], 'west': [C1], 'south': [C2]}),
    ]
    # 根: 左右で数も向きも変える（櫛にしない）
    roots = [
        ('ra', [(-22, 12, 30), (-46, -24, 10), (-54, -62, -2)], (19, 14, 9)),
        ('rb', [(22, 6, 50), (44, -32, 62), (40, -64, 76)], (17, 12, 8)),
        ('rc', [(14, -8, 24), (32, -44, 6), (36, -66, -6)], (14, 10, 6)),
        ('rd', [(-14, -16, 54), (-30, -50, 72), (-26, -66, 84)], (14, 10, 6)),
        ('re', [(-6, -40, 26), (-8, -66, 10)], (11, 7)),
    ]
    for tag, pts, ws in roots:
        for i, (a, c) in enumerate(zip(pts, pts[1:])):
            s = seg(f'{tag}{i}', 'legs', a, c, ws[i], ws[i], 'bk')
            if i == 0:
                w, h = fsize(s, 'north')
                g = blank(w, h)
                crack(g, [(0, 0.5), (0.4, 0.4), (0.7, 0.6), (1, 0.5)])
                put(s, 'north', g)
                put(s, 'south', g)
            b.append(s)
    # 折れた白い柱（左の後ろ、上が折れて傾く）と金の帯
    b += [
        Box('pillar', 'legs', [-60, -64, 44], [-44, 22, 60], 'wh', rot=[0, 0, -6], pivot=[-52, -64, 52]),
        Box('pillar_band', 'legs', [-61.5, 6, 42.5], [-42.5, 10, 61.5], 'gd', rot=[0, 0, -6], pivot=[-52, -64, 52]),
        Box('pillar_top', 'legs', [-58, 24, 46], [-44, 40, 58], 'wh', rot=[4, 0, -24], pivot=[-50, 24, 52]),
        # 右は短い柱の切り株
        Box('stump', 'legs', [42, -64, 34], [54, -14, 46], 'wh', rot=[0, 0, 8], pivot=[48, -64, 40]),
    ]
    # 腰の右から下へ垂れる鉄の鎖
    b += chain('lchain', 'legs', (26, 30, 24), (40, -56, 10), 9, 6, 'ir')
    return b


def chain(tag, bone, a, c, n, s, mat):
    """a から c へ n 個の輪。輪は平たい・立つを交互にした短い角材"""
    out = []
    for i in range(n):
        t0, t1 = i / n, (i + 1.15) / n
        p = [a[k] + (c[k] - a[k]) * t0 for k in range(3)]
        q = [a[k] + (c[k] - a[k]) * min(1.0, t1) for k in range(3)]
        h, w = (s, s * 0.45) if i % 2 == 0 else (s * 0.45, s)
        out.append(seg(f'{tag}{i}', bone, p, q, h, w, mat))
    return out


# ---- 胴（骨 body）・核（骨 core） ----

def body():
    chest = Box('chest', 'body', [-40, 64, 14], [40, 106, 62], 'bk', rot=[10, 0, 0], pivot=[0, 64, 40])
    w, h = fsize(chest, 'north')
    g = blank(w, h)
    crack(g, [(0.0, 0.3), (0.12, 0.45), (0.1, 0.7), (0.2, 1.0)])
    crack(g, flipx([(0.0, 0.2), (0.1, 0.38), (0.16, 0.62), (0.1, 0.9)]))
    # 胸の星座（左右の上の角に）
    stars(g, [(0.12, 0.12), (0.2, 0.2), (0.26, 0.1), (0.8, 0.14), (0.72, 0.22), (0.86, 0.26)], big=(0, 3))
    put(chest, 'north', g)
    cracked(chest, {'east': [C1, C3], 'west': [flipx(C1), C5], 'south': [C2, C4], 'up': [C3]})
    b = [
        chest,
        cracked(Box('waist', 'body', [-25, 40, 24], [25, 70, 58], 'bk'), {'north': [C4], 'east': [C2], 'west': [C5], 'south': [C1]}),
        Box('cage', 'body', [-15, 68, 9], [15, 98, 16], 'bd'),
        Box('trap', 'body', [-36, 98, 24], [36, 110, 58], 'bk', rot=[6, 0, 0], pivot=[0, 98, 40]),
        Box('collar', 'body', [-18, 104, 26], [18, 114, 50], 'bd'),
        Box('sternum', 'body', [-4, 60, 14], [4, 66.5, 20], 'gd'),
    ]
    # 金の肋: 胸骨から外へ開いて脇へ回る籠（左右の対）
    for i, y in enumerate((90, 83, 76, 69)):
        r1 = seg(f'rib{i}a', 'body', (12, y, 9 + i * 0.8), (20, y - 4, 3 + i), 3.4, 4, 'gd')
        r2 = seg(f'rib{i}b', 'body', (19, y - 4, 3 + i), (34, y - 9, 13 + i), 3.4, 4, 'gd')
        b += [r1, mirror(r1, f'rib{i}a_m'), r2, mirror(r2, f'rib{i}b_m')]
    # 腰に巻く金の鎖（二本目）
    b += chain('belt', 'body', (-27, 52, 22.5), (27, 46, 22.5), 10, 5, 'gd')
    b += chain('beltb', 'body', (27, 46, 57.5), (-27, 52, 57.5), 10, 5, 'gd')  # 後ろへも回す
    # 背の門へ渡す鉄の鎖（左右で高さを変える。先は輪の厚みに沈める。門は待機でも回るが輪は回転対称）
    b += chain('gch_l', 'body', (-30, 108, 56), (-54, 166, 97), 11, 7, 'ir')
    b += chain('gch_r', 'body', (28, 92, 56), (66, 75, 97), 10, 7, 'ir')
    return b


def core():
    # 核: 菱形の星（Z に回る技で回ってもよい形）と、外の細い金の枠
    return [
        Box('core', 'core', [-5, 73.8, 5.5], [5, 83.8, 11.5], 'st', rot=[0, 0, 45], pivot=[0, 78.8, 8.5]),
        Box('core_frame', 'core', [-7.5, 71.3, 7.5], [7.5, 86.3, 12.5], 'gd', rot=[0, 0, 45], pivot=[0, 78.8, 10]),
    ]


# ---- 頭（骨 head・jaw・sigil） ----

def mask_art(w, h, top):
    """白い面の前: 目はない。縦の裂け目（黒）と両脇の金の歯、眉の陰の線。top=True は上の面（head）"""
    g = blank(w, h)
    u = PPU
    cx = w // 2
    for y in range(h):
        for x in range(w):
            if top and 10 * u <= y < 12 * u and 4 * u <= x < w - 4 * u and abs(x - cx) > 3 * u:
                g[y][x] = 'W' if y >= 11 * u else 'v'  # 眉の下の陰（目のない面に影だけ）
    y0 = 15 * u if top else 0
    for y in range(y0, h):
        k = (y - y0) // u
        for x in range(cx - 2 * u, cx + 2 * u):
            g[y][x] = 'm'
        if k % 4 in (0, 1, 2):
            t = 'Y' if k % 4 == 0 else 'y'
            for d in range(u):  # 金の歯（裂け目の両の縁）
                g[y][cx - 2 * u + d] = g[y][cx + u + d] = t
        for d in range(u):
            g[y][cx - 3 * u + d] = g[y][cx + 2 * u + d] = 'v'
    if top:
        for x in range(cx - 2 * u, cx + 2 * u):
            for d in range(u):
                g[y0 - 1 - d][x] = 'v'
    # 頬の縦の陰
    for y in range((10 if top else 0) * u, h):
        for d in range(u):
            g[y][3 * u + d] = 'v'
            g[y][w - 4 * u + d] = 'v'
    return g


def mouth_art(w, h):
    """口の中（顎の上の面・面の下の面）: 暗い口と、前の縁に金の歯"""
    g = [['m'] * w for _ in range(h)]
    for x in range(w):
        if (x // PPU) % 3 != 2:
            for d in range(2 * PPU):
                g[d][x] = 'Y' if d < PPU else 'y'
    return g


def head():
    mask = Box('mask', 'head', [-23, 105, 4], [23, 145, 40], 'wh')
    put(mask, 'north', mask_art(*fsize(mask, 'north'), True))
    put(mask, 'down', mouth_art(*fsize(mask, 'down')))
    b = [
        mask,
        Box('brow', 'head', [-21, 136, 0], [21, 147, 12], 'wh'),
        cracked(Box('hood', 'head', [-26, 108, 28], [26, 150, 54], 'bk'), {'south': [C1, C2], 'east': [C3], 'west': [C5]}),
        Box('mouth_in', 'head', [-4, 104, 8], [4, 126, 30], 'mo'),
        Box('cheek_l', 'head', [-27, 105, 8], [-21, 132, 32], 'wh', rot=[0, -10, 0], pivot=[-23, 118, 20]),
    ]
    b.append(mirror(b[-1], 'cheek_r'))
    # 角: 右は金、左は黒（左右の違い 1）。前へ反って先が下がる。どちらにも金の輪
    for side, mat in ((1, 'gd'), (-1, 'bk')):
        pts = [(side * 18, 136, 28), (side * 33, 149, 31), (side * 45, 153, 22), (side * 53, 154, 6), (side * 55, 149, -8)]
        ws = (13, 10, 8, 5)
        nm = 'hr' if side > 0 else 'hl'
        for i, (a, c) in enumerate(zip(pts, pts[1:])):
            s = seg(f'{nm}{i}', 'head', a, c, ws[i], ws[i], mat)
            if side < 0:  # 黒い角は門の暗い輪に沈むので、星の割れ目を縦に通して読ませる
                cracked(s, {f: [[(0, 0.5), (0.35, 0.35), (0.65, 0.65), (1, 0.5)]] for f in ('north', 'south', 'up')})
            b.append(s)
        a, c = pts[1], pts[2]
        r0 = [a[k] + (c[k] - a[k]) * 0.35 for k in range(3)]
        r1 = [a[k] + (c[k] - a[k]) * 0.55 for k in range(3)]
        b.append(seg(f'{nm}_ring', 'head', r0, r1, 13.5, 13.5, 'gd' if side < 0 else 'bk'))
    # 金の棘の冠と、真ん中の星の宝石
    for i, (x, hgt, lean) in enumerate(((0, 22, 0), (8, 16, 9), (15, 11, 16))):
        s = seg(f'crown{i}', 'head', (x, 145, 12 + i * 3), (x * 1.3 + 0.01, 145 + hgt, 10 + i * 3 - lean * 0.3), 3.4, 3.4, 'gd')
        b.append(s)
        if x:
            b.append(mirror(s, f'crown{i}_m'))
    b.append(Box('crown_band', 'head', [-17, 144, 8], [17, 148, 22], 'gd'))
    b.append(Box('crown_gem', 'head', [-3, 150, 8], [3, 156, 11], 'st', rot=[0, 0, 45], pivot=[0, 153, 9.5]))
    return b


def jaw():
    chin = Box('chin', 'jaw', [-17, 92, 5], [17, 107, 34], 'wh')
    put(chin, 'north', mask_art(*fsize(chin, 'north'), False))
    put(chin, 'up', mouth_art(*fsize(chin, 'up')))
    return [chin, Box('jaw_in', 'jaw', [-4, 98, 9], [4, 108, 30], 'mo')]


def sigil_art(w, h, kind):
    """天秤の印: 輪・縦の柱・横の竿・二つの皿（ふだんは scale 0 で見えない合図）"""
    g = blank(w, h)
    cx, cy = (w - 1) / 2, (h - 1) / 2
    r = min(w, h) / 2 - 1
    for y in range(h):
        for x in range(w):
            d = math.hypot(x - cx, y - cy)
            if r - 1.2 <= d <= r:
                g[y][x] = 'G'
            elif r - 3.2 <= d <= r - 2.2 and kind == 'big':
                g[y][x] = 'g'
    line(g, int(cx), int(cy - r * 0.7), int(cx), int(cy + r * 0.6), 'G')
    line(g, int(cx - r * 0.6), int(cy - r * 0.35), int(cx + r * 0.6), int(cy - r * 0.35), 'G')
    for sx in (-1, 1):
        px = int(cx + sx * r * 0.6)
        line(g, px, int(cy - r * 0.35), px - 3, int(cy + r * 0.1), 'g')
        line(g, px, int(cy - r * 0.35), px + 3, int(cy + r * 0.1), 'g')
        line(g, px - 4, int(cy + r * 0.12), px + 4, int(cy + r * 0.12), 'G')
    return g


def sigil():
    s = Box('sigil', 'sigil', [-17.5, 139.3, 30.3], [17.5, 174.3, 30.3], 'cl', rim=False)
    g = sigil_art(*fsize(s, 'north'), 'big')
    put(s, 'north', g)
    put(s, 'south', g)
    return [s]


def palm():
    s = Box('palm_sigil', 'palm_l', [-53, -5.2, -49.6], [-31, -5.2, -27.6], 'cl', rim=False)
    g = sigil_art(*fsize(s, 'up'), 'small')
    put(s, 'up', g)
    put(s, 'down', g)
    return [s]


# ---- 右腕（天の手: 白い衣と金の籠手）。骨 arm_r・fore_r・hand_r・index_r・fingers_r ----

def arm_r():
    sh = Box('pau_r', 'arm_r', [16, 106, 16], [56, 119, 58], 'cw', rot=[0, 0, -16], pivot=[30, 110, 36])
    # 白い肩当てに金の縫い
    w, h = fsize(sh, 'up')
    g = blank(w, h)
    for x in range(2 * PPU, w - 2 * PPU, 3 * PPU):
        for d in range(PPU):
            g[2 * PPU][x + d] = g[h - 3 * PPU][x + d] = 'y'
    for y in range(2 * PPU, h - 2 * PPU, 3 * PPU):
        for d in range(PPU):
            g[y + d][2 * PPU] = g[y + d][w - 3 * PPU] = 'y'
    put(sh, 'up', g)
    b = [
        sh,
        Box('pau_r_rim', 'arm_r', [18, 101, 14], [60, 107, 60], 'gd', rot=[0, 0, -16], pivot=[30, 110, 36]),
        seg('ua_r', 'arm_r', (32, 98, 36), (41, 55, 15), 22, 22, 'cw'),
        Box('cuff_r', 'arm_r', [29, 48, 3], [53, 64, 27], 'cw'),
        Box('cuff_r_rim', 'arm_r', [28, 46, 2], [54, 50, 28], 'gd'),
    ]
    fa = [(41, 54, 14), (42, 10, -26)]
    b.append(seg('fa_r', 'fore_r', fa[0], fa[1], 15, 15, 'gd'))
    for i, (t0, t1) in enumerate(((0.12, 0.2), (0.78, 0.86))):
        p = [fa[0][k] + (fa[1][k] - fa[0][k]) * t0 for k in range(3)]
        q = [fa[0][k] + (fa[1][k] - fa[0][k]) * t1 for k in range(3)]
        b.append(seg(f'brace_r{i}', 'fore_r', p, q, 19, 19, 'gd'))
    b += [
        Box('hand_r', 'hand_r', [29, 1, -50], [55, 14, -22], 'gd'),
        seg('thumb_r0', 'hand_r', (30, 8, -28), (24, 4, -40), 7, 7, 'gd'),
        seg('thumb_r1', 'hand_r', (24, 4, -40), (23, 1, -48), 5, 5, 'wh'),
    ]
    # 人さし指（index_r）: 立てる合図があるので別の骨
    b += [
        seg('idx0', 'index_r', (33.2, 4, -46), (33.2, 2.5, -60), 7, 7, 'gd'),
        seg('idx1', 'index_r', (33.2, 2.5, -60), (33.2, 0.5, -70), 6, 6, 'gd'),
        seg('idx2', 'index_r', (33.2, 0.5, -70), (33.2, -1.5, -76), 4.5, 4.5, 'wh'),
    ]
    for i, (x, ln) in enumerate(((39, 1.0), (45.5, 1.06), (51.5, 0.9))):
        z1, z2, z3 = -46, -46 - 13 * ln, -46 - 23 * ln
        b += [
            seg(f'fg{i}a', 'fingers_r', (x, 4, z1), (x, 2.5, z2), 6.4, 6.4, 'gd'),
            seg(f'fg{i}b', 'fingers_r', (x, 2.5, z2), (x, 0.5, z3), 5.4, 5.4, 'gd'),
            seg(f'fg{i}c', 'fingers_r', (x, 0.5, z3), (x, -1.5, z3 - 6), 4, 4, 'wh'),
        ]
    return b


# ---- 左腕（淵の手: 黒い石・紫の筋・金の枷と鎖）。骨 arm_l・fore_l・hand_l ----

VEIN = [(0.1, 0.0), (0.3, 0.35), (0.2, 0.6), (0.45, 1.0)]


def veined(b, faces):
    for f in faces:
        w, h = fsize(b, f)
        g = blank(w, h)
        crack(g, VEIN, core='q', edge='p')
        crack(g, flipx(C2), core='q', edge='p')
        put(b, f, g)
    return b


def arm_l():
    # 左の肩当ては右より大きく、黒い石の段に星座と上へ突き出す 2 本の石の棘（左右の違い 2）
    sh = Box('pau_l', 'arm_l', [-62, 104, 12], [-16, 122, 60], 'bk', rot=[0, 0, 18], pivot=[-30, 110, 36])
    w, h = fsize(sh, 'up')
    g = blank(w, h)
    stars(g, [(0.15, 0.2), (0.3, 0.35), (0.42, 0.25), (0.55, 0.5), (0.7, 0.42), (0.85, 0.7), (0.35, 0.75)], big=(0, 3, 5))
    for (a, c) in ((0, 1), (1, 2), (1, 3), (3, 4), (4, 5)):
        pts = [(0.15, 0.2), (0.3, 0.35), (0.42, 0.25), (0.55, 0.5), (0.7, 0.42), (0.85, 0.7)]
        line(g, int(pts[a][0] * (w - 1)), int(pts[a][1] * (h - 1)), int(pts[c][0] * (w - 1)), int(pts[c][1] * (h - 1)), 'b')
    stars(g, [(0.15, 0.2), (0.3, 0.35), (0.42, 0.25), (0.55, 0.5), (0.7, 0.42), (0.85, 0.7)], big=(0, 3, 5))
    put(sh, 'up', g)
    cracked(sh, {'east': [C3], 'west': [C3], 'north': [C1], 'south': [C2]})
    b = [
        sh,
        Box('pau_l2', 'arm_l', [-58, 114, 18], [-26, 128, 54], 'bk', rot=[0, 0, 24], pivot=[-34, 118, 36]),
        Box('pau_l_rim', 'arm_l', [-62, 101, 11], [-18, 105, 61], 'gd', rot=[0, 0, 18], pivot=[-30, 110, 36]),
        seg('spk_l0', 'arm_l', (-48, 120, 40), (-66, 144, 46), 11, 11, 'bk'),
        seg('spk_l1', 'arm_l', (-38, 122, 26), (-50, 138, 18), 8, 8, 'bk'),
        veined(seg('ua_l', 'arm_l', (-32, 98, 36), (-41, 55, 15), 20, 20, 'bk'), ('north', 'south', 'up', 'down')),
        Box('elbow_l', 'arm_l', [-50, 46, 4], [-31, 62, 25], 'bd'),
    ]
    fa = [(-41, 54, 14), (-42, 10, -26)]
    b.append(veined(seg('fa_l', 'fore_l', fa[0], fa[1], 16, 16, 'bk'), ('north', 'south', 'up', 'down')))
    p = [fa[0][k] + (fa[1][k] - fa[0][k]) * 0.68 for k in range(3)]
    q = [fa[0][k] + (fa[1][k] - fa[0][k]) * 0.86 for k in range(3)]
    b.append(seg('shackle', 'fore_l', p, q, 23, 23, 'gd'))
    # 枷から垂れる切れた鎖（橋の下へ）
    b += chain('shch', 'fore_l', (-53, 18, -16), (-64, -40, -4), 9, 6, 'ir')
    b += [
        veined(Box('hand_l', 'hand_l', [-56, 0, -50], [-28, 14, -22], 'bk'), ('up',)),
        seg('thumb_l0', 'hand_l', (-30, 8, -28), (-23, 3, -40), 7, 7, 'bk'),
        seg('thumb_l1', 'hand_l', (-23, 3, -40), (-21, -1, -48), 5, 5, 'wh'),
    ]
    # 鉤爪: 4 本。長さと曲がりを少しずつ変え、先は骨の白
    for i, (x, ln, dip) in enumerate(((-34, 0.95, 4), (-40, 1.08, 5), (-46.5, 1.04, 5), (-52.5, 0.86, 3))):
        z1, z2, z3 = -48, -48 - 12 * ln, -48 - 21 * ln
        b += [
            seg(f'cl{i}a', 'hand_l', (x, 5, z1), (x, 5.5, z2), 6, 5.6, 'bk'),
            seg(f'cl{i}b', 'hand_l', (x, 5.5, z2), (x, 1, z3), 5, 4.8, 'bk'),
            seg(f'cl{i}c', 'hand_l', (x, 1, z3), (x, -dip, z3 - 6), 4, 3.6, 'wh'),
        ]
    return b


# ---- 背の門（骨 rift）: 輪・内の夜空・羽 16 枚 ----

CX, CY, CZ = 0.0, 112.8, 98.4
SKY = [(0.3, 0.2), (0.62, 0.14), (0.78, 0.3), (0.2, 0.42), (0.45, 0.36), (0.86, 0.52), (0.14, 0.66), (0.36, 0.58),
       (0.58, 0.7), (0.74, 0.8), (0.28, 0.84), (0.5, 0.9), (0.68, 0.5), (0.52, 0.22), (0.9, 0.68), (0.1, 0.5)]


def rift():
    b = []
    n = 16
    R, Ri = 76, 67
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1.08) / n
        p = (CX + R * math.sin(a0), CY + R * math.cos(a0), CZ)
        q = (CX + R * math.sin(a1), CY + R * math.cos(a1), CZ)
        b.append(seg(f'ring{i}', 'rift', p, q, 10, 12, 'bk'))
        p = (CX + Ri * math.sin(a0), CY + Ri * math.cos(a0), CZ)
        q = (CX + Ri * math.sin(a1), CY + Ri * math.cos(a1), CZ)
        b.append(seg(f'gring{i}', 'rift', p, q, 4, 14, 'gd'))
    # 内の夜空（厚さ 0 の板、丸く切る）
    sky = Box('sky', 'rift', [CX - Ri, CY - Ri, CZ], [CX + Ri, CY + Ri, CZ], 'cl', rim=False)
    w, h = fsize(sky, 'north')
    g = blank(w, h)
    for y in range(h):
        for x in range(w):
            d = math.hypot(x - (w - 1) / 2, y - (h - 1) / 2) / (w / 2)
            if d <= 1.0:
                g[y][x] = 'N' if d < 0.55 else 'n'
    stars(g, SKY, big=(1, 4, 8, 11))
    put(sky, 'north', g)
    put(sky, 'south', g)
    b.append(sky)
    # 羽: 長短交互（二列に見える）。白い羽に金の軸
    for i in range(n):
        ln, wd = (34, 16) if i % 2 == 0 else (20, 11)
        ang = 360 * (i + 0.5) / n
        f = Box(f'fth{i}', 'rift', [CX - wd / 2, CY + R + 2, CZ], [CX + wd / 2, CY + R + 2 + ln, CZ], 'cl',
                rot=[0, 0, ang], pivot=[CX, CY, CZ], rim=False)
        fw, fh = fsize(f, 'north')
        g = blank(fw, fh)
        for y in range(fh):
            half = (fw / 2) * (y / max(1, fh - 1)) ** 0.5 if y < fh * 0.75 else (fw / 2) * (1 - (y - fh * 0.75) / (fh * 0.3))
            for x in range(fw):
                dx = abs(x - (fw - 1) / 2)
                if dx <= half:
                    g[fh - 1 - y][x] = 'y' if dx < 0.8 else ('W' if dx > half - 1 else 'w')
        put(f, 'north', g)
        put(f, 'south', g)
        b.append(f)
    return b


def model():
    return legs() + body() + core() + head() + jaw() + sigil() + palm() + arm_r() + arm_l() + rift()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'tower_master_F.geo.json', out / 'tower_master_F.png', PPU,
              'geometry.tower_master_lowpoly', glow_png=out / 'tower_master_glow.png')
    print(r)
