# -*- coding: utf-8 -*-
"""雷角の大羊（storm_ram）の箱の模型（12/02、手順 1 のラフ）。
  python -I tools/models/mob/storm_ram_final.py <出力フォルダ>
嵐の高地の名のある強敵（doc 44 の 5）。角の突進・後ろ脚で立つ雷の蹄・頭突き。前は -Z、左（_l）は +X。骨は今の geo のまま。
形: 背の毛が「雷雲」の大羊。肩が高く盛り上がった毛の塊（下側は雨雲の暗い灰）・低く前へ出た長い顔・額の厚い骨の板（頭突きの槌）・
左右に大きく巻く二本の角（右は先が折れている）・背の上に浮く小さな雲 2 つ（大きさ違い）・白い靴下の毛と黒い割れた蹄。
色: 毛は白い雲（巻き毛の線・腹側は嵐の灰・暗い稲妻のジグザグ）/ 顔と脚は暗い青墨 / 角と額の板は象牙（暗い輪）/ 目は横長の瞳の黄。
光る所は角の外側の溝だけ（淡い青の雷が角を走る）。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, face_wh, FACES  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/storm_ram_lowpoly.geo.json'
PPU = 2


# ---- この組の道具（mobkit を変えずに足す） ----
def segz(name, bone, a, b, h, w, mat, ext=0.0, **kw):
    """a から b へ伸びる角材。Z に沿った箱を X → Y の順で回すだけ（断面が転がらない）。h は Y、w は X の太さ。
    ext は両端を少し伸ばして継ぎ目を沈める量"""
    dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    if dz >= 0:
        rx = math.degrees(math.asin(dy / ln))
        ry = math.degrees(math.atan2(dx, dz))
        frm = [a[0] - w / 2, a[1] - h / 2, a[2] - ext]
        to = [a[0] + w / 2, a[1] + h / 2, a[2] + ln + ext]
    else:
        rx = math.degrees(math.asin(-dy / ln))
        ry = math.degrees(math.atan2(-dx, -dz))
        frm = [a[0] - w / 2, a[1] - h / 2, a[2] - ln - ext]
        to = [a[0] + w / 2, a[1] + h / 2, a[2] + ext]
    return Box(name, bone, frm, to, mat, rot=[round(rx, 2), round(ry, 2), 0], pivot=list(a), **kw)


def mir(b, name, bone):
    """左右の写し。east/west の絵は前後も返す（mobkit の mirror は前後をそのまま写す）"""
    m = mirror(b, name, bone)
    for f in ('east', 'west'):
        if f in m.art:
            lines, pal, gl = m.art[f]
            m.art[f] = ([ln[::-1] for ln in lines], pal, gl)
    return m


def wh(b, face):
    return dict(zip(FACES, face_wh(b, PPU)))[face]


def paint(b, faces, fn, pal, glow=''):
    for f in faces:
        w, h = wh(b, f)
        b.art[f] = (fn(w, h, f), pal, glow)
    return b


def check_art(boxes, mats):
    for b in boxes:
        if mats[b.mat].get('pat') == 'clear':
            continue
        for f, (lines, _, _) in b.art.items():
            w, h = wh(b, f)
            assert len(lines) == h and all(len(ln) == w for ln in lines), f'絵の大きさ違い {b.name}.{f}: 面 {w}x{h} / 絵 {len(lines[0])}x{len(lines)}'


# ---- 色 ----
MATS = {
    'wl': {'ramp': ['#7d838f', '#949aa6', '#aab0bb', '#bec4ce', '#d0d5dd', '#dfe3ea', '#ebeef3', '#f6f8fb'], 'pat': 'plain', 'noise': 0.25},
    'wd': {'ramp': ['#24262e', '#2c2f38', '#353843', '#3e424d', '#484c58', '#525663', '#5c616e', '#676c79'], 'pat': 'plain', 'noise': 0.4},
    'sk': {'ramp': ['#101117', '#16171e', '#1c1e26', '#23252e', '#2a2d37', '#323541', '#3b3e4b', '#454856'], 'pat': 'plain', 'noise': 0.3},
    'hn': {'ramp': ['#5f5748', '#766c5a', '#8c816c', '#a2977f', '#b7ad94', '#cac1a9', '#dcd4bf', '#ece6d5'], 'pat': 'plain', 'noise': 0.3},
    'hf': {'ramp': ['#0b0c10', '#111217', '#17181e', '#1d1f26', '#24262e', '#2c2e37', '#353843', '#3f424e'], 'pat': 'plain', 'noise': 0.2},
}

P = {
    'C': '#f9fbfd', 'c': '#8a92a1', 'g': '#585c69', 'G': '#363944', 'z': '#454b5e', 'Z': '#2b3040',
    'h': '#d8cfb8', 'H': '#f1ebd9', 'r': '#7f7561', 'R': '#5f5747', 'e': '#8fd6ff', 'E': '#e6f8ff',
    'k': '#0c0d11', 's': '#2a2c35', 'S': '#5a5e6c', 'y': '#e6bd52', 'Y': '#fff0a6', 'l': '#c9ced8',
    'f': '#08090c', 'F': '#6a6f7c', 'n': '#3a0f12',
}


# ---- 模様 ----
def wool(under=0.28, zig=None, seed=0):
    """白い巻き毛（3 行ごとに半分ずらす）・下は嵐の灰（ぎざぎざの縁）・暗い稲妻のジグザグ"""
    tile = ['.CCc..', 'C...c.', 'c..cc.', '.cc...']

    def fn(w, h, f):
        cut = int(round(h * (1 - under)))
        out = []
        for y in range(h):
            row = []
            for x in range(w):
                band = y // 4
                ch = tile[y % 4][(x + seed + (band % 2) * 3) % 6]
                edge = cut + (0, 1, 2, 1, 0, 2)[(x + seed) % 6]
                if under and y >= edge:
                    ch = 'G' if y >= edge + 3 else 'g'
                if zig is not None:
                    zy = int(h * zig) + (0, 1, 2, 3, 2, 1)[(x + seed) % 6]
                    if y in (zy, zy + 1):
                        ch = 'z' if y == zy else 'Z'
                row.append(ch)
            out.append(''.join(row))
        return out
    return fn


def horn(groove=False):
    """象牙の角: 長さに沿って 4 画素ごとの暗い輪。外の面は真ん中に光る溝"""
    def fn(w, h, f):
        along_w = f in ('east', 'west')
        out = []
        for y in range(h):
            row = []
            for x in range(w):
                t = x if along_w else y
                c = 'r' if t % 4 == 3 else ('H' if t % 4 == 0 else '.')
                if groove and along_w and y in (h // 2 - 1, h // 2):
                    c = 'E' if (t % 4 == 1) else 'e'
                row.append(c)
            out.append(''.join(row))
        return out
    return fn


def rows(*lines):
    return lambda w, h, f: [ln[:w].ljust(w, '.') for ln in (list(lines) + ['.' * w] * h)[:h]]


# ---- 部品 ----
def body():
    b = [
        Box('core', 'body', [-6.5, 11, -12], [6.5, 24, 12], 'sk'),
        paint(Box('chest_wool', 'body', [-9.2, 12.5, -15], [9.2, 31.5, -3.5], 'wl'),
              ('east', 'west', 'north'), wool(0.3, None, 0), P),
        paint(Box('hump', 'body', [-7, 31.0, -13.5], [7, 34.2, -5], 'wl'), ('east', 'west', 'north', 'south'), wool(0, None, 1), P),
        paint(Box('mid_wool', 'body', [-8.6, 12, -4.5], [8.6, 28.5, 6], 'wl', rot=[-6, 0, 0], pivot=[0, 20, 6]),
              ('east', 'west'), wool(0.3, None, 3), P),
        paint(Box('rump_wool', 'body', [-8.2, 12.5, 5], [8.2, 25.5, 14.5], 'wl', rot=[-4, 0, 0], pivot=[0, 19, 14.5]),
              ('east', 'west', 'south'), wool(0.32, None, 2), P),
        Box('belly', 'body', [-6.8, 10.2, -12], [6.8, 12.8, 12], 'wd'),
        paint(Box('bib', 'body', [-5.2, 13, -17.5], [5.2, 24, -14], 'wl', rot=[-12, 0, 0], pivot=[0, 26, -14]),
              ('north', 'east', 'west'), wool(0.25, None, 1), P),
        Box('neck', 'body', [-3.8, 16.5, -20], [3.8, 25, -12], 'sk'),
    ]
    # 雲の縁のこぶ: 毛の外形を雲のようにでこぼこにする（左右と上）
    lumps = [('lump_sh', [8.4, 17.5, -13.5], [9.6, 28.5, -6.5]), ('lump_md', [8.0, 15.0, -2.5], [9.8, 24.0, 4.0]),
             ('lump_rp', [7.6, 14.0, 7.0], [9.2, 21.5, 12.5])]
    for nm, a, c in lumps:
        lb = paint(Box(nm + '_l', 'body', a, c, 'wl'), ('west', 'north', 'south', 'up'), wool(0.3, None, 4), P)
        b += [lb, mir(lb, nm + '_r', 'body')]
    b += [
        paint(Box('hump_top', 'body', [-4.6, 34.0, -12.0], [4.6, 35.6, -7.0], 'wl'), ('east', 'west', 'north', 'south'), wool(0, None, 2), P),
        paint(Box('mid_top', 'body', [-5.5, 28.0, -4.0], [5.5, 30.0, 3.5], 'wl', rot=[-6, 0, 0], pivot=[0, 20, 6]),
              ('east', 'west', 'north', 'south'), wool(0, None, 5), P),
        paint(Box('rump_top', 'body', [-5.0, 25.0, 6.0], [5.0, 26.6, 12.5], 'wl', rot=[-4, 0, 0], pivot=[0, 19, 14.5]),
              ('east', 'west', 'south'), wool(0, None, 1), P),
    ]
    # 背の上に浮く雲（大小、少しずらす）: 白いこぶ 2 つと雨雲の暗い下
    b += [
        paint(Box('cloud_a', 'body', [-5.0, 37.6, -11.5], [2.4, 40.0, -5.5], 'wl'), ('east', 'west', 'north', 'south'), wool(0, None, 0), P),
        paint(Box('cloud_a2', 'body', [-1.0, 38.4, -9.4], [4.0, 41.4, -4.2], 'wl'), ('east', 'west', 'north', 'south'), wool(0, None, 3), P),
        Box('cloud_a_lo', 'body', [-4.2, 36.8, -10.8], [3.4, 37.7, -4.8], 'wd'),
        paint(Box('cloud_b', 'body', [1.6, 36.2, -0.5], [5.6, 38.0, 3.0], 'wl'), ('east', 'west', 'north', 'south'), wool(0, None, 2), P),
        paint(Box('cloud_b2', 'body', [3.4, 36.8, 0.6], [6.6, 39.0, 3.6], 'wl'), ('east', 'west', 'north', 'south'), wool(0, None, 4), P),
        Box('cloud_b_lo', 'body', [2.0, 35.4, 0.0], [6.0, 36.3, 3.2], 'wd'),
    ]
    return b


def tail():
    return [paint(Box('tail_tuft', 'tail', [-2.4, 18.5, 12.5], [2.4, 24, 17], 'wl', rot=[-28, 0, 0], pivot=[0, 23.5, 13]),
                  ('east', 'west', 'south', 'up'), wool(0, None, 0), P)]


HORN_L = [(3.4, 28.4, -17.0), (7.0, 32.2, -13.4), (9.8, 32.2, -7.4), (11.6, 27.0, -4.4), (12.0, 21.4, -7.0), (11.6, 19.0, -12.8), (11.0, 22.0, -17.4)]
HORN_T = [5.2, 4.8, 4.4, 3.8, 3.2, 2.6]


def head():
    b = [
        Box('skull', 'head', [-4.4, 20.5, -21.5], [4.4, 29, -11], 'sk'),
        paint(Box('brow_plate', 'head', [-5.0, 24.0, -23.0], [5.0, 30.2, -16.5], 'hn', rot=[16, 0, 0], pivot=[0, 29.6, -16.5]),
              ('north', 'up', 'east', 'west'), horn(), P),
        paint(Box('face', 'head', [-3.2, 15.5, -29], [3.2, 22.5, -20], 'sk', rot=[28, 0, 0], pivot=[0, 22, -20]),
              ('north',), rows('.ssssssssss.', 'SSSSSSSSSSSS', 'ssssssssssss', 'ssssssssssss', 'sssssssssss',
                               'ssssssssssss', 'ssssssssssss', 'sssssssssss', 'sk.ssss.ks', 'skkssskks', 'ssssssssssss',
                               'lllllllllll', 'nnnnnnnnnnnn', 'llllllllllll'), P),
        paint(Box('eye_l', 'head', [4.2, 23.0, -21.0], [4.9, 25.0, -18.0], 'sk'), ('west',),
              rows('SSSSSS', 'yYyyyy', 'ykkkky', 'yyyyys'), P),
        Box('ear_l', 'head', [4.2, 22.4, -15.4], [8.0, 23.6, -13.0], 'sk'),
    ]
    # 角: 左は巻ききる、右は 6 節目で折れる（左右非対称）
    for i in range(len(HORN_L) - 1):
        t = HORN_T[i]
        hb = segz(f'horn_l{i}', 'head', HORN_L[i], HORN_L[i + 1], t, t, 'hn', ext=0.7)
        paint(hb, ('west',), horn(True), P, 'eE')
        paint(hb, ('east', 'up', 'down'), horn(False), P)
        b.append(hb)
    by = {x.name: x for x in b}
    for n in ('eye_l', 'ear_l'):
        b.append(mir(by[n], n[:-2] + '_r', 'head'))
    for i in range(len(HORN_L) - 2):
        b.append(mir(by[f'horn_l{i}'], f'horn_r{i}', 'head'))
    # 折れ口: 右の 5 節目の先に暗い割れ目の短い箱
    hx, hy, hz = HORN_L[5]
    b.append(Box('horn_r_break', 'head', [-hx - 1.6, hy - 1.4, hz - 0.6], [-hx + 1.6, hy + 1.4, hz + 0.4], 'hf'))
    return b


def leg(tag, pts, side_bone):
    """pts = (付け根, 膝, 蹄の上)。毛の半ズボン・節ごとに向きの違う 2 本の角材・膝の瘤・白い靴下の毛・割れた黒い蹄"""
    top, knee, foot = pts
    x = top[0]
    br = (Box(f'{tag}_breech', side_bone, [x - 3.2, top[1] - 5.5, top[2] - 3.6], [x + 3.2, top[1] + 2.5, top[2] + 3.6], 'wl'))
    paint(br, ('east', 'west', 'north', 'south'), wool(0, None, 1), P)
    b = [
        br,
        segz(f'{tag}_up', side_bone, top, knee, 4.0, 3.8, 'sk', ext=0.8),
        Box(f'{tag}_knee', side_bone, [x - 2.1, knee[1] - 1.6, knee[2] - 1.8], [x + 2.1, knee[1] + 1.6, knee[2] + 1.8], 'sk'),
        segz(f'{tag}_lo', side_bone, knee, foot, 3.0, 3.0, 'sk', ext=0.6),
        paint(Box(f'{tag}_sock', side_bone, [x - 2.0, 2.4, foot[2] - 2.0], [x + 2.0, 4.8, foot[2] + 2.0], 'wl'),
              ('north', 'south', 'east', 'west'), rows('CCcCCcCC', 'cCC.cCCc', '.cc..cc.', 'cc.cc.cc', 'c.cc.c.c'), P),
        paint(Box(f'{tag}_hoof', side_bone, [x - 2.1, 0, foot[2] - 2.6], [x + 2.1, 2.6, foot[2] + 1.8], 'hf'),
              ('north',), rows('FFFFkFFFF', 'ffffkffff', 'ffffkffff', 'ffffkffff', 'FFFFFFFFF'), P),
    ]
    return b


def legs():
    b = leg('fore_l', ((4.1, 15.5, -8.2), (4.1, 8.0, -7.2), (4.1, 2.6, -9.4)), 'fore_l')
    b += leg('hind_l', ((4.3, 17.0, 9.0), (4.3, 9.6, 11.8), (4.3, 2.6, 10.0)), 'hind_l')
    out = []
    for x in b:
        out.append(x)
        nb = x.bone.replace('_l', '_r')
        out.append(mir(x, x.name.replace('_l_', '_r_'), nb))
    return out


def model():
    return body() + tail() + head() + legs()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    boxes = model()
    check_art(boxes, MATS)
    r = build(boxes, MATS, BONES, out / 'storm_ram_F.geo.json', out / 'storm_ram_F.png', PPU,
              'geometry.storm_ram_lowpoly', glow_png=out / 'storm_ram_glow.png')
    print(r)
