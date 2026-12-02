# -*- coding: utf-8 -*-
"""雷獣（raiju）の箱の模型のラフ（12/02、手順 1。組 storm04）。
  python -I tools/models/mob/raiju_final.py <出力フォルダ>
嵐の上（雷翼の巨神の背、doc 12 の 5.2）の中ボス。稲妻と落ちてくる狼に近い四足の獣。geo は root が Y 180 度なので、geo の座標では頭が +Z。
形: 肩が高く頭が低い前のめりの構え。厚い胸と肩の瘤・頬の白い毛の房・重い眉・長い鼻面と大きな白い牙と爪。
背の鬣は首から腰まで、肩で一番高い稲妻の棘の板（光る）が並び、その上に浮く稲光の欠片 2 つ。尾は 3 節の折れ線（稲妻の形）で、先に光る稲妻の板。
強敵なので左右非対称: 左の角は長く後ろへ反り、右の角は折れて短い。右の目に古い雷の傷。
色: 体は暗い灰青の毛 / 胸・腹・頬・脇の稲妻の縞は青白い毛 / 爪と牙は骨の白 / 角は黒鉄 / 光る所は鬣の棘と尾の先の稲妻（淡い水色）。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, face_wh  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/raiju_lowpoly.geo.json'
PPU = 2

MATS = {
    'fr': {'ramp': ['#1c2130', '#242a3c', '#2d3449', '#373f57', '#424b65', '#4e5874', '#5b6583', '#697393'], 'pat': 'plain', 'noise': 0.35},
    'pf': {'ramp': ['#7d8aa6', '#8e9bb5', '#a0acc4', '#b2bdd2', '#c3cddf', '#d3dbea', '#e1e8f3', '#eef3fa'], 'pat': 'plain', 'noise': 0.3},
    'bn': {'ramp': ['#6e6a5c', '#837e6d', '#98937f', '#aca893', '#c0bca7', '#d2cfbc', '#e2e0d0', '#f0efe4'], 'pat': 'plain', 'noise': 0.2},
    'hn': {'ramp': ['#0d0f15', '#14171f', '#1b1f29', '#232834', '#2c323f', '#363d4b', '#414958', '#4e5666'], 'pat': 'plain', 'noise': 0.25},
    'mo': {'ramp': ['#1d0a14', '#280e1a', '#331220', '#3f1727', '#4b1d2e', '#572335', '#642a3d', '#713245'], 'pat': 'plain', 'noise': 0.2},
    'gl': {'ramp': ['#3fb6ec', '#55c2f0', '#6cccf3', '#84d7f6', '#9ce1f8', '#b4eafa', '#ccf2fc', '#e6faff'], 'pat': 'plain', 'noise': 0.2, 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#0b0d14', 'f': '#2d3449', 'F': '#5b6583', 'p': '#a0acc4', 'q': '#d3dbea', 'Q': '#eef3fa',
    'w': '#f0efe4', 'W': '#c0bca7', 'r': '#4b1d2e', 'R': '#713245', 'y': '#ffe9a6', 'Y': '#fff8dc',
    'h': '#232834', 'H': '#4e5666', 'e': '#84d7f6', 'E': '#e6faff', 'c': '#3fb6ec',
}


def rody(name, bone, a, b, wx, wz, mat, **kw):
    """縦に近い角材: a から b へ。X と Z だけで回す（断面は転がらない）"""
    dx, dy, dz = (b[i] - a[i] for i in range(3))
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    ax = math.degrees(math.asin(max(-1, min(1, -dz / ln))))
    az = math.degrees(math.atan2(dx, dy))
    return Box(name, bone, [a[0] - wx / 2, a[1], a[2] - wz / 2], [a[0] + wx / 2, a[1] + ln, a[2] + wz / 2], mat,
               rot=[round(ax, 3), 0, round(az, 3)], pivot=list(a), **kw)


def rodz(name, bone, a, b, wx, hy, mat, **kw):
    """前後に近い角材: a から b へ。X と Y だけで回す（断面は転がらない）。wx は幅、hy は高さ"""
    if b[2] < a[2]:
        a, b = b, a
    dx, dy, dz = (b[i] - a[i] for i in range(3))
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    ax = math.degrees(math.asin(max(-1, min(1, dy / ln))))
    ay = math.degrees(math.atan2(dx, dz))
    return Box(name, bone, [a[0] - wx / 2, a[1] - hy / 2, a[2]], [a[0] + wx / 2, a[1] + hy / 2, a[2] + ln], mat,
               rot=[round(ax, 3), round(ay, 3), 0], pivot=list(a), **kw)


def px(b, face):
    return dict(zip(('north', 'south', 'east', 'west', 'up', 'down'), face_wh(b, PPU)))[face]


def canvas(w, h, ch='.'):
    return [[ch] * w for _ in range(h)]


def lines(c):
    return [''.join(r) for r in c]


def bolt_stripes(w, h, gap=14, depth=0.6, start=4):
    """脇の稲妻の縞: 背から下へ 3 回折れて細る青白い毛の帯（太さ 3 から 1）。下は腹の明るい帯"""
    c = canvas(w, h)
    d = int(h * depth)
    for x0 in range(start, w, gap):
        pts = [(x0, 0), (x0 - 4, d * 0.35), (x0 + 1, d * 0.55), (x0 - 4, d)]
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            n = int(max(abs(xb - xa), abs(yb - ya))) + 1
            for i in range(n + 1):
                x = int(round(xa + (xb - xa) * i / n))
                y = int(round(ya + (yb - ya) * i / n))
                th = 2 if y < d * 0.5 else 1
                for t in range(-1, th):
                    if 0 <= y < h and 0 <= x + t < w:
                        c[y][x + t] = 'q' if t < th - 1 else 'p'
    for y in range(h - 3, h):
        for x in range(w):
            c[y][x] = 'p' if y == h - 3 else 'q'
    return lines(c)


def spike_art(w, h):
    """鬣の棘の板（透ける板）: 根元が広く、縁が稲妻のように折れて尖る。全部が光る"""
    c = canvas(w, h)
    for y in range(h):
        t = y / max(1, h - 1)           # 0 = 上の先、1 = 根元
        half = max(0.6, (w / 2) * t)
        jag = (1.2 if (y // 3) % 2 else -0.6) * t
        lo, hi = int(w / 2 - half + jag), int(w / 2 + half + jag)
        for x in range(max(0, lo), min(w, hi + 1)):
            c[y][x] = 'E' if x in (lo, hi) or y < 2 else ('e' if (x + y) % 5 else 'c')
    return lines(c)


def bolt_art(w, h):
    """尾の先の稲妻（透ける板、東の面。左が根元）: 3 回折れる太い稲妻"""
    c = canvas(w, h)
    pts = [(0, h * 0.45), (w * 0.35, h * 0.2), (w * 0.45, h * 0.6), (w * 0.8, h * 0.3), (w - 1, h * 0.55)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for i in range(n + 1):
            x = int(x0 + (x1 - x0) * i / n)
            y = int(y0 + (y1 - y0) * i / n)
            th = max(1, int(3 * (1 - x / w)) + 1)
            for t in range(-th, th + 1):
                if 0 <= y + t < h and 0 <= x < w:
                    c[y + t][x] = 'E' if abs(t) < th else 'e'
    return lines(c)


def face_art(w, h):
    """頭の前（南の面）: 鼻面の両脇に黄色い目（暗い眼窩の中）、右の目に縦の古傷"""
    c = canvas(w, h)
    ey = 12
    for cx in (1, w - 5):
        for x in range(cx, cx + 4):
            for y in (ey - 1, ey, ey + 1, ey + 2):
                c[y][x] = 'k'
        for x in range(cx + 1, cx + 3):
            c[ey][x] = 'Y'
            c[ey + 1][x] = 'y'
    sx = w - 3
    for y in range(ey - 6, min(h, ey + 8)):
        if c[y][sx] not in 'Yy':
            c[y][sx] = 'q'
    return lines(c)


def jaw_box():
    j = Box('jaw_main', 'jaw', [-5.2, 29.4, 39.5], [5.2, 33.0, 53.6], 'fr')
    w, h = px(j, 'up')
    j.art = {'up': (['w' + 'W' + 'w' * (w - 4) + 'W' + 'w'] + ['w' + 'r' * (w - 2) + 'w'] * (h - 2) + ['R' * w], P, '')}
    return j


def model():
    b = []
    # ---- 胸（肩が高い。前は +Z）
    ruff = Box('ruff', 'chest', [-6.6, 14.0, 22.0], [6.6, 33.0, 27.6], 'pf')
    ruff.tiles = [(('south',), ['qQpq', 'pqqp'], P, '', 2)]
    b += [
        Box('chest_core', 'chest', [-10.5, 13.0, 4.0], [10.5, 37.0, 24.0], 'fr'),
        Box('hump', 'chest', [-8.6, 36.6, 5.0], [8.6, 41.4, 21.0], 'fr', rot=[6, 0, 0], pivot=[0, 37, 21]),
        ruff,
        Box('ruff_fringe', 'chest', [-6.6, 10.2, 27.5], [6.6, 14.4, 27.5], 'cl', rim=False,
            art={'south': (['QqQqQqQqQqQqQqQq'] * 4 + ['Q.q.Q.q.Q.q.Q.q.', 'Q...Q...Q...Q...'] * 2, P, ''),
                 'north': (['QqQqQqQqQqQqQqQq'] * 4 + ['Q.q.Q.q.Q.q.Q.q.', 'Q...Q...Q...Q...'] * 2, P, '')}),
        Box('neck', 'chest', [-6.6, 27.0, 20.0], [6.6, 39.0, 32.0], 'fr', rot=[-14, 0, 0], pivot=[0, 33, 20]),
    ]
    cs = b[0]
    w, h = px(cs, 'east')
    cs.art = {'east': (bolt_stripes(w, h, 16, 0.55, 6), P, ''), 'west': ([ln[::-1] for ln in bolt_stripes(w, h, 16, 0.55, 6)], P, '')}

    # ---- 頭（低く前へ）
    skull = Box('skull', 'head', [-8.6, 30.4, 29.0], [8.6, 45.6, 42.0], 'fr')
    sw, sh = px(skull, 'south')
    skull.art = {'south': (face_art(sw, sh), P, '')}
    muzzle = Box('muzzle', 'head', [-5.6, 33.0, 41.5], [5.6, 41.0, 54.6], 'fr')
    mw, mh = px(muzzle, 'up')
    muzzle.art = {'up': (['F' * mw] + ['f' * mw] * (mh - 2) + ['k' * mw], P, '')}
    b += [
        skull, muzzle,
        Box('brow', 'head', [-9.2, 41.4, 40.0], [9.2, 44.4, 44.0], 'fr', rot=[-8, 0, 0], pivot=[0, 42, 40]),
        Box('nose', 'head', [-2.6, 39.0, 53.6], [2.6, 41.6, 55.6], 'hn'),
        Box('palate', 'head', [-5.2, 31.8, 42.0], [5.2, 33.2, 54.2], 'mo'),
        Box('fangs_up', 'head', [-5.0, 29.4, 53.8], [5.0, 32.0, 53.8], 'cl', rim=False,
            art={'south': (['wwWwwwwwwwwWwwwww', 'w.w...ww...w..w.w', 'w.......w.......w'], P, ''),
                 'north': (['wwWwwwwwwwwWwwwww', 'w.w...ww...w..w.w', 'w.......w.......w'], P, '')}),
        Box('crown', 'head', [-5.6, 45.4, 31.0], [5.6, 47.4, 40.0], 'fr'),
    ]
    cheek = Box('cheek_l', 'head', [-11.0, 29.0, 30.5], [-8.0, 40.0, 40.5], 'pf', rot=[0, -12, 0], pivot=[-7.4, 34, 40])
    cheek.tiles = [(('east', 'west'), ['qp', 'Qq'], P, '', 0)]
    cfr = Box('cheek_fr_l', 'head', [-11.4, 25.6, 30.5], [-11.4, 29.4, 40.5], 'cl', rot=[0, -12, 0], pivot=[-7.4, 34, 40], rim=False,
              art={'west': (['qQqQqQqQqQqQqQqQqQ', 'q.Q.q.Q.q.Q.q.Q.q.', '..Q...Q...Q...Q...'], P, ''),
                   'east': (['QqQqQqQqQqQqQqQqQq', '.q.Q.q.Q.q.Q.q.Q.q', '...Q...Q...Q...Q..'], P, '')})
    b += [cheek, mirror(cheek, 'cheek_r'), cfr, mirror(cfr, 'cheek_fr_r')]
    # 耳（狼の尖った耳。内は青白い毛、先は白）と、鼻面の上の稜（鼻先へ下がる）
    ear = Box('ear_l', 'head', [-8.4, 45.0, 32.6], [-4.4, 51.6, 35.8], 'fr', rot=[-18, 0, 16], pivot=[-6.4, 45.4, 34.2],
              art={'south': (['..ffff..', '.fqqqqf.', '.fqQQqf.', 'fqqQQqqf', 'fqqqqqqf', 'fqqqqqqf', 'fqqqqqqf', 'fqqqqqqf',
                              'ffqqqqff', 'ffffffff', 'ffffffff', 'ffffffff', 'ffffffff'], P, '')})
    tipe = Box('ear_tip_l', 'head', [-7.6, 51.2, 33.2], [-5.2, 54.8, 35.2], 'pf', rot=[-18, 0, 16], pivot=[-6.4, 45.4, 34.2])
    b += [ear, mirror(ear, 'ear_r'), tipe, mirror(tipe, 'ear_tip_r'),
          Box('bridge', 'head', [-3.8, 40.6, 42.0], [3.8, 42.4, 52.6], 'fr', rot=[-6, 0, 0], pivot=[0, 41, 42])]
    # 角: 左は長く後ろへ反る 2 節、右は折れて短い（非対称）
    b += [
        rodz('horn_l1', 'head', [-5.6, 43.4, 36.0], [-9.0, 51.0, 25.0], 3.8, 3.8, 'hn'),
        rodz('horn_l2', 'head', [-9.0, 50.4, 25.8], [-9.6, 58.6, 14.0], 2.8, 2.8, 'hn'),
        rodz('horn_l3', 'head', [-9.6, 58.0, 14.8], [-9.0, 62.6, 7.6], 2.0, 2.0, 'pf'),
        rodz('horn_r1', 'head', [5.6, 43.4, 36.0], [8.4, 49.6, 28.4], 3.8, 3.8, 'hn'),
        Box('horn_r_break', 'head', [7.0, 48.2, 27.6], [9.8, 50.6, 30.0], 'hn', rot=[20, 0, 15], pivot=[8.4, 49.4, 28.8],
            art={'up': (['pqqp', 'qQQq', 'qQQq', 'pqqp'], P, '')}),
    ]
    # 下あご: 白い下の牙、口の中は暗い赤、あごの下に白い毛
    b += [
        jaw_box(),
        Box('fangs_lo', 'jaw', [-4.8, 33.0, 53.0], [4.8, 35.0, 53.0], 'cl', rim=False,
            art={'south': (['w.......w.......w', 'w.w..ww...ww..w.w', 'wwwWwwwwwwwwwWwww'], P, ''),
                 'north': (['w.......w.......w', 'w.w..ww...ww..w.w', 'wwwWwwwwwwwwwWwww'], P, '')}),
        Box('chin_fur', 'jaw', [-3.6, 27.6, 41.0], [3.6, 29.6, 51.0], 'pf'),
    ]

    # ---- 胴（前が上がる）と腹
    waist = Box('waist', 'body', [-8.2, 16.0, -18.0], [8.2, 32.0, 6.0], 'fr', rot=[5, 0, 0], pivot=[0, 24, -18])
    hips = Box('hips', 'body', [-8.8, 14.0, -31.0], [8.8, 29.0, -16.0], 'fr', rot=[3, 0, 0], pivot=[0, 22, -16])
    for x in (waist, hips):
        w, h = px(x, 'east')
        x.art = {'east': (bolt_stripes(w, h), P, ''), 'west': ([ln[::-1] for ln in bolt_stripes(w, h)], P, '')}
    b += [waist, hips, Box('belly', 'body', [-6.4, 14.6, -26.0], [6.4, 16.6, 5.0], 'pf')]

    # ---- 鬣: 白い毛の稜と、光る稲妻の棘の板（肩で高く、腰へ低く）と浮く欠片
    b += [
        Box('mane_ridge1', 'mane', [-3.0, 40.6, 6.0], [3.0, 43.2, 24.0], 'pf'),
        Box('mane_ridge2', 'mane', [-2.6, 31.4, -16.0], [2.6, 34.4, 7.0], 'pf', rot=[5, 0, 0], pivot=[0, 24, -18]),
        Box('mane_ridge3', 'mane', [-2.2, 28.4, -30.0], [2.2, 30.8, -15.0], 'pf', rot=[3, 0, 0], pivot=[0, 22, -16]),
    ]
    spikes = ((22.0, 42.4, 18, 7.0, -10), (15.0, 42.6, 23, 8.0, -14), (8.0, 42.2, 17, 7.0, -18),
              (0.0, 33.6, 13, 6.0, -20), (-8.0, 33.2, 10, 5.0, -22), (-16.0, 31.0, 8, 4.4, -24), (-24.0, 30.0, 6, 3.6, -26))
    for i, (z, y, hgt, wd, tilt) in enumerate(spikes):
        art = spike_art(int(wd * 2), int(hgt * 2))
        for sd, ry in (('a', 26), ('b', -26)):
            b.append(Box(f'spike{i}{sd}', 'mane', [0, y - 1.0, z - wd / 2], [0, y + hgt, z + wd / 2], 'cl', rim=False,
                         rot=[tilt, ry, 0], pivot=[0, y, z], art={'east': (art, P, 'eEc'), 'west': (art, P, 'eEc')}))
    for i, (x, y, z, s) in enumerate(((-3.0, 66.0, 17.0, 2.6), (4.0, 61.0, 6.0, 2.0))):
        b.append(Box(f'shard{i}', 'mane', [x - s / 2, y - s / 2, z - s / 2], [x + s / 2, y + s / 2, z + s / 2], 'gl',
                     rot=[45, 45, 0], pivot=[x, y, z]))

    # ---- 前脚（geo の +X。反対は鏡）: 肩の瘤・太い上腕・前へ出る前腕・白い毛の手首・大きな白い爪 4 本
    fl = [
        Box('fl_shoulder', 'leg_fl', [4.6, 19.0, 8.6], [13.0, 33.0, 21.4], 'fr', rot=[0, 0, -6], pivot=[8, 33, 15]),
        rody('fl_upper', 'leg_fl', [8.8, 22.0, 15.0], [9.0, 13.0, 16.8], 5.8, 6.2, 'fr'),
        Box('fl_elbow', 'leg_fl_lo', [6.0, 11.6, 12.6], [11.8, 16.6, 18.4], 'fr'),
        rody('fl_fore', 'leg_fl_lo', [8.9, 3.6, 19.2], [8.9, 14.4, 15.6], 4.4, 4.6, 'fr'),
        Box('fl_cuff', 'leg_fl_lo', [6.2, 2.8, 16.6], [11.6, 6.4, 21.8], 'pf'),
        Box('fl_paw', 'leg_fl_lo', [5.6, 0.0, 16.6], [12.2, 3.4, 25.0], 'fr'),
    ]
    for k, x in enumerate((6.5, 8.1, 9.7, 11.3)):
        fl.append(Box(f'fl_claw{k}', 'leg_fl_lo', [x - 0.7, 0.0, 24.4], [x + 0.7, 2.0, 29.0], 'bn', rot=[-24, 0, 0], pivot=[x, 1.6, 24.6],
                      art={'up': (['ww', 'ww', 'ww', 'wW', 'WW', 'WW', 'WW', 'WW', 'WW'], P, '')}))
    for x in fl:
        b += [x, mirror(x, x.name.replace('fl_', 'fr_'), x.bone.replace('leg_fl', 'leg_fr'))]

    # ---- 後ろ脚: 太い腿・後ろへ傾く脛・白い毛の足首・前へ向く白い爪
    bl = [
        Box('bl_thigh', 'leg_bl', [3.6, 11.0, -20.0], [13.4, 30.0, -5.0], 'fr', rot=[-8, 0, 0], pivot=[8, 30, -12]),
        Box('bl_knee', 'leg_bl_lo', [6.0, 9.6, -12.4], [11.6, 15.0, -5.6], 'fr'),
        rody('bl_shin', 'leg_bl_lo', [8.8, 3.6, -16.6], [8.8, 13.0, -9.0], 4.2, 4.4, 'fr'),
        Box('bl_cuff', 'leg_bl_lo', [6.2, 2.8, -19.2], [11.4, 5.8, -13.8], 'pf'),
        Box('bl_paw', 'leg_bl_lo', [5.6, 0.0, -19.6], [12.0, 3.2, -10.6], 'fr'),
    ]
    w, h = px(bl[0], 'east')
    bl[0].art = {'east': (bolt_stripes(w, h, 14, 0.5, 6), P, ''), 'west': ([ln[::-1] for ln in bolt_stripes(w, h, 14, 0.5, 6)], P, '')}
    for k, x in enumerate((6.5, 8.1, 9.7, 11.3)):
        bl.append(Box(f'bl_claw{k}', 'leg_bl_lo', [x - 0.7, 0.0, -11.0], [x + 0.7, 1.8, -7.2], 'bn', rot=[-22, 0, 0], pivot=[x, 1.4, -10.8],
                      art={'up': (['ww', 'ww', 'wW', 'WW', 'WW', 'WW', 'WW'], P, '')}))
    for x in bl:
        b += [x, mirror(x, x.name.replace('bl_', 'br_'), x.bone.replace('leg_bl', 'leg_br'))]

    # ---- 尾: 3 節の折れ線（稲妻）。上に白い毛の稜、先に光る稲妻の板
    t1 = rodz('tail1', 'tail', [0.0, 28.0, -27.0], [-5.6, 34.0, -46.6], 7.0, 6.6, 'fr')
    t2 = rodz('tail2', 'tail_2', [-5.6, 33.4, -45.0], [5.6, 30.4, -62.6], 5.6, 5.4, 'fr')
    t3 = rodz('tail3', 'tail_3', [5.6, 30.6, -61.0], [-2.6, 35.6, -75.0], 4.2, 4.0, 'fr')
    for t in (t1, t2, t3):
        t.tiles = [(('up',), ['qp'], P, '', 0)]
        w, h = px(t, 'east')
        t.art = {f: (['p' * w, 'q' * w] + ['.' * w] * (h - 4) + ['p' * w, 'q' * w], P, '') for f in ('east', 'west')}
    ba = bolt_art(28, 16)
    tip = Box('tail_bolt', 'tail_3', [-2.6, 30.0, -86.0], [-2.6, 41.0, -72.0], 'cl', rim=False,
              art={'east': (ba, P, 'eE'), 'west': ([ln[::-1] for ln in ba], P, 'eE')})
    b += [t1, t2, t3, tip]
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'raiju_F.geo.json', out / 'raiju_F.png', PPU,
              'geometry.raiju_lowpoly', glow_png=out / 'raiju_glow.png')
    print(r)
