# -*- coding: utf-8 -*-
"""珊瑚に呑まれた祭司（temple_keeper）の箱の模型（12/02、手順 1 のラフ。組 other05）。
  python -I tools/models/mob/temple_keeper_final.py <出力フォルダ>
沈んだ神殿（deep_temple）の奥の主。長衣の祭司の亡骸に珊瑚と貝が育ち、裾から触手 4 本が這い出る。三叉の槍（fore_r に焼き込み）。
技: 潮の槍・三連の突き・渦・満ち潮（槍を掲げて回る）・潮の眼（貝の仮面が左右に割れ、奥の一つ目から光の帯）。前は -Z、骨は今の geo のまま。
形: 背の曲がった高い祭司。大きな頭巾に縦に割れる貝の仮面 / 頭巾の左から大きな珊瑚の角（右は小さな芽だけ）/ 頭の後ろに欠けた石の輪が浮く /
左肩に大きな帆立の肩当て（右は無い）/ 三段に広がる長衣と破れた裾 / 胸から裾へ金の帯（前後）/ 右手に緑青の三叉の槍、左手は細長い爪。
色: 長衣は深い青緑 / 珊瑚は紅 / 仮面と石の輪は貝の白 / 槍は緑青の銅 / 帯は金。光る所は仮面の奥の一つ目だけ（淡い水色）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg  # noqa: E402
from ash_kit import draw, check, rod_x, rod_z, wh  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/temple_keeper_lowpoly.geo.json'
PPU = 2


def mir(b, name, bone):
    """mobkit.mirror は east/west の絵の前後を返さないので、ここで返す"""
    m = mirror(b, name, bone)
    for f in ('east', 'west'):
        if f in m.art:
            lines, pal, gl = m.art[f]
            m.art[f] = ([ln[::-1] for ln in lines], pal, gl)
    return m


MATS = {
    'rb': {'ramp': ['#0e1c20', '#14262b', '#1a3137', '#213d43', '#2a4a51', '#33585f', '#3e676e', '#4a777e'], 'pat': 'cloth', 'noise': 0.3},
    'dk': {'ramp': ['#05090a', '#070c0e', '#0a1013', '#0d1518', '#111a1e', '#152024', '#1a262a', '#1f2c31'], 'pat': 'plain', 'noise': 0.2},
    'tn': {'ramp': ['#0c1a1c', '#122428', '#182e32', '#1f393d', '#284549', '#325257', '#3d5f63', '#496d70'], 'pat': 'plain', 'noise': 0.4},
    'sk': {'ramp': ['#3a4a47', '#4a5c58', '#5b6e69', '#6c807a', '#7e918b', '#90a29b', '#a2b3ab', '#b4c3bb'], 'pat': 'plain', 'noise': 0.4},
    'mk': {'ramp': ['#7d7262', '#93887a', '#a89e8e', '#bcb3a2', '#cec6b5', '#ddd6c6', '#eae4d6', '#f5f1e6'], 'pat': 'plain', 'noise': 0.3},
    'st': {'ramp': ['#55534c', '#69665e', '#7d7a71', '#918d83', '#a4a095', '#b6b2a7', '#c7c3b8', '#d6d3c9'], 'pat': 'stone', 'noise': 0.6},
    'co': {'ramp': ['#5a1414', '#78201e', '#962e2a', '#b23e36', '#c95244', '#dc6a58', '#ea8670', '#f6a890'], 'pat': 'plain', 'noise': 0.5},
    'br': {'ramp': ['#1c2a25', '#25382f', '#2f4a3c', '#3c5d4b', '#4c725c', '#5f8970', '#76a087', '#90b8a0'], 'pat': 'metal', 'noise': 0.4},
    'gd': {'ramp': ['#4a3410', '#624616', '#7c5a1e', '#967028', '#b08834', '#c8a044', '#dcb85a', '#ecd078'], 'pat': 'metal', 'noise': 0.3},
    'eg': {'ramp': ['#6fe0dc', '#84e6e2', '#99ece8', '#aef1ee', '#c2f5f3', '#d5f9f7', '#e8fcfb', '#f6fffe'], 'pat': 'plain', 'noise': 0.1, 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#05090a', 'K': '#111a1e', 'm': '#a89e8e', 'M': '#f5f1e6', 'c': '#b23e36', 'C': '#f6a890',
    'g': '#7c5a1e', 'G': '#ecd078', 'r': '#1a3137', 'R': '#3e676e', 'w': '#ddd6c6', 's': '#4a5c58', 'n': '#122428',
    'e': '#c2f5f3',
}


# ---- 絵 ----
def mask_fn(x, y, w, h):
    """貝の仮面の半分: 縦の筋（帆立の放射）、目の高さに暗い切れ込み、下の縁に紅の線、割れ目の縁は明るい"""
    if y in (h - 2,):
        return 'c'
    if y == h - 1:
        return 'm'
    if y == 0:
        return 'M'
    if 7 <= y <= 8 and 1 <= x <= w - 2:
        return 'k'
    if x % 3 == 1:
        return 'm'
    return '.'


def hood_front(x, y, w, h):
    """頭巾の前: 縁 2 画素の青緑、中は暗い（仮面の回りの影）"""
    return 'R' if (x < 2 or x >= w - 2 or y < 2) else 'k'


def stole_fn(x, y, w, h):
    """金の帯: 縁の線と、6 行ごとに輪の紋（祭司の眼の印）"""
    if x in (0, w - 1):
        return 'g'
    yy = y % 8
    if yy in (2, 5) and 1 <= x <= w - 2:
        return 'G' if x in (2, w - 3) or yy == 2 and 2 <= x <= w - 3 or yy == 5 and 2 <= x <= w - 3 else '.'
    if 3 <= yy <= 4 and x in (2, w - 3):
        return 'G'
    if 3 <= yy <= 4 and x in (w // 2 - 1, w // 2):
        return 'k'
    return '.'


def tatter(w, h, base='r', hi='R'):
    cut = [(h - 1 - (0, 3, 1, 5, 2, 0, 4, 1, 3)[(x // 2) % 9]) for x in range(w)]
    return [''.join((hi if y < 2 else base) if y <= cut[x] else '.' for x in range(w)) for y in range(h)]


def shell_fn(x, y, w, h):
    """帆立の肩当て: 放射の筋と縁の紅"""
    if y == h - 1:
        return 'c'
    if y == 0:
        return 'M'
    return 'm' if x % 4 == 0 else '.'


def ring_fn(x, y, w, h):
    """石の輪の刻み: 4 画素ごとに縦の溝"""
    return 'K' if x % 5 == 2 and 0 < y < h - 1 else '.'


# ---- 部品 ----
def head():
    hood = Box('hood', 'head', [-5.6, 40.0, -5.6], [5.6, 52.4, 4.6], 'rb')
    draw(hood, 'north', hood_front, P)
    b = [
        hood,
        Box('hood_peak', 'head', [-4.4, 51.6, -3.6], [4.4, 54.6, 4.0], 'rb', rot=[-14, 0, 0], pivot=[0, 52, 0]),
        Box('hood_tail', 'head', [-3.0, 46.0, 3.6], [3.0, 53.0, 7.4], 'rb', rot=[-22, 0, 0], pivot=[0, 52, 4]),
        Box('eye', 'head', [-1.5, 46.4, -5.85], [1.5, 48.8, -5.5], 'eg'),
        Box('eye_lid', 'head', [-2.2, 48.8, -5.8], [2.2, 49.6, -5.5], 'dk'),
    ]
    mk = Box('mask_l', 'mask_l', [0.0, 42.4, -6.9], [4.2, 51.4, -5.9], 'mk')
    draw(mk, 'north', mask_fn, P)
    draw(mk, 'south', mask_fn, P)
    b += [mk, mir(mk, 'mask_r', 'mask_r')]
    # 仮面の上の縁に紅の小さな珊瑚（左右に 1 つずつ、左を大きく）
    b.append(Box('mask_coral_l', 'mask_l', [2.6, 50.8, -6.8], [3.8, 53.0, -5.9], 'co'))
    b.append(Box('mask_coral_r', 'mask_r', [-3.4, 50.8, -6.8], [-2.4, 52.0, -5.9], 'co'))
    # 左の大きな珊瑚の角（XY の面で枝分かれ）、右は芽だけ
    for i, (a, c, wd) in enumerate((
            ((3.6, 50.0, -0.5), (8.6, 58.0, -0.5), 2.2),
            ((8.0, 57.0, -0.5), (7.2, 63.4, -0.5), 1.6),
            ((8.2, 57.2, -0.5), (12.6, 61.0, -0.5), 1.5),
            ((5.8, 53.6, -0.5), (11.4, 55.2, -0.5), 1.6),
            ((10.8, 55.0, -0.5), (12.6, 57.8, -0.5), 1.1))):
        b.append(rod_z(f'coral{i}', 'head', a, c, wd + 0.4, wd, 'co'))
    for i, (x, y) in enumerate(((7.2, 63.4), (12.6, 61.0), (12.6, 57.8))):
        b.append(Box(f'coral_tip{i}', 'head', [x - 0.9, y - 0.6, -1.4], [x + 0.9, y + 0.8, 0.4], 'mk'))
    b.append(rod_z('coral_sprout', 'head', (-3.8, 50.6, 0.0), (-6.0, 54.4, 0.0), 1.4, 1.2, 'co'))
    b.append(Box('coral_sprout_tip', 'head', [-6.8, 54.0, -0.6], [-5.4, 55.2, 0.6], 'mk'))
    # 頭の後ろに浮く欠けた石の輪（6 片のうち 2 片が無い）
    import math
    cx, cy, cz, r = 0.0, 49.0, 9.0, 9.0
    for i, ang in enumerate((100, 150, 200, 330, 20)):
        a0, a1 = math.radians(ang), math.radians(ang + 40)
        p0 = (cx + r * math.cos(a0), cy + r * math.sin(a0), cz)
        p1 = (cx + r * math.cos(a1), cy + r * math.sin(a1), cz)
        piece = rod_z(f'halo{i}', 'head', p0, p1, 1.6, 2.0, 'st')
        b.append(piece)
    return b


def torso():
    t = 'torso'
    b = [
        Box('chest', t, [-7.0, 22.0, -5.0], [7.0, 36.0, 5.0], 'rb', rot=[8, 0, 0], pivot=[0, 24, 0]),
        Box('mantle', t, [-9.6, 32.6, -6.2], [9.6, 39.4, 6.0], 'rb', rot=[8, 0, 0], pivot=[0, 24, 0]),
        Box('hump', t, [-6.2, 30.0, 3.4], [6.2, 38.6, 8.4], 'rb', rot=[8, 0, 0], pivot=[0, 24, 0]),
        Box('neck', t, [-2.6, 38.6, -3.6], [2.6, 42.0, 1.6], 'dk'),
    ]
    for side, z0, z1 in (('f', -5.5, -4.9), ('b', 4.9, 5.5)):
        s = Box(f'stole_{side}', t, [-1.6, 22.4, z0], [1.6, 39.6, z1], 'gd', rot=[8, 0, 0], pivot=[0, 24, 0])
        draw(s, 'north' if side == 'f' else 'south', stole_fn, P)
        b.append(s)
    # 背の瘤から後ろ上へ伸びる珊瑚（右寄り）と、右肩の小さな貝殻の群れ
    for i, (a, c, wd) in enumerate((((-3.0, 36.0, 7.0), (-3.0, 42.0, 11.5), 1.8),
                                    ((-3.0, 40.0, 10.0), (-3.0, 41.2, 14.0), 1.2))):
        b.append(rod_x(f'back_coral{i}', t, a, c, wd, wd + 0.2, 'co'))
    b.append(Box('back_coral_tip', t, [-3.9, 41.0, 13.4], [-2.1, 42.4, 14.8], 'mk'))
    for i, (x, y, z) in enumerate(((-8.0, 39.0, -2.0), (-6.6, 39.4, 1.6), (-8.6, 38.6, 3.2))):
        b.append(Box(f'barnacle{i}', t, [x - 1, y - 0.6, z - 1], [x + 1, y + 1.2, z + 1], 'mk'))
    return b


def robe():
    r = 'robe'
    b = [
        Box('robe_hi', r, [-7.6, 15.0, -6.0], [7.6, 23.6, 6.0], 'rb'),
        Box('robe_mid', r, [-9.6, 7.0, -8.0], [9.6, 16.0, 8.0], 'rb'),
        Box('robe_lo', r, [-12.0, 0.6, -11.0], [12.0, 7.6, 11.0], 'rb'),
    ]
    for nm, (z, y0, y1, xw) in (('hi', (-6.0, 15.2, 23.2, 1.6)), ('mid', (-8.0, 7.2, 15.8, 1.8)), ('lo', (-11.0, 0.8, 7.4, 2.0))):
        f = Box(f'stole_{nm}_f', r, [-xw, y0, z - 0.4], [xw, y1, z + 0.2], 'gd')
        draw(f, 'north', stole_fn, P)
        k = Box(f'stole_{nm}_b', r, [-xw, y0, -z - 0.2], [xw, y1, -z + 0.4], 'gd')
        draw(k, 'south', stole_fn, P)
        b += [f, k]
    # 破れた裾（透ける板）を前後左右に
    for nm, frm, to, faces in (('f', [-12, -1.4, -11.05], [12, 2.0, -11.05], ('north', 'south')),
                               ('b', [-12, -1.4, 11.05], [12, 2.0, 11.05], ('north', 'south')),
                               ('l', [12.05, -1.4, -11], [12.05, 2.0, 11], ('east', 'west'))):
        p = Box(f'hem_{nm}', r, frm, to, 'cl', rim=False)
        for fc in faces:
            w, h = wh(p, fc)
            p.art[fc] = (tatter(w, h), P, '')
        b.append(p)
        if nm == 'l':
            b.append(mir(p, 'hem_r', r))
    # 上の二段の裾にも破れた縁（重ね着の衣に見せる。前後左右）
    for nm, (y, hx, hz) in (('hi', (15.0, 7.6, 6.0)), ('mid', (7.0, 9.6, 8.0))):
        for k, frm, to, faces in (('f', [-hx, y - 2.6, -hz - 0.05], [hx, y + 0.4, -hz - 0.05], ('north', 'south')),
                                  ('b', [-hx, y - 2.6, hz + 0.05], [hx, y + 0.4, hz + 0.05], ('north', 'south')),
                                  ('l', [hx + 0.05, y - 2.6, -hz], [hx + 0.05, y + 0.4, hz], ('east', 'west'))):
            p = Box(f'tier_{nm}_{k}', r, frm, to, 'cl', rim=False)
            for fc in faces:
                w, h = wh(p, fc)
                p.art[fc] = (tatter(w, h), P, '')
            b.append(p)
            if k == 'l':
                b.append(mir(p, f'tier_{nm}_r', r))
    # 右の腰に育った珊瑚の塊（左右非対称の 3 つめ）
    for i, (a, c, wd) in enumerate((((-9.0, 10.0, -3.0), (-13.0, 15.0, -3.0), 2.0),
                                    ((-11.6, 13.0, -3.0), (-11.0, 18.4, -3.0), 1.4))):
        b.append(rod_z(f'hip_coral{i}', r, a, c, wd + 0.4, wd, 'co'))
    b.append(Box('hip_coral_tip', r, [-14.0, 14.2, -4.0], [-12.4, 15.8, -2.2], 'mk'))
    return b


def arms():
    b = [
        seg('upper_l', 'arm_l', (9.4, 38.6, 0.0), (11.0, 28.0, -2.0), 4.2, 4.2, 'rb'),
        seg('fore_l_bone', 'fore_l', (11.0, 29.4, -2.0), (12.0, 18.4, -6.6), 3.0, 3.0, 'sk'),
        seg('sleeve_l', 'fore_l', (11.0, 30.0, -2.0), (11.6, 23.0, -4.6), 5.6, 5.6, 'rb'),
        Box('hand_l', 'fore_l', [10.6, 15.6, -8.4], [13.6, 19.2, -5.4], 'sk'),
    ]
    # 細長い爪 3 本（明るい骨の色）
    for i, dx in enumerate((-1.0, 0.0, 1.0)):
        b.append(seg(f'claw{i}_l', 'fore_l', (12.1 + dx, 16.0, -7.0), (12.1 + dx * 1.4, 11.2, -9.6), 0.8, 0.8, 'mk'))
    # 左肩の帆立の肩当て（右には無い）
    sh = Box('pauldron', 'arm_l', [7.4, 37.0, -5.2], [14.6, 40.0, 5.2], 'mk', rot=[0, 0, -18], pivot=[9.4, 38.6, 0])
    draw(sh, 'east', shell_fn, P)
    draw(sh, 'north', shell_fn, P)
    draw(sh, 'south', shell_fn, P)
    sh2 = Box('pauldron_top', 'arm_l', [8.0, 39.6, -3.6], [12.6, 42.0, 3.6], 'mk', rot=[0, 0, -18], pivot=[9.4, 38.6, 0])
    b += [sh, sh2, Box('pauldron_coral', 'arm_l', [11.4, 40.0, -1.0], [12.6, 44.2, 0.4], 'co', rot=[0, 0, -18], pivot=[9.4, 38.6, 0])]
    # 右腕と槍（fore_r に焼き込み）
    b += [
        seg('upper_r', 'arm_r', (-9.4, 38.6, 0.0), (-11.0, 28.0, -2.0), 4.2, 4.2, 'rb'),
        Box('shoulder_wrap_r', 'arm_r', [-12.0, 35.0, -3.0], [-7.6, 39.6, 3.0], 'rb'),
        seg('fore_r_bone', 'fore_r', (-11.0, 29.4, -2.0), (-11.0, 21.6, -8.4), 3.0, 3.0, 'sk'),
        seg('sleeve_r', 'fore_r', (-11.0, 30.0, -2.0), (-11.0, 24.6, -6.0), 5.6, 5.6, 'rb'),
        Box('hand_r', 'fore_r', [-12.8, 19.6, -10.8], [-9.2, 23.4, -7.2], 'sk'),
        Box('shaft', 'fore_r', [-11.6, 3.6, -9.6], [-10.4, 40.0, -8.4], 'br'),
        Box('butt', 'fore_r', [-12.0, 2.6, -10.0], [-10.0, 4.6, -8.0], 'br'),
        Box('collar_t', 'fore_r', [-12.4, 38.0, -10.4], [-9.6, 40.4, -7.6], 'gd'),
        Box('cross', 'fore_r', [-16.0, 40.0, -9.8], [-6.0, 41.6, -8.2], 'br'),
        Box('prong_m', 'fore_r', [-11.7, 41.4, -9.7], [-10.3, 49.0, -8.3], 'br'),
        Box('prong_m_tip', 'fore_r', [-11.3, 48.8, -9.3], [-10.7, 50.6, -8.7], 'mk'),
    ]
    pl = Box('prong_o', 'fore_r', [-7.4, 41.4, -9.6], [-6.0, 47.0, -8.4], 'br')
    plt = Box('prong_o_tip', 'fore_r', [-7.0, 46.8, -9.3], [-6.4, 48.4, -8.7], 'mk')
    barb = Box('barb_o', 'fore_r', [-8.6, 44.0, -9.4], [-7.2, 44.8, -8.6], 'br')
    b += [pl, plt, barb]
    # 外の刃を軸 x=-11 で返す
    for x in (pl, plt, barb):
        m = Box(x.name.replace('_o', '_i'), 'fore_r', [-22 - x.to[0], x.frm[1], x.frm[2]], [-22 - x.frm[0], x.to[1], x.to[2]], x.mat)
        b.append(m)
    # 軸に絡む珊瑚の小枝（前後どちらからも見える）
    b.append(rod_z('shaft_coral', 'fore_r', (-11.0, 30.0, -9.0), (-13.8, 33.6, -9.0), 1.2, 1.0, 'co'))
    return b


def tentacles():
    b = []
    pts = [((0, 4.6, -8.0), (0.6, 2.4, -14.0), 5.0), ((0.6, 2.4, -14.0), (1.4, 1.6, -19.6), 3.6), ((1.4, 1.6, -19.6), (2.2, 4.4, -23.0), 2.4)]
    for k, (a, c, w) in enumerate(pts):
        t0 = rod_x(f't0_{k}', 'tent0', a, c, w, w, 'tn')
        t0.tiles = [(('east', 'west'), ['.w..'], P, '', -2)]
        b.append(t0)
        t2 = rod_x(f't2_{k}', 'tent2', (-a[0], a[1], -a[2]), (-c[0], c[1], -c[2]), w, w, 'tn')
        t2.tiles = [(('east', 'west'), ['.w..'], P, '', -2)]
        b.append(t2)
    side = [((8.0, 4.6, 0.0), (14.0, 2.4, -0.6), 5.0), ((14.0, 2.4, -0.6), (19.6, 1.6, -1.4), 3.6), ((19.6, 1.6, -1.4), (23.0, 4.4, -2.2), 2.4)]
    for k, (a, c, w) in enumerate(side):
        t1 = seg(f't1_{k}', 'tent1', a, c, w, w, 'tn')
        t1.tiles = [(('north', 'south'), ['.w..'], P, '', -2)]
        b.append(t1)
        t3 = seg(f't3_{k}', 'tent3', (-a[0], a[1], -a[2]), (-c[0], c[1], -c[2]), w, w, 'tn')
        t3.tiles = [(('north', 'south'), ['.w..'], P, '', -2)]
        b.append(t3)
    return b


def model():
    return head() + torso() + robe() + arms() + tentacles()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    boxes = model()
    check(boxes, MATS)
    r = build(boxes, MATS, BONES, out / 'temple_keeper_F.geo.json', out / 'temple_keeper_F.png', PPU,
              'geometry.temple_keeper_lowpoly', glow_png=out / 'temple_keeper_glow.png')
    print(r)
