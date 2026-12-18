# -*- coding: utf-8 -*-
"""逆さ砂の蛇（rift_serpent）の箱の模型のラフ（12/02、手順 1。組 storm04）。
  python -I tools/models/mob/rift_serpent_final.py <出力フォルダ>
月の世界・区画 4「下弦の淵」の敵（doc 46 の 4.6）。割れた砂時計からこぼれた月の砂が蛇の形になったもの。動かず、砂の礫を 3 つ吐き、寄られると潜る。
形: 横に倒れて半ば埋もれた銀の砂時計（左の玉は無事で砂が下に溜まる。右の玉は割れて硝子の破片が立つ）。割れた玉から砂の胴が 3 節で S に立ち上がり、
頭は三日月の嘴（上あご = 骨 jaw の先が下へ、下あごの先が上へ反り、合わせて三日月）・銀の角 2 本・星の目。割れ目のまわりに浮く硝子の欠片 3 つ。
色: 胴は青灰の月の砂（暗い砂の波の帯）/ 砂時計の枠と角は銀 / 硝子は淡い水色 / 足もとは灰の月の砂の山 /
光る所は砂の流れ（胴の筋と、割れた玉からこぼれる砂の筋）。残り鎧の月の砂と同じ淡い青白（前の絵の色）。
砂時計は少し傾いて片側が砂に埋もれる（下の柱 2 本は埋まって見えない）。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, face_wh  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/rift_serpent_lowpoly.geo.json'
PPU = 2

MATS = {
    'sd': {'ramp': ['#2c3858', '#364466', '#415175', '#4d5e84', '#5a6c93', '#687ba2', '#778ab0', '#8799bd'], 'pat': 'plain', 'noise': 0.4},
    'sv': {'ramp': ['#4c525e', '#5f6672', '#747b87', '#8a919c', '#a1a7b1', '#b8bdc5', '#cfd3d9', '#e7eaee'], 'pat': 'metal', 'noise': 0.25},
    'gs': {'ramp': ['#5d7590', '#6d859f', '#7e96ae', '#90a7bd', '#a3b8cb', '#b6c8d8', '#cad8e4', '#e0ebf2'], 'pat': 'plain', 'noise': 0.2},
    'md': {'ramp': ['#26262f', '#2f2f3a', '#383946', '#434452', '#4f505f', '#5b5d6c', '#686a7a', '#767888'], 'pat': 'stone', 'noise': 0.5},
    'mo': {'ramp': ['#120d24', '#18122e', '#1e1738', '#251d42', '#2c234c', '#342a56', '#3c3160', '#45396b'], 'pat': 'plain', 'noise': 0.2},
    'gl': {'ramp': ['#7fb0ec', '#8fbcf0', '#a0c8f3', '#b2d4f6', '#c4dff9', '#d6e9fb', '#e8f3fd', '#f8fcff'], 'pat': 'plain', 'noise': 0.2, 'glow': True},
    'cc': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#0a0e1c', 'd': '#2c3858', 'D': '#415175', 'a': '#778ab0', 'A': '#a9b8d4',
    's': '#a1a7b1', 'S': '#e7eaee', 'g': '#a3b8cb', 'G': '#eef6fb', 'h': '#7e96ae',
    'e': '#a0c8f3', 'E': '#eef7ff', 'y': '#fff6c8', 'Y': '#ffffff', 'm': '#4f505f', 'M': '#767888',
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


def sand_flow(w, h, phase=0):
    """砂の胴の面: ゆるく斜めに下る暗い砂の波の帯（太さ 2）と、まばらな光る砂の筋"""
    out = []
    for y in range(h):
        row = []
        for x in range(w):
            k = (x + y // 2 + phase) % 11
            if k == 0 and (y // 3 + phase) % 4 == 0:
                row.append('E')
            elif k == 0:
                row.append('e')
            elif k in (5, 6):
                row.append('D' if k == 5 else 'd')
            else:
                row.append('.')
        out.append(''.join(row))
    return out


def glass_art(w, h, sand_rows=0):
    """硝子の玉の面: 縁の明るい線・斜めの光の筋 2 本・下に溜まった砂（sand_rows 行）"""
    out = []
    for y in range(h):
        row = []
        for x in range(w):
            if y >= h - sand_rows:
                ch = 'a' if y == h - sand_rows else 'D'
            elif x in (0, w - 1) or y == 0:
                ch = 'G'
            elif (x - y) in (2, 3) or (x - y) == 6:
                ch = 'G'
            else:
                ch = '.'
            row.append(ch)
        out.append(''.join(row))
    return out


def shard_art(w, h):
    """立つ硝子の破片（透ける板）: 尖った三角の欠片 2 枚"""
    c = [['.'] * w for _ in range(h)]
    for y in range(h):
        t = 1 - y / max(1, h - 1)
        for x in range(w):
            u = x / max(1, w - 1)
            if abs(u - 0.3) < 0.28 * (1 - t) + 0.02 or (abs(u - 0.75) < 0.2 * (1 - t) + 0.02 and y > h // 3):
                c[y][x] = 'G' if (x + y) % 4 == 0 else 'g'
    return [''.join(r) for r in c]


def stream_art(w, h):
    """割れた玉からこぼれる砂（透ける板）: 縦の細い流れ 3 本、下で広がる"""
    c = [['.'] * w for _ in range(h)]
    for y in range(h):
        spread = y * 2 // h
        for cx in (w // 4, w // 2, (3 * w) // 4):
            for x in range(cx - spread, cx + spread + 1):
                if 0 <= x < w and (y + x) % 3:
                    c[y][x] = 'E' if (y // 2) % 2 else 'e'
    return [''.join(r) for r in c]


def model():
    b = []
    # ---- 足もとの月の砂の山（段に低くなる）
    b += [
        Box('mound0', 'base', [-20.0, -1.4, -8.0], [5.6, 1.4, 9.0], 'md'),
        Box('mound1', 'base', [-21.0, 1.4, -7.0], [-4.0, 3.2, 7.0], 'md'),
        Box('mound3', 'base', [-21.6, 3.2, -6.0], [-12.0, 4.4, 6.0], 'md'),
        Box('mound2', 'base', [-2.0, -1.4, 9.0], [5.0, 0.8, 13.0], 'md'),
    ]
    # ---- 砂時計（X に沿って横に倒れる）: 両端の銀の板・四隅の柱・左の玉（無事）・くびれ・右の玉（割れている）
    for nm, x0, x1 in (('cap_l', -19.4, -17.6), ('cap_r', 2.2, 4.0)):
        b.append(Box(nm, 'base', [x0, -0.6, -5.4], [x1, 10.0, 5.4], 'sv',
                     art={f: (['SSSSSSSSSSSSSSSSSSSSSSSSS', 'S' + 's' * 23 + 'S'], P, '') for f in ('east', 'west')}))
    for nm, x0, x1 in (('capx_l', -19.2, -17.8), ('capx_r', 2.4, 3.8)):
        b.append(Box(nm, 'base', [x0, 0.4, -6.4], [x1, 9.0, 6.4], 'sv'))
    for i, (y, z) in enumerate(((9.0, -5.0), (9.0, 5.0))):
        b.append(Box(f'post{i}', 'base', [-17.8, y - 0.6, z - 0.6], [2.4, y + 0.6, z + 0.6], 'sv'))
    cy = 4.7
    bulb = []
    for nm, x0, x1, r in (('bl_cap', -17.6, -15.4, 3.6), ('bl_mid', -15.6, -11.4, 4.5), ('bl_neck', -11.6, -9.6, 3.0)):
        g = Box(nm, 'base', [x0, cy - r, -r], [x1, cy + r, r], 'gs')
        for f in ('north', 'south', 'east', 'west'):
            w, h = px(g, f)
            g.art[f] = (glass_art(w, h, int(r * 2) - 1), P, '')
        bulb.append(g)
    for nm, x0, x1, r in (('br_neck', -7.4, -5.2, 3.0), ('br_mid', -5.4, 0.4, 4.5), ('br_cap', 0.2, 2.2, 3.6)):
        g = Box(nm, 'base', [x0, cy - r, -r], [x1, cy - 0.2, r], 'gs')
        for f in ('north', 'south', 'east', 'west'):
            w, h = px(g, f)
            g.art[f] = (glass_art(w, h, 0), P, '')
        bulb.append(g)
    b += bulb + [
        Box('waist', 'base', [-9.8, cy - 1.1, -1.1], [-7.2, cy + 1.1, 1.1], 'gs'),
        Box('waist_ring', 'base', [-9.0, cy - 1.7, -1.7], [-8.0, cy + 1.7, 1.7], 'sv'),
        Box('br_back', 'base', [-5.2, cy - 0.4, 3.6], [0.2, cy + 2.6, 4.5], 'gs'),
        Box('sand_pool', 'base', [-5.0, cy - 1.2, -3.8], [0.0, cy - 0.2, 3.8], 'sd',
            art={'up': (sand_flow(10, 15, 2), P, 'eE')}),
    ]
    # 砂時計の全部を同じ回しで傾ける（左の端が砂に沈み、右の割れた玉が上を向く）
    for x in b:
        if x.rot is None and not x.name.startswith('mound'):
            x.rot, x.pivot = [5, 0, 7], [-8.0, 1.0, 0.0]
    sa = shard_art(10, 12)
    for i, (x, z, ry, hh) in enumerate(((-5.6, -4.2, 20, 6.0), (0.6, -4.0, -30, 4.6), (-1.6, 4.2, 70, 5.4))):
        b.append(Box(f'gshard{i}', 'base', [x - 2.2, 3.4, z], [x + 2.2, 3.4 + hh, z], 'cc', rot=[0, ry, 0], pivot=[x, 3.4, z], rim=False,
                     art={'north': (sa, P, ''), 'south': ([ln[::-1] for ln in sa], P, '')}))
    st = stream_art(10, 10)
    b.append(Box('spill', 'base', [-1.2, -1.2, -4.6], [3.8, 3.6, -4.6], 'cc', rim=False,
                 art={'north': (st, P, 'eE'), 'south': ([ln[::-1] for ln in st], P, 'eE')}))
    # 浮く硝子の欠片（割れ目のまわり）
    for i, (x, y, z, s) in enumerate(((-7.0, 12.4, 4.6, 1.6), (3.0, 9.6, -5.4, 1.3), (-10.4, 13.4, -3.0, 1.1))):
        b.append(Box(f'float{i}', 'base', [x - s / 2, y - s, z - s / 2], [x + s / 2, y + s, z + s / 2], 'gs',
                     rot=[30, 45, 20], pivot=[x, y, z], art={f: (['GG', 'Gg', 'gg', 'gh'], P, '') for f in ('north', 'south', 'east', 'west')}))

    # ---- 砂の胴: 3 節で S に立ち上がる（下ほど太い）。継ぎ目は親へ沈める
    segs = [
        ('body1', 'seg1', (-3.0, 3.0, 0.0), (0.0, 14.0, -0.4), 6.4, 6.2),
        ('body2', 'seg2', (0.0, 12.6, -0.5), (-1.4, 22.2, -1.2), 5.4, 5.2),
        ('body3', 'seg3', (-1.0, 20.6, -0.8), (-1.0, 28.6, -3.0), 4.6, 4.4),
    ]
    for i, (nm, bone, a, e, wx, wz) in enumerate(segs):
        r = rody(nm, bone, a, e, wx, wz, 'sd')
        for f in ('north', 'south', 'east', 'west'):
            w, h = px(r, f)
            r.art[f] = (sand_flow(w, h, i * 3 + len(f)), P, 'eE')
        b.append(r)
        # 節の根元の砂の輪（少し太い、暗い帯）
        b.append(rody(nm + '_ring', bone, a, [a[k] + (e[k] - a[k]) * 0.18 for k in range(3)], wx + 0.8, wz + 0.8, 'sd',
                      art={f: (['A' * 14, 'a' * 14, 'D' * 14, 'd' * 14], P, '') for f in ('north', 'south', 'east', 'west')}))
    # 首の後ろの三日月の鰭（透ける板。左右 2 枚）
    fin = ['....aA', '...aAa', '..aAa.', '.aAa..', 'aAa...', 'aAa...', '.aAa..', '..aAa.', '...aAa', '....aA']
    for sd, ry in (('a', 25), ('b', -25)):
        b.append(Box(f'fin{sd}', 'seg3', [-1.0, 20.4, 1.0], [-1.0, 28.0, 4.6], 'cc', rot=[0, ry, 0], pivot=[-1.0, 24, 1.4], rim=False,
                     art={'east': (fin, P, ''), 'west': ([ln[::-1] for ln in fin], P, '')}))

    # ---- 頭（前は -Z）: 頭蓋・下あごの先が上へ反る・星の目・銀の角
    skull = Box('skull', 'head', [-3.9, 27.4, -8.2], [1.9, 31.8, 1.0], 'sd')
    eye = ['........', '...Y....', '..YyY...', '...Y....', '........']
    skull.art = {'west': (['.' * 18] * 3 + [('.' * 3) + r + ('.' * 7) for r in eye], P, ''),
                 'east': (['.' * 18] * 3 + [('.' * 7) + r[::-1] + ('.' * 3) for r in eye], P, ''),
                 'up': (sand_flow(12, 18, 1), P, 'eE')}
    b += [
        skull,
        Box('lower_jaw', 'head', [-3.4, 26.2, -11.0], [1.4, 28.0, -6.0], 'sd',
            art={'up': (['SSSSSSSSSS'] + ['kkkkkkkkkk'] * 9, P, '')}),
        Box('lower_tip', 'head', [-2.6, 26.4, -15.0], [0.6, 28.4, -10.6], 'sv', rot=[-30, 0, 0], pivot=[-1.0, 27.2, -10.8]),
        rody('horn_l1', 'head', [-3.2, 31.2, -2.0], [-6.2, 34.6, 3.6], 1.8, 1.8, 'sv'),
        rody('horn_l2', 'head', [-6.2, 34.2, 3.4], [-6.6, 38.8, 1.2], 1.3, 1.3, 'sv'),
        rody('horn_r1', 'head', [1.2, 31.2, -2.0], [4.2, 34.6, 3.6], 1.8, 1.8, 'sv'),
        rody('horn_r2', 'head', [4.2, 34.2, 3.4], [4.6, 38.8, 1.2], 1.3, 1.3, 'sv'),
    ]
    # 上あご（骨 jaw。支点の後ろで蝶番、上へ開く）: 鼻面と、下へ鉤に曲がる銀の先（下あごの先と合わせて三日月）
    b += [
        Box('snout', 'jaw', [-3.6, 28.2, -12.0], [1.6, 31.6, -5.0], 'sd',
            art={'down': (['kkkkkkkkkk'] * 13 + ['SSSSSSSSSS'], P, ''), 'up': (sand_flow(10, 14, 4), P, 'eE')}),
        Box('upper_tip', 'jaw', [-2.6, 25.8, -15.0], [0.6, 30.0, -11.4], 'sv', rot=[26, 0, 0], pivot=[-1.0, 30.0, -11.6]),
        Box('fangs', 'jaw', [-3.2, 27.0, -11.4], [1.2, 28.2, -11.4], 'cc', rim=False,
            art={'north': (['SSSSSSSSS', 'S.S...S.S'], P, ''), 'south': (['SSSSSSSSS', 'S.S...S.S'], P, '')}),
    ]
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'rift_serpent_F.geo.json', out / 'rift_serpent_F.png', PPU,
              'geometry.rift_serpent_lowpoly', glow_png=out / 'rift_serpent_glow.png')
    print(r)
