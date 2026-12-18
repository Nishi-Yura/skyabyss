# -*- coding: utf-8 -*-
"""熔岩の大蛇（lava_wyrm）の箱の模型のラフ（12/02、手順 1・組 ember07）。
  python -I tools/models/mob/lava_wyrm_final.py <出力フォルダ>
燠の土地（EMBER）の奥のダンジョン「熔岩の管の坑」（deep_lava）の主（LavaWyrm.java）。噛みつき・熔岩の吐き・潜り・伸びる突き・尾の薙ぎ。
前は -Z、frill_l は +X（geo の支点の符号どおり）。1 単位 = 2 画素。骨は今の geo のまま（とぐろの節は seg1〜4 の支点で折れる）。
形: 地面に巻いたとぐろ（右回りに一周し、尾の先は胴の上へ乗り上げて小さく巻く）から、コブラのように太い首を高くもたげる大蛇。
  頭は長い楔（眉の張り出し・後ろへ反る大きな角 2 本と頬の小角 2 本・骨の白い唇の線と牙）。首の付け根の左右に骨の肋の襟巻（暗い赤の膜）。
  背は頭の後ろから尾の先まで黒曜の小さな棘の板の列。
色: 鱗は黒曜の黒（赤みの鱗の模様）/ 腹の鱗板は灰褐 / 角は暗い灰で先が骨の白 / 襟巻の膜は暗い赤 / 牙・唇は骨の白 / 目は黄（光らない）。
光る所は体の下側だけ: 腹の鱗板の継ぎ目と喉・口の中の熾（吐く前に喉が光る話から）。大胆な所: 高くもたげた首と大きな頭と角・襟巻・積み上がるとぐろ。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, face_wh  # noqa: E402
from ember07_kit import zseg, fit, both, FI, geo_pt  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/lava_wyrm_lowpoly.geo.json'

MATS = {
    'sc': {'ramp': ['#100c0d', '#171112', '#1f1718', '#281e1f', '#322526', '#3d2d2d', '#493535', '#563f3d'], 'pat': 'scale', 'noise': 0.4,
           'scale_k': 0.8},
    'bl': {'ramp': ['#2c2421', '#382e2a', '#443833', '#51433d', '#5e4e46', '#6b5a50', '#78665a', '#867264'], 'pat': 'plain', 'noise': 0.3},
    'hn': {'ramp': ['#1a1717', '#221e1e', '#2b2626', '#352f2f', '#403939', '#4b4444', '#574f4f', '#645b5b'], 'pat': 'plain', 'noise': 0.3},
    'bn': {'ramp': ['#6e6450', '#837861', '#988d74', '#aca288', '#bfb69c', '#d0c8b0', '#dfd8c3', '#ece7d5'], 'pat': 'plain', 'noise': 0.3},
    'mo': {'ramp': ['#1a0606', '#240909', '#2e0c0b', '#38100e', '#431411', '#4e1814', '#5a1d17', '#66221a'], 'pat': 'plain', 'noise': 0.3},
    'hot': {'ramp': ['#8c2a10', '#b8401a', '#e46c20', '#fc9c38', '#ffb050', '#ffc868', '#ffdc90', '#ffefc0'], 'pat': 'plain', 'noise': 0.5,
            'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#0a0707', 's': '#1f1718', 'S': '#4a2a22', 'h': '#2b2626', 'H': '#574f4f',
    'b': '#5e4e46', 'B': '#78665a', 'v': '#3a302b',
    'w': '#ece7d5', 'W': '#bfb69c',
    'm': '#4a1810', 'M': '#6a2418', 'n': '#2a0c08',
    'y': '#f2c44a', 'Y': '#fff0b0',
    'r': '#b8401a', 'o': '#fc9c38', 'E': '#ffc868',
}
GL = 'roE'


BAND = {8: 'k', 9: 'S', 10: 'S', 11: 'S', 12: 'S', 13: 'k'}   # 背から脇へ回る赤茶の横縞（BP 画素ごと）
BP = 22


def banded(box, faces=('up', 'east', 'west')):
    """上の面は行、脇の面は列で横縞を入れる"""
    for f in faces:
        w, h = face_wh(box, 2)[FI[f]]
        if f in ('up', 'down'):
            rows = [BAND.get(y % BP, '.') * w for y in range(h)]
        else:
            rows = [''.join(BAND.get(x % BP, '.') for x in range(w))] * h
        box.art[f] = (rows, P, '')
    return box


def scutes(box, faces=('east', 'west'), frac=0.24, plate=6):
    """脇の面の下 frac を腹の鱗板にし、板の継ぎ目を光らせる。down の面は横の継ぎ目を光らせる（画素は face_wh から）"""
    for f in faces:
        w, h = face_wh(box, 2)[FI[f]]
        band = max(2, int(round(h * frac)))
        rows = []
        for y in range(h):
            if y < h - band - 1:
                rows.append(''.join(BAND.get(x % BP, '.') for x in range(w)))
            elif y == h - band - 1:
                rows.append('k' * w)
            else:
                rows.append(''.join(('o' if y == h - band else 'r') if x % plate == 0 else ('B' if y == h - band else 'b') for x in range(w)))
        box.art[f] = (rows, P, GL)
    w, h = face_wh(box, 2)[FI['down']]
    box.art['down'] = ([('r' * w) if y % plate == 0 else ''.join('B' if x in (0, w - 1) else 'b' for x in range(w)) for y in range(h)], P, GL)
    return box


def spikes(name, bone, a, b, h, ht, back=False):
    """背の棘の板（厚さ 0）。a→b は胴の芯。棘は芯から h/2 の所から高さ ht。back=True は首用（棘を local -Y 側へ）"""
    import math
    dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    pl = zseg(name, bone, a, b, h + 2 * ht, 0, 'cl', rim=False)
    if back:   # 首: 後ろ（+Z）を向く側へ棘を置く
        back = geo_pt([a[0], a[1] + 1, a[2]], pl.rot, list(a))[2] < a[2]
    wpx, hpx = face_wh(pl, 2)[FI['east']]
    tip = max(2, int(round(ht * 2)))
    rows = [[' '] * wpx for _ in range(hpx)]
    period = 6
    for x in range(wpx):
        ph = x % period
        hgt = int(round(tip * (1 - abs(ph - period / 2) / (period / 2))))
        for t in range(hgt):
            y = (tip - 1 - t) if not back else (hpx - tip + t)
            rows[y][x] = 'H' if t == hgt - 1 else ('S' if t > 1 else 's')
    lines = [''.join(r) for r in rows]
    pl.art = {'east': (lines, P, ''), 'west': ([ln_[::-1] for ln_ in lines], P, '')}
    return pl


def chain(tag, bone, pts, hs, ext=None):
    """節の芯の点の列 pts を角材でつなぎ、腹の鱗板と背の棘の板をつける"""
    out = []
    for i in range(len(pts) - 1):
        h = hs[i]
        e = h * 0.42 if ext is None else ext
        bx = zseg(f'{tag}{i}', bone, pts[i], pts[i + 1], h, h * 1.05, 'sc', ext0=e, ext1=e)
        scutes(bx)
        banded(bx, ('up',))
        out.append(bx)
        # 背の丸み: 上の真ん中に細い背の筋の箱を重ねる
        up = lambda p, d: (p[0], p[1] + d, p[2])
        rd = zseg(f'{tag}{i}_rd', bone, up(pts[i], h * 0.5), up(pts[i + 1], h * 0.5), h * 0.28, h * 0.62, 'sc', ext0=e * 0.8, ext1=e * 0.8)
        out.append(banded(rd))
        out.append(spikes(f'{tag}{i}_sp', bone, pts[i], pts[i + 1], h * 1.28, max(1.6, h * 0.26)))
    return out


def coil():
    def P3(x, z, h, lift=0.0):
        return (x, 0.6 + h / 2 + lift, z)
    b = []
    # 首の下（前）が太く持ち上がり、右回りに後ろ・左へ行くほど低く細る（輪の上の縁が傾く）
    b += chain('bd', 'body', [P3(-2, -10, 13, 3.0), P3(7.5, -12.5, 12.6, 2.0), P3(13.6, -6.5, 12, 1.0), P3(15, 1.5, 11.2), P3(11.9, 8.2, 10.4)],
               [13, 12.6, 12, 11.2])
    b += chain('s1', 'seg1', [P3(11.9, 8.2, 10), P3(6.5, 13.6, 9), P3(-6.4, 12.4, 8)], [10, 9])
    b += chain('s2', 'seg2', [P3(-6.4, 12.4, 8), P3(-11.6, 6.6, 7.4), P3(-12.0, -0.6, 6.8), P3(-8.9, -4.3, 6.2)], [8, 7.4, 6.8])
    # 尾の手前は胴の上へ乗り上げ、尾の先は輪の上を這って小さく巻く
    b += chain('s3', 'seg3', [(-8.9, 3.8, -4.3), (-5.0, 9.0, -8.2), (0.6, 16.4, -8.6), (4.2, 17.4, -6.9)], [6.2, 5.6, 5.0])
    b += chain('s4', 'seg4', [(4.2, 17.4, -6.9), (10.4, 15.0, -3.4), (12.6, 12.8, 2.6), (10.0, 11.4, 7.6), (6.4, 11.0, 8.6)],
               [4.6, 3.8, 3.0, 2.2], ext=0.9)
    return b


NECK_FRONT = None


def neck():
    b = []
    nk = zseg('neck0', 'neck', (0, 4.0, -9.0), (0, 29.0, -16.4), 10.6, 11.6, 'sc', ext0=1.0, ext1=2.0)
    nk2 = zseg('neck1', 'neck2', (0, 27.6, -16.4), (0, 45.0, -14.6), 9.4, 10.0, 'sc', ext0=1.0, ext1=1.5)
    for x in (nk, nk2):
        # 前（喉）を向く面（up か down）に喉の鱗板の横の継ぎ目を光らせる
        a = x.pivot
        fu = geo_pt([a[0], a[1] + 1, a[2]], x.rot, a)[2] < a[2]
        face = 'up' if fu else 'down'
        w, h = face_wh(x, 2)[FI[face]]
        x.art[face] = ([('r' * w) if y % 5 == 0 else ''.join('B' if xx in (0, w - 1) else 'b' for xx in range(w)) for y in range(h)], P, GL)
        b.append(x)
    b.append(spikes('neck0_sp', 'neck', (0, 4.0, -9.0), (0, 29.0, -16.4), 10.6, 1.8, back=True))
    b.append(spikes('neck1_sp', 'neck2', (0, 27.6, -16.4), (0, 45.0, -14.6), 9.4, 1.8, back=True))
    return b


# 襟巻（12 x 14、1 字 = 1 単位。左が首の付け根、右が外）: 骨の肋が放射に広がり、間に暗い赤の膜、外の縁はぎざぎざ
FRILL = [
    '......H.....',
    '.....Hm..H..',
    '....HmmmH.H.',
    '...HmMmHmH..',
    '..HmMmHmMmHH',
    '.HmMmHMmMmHm',
    'SHHHHHHHHHHH',
    'SmMmMmMmMmMH',
    '.SMmMmMmMmH.',
    '..SmMmMmMH..',
    '...SmMmMH...',
    '....SmMH....',
    '.....SH.....',
    '......S.....',
]


def frills():
    fl = Box('frill_l', 'frill_l', [3.4, 31.6, -11.6], [15.4, 45.6, -11.6], 'cl', rot=[0, -22, 0], pivot=[3.0, 38.5, -12.5], rim=False)
    fit(fl, 'north', FRILL, P)
    fit(fl, 'south', FRILL, P, flip=True)
    root = Box('frill_root_l', 'frill_l', [2.0, 35.0, -13.6], [5.4, 42.0, -10.0], 'sc')
    out = [fl, root]
    out += [mirror(fl, 'frill_r', 'frill_r'), mirror(root, 'frill_root_r', 'frill_r')]
    return out


# 頭の脇（14 x 9、1 字 = 1 単位。左が前）: 骨の唇の線・目（黄、縦の瞳）・頬の鱗
HEAD_SIDE = [
    '..............',
    '..............',
    '......kkk.....',
    '......yky.....',
    '..............',
    '..............',
    '..............',
    'wwwwwwwwwwwwww',
    '..............',
]


def head():
    b = [
        Box('cranium', 'head', [-7.0, 44.6, -21.0], [7.0, 53.6, -10.4], 'sc'),
        Box('snout', 'head', [-5.0, 44.6, -30.0], [5.0, 50.6, -20.0], 'sc', rot=[-4, 0, 0], pivot=[0, 47, -20]),
        Box('snout_tip', 'head', [-3.6, 45.0, -32.0], [3.6, 49.0, -29.4], 'sc', rot=[-4, 0, 0], pivot=[0, 47, -20]),
        Box('brow_l', 'head', [2.6, 52.0, -23.0], [7.8, 55.0, -14.0], 'hn', rot=[-8, 0, 0], pivot=[5, 53, -18]),
        Box('palate', 'head', [-4.4, 44.0, -29.6], [4.4, 44.6, -15.0], 'hot'),
        Box('fangs_up', 'head', [-4.6, 42.4, -29.6], [4.6, 44.6, -29.6], 'cl', rim=False),
        Box('nostril_l', 'head', [1.4, 48.8, -32.4], [3.0, 49.6, -31.6], 'mo', rot=[-4, 0, 0], pivot=[0, 47, -20]),
    ]
    by = {x.name: x for x in b}
    both(by['cranium'], 'west', [ln[:10] for ln in HEAD_SIDE], P)
    both(by['snout'], 'west', ['..........', '..........', '..........', '..........', '..........', 'wwwwwwwwww'], P)
    fit(by['fangs_up'], 'north', ['wwwwwwwwwwwwwwwwww', 'w.w..w.w..w.w..w.w', 'w.....w....w.....w', 'w.....w....w.....w'], P)
    fit(by['fangs_up'], 'south', ['wwwwwwwwwwwwwwwwww', 'w.w..w.w..w.w..w.w', 'w.....w....w.....w', 'w.....w....w.....w'], P)
    # 牙の板の左右（口の脇）
    for sx in (-1, 1):
        sb = Box(f'fangs_side{"l" if sx > 0 else "r"}', 'head', [sx * 4.6, 42.4, -29.6], [sx * 4.6, 44.6, -16.0], 'cl', rim=False)
        both(sb, 'east', ['wwwwwwwwwwwwwwwwwwwwwwwwwww', '.w..w...w..w...w..w...w..w.', '.w......w.......w......w...'], P)
        b.append(sb)
    # 角: 頭の後ろの大角（後ろへ反る）と頬の小角
    horn = [
        zseg('horn_l0', 'head', (4.4, 52.0, -14.0), (6.6, 56.0, -5.0), 3.6, 3.6, 'hn', ext0=1.4),
        zseg('horn_l1', 'head', (6.6, 55.6, -5.4), (7.4, 56.6, 3.4), 2.8, 2.8, 'hn', ext0=0.6),
        zseg('horn_l2', 'head', (7.4, 56.4, 3.0), (6.8, 54.6, 8.6), 1.8, 1.8, 'bn', ext0=0.4),
        zseg('cheek_l', 'head', (6.4, 47.0, -14.0), (10.2, 47.6, -6.0), 2.2, 2.2, 'hn', ext0=0.8),
        zseg('cheek_l1', 'head', (10.0, 47.6, -6.4), (11.2, 48.6, -2.4), 1.4, 1.4, 'bn', ext0=0.4),
    ]
    b += horn
    for x in [by['brow_l'], by['nostril_l']] + horn:
        b.append(mirror(x, x.name.replace('_l', '_r')))
    # 頭の後ろから首へ続く棘
    b.append(spikes('head_sp', 'head', (0, 49.0, -20.0), (0, 49.0, -10.4), 9.0, 1.6))
    return b


def jaw():
    b = [
        Box('jaw_main', 'jaw', [-4.8, 40.4, -29.0], [4.8, 44.0, -14.0], 'sc'),
        Box('tongue', 'jaw', [-3.6, 44.0, -27.6], [3.6, 44.4, -15.0], 'hot'),
        Box('fangs_lo', 'jaw', [-4.4, 44.0, -28.6], [4.4, 45.8, -28.6], 'cl', rim=False),
        Box('throat', 'jaw', [-3.6, 40.0, -22.0], [3.6, 40.6, -13.0], 'bl'),
    ]
    by = {x.name: x for x in b}
    both(by['jaw_main'], 'west', ['wwwwwwwwwwwwwww', '...............', '...............', '...............'], P)
    lo = ['.w.w..w.w..w.w.', '.w.w..w.w..w.w.', 'wwwwwwwwwwwwwww']
    fit(by['fangs_lo'], 'north', lo, P)
    fit(by['fangs_lo'], 'south', lo, P, flip=True)
    w, h = face_wh(by['throat'], 2)[FI['down']]
    by['throat'].art['down'] = ([('r' * w) if y % 4 == 0 else 'b' * w for y in range(h)], P, GL)
    return b


def model():
    return coil() + neck() + frills() + head() + jaw()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'lava_wyrm_F.geo.json', out / 'lava_wyrm_F.png', 2,
              'geometry.lava_wyrm_lowpoly', glow_png=out / 'lava_wyrm_glow.png')
    print(r)
