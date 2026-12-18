# -*- coding: utf-8 -*-
"""灰の渦（ash_whirl）の箱の模型（12/02、手順 1 のラフ）。
  python -I tools/models/mob/ash_whirl_final.py <出力フォルダ>
灰の荒野の夜の敵（doc 44）。宙に浮く割れた素焼きの壺（灰の壺の精）から灰の渦が立つ。近づくと回り、灰を吹き上げる。前は -Z。
骨の割り振りは元のラフ（tools/rough/lowpoly/late_foes/ash_whirl.py の C）のまま: 壺 = ring0（下・ゆっくり回る）、芯 = core（壺の口）、
  渦の柱 = spin、渦の帯 = ring1（中）・ring2（上・広い）、顔 = mask（上の前。吹き上げで傾く）。
形: 下ぶくれの八角の壺（口が欠けている）→ 口から上へ広がりながらねじれる灰の柱 → 上で大きく開く渦の板の輪。上の前に素焼きの面（目と口の穴）。
  逆さの円錐の影で、ほかの敵と遠目で分かれる。
色: 壺は素焼きの赤茶（腹に煤の渦の帯、ひびは暗く縁が赤い）/ 渦は灰の濃淡（明るい筋）/ 面は壺と同じ素焼き / 光る所は壺の口の芯（熾）だけ。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, build, face_wh  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/ash_whirl_lowpoly.geo.json'
PPU = 2

MATS = {
    'cy': {'ramp': ['#4a2a1c', '#5e3624', '#72432c', '#865236', '#9a6242', '#ad7450', '#bf8760', '#cf9b74'], 'pat': 'plain', 'noise': 0.3},
    'ah': {'ramp': ['#2a2624', '#36312e', '#433d39', '#514a45', '#605852', '#6f6760', '#80786f', '#928a80'], 'pat': 'plain', 'noise': 0.3},
    'em': {'ramp': ['#a1340c', '#c74a12', '#e0661a', '#f08328', '#ffa040', '#ffc262', '#ffe39a', '#fff4d0'], 'pat': 'plain', 'noise': 0.2, 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}
P = {'k': '#1a1210', 'c': '#8a3416', 'z': '#2a1c16', 'Z': '#3e2a20', 'a': '#aaa49c', 'A': '#d4cec4', 'g': '#64605c', 'G': '#48403a',
     'y': '#cf9b74', 'o': '#120c0a'}


def face(b, f):
    return dict(zip(('north', 'south', 'east', 'west', 'up', 'down'), face_wh(b, PPU)))[f]


def check(boxes):
    for b in boxes:
        for f, (lines, _p, _g) in b.art.items():
            if MATS[b.mat].get('pat') == 'clear':
                continue
            w, h = face(b, f)
            assert len(lines) == h and all(len(ln) == w for ln in lines), f'絵の大きさ違い {b.name}.{f}: {len(lines[0])}x{len(lines)} != {w}x{h}'


def streak(w, h, ph=0):
    """灰の柱のねじれの筋（斜めの明るい線）"""
    return [''.join('A' if (x + y + ph) % 10 == 0 else 'a' if (x + y + ph) % 10 in (1, 2, 3, 4) else '.' for x in range(w)) for y in range(h)]


def pot_side(w, h, crack):
    """壺の腹の脇: 上から 3 行目に煤の渦の帯（S 字の波）、ひび（暗い線と赤い縁）"""
    out = [['.'] * w for _ in range(h)]
    band = h // 2 - 2
    wave = 'zz..zz..'
    for x in range(w):
        out[band][x] = 'Z'
        out[band + 4][x] = 'Z'
        for dy in range(1, 4):
            out[band + dy][x] = 'z'  # 煤の帯は無地（点線の波は置かない）
    x = crack
    for y in range(h):
        if band <= y <= band + 4:
            x += 1 if y % 2 else 0
            continue
        if 0 <= x < w:
            out[y][x] = 'k'
            if x + 1 < w:
                out[y][x + 1] = 'c'
        x += 1 if y % 3 == 0 else -1 if y % 3 == 1 else 0
    return [''.join(r) for r in out]


SWOOSH = [
    '..........ggaaAA',
    '.......ggGaaaAA.',
    '....gGGGaaa.....',
    '.gGGGga.........',
    'GGgg............',
    '................',
    '.........ggaaA..',
    '....gggGaa......',
]
MASK_N = [  # 10 x 10（素焼きの面）: 欠けた上の縁・煤の眉・目の穴 2 つ・縦長の口の穴・頬の煤の渦
    'yy.yyyy.yy',
    'yZZyyyyZZy',
    '..........',
    '.oo....oo.',
    '.oo....oo.',
    '..........',
    'z...oo...z',
    'zz..oo..zz',
    '....oo....',
    'yy..yy..yy',
]


def pot():
    main = Box('pot', 'ring0', [-4.2, 2.0, -4.2], [4.2, 9.0, 4.2], 'cy')
    for i, f in enumerate(('north', 'south', 'east', 'west')):
        w, h = face(main, f)
        main.art[f] = (pot_side(w, h, 2 + i * 3), P, '')
    b = [
        main,
        # 45 度回した箱で八角に丸める
        Box('pot45', 'ring0', [-3.7, 2.4, -3.7], [3.7, 8.6, 3.7], 'cy', rot=[0, 45, 0], pivot=[0, 5, 0]),
        Box('foot', 'ring0', [-2.4, 0.8, -2.4], [2.4, 2.2, 2.4], 'cy'),
        Box('shoulder', 'ring0', [-3.4, 8.8, -3.4], [3.4, 10.0, 3.4], 'cy'),
        Box('neck', 'ring0', [-2.4, 9.8, -2.4], [2.4, 11.0, 2.4], 'cy'),
    ]
    # 欠けた口: 縁の 4 片を高さ違いに（1 片は欠けて無い → 芯が見える）
    for nm, frm, to in (('lip_n', [-2.6, 10.8, -2.8], [2.0, 12.0, -2.2]), ('lip_e', [2.2, 10.8, -2.6], [2.8, 12.6, 2.6]),
                        ('lip_s', [-1.2, 10.8, 2.2], [2.6, 11.6, 2.8]), ('lip_w', [-2.8, 10.8, -1.0], [-2.2, 12.2, 2.6])):
        # 東の片は外へ反る（12/02 Blockbench で手直し）
        kw = {'rot': [0, 0, -15], 'pivot': [2.5, 10.8, 0]} if nm == 'lip_e' else {}
        b.append(Box(nm, 'ring0', frm, to, 'cy', **kw))
    return b


def core():
    return [
        Box('ember', 'core', [-1.8, 10.4, -1.8], [1.8, 12.6, 1.8], 'em'),
        Box('ember_top', 'core', [-1.0, 12.4, -1.0], [1.0, 13.4, 1.0], 'em'),
    ]


def column():
    b = []
    for i, (r, y0, y1, ry) in enumerate(((1.4, 12.8, 16.4, 15), (2.2, 16.0, 19.6, 35), (3.0, 19.2, 22.6, 55), (3.6, 22.2, 24.4, 75))):
        c = Box(f'col{i}', 'spin', [-r, y0, -r], [r, y1, r], 'ah', rot=[0, ry, 0], pivot=[0, y0, 0])
        for f in ('north', 'south', 'east', 'west'):
            w, h = face(c, f)
            c.art[f] = (streak(w, h, i * 2 + len(f)), P, '')
        b.append(c)
    return b


def ring(bone, n, r, y0, y1, wd, tilt0, tag):
    b = []
    for i in range(n):
        ry = i * 360.0 / n + tilt0
        # 輪に沿った板（厚さ 0）。外の面と内の面の両方に渦の筋
        yy = y0 + (0.8 if i % 2 else 0)
        b.append(Box(f'{tag}{i}', bone, [-wd / 2, yy, -r], [wd / 2, yy + (y1 - y0), -r], 'cl', rim=False,
                     rot=[0, round(ry, 2), 0], pivot=[0, yy, 0],
                     art={'north': (SWOOSH, P, ''), 'south': ([ln[::-1] for ln in SWOOSH], P, '')}))
    return b


def mask():
    # ring2 の板の角（半径 7.9）より前に浮かせる
    m = Box('mask', 'mask', [-2.6, 21.6, -9.8], [2.6, 26.8, -8.6], 'cy', art={'north': (MASK_N, P, '')})
    w, h = face(m, 'north')
    assert (w, h) == (10, 10), (w, h)
    return [m, Box('mask_back', 'mask', [-1.8, 22.4, -8.8], [1.8, 25.8, -8.1], 'cy')]


def model():
    b = pot() + core() + column() + ring('ring1', 4, 3.4, 14.0, 18.0, 5.0, 20, 'sw1') + ring('ring2', 5, 6.8, 19.4, 26.6, 8.0, 0, 'sw2') + mask()
    check(b)
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'ash_whirl_F.geo.json', out / 'ash_whirl_F.png', PPU,
              'geometry.ash_whirl_lowpoly', glow_png=out / 'ash_whirl_glow.png')
    print(r)
