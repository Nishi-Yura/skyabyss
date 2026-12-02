# -*- coding: utf-8 -*-
"""雷蛾（static_moth）の箱の模型（12/02、手順 1 の設計ファイル）。
  python -I tools/models/mob/static_moth_final.py <出力フォルダ>
雷の背（嵐の土地）の飛ぶ敵。宙を舞い、4 秒かけて帯電して（翅の模様が明るくなる）放電を人から人へ跳ばす（doc 12 §敵）。
骨は今の geo のまま（root が Y 180° 回るので、設計の前は +Z。触角の骨が z +5）。1 単位 = 2 画素。
形: 綿毛の胸（前に白い襟巻き）・大きな黒い複眼の小さな頭・羽毛の櫛の触角 2 本・下へ反る 3 節の縞の腹・
大きく張った三角の前翅と丸い後翅（厚さ 0 の板。前の縁に暗い翅脈の角材）・細い脚 3 対。
色: 胴は青灰の綿毛 / 翅は鈍い青に紺の縁と翅脈 / 襟と翅の縁の房は白 / 差し色は稲妻の淡い黄。
光る所は翅の稲妻のジグザグの帯だけ（帯電で明るくなる所。帯電の絵 static_moth_charge.png も書く）。
"""
import json
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg, face_wh, FACES  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/static_moth_lowpoly.geo.json'
PPU = 2

MATS = {
    'fu': {'ramp': ['#5e6c88', '#6f7e9b', '#8090ad', '#91a2bf', '#a3b4cf', '#b5c5dd', '#c8d6ea', '#dde7f4'], 'pat': 'plain', 'noise': 0.3},
    'wt': {'ramp': ['#8f9bb3', '#a1adc3', '#b3bed2', '#c4cedf', '#d3dcea', '#e0e7f2', '#ebf0f8', '#f6f9fd'], 'pat': 'plain', 'noise': 0.3},
    'nv': {'ramp': ['#141d36', '#1b2645', '#223054', '#2a3a63', '#334572', '#3d5081', '#485c90', '#55699e'], 'pat': 'plain', 'noise': 0.3},
    'ey': {'ramp': ['#07080d', '#0b0d14', '#10131c', '#151924', '#1b202d', '#222837', '#2a3142', '#333b4f'], 'pat': 'plain', 'noise': 0.2},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#0b0d14', 'n': '#1b2645', 'N': '#2a3a63', 'v': '#3a4a70', 'b': '#647898', 'B': '#7487a6', 'c': '#8a9cba',
    'f': '#c8d6ea', 'F': '#eef3fa', 'g': '#91a2bf', 'G': '#b5c5dd', 'z': '#ffe46a', 'Z': '#fff8d6', 'h': '#9fb4d8',
}


# ---- 絵の道具（面の大きさに合わせる。art は面より大きいと黙って切られるので必ずここを通す） ----
def fit(lines, w, h):
    H0, W0 = len(lines), max(len(ln) for ln in lines)
    lines = [ln.ljust(W0, '.') for ln in lines]
    return [''.join(lines[int(y * H0 / h)][int(x * W0 / w)] for x in range(w)) for y in range(h)]


def A(b, f, lines, glow='', pal=P):
    w, h = dict(zip(FACES, face_wh(b, PPU)))[f]
    if len(lines) != h or len(lines[0]) != w:
        lines = fit(lines, w, h)
    b.art[f] = (lines, pal, glow)
    return b


def shape(w, h, inside, paint):
    """inside(u, v) で形を決め、paint(u, v, x, y, edge) で字を返す（外は '.' = 透明）"""
    m = [[inside(x / (w - 1), y / (h - 1)) for x in range(w)] for y in range(h)]
    out = []
    for y in range(h):
        row = ''
        for x in range(w):
            if not m[y][x]:
                row += '.'
                continue
            edge = any(not (0 <= x + dx < w and 0 <= y + dy < h and m[y + dy][x + dx])
                       for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            row += paint(x / (w - 1), y / (h - 1), x, y, edge)
        out.append(row)
    return out


# ---- 翅（列 0 = 付け根、行 0 = 前の縁） ----
def fore_in(u, v):
    depth = 0.42 + 0.58 * min(1, u / 0.8)          # 付け根は細く、外へ広がる
    if v > depth:
        return False
    return v >= 0 and (u - 0.78) / 0.22 + v / 1.0 <= 1.0 + 0.02 or u < 0.78   # 外の縁を斜めに落とす


def zig(v, amp=2.0, per=5.0):
    t = (v * 22) % per / per
    return amp * (4 * t - 1 if t < 0.5 else 3 - 4 * t)


def fore_paint(u, v, x, y, edge):
    if edge:
        return 'f' if v > 0.6 and u > 0.5 else 'n'
    zc = 16 + zig(v)                                 # 稲妻の帯（真ん中を縦に走るジグザグ）
    if abs(x - zc) < 0.9:
        return 'Z'
    if abs(x - zc) < 1.9:
        return 'z'
    zc2 = 26 + zig(v, 1.4, 4) - 6 * v                # 先の小さなジグザグ
    if abs(x - zc2) < 0.8 and v < 0.8:
        return 'z'
    if y in (2, 3) and x < 28:
        return 'v'                                   # 前の翅脈
    if (x - 2) % 7 == 0 and y > 4 and abs(y - (x * 0.35 + 6)) < 1.2:
        return 'v'
    if u > 0.86:
        return 'N'
    if x < 6:
        return 'g'                                   # 付け根の綿毛
    return 'b'


def hind_in(u, v):
    du, dv = (u - 0.38) / 0.66, (v - 0.4) / 0.62
    return du * du + dv * dv <= 1.0 and u >= 0


def hind_paint(u, v, x, y, edge):
    if edge:
        return 'f' if v > 0.5 else 'n'
    zc = 11 + zig(v, 1.6, 4)
    if abs(x - zc) < 0.9:
        return 'Z'
    if abs(x - zc) < 1.7:
        return 'z'
    if u > 0.78 or v > 0.86:
        return 'N'
    if x < 4:
        return 'g'
    return 'B'


ANT = shape(10, 16, lambda u, v: True,
            lambda u, v, x, y, e: ('n' if abs(x - (4 + 3 * (1 - v))) < 0.8 else
                                   ('G' if (y % 2 == 0 and abs(x - (4 + 3 * (1 - v))) < 3.2 + 1.5 * (1 - abs(v - 0.5) * 2)) else '.')))

TUFT = ['.F..F.F..F.', 'FfF.fFfF.fF', 'ffFfffFffFf', 'fffffffffff']


def moth():
    b = []
    # 胸: 綿毛の塊と前の白い襟巻き、背の綿の房
    th = Box('thorax', 'body', [-2.6, 4.2, -1.6], [2.6, 9.4, 4.4], 'fu')
    A(th, 'up', ['GGGGGGGGGG', 'gGGGGGGGGg'] + ['gggggggggg'] * 10)
    b.append(th)
    b.append(A(Box('ruff', 'body', [-3.2, 4.4, 3.2], [3.2, 9.9, 4.9], 'wt'), 'south',
               ['FFFFFFFFFFFF', 'fFFFFFFFFFFf'] + ['ffffffffffff'] * 8 + ['GGGGGGGGGGGG']))
    b.append(A(A(Box('tuft_a', 'body', [0, 9.0, -1.2], [0, 11.2, 4.0], 'cl', rim=False), 'east', TUFT), 'west', TUFT))
    b.append(A(A(Box('tuft_b', 'body', [-2.2, 9.0, 1.4], [2.2, 10.8, 1.4], 'cl', rim=False), 'north', TUFT), 'south', TUFT))
    # 頭: 紺の小さな頭、大きな黒い複眼（両脇）、口の房
    hd = Box('head', 'body', [-1.9, 5.0, 4.4], [1.9, 8.4, 7.4], 'nv')
    A(hd, 'south', ['NNNNNNNN', 'nNnnnnNn', 'nnnnnnnn', 'nnnffnnn', 'nnffffnn', 'nnnffnnn', 'nnnnnnnn'])
    b.append(hd)
    eye = Box('eye_l', 'body', [-2.7, 5.4, 4.9], [-1.5, 8.0, 7.0], 'ey')
    for f in ('west', 'south', 'north', 'up'):
        w, h = dict(zip(FACES, face_wh(eye, PPU)))[f]
        A(eye, f, ['k' * w if y else 'v' * w for y in range(h)] if f == 'up' else
          [''.join('h' if (y == 1 and x == 1) else ('v' if y == 0 else 'k') for x in range(w)) for y in range(h)])
    b.append(eye)
    b.append(mirror(eye, 'eye_r'))
    # 腹: 3 節を下へ反らせる。紺と青灰の縞
    for nm, frm, to, ang, wdt in (('abd_a', [-2.3, 4.4, -6.6], [2.3, 8.6, -1.0], 8, 9),
                                  ('abd_b', [-1.7, 4.8, -10.6], [1.7, 7.8, -6.0], 15, 7),
                                  ('abd_c', [-1.0, 5.3, -13.2], [1.0, 7.1, -10.1], 22, 4)):
        bx = Box(nm, 'body', frm, to, 'fu', rot=[ang, 0, 0], pivot=[0, 6.6, -1.0])
        for f in ('east', 'west', 'up'):
            w, h = dict(zip(FACES, face_wh(bx, PPU)))[f]
            if f == 'up':
                A(bx, f, [('nnnn' if (y // 3) % 2 == 0 else 'gggg') * w for y in range(h)])
            else:
                A(bx, f, [''.join(('n' if (x // 3) % 2 == 0 else ('G' if y == 0 else 'g')) for x in range(w)) for y in range(h)])
        b.append(bx)
    # 脚 3 対（左。右は鏡）: 胸の下から外へ、膝で折れて下へ
    for i, z in enumerate((3.4, 1.6, -0.4)):
        knee = (3.2 + 0.3 * i, 3.4, z + 1.2 - 1.2 * i)
        b.append(seg(f'leg{i}a_l', 'body', (1.4, 4.8, z), knee, 0.7, 0.7, 'nv'))
        b.append(seg(f'leg{i}b_l', 'body', knee, (knee[0] + 0.4, 2.0, knee[2] + 0.6 - 0.8 * i), 0.6, 0.6, 'nv'))
    # 触角（骨 antennae）: 羽毛の櫛の板を外と前へ開く
    for nm, s in (('ant_l', -1), ('ant_r', 1)):
        a = Box(nm, 'antennae', [s * 0.9, 7.8, 6.0], [s * 0.9, 15.2, 10.4], 'cl', rim=False,
                rot=[-20, s * -30, s * 42], pivot=[s * 0.9, 8.0, 6.4])
        A(A(a, 'east', [ln for ln in ANT]), 'west', [ln[::-1] for ln in ANT])
        b.append(a)
    b.append(Box('ant_root', 'antennae', [-1.3, 7.6, 5.8], [1.3, 8.6, 7.0], 'nv'))
    # 翅（左 = +X の骨 wing_l。右は鏡）: 北の面を上へ向けた厚さ 0 の板（X -90°）。上下の面の絵は左右が返ることがあるので使わない
    fw, fh = 32, 22
    fore = Box('fore_l', 'wing_l', [1.2, 7.6, -3.0], [17.0, 7.6 + 11.0, -3.0], 'cl', rim=False, rot=[-90, 0, -22], pivot=[1.0, 7.6, -3.0])
    fart = shape(fw, fh, fore_in, fore_paint)
    A(fore, 'north', fart, 'zZ')
    A(fore, 'south', [ln[::-1] for ln in fart], 'zZ')
    b.append(fore)
    hw, hh = 22, 16
    hind = Box('hind_l', 'wing_l', [1.0, 7.2, -9.4], [12.0, 7.2 + 8.0, -9.4], 'cl', rim=False, rot=[-90, 0, -14], pivot=[1.0, 7.2, -9.4])
    hart = [ln for ln in shape(hw, hh, hind_in, hind_paint)][::-1]
    A(hind, 'north', hart, 'zZ')
    A(hind, 'south', [ln[::-1] for ln in hart], 'zZ')
    b.append(hind)
    b.append(Box('costa_l', 'wing_l', [1.2, 7.3, 7.2], [14.6, 7.9, 8.0], 'nv', rot=[0, 0, -22], pivot=[1.0, 7.6, 7.6]))
    by = {x.name: x for x in b}
    for nm in ('fore_l', 'hind_l', 'costa_l'):
        b.append(mirror(by[nm], nm[:-2] + '_r', 'wing_r'))
    for i in range(3):
        for p in 'ab':
            b.append(mirror(by[f'leg{i}{p}_l'], f'leg{i}{p}_r'))
    return b


def charge_png(geo, png, out):
    """帯電の絵: 翅の面だけを明るくした絵（ChargeLayer が足す）"""
    g = json.loads(Path(geo).read_text(encoding='utf-8'))['minecraft:geometry'][0]
    src = Image.open(png).convert('RGBA')
    im = Image.new('RGBA', src.size, (0, 0, 0, 0))
    for bone in g['bones']:
        if bone['name'] not in ('wing_l', 'wing_r'):
            continue
        for c in bone.get('cubes', []):
            for f in c['uv'].values():
                (u, v), (w, h) = f['uv'], f['uv_size']
                u, w = (u + w, -w) if w < 0 else (u, w)
                v, h = (v + h, -h) if h < 0 else (v, h)
                for y in range(int(v), int(v + h)):
                    for x in range(int(u), int(u + w)):
                        r, gg, bb, a = src.getpixel((x, y))
                        if a:
                            im.putpixel((x, y), (min(255, r + 90), min(255, gg + 90), min(255, bb + 40), a))
    im.save(out)


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(moth(), MATS, BONES, out / 'static_moth_F.geo.json', out / 'static_moth_F.png', PPU,
              'geometry.static_moth_lowpoly', glow_png=out / 'static_moth_glow.png')
    charge_png(out / 'static_moth_F.geo.json', out / 'static_moth_F.png', out / 'static_moth_charge.png')
    print(r)
