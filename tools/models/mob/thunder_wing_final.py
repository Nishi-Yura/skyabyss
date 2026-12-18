# -*- coding: utf-8 -*-
"""雷翼の巨神（thunder_wing）の箱の模型（12/02、手順 1 のラフ。近景だけ）。
  python -I tools/models/mob/thunder_wing_final.py <出力フォルダ>
第三の巨神。嵐をまとう大鷲（doc 12、元の案 A 嵐の大鷲）。描画は StormWingRenderer で 8 倍・近中遠の 3 段（_mid/_far は未定）。
前は -Z、左（_l）は +X。骨は今の geo のまま。1 単位 = 1 画素（岩鯨・潮殻と同じ）。外形は前のメッシュの骨ごとの範囲に収める（当たりの体積・乗り口）。
形: 地上から見上げて猛禽と読める影が最優先。白い頭と黄金の鉤の嘴・張り出した眉・幅の広い翼（腕は外へ少し上がる）と指のように開いた初列風切 7 枚・
白い帯の扇の尾 9 枚・腹の下に握った爪。頭の上に銅の避雷針の冠 7 本。背に石の台と風の民の塔 2 つ・天窓の枠、腰に羽根の門。
色: 背と翼は嵐の青墨（羽の鱗）、翼の上に淡い黄の稲妻の筋 / 腹と翼の下は明るい灰に暗い横斑 / 頭と尾の先は白 / 嘴と足は黄金 / 冠は銅 / 遺跡は灰の石。
光る所は手首の瘤だけ（左は白青の風、右は金の雷。doc 12 の仕様で左右の色が違う）。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg, face_wh, FACES  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/thunder_wing_lowpoly.geo.json'
PPU = 1


# ---- この組の道具（storm_ram_final.py と同じ） ----
def segz(name, bone, a, b, h, w, mat, ext=0.0, **kw):
    """a から b へ伸びる角材。Z に沿った箱を X → Y の順で回すだけ（断面が転がらない）。h は Y、w は X の太さ"""
    dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    if dz >= 0:
        rx, ry = math.degrees(math.asin(dy / ln)), math.degrees(math.atan2(dx, dz))
        frm, to = [a[0] - w / 2, a[1] - h / 2, a[2] - ext], [a[0] + w / 2, a[1] + h / 2, a[2] + ln + ext]
    else:
        rx, ry = math.degrees(math.asin(-dy / ln)), math.degrees(math.atan2(-dx, -dz))
        frm, to = [a[0] - w / 2, a[1] - h / 2, a[2] - ln - ext], [a[0] + w / 2, a[1] + h / 2, a[2] + ext]
    return Box(name, bone, frm, to, mat, rot=[round(rx, 2), round(ry, 2), 0], pivot=list(a), **kw)


def mir(b, name, bone):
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


MATS = {
    'fb': {'ramp': ['#232736', '#2b3042', '#343a4f', '#3e455c', '#49516a', '#555e78', '#626b86', '#6f7894'], 'pat': 'scale', 'scale_k': 0.7, 'noise': 0.4},
    'fw': {'ramp': ['#1c2030', '#232839', '#2b3143', '#343a4e', '#3e4559', '#495065', '#545c72', '#60687f'], 'pat': 'scale', 'scale_k': 0.6, 'noise': 0.3},
    'un': {'ramp': ['#5a606e', '#6a707e', '#7a808e', '#8a909d', '#9aa0ac', '#aab0bb', '#babfc8', '#c9cdd5'], 'pat': 'plain', 'noise': 0.4},
    'hw': {'ramp': ['#9ea3ad', '#afb4bd', '#bfc3cb', '#cdd1d8', '#d9dce2', '#e3e6eb', '#eceef2', '#f5f6f8'], 'pat': 'scale', 'scale_k': 0.4, 'noise': 0.3},
    'bk': {'ramp': ['#6b4a12', '#80591a', '#956a22', '#a97b2b', '#bc8d36', '#cc9f45', '#dab157', '#e6c26b'], 'pat': 'plain', 'noise': 0.3},
    'cu': {'ramp': ['#3d2717', '#4f331e', '#624026', '#754e2f', '#885d38', '#9a6d43', '#ab7e50', '#bb905f'], 'pat': 'metal', 'noise': 0.3},
    'tk': {'ramp': ['#0c0c10', '#121217', '#18181e', '#1f1f26', '#26262e', '#2e2e37', '#373741', '#41414c'], 'pat': 'plain', 'noise': 0.2},
    'st': {'ramp': ['#3e3c3a', '#4a4845', '#565350', '#625f5b', '#6e6b66', '#7b7771', '#88847d', '#959189'], 'pat': 'stone', 'noise': 0.5},
    'kw': {'ramp': ['#9fdcff', '#b2e4ff', '#c4ebff', '#d4f1ff', '#e2f6ff', '#eefaff', '#f6fdff', '#ffffff'], 'pat': 'plain', 'noise': 0.2, 'glow': True},
    'kg': {'ramp': ['#d9a520', '#e2b232', '#e9be45', '#efc958', '#f4d36c', '#f8dd82', '#fbe699', '#fdefb2'], 'pat': 'plain', 'noise': 0.2, 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'L': '#b9bec8', 'y': '#e8d37a', 'Y': '#fff1b0', 'u': '#3a3f4e', 'w': '#eef0f4', 'W': '#d0d4dc', 'k': '#0c0c10', 'a': '#e0901c', 'A': '#ffc55a',
    'n': '#1c2030', 'N': '#3e4559', 'g': '#6a5a2a', 's': '#565350', 'S': '#8a867f', 'b': '#253042', 'B': '#7fb3d8', 'c': '#9a6d43',
}


# ---- 模様 ----
def bolts(n=2):
    """翼の上: 長さ（幅の向き）に沿う淡い黄の稲妻の筋を n 本"""
    def fn(w, h, f):
        rows = [['.'] * w for _ in range(h)]
        for i in range(n):
            base = int(h * (i + 1) / (n + 1))
            for x in range(w):
                y = base + (0, 1, 2, 3, 4, 3, 2, 1)[(x + i * 3) % 8] - 2
                for yy, c in ((y, 'Y'), (y + 1, 'y')):
                    if 0 <= yy < h:
                        rows[yy][x] = c
        return [''.join(r) for r in rows]
    return fn


def underbars(w, h, f):
    """腹と翼の下: 明るい灰の地（暗い素材の面も埋める）に暗い短い横斑"""
    return [''.join('u' if (y % 6 == 2 and (x + (y // 6) * 3) % 7 < 3) else ('W' if (x + y) % 5 else 'L') for x in range(w)) for y in range(h)]


def tip_band(frac=0.3, ch='w'):
    """羽の先の白い帯（長さの向きの終わり frac）。上の面は列が長さ、脇は列が長さ"""
    def fn(w, h, f):
        along_w = f in ('east', 'west', 'up', 'down') and w >= h
        out = []
        for y in range(h):
            row = []
            for x in range(w):
                t = (x / max(1, w - 1)) if along_w else (y / max(1, h - 1))
                if f == 'down' and not along_w:
                    t = 1 - t
                row.append(ch if t > 1 - frac else '.')
            out.append(''.join(row))
        return out
    return fn


def head_side(w, h, f):
    """頭の脇: 前寄りに琥珀の目と暗い眉の影（west は列 0 が前、east は後ろ）"""
    rows = [['.'] * w for _ in range(h)]
    ex, ey = 7, 6
    for y in range(ey - 2, ey - 0):
        for x in range(ex - 2, ex + 9):
            rows[y][x] = 'N'
    for y in range(ey, ey + 5):
        for x in range(ex, ex + 6):
            rows[y][x] = 'a' if (x, y) != (ex + 1, ey) else 'A'
    for y in range(ey + 1, ey + 4):
        for x in range(ex + 2, ex + 4):
            rows[y][x] = 'k'
    out = [''.join(r) for r in rows]
    return out if f == 'west' else [ln[::-1] for ln in out]


# ---- 部品 ----
def body():
    b = [
        Box('chest', 'body', [-30, 18, -50], [30, 60, -10], 'fb'),
        Box('mid', 'body', [-32, 16, -12], [32, 61, 30], 'fb'),
        Box('hips', 'body', [-26, 20, 28], [26, 57, 62], 'fb'),
        Box('rump', 'body', [-18, 34, 58], [18, 50, 72], 'fb'),
        Box('breast', 'body', [-26, 14, -46], [26, 20, 24], 'un'),
    ]
    for x in b:
        paint(x, ('down',), underbars, P)
    return b


def ruins():
    return [
        Box('terrace', 'ruins', [-18, 60, -12], [18, 63, 30], 'st'),
        paint(Box('tower_a', 'ruins', [6, 63, 4], [14, 85, 12], 'st'), ('north', 'south', 'east', 'west'),
              lambda w, h, f: ['.' * w] * 4 + ['..kk..k.'[:w]] * 3 + ['.' * w] * (h - 7), P),
        Box('roof_a', 'ruins', [5, 85, 3], [15, 88, 13], 'cu'),
        Box('spire_a', 'ruins', [8.5, 88, 6.5], [11.5, 88.4, 9.5], 'cu'),
        paint(Box('tower_b', 'ruins', [-16, 63, 16], [-8, 76, 24], 'st'), ('north', 'south', 'east', 'west'),
              lambda w, h, f: ['.' * w] * 3 + ['...kk...'[:w]] * 3 + ['.' * w] * (h - 6), P),
        Box('roof_b', 'ruins', [-17, 76, 15], [-7, 78, 25], 'cu'),
        paint(Box('skylight', 'ruins', [-13, 63, -10], [2, 67, 4], 'st'), ('up',),
              lambda w, h, f: [''.join('S' if x in (0, w - 1, w // 2) or y in (0, h - 1, h // 2) else 'B' for x in range(w)) for y in range(h)], P),
    ]


def gate():
    b = [
        Box('pillar_l', 'gate', [10, 49, 43], [14, 70, 46], 'st'),
        Box('lintel', 'gate', [-14, 66, 43], [14, 70, 46], 'st'),
        paint(Box('gate_feather_l', 'gate', [3, 52, 44.5], [10, 66, 44.5], 'cl', rim=False), ('north', 'south'),
              lambda w, h, f: [('...' + 'N' * 4)[:w] if y < h - 2 else 'N' * w for y in range(h)], P),
    ]
    by = {x.name: x for x in b}
    b.append(mir(by['pillar_l'], 'pillar_r', 'gate'))
    b.append(mir(by['gate_feather_l'], 'gate_feather_r', 'gate'))
    return b


def neck_head():
    b = [
        paint(segz('neck_a', 'neck', (0, 44, -46), (0, 52, -86), 22, 26, 'hw', ext=2), ('down',), underbars, P),
        Box('ruff', 'neck', [-15, 30, -62], [15, 56, -46], 'hw'),
        paint(Box('skull', 'head', [-12, 45, -112], [12, 66, -80], 'hw'), ('east', 'west'), head_side, P),
        Box('brow', 'head', [-13.5, 60, -110], [13.5, 66.5, -94], 'hw'),
        Box('cere', 'head', [-6.5, 50, -116], [6.5, 62, -108], 'bk'),
        paint(Box('beak_up', 'head', [-5.5, 47, -124.5], [5.5, 59, -114], 'bk', rot=[14, 0, 0], pivot=[0, 59, -114]), (), None, P),
        Box('beak_hook', 'head', [-4, 40, -125], [4, 48, -119], 'bk'),
        Box('beak_lo', 'head', [-4.5, 43, -118], [4.5, 48, -108], 'bk'),
        Box('gape', 'head', [-5.2, 47.6, -112], [5.2, 49, -102], 'tk'),
    ]
    # 銅の避雷針の冠 7 本（真ん中が一番高く、外へ開いて後ろへ反る）
    for i, x in enumerate((-9, -6, -3, 0, 3, 6, 9)):
        hgt = 23 - abs(x) * 1.0
        b.append(segz(f'rod{i}', 'crest', (x * 0.8, 64, -93), (x * 1.0, 64 + hgt, -89), 2.4, 2.4, 'cu', ext=1))
        b.append(Box(f'rod{i}_tip', 'crest', [x * 1.0 - 1.5, 64 + hgt - 0.6, -90.5], [x * 1.0 + 1.5, 64 + hgt + 2.2, -87.5], 'cu'))
    return b


def wing():
    """左の翼（右は鏡）。腕は外へ少し上がる。手首の瘤は光る"""
    b = [
        seg('arm_l', 'wing_l', (26, 48, -14), (152, 60, -24), 10, 18, 'fw'),
        paint(seg('cov_l', 'wing_l', (26, 49, 6), (150, 59, -6), 6, 46, 'fw'), ('down',), bolts(2), P),
        seg('sec_l', 'wing_l', (28, 47, 34), (148, 58, 22), 4, 22, 'fw'),
        paint(seg('sec_fringe_l', 'wing_l', (30, 46.5, 40), (146, 57.5, 28), 0.01, 8, 'cl', rim=False), ('up', 'down'),
              lambda w, h, f: [''.join('n' if (x % 9) < 7 or y < h // 2 else '.' for x in range(w)) for y in range(h)], P),
        Box('knob_l', 'hand_l', [143, 57.5, -31], [157, 71, -17], 'kw'),
        seg('hand_base_l', 'hand_l', (146, 64, -22), (178, 67, -18), 8, 26, 'fw'),
    ]
    # seg で +X へ伸ばした箱は Z に約 180 度回るので、絵の up が下を向く（下見の真上・真下で確かめた）
    for x in b[:3]:
        paint(x, ('up',), underbars, P)
    # 初列風切 7 枚: 手首から外へ扇に開く（前寄りは短く、後ろ寄りは長く）
    for i in range(7):
        th = math.radians(-14 + i * 10)
        ln = 70 + i * 2
        a = (156, 65, -22 + i * 1.5)
        tip = (a[0] + ln * math.cos(th), 69 - i * 0.4, a[2] + ln * math.sin(th))
        f = seg(f'prim{i}_l', 'hand_l', a, tip, 3, 9.5, 'fw')
        paint(f, ('up',), tip_band(0.18, 'W'), P)
        paint(f, ('down',), tip_band(0.18, 'w'), P)
        b.append(f)
    return b


def wings():
    out = []
    for x in wing():
        out.append(x)
        m = mir(x, x.name[:-2] + '_r', x.bone.replace('_l', '_r'))
        if m.mat == 'kw':
            m.mat = 'kg'
        out.append(m)
    return out


def tail():
    b = [Box('tail_root', 'tail', [-20, 41, 56], [20, 45.5, 76], 'fw')]
    for i in range(9):
        t = (i - 4) / 4.0
        b.append(paint(segz(f'tf{i}', 'tail', (t * 12, 42.5 + abs(t) * 0.6, 62), (t * 47, 43 - abs(t) * 0.8, 129 - abs(t) * 10), 3, 14, 'fw', ext=1),
                       ('up', 'down'), tip_band(0.32, 'w'), P))
    return b


def legs():
    b = [
        Box('thigh_l', 'leg_l', [5, 20, 22], [22, 36, 42], 'un'),
        segz('tarsus_l', 'leg_l', (13.5, 25, 33), (13.5, 19, 38), 6, 6, 'bk', ext=1),
        Box('fist_l', 'leg_l', [8, 15.5, 33], [19, 21, 42.5], 'bk'),
    ]
    for i, dx in enumerate((-3.5, 0, 3.5)):
        b.append(Box(f'talon{i}_l', 'leg_l', [13.5 + dx - 1.1, 13.4, 38.5], [13.5 + dx + 1.1, 16, 42.4], 'tk'))
    out = []
    for x in b:
        out.append(x)
        out.append(mir(x, x.name[:-2] + '_r', 'leg_r'))
    return out


def model():
    return body() + ruins() + gate() + neck_head() + wings() + tail() + legs()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    boxes = model()
    check_art(boxes, MATS)
    r = build(boxes, MATS, BONES, out / 'thunder_wing_F.geo.json', out / 'thunder_wing_F.png', PPU,
              'geometry.thunder_wing_lowpoly', glow_png=out / 'thunder_wing_glow.png')
    print(r)
