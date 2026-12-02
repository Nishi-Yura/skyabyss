# -*- coding: utf-8 -*-
"""灰の這い跡（ash_trail）の箱の模型（12/02、手順 1 のラフ）。
  python -I tools/models/mob/ash_trail_final.py <出力フォルダ>
淵の灰の層の敵（doc 36。灰の荒野ではない）。光の中でだけ姿が出て、外では床の灰の跡（骨 prints）だけ残る。遅れて飛びつく。前は -Z。
形: 「手だけの這い」。低く小さな炭の体（胸が高く腰が下がる）に、肘を背より高く突き上げた長い 2 本の腕と、床に指を広げた大きな手。
  頭は低く前へ出た灰白の割れた仮面（目は暗い穴）。後ろの短い 4 本の脚。背に灰の欠片の列、尻から灰の尾がたなびく。
色: 体は炭の黒（焼けた木のひび割れの模様。ひびの縁に灰白）/ 仮面・爪は灰白 / 光る所は掌と床の手形の芯（まだ燻る熾の橙）だけ。
  手形（prints）は光の外でも描かれるので、暗がりで跡だけが燻って見える。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, build, face_wh, seg, darken  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/ash_trail_lowpoly.geo.json'
PPU = 2

MATS = {
    'ch': {'ramp': ['#141113', '#1b1719', '#231e20', '#2c2628', '#352e30', '#40383a', '#4b4244', '#574d4f'], 'pat': 'plain', 'noise': 0.3},
    'as': {'ramp': ['#4a4644', '#5c5754', '#6e6864', '#807a75', '#938c86', '#a59e97', '#b7b0a8', '#c8c1b8'], 'pat': 'plain', 'noise': 0.3},
    'em': {'ramp': ['#7a2408', '#a1340c', '#c74a12', '#e0661a', '#f08328', '#ffa040', '#ffc262', '#ffe39a'], 'pat': 'plain', 'noise': 0.2, 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}
P = {'k': '#0b090a', 'a': '#8a837d', 'A': '#b7b0a8', 'g': '#5c5754', 'd': '#2c2628',
     'e': '#e0661a', 'E': '#ffc262', 'o': '#1a1012'}


def face(b, f):
    return dict(zip(('north', 'south', 'east', 'west', 'up', 'down'), face_wh(b, PPU)))[f]


STAGE = 0   # 段: 0 形 1 元・1 歪み・2 崩れ（doc 36 §4.2。暗くし、光る割れ目を足し、部品を欠いて浮かせる）


def charred(w, h, off=0):
    """炭の面（12/02 無地に。亀甲の繰り返しをやめた）: 横に折れながら走るひび 1 本（暗い k、上の縁に灰白 a）。
    段 1 から芯が熾の e で光り、段 2 は 2 本目のひびも足す"""
    out = [['.'] * w for _ in range(h)]
    if w < 4 or h < 3:
        return [''.join(r) for r in out]
    lines = [(h // 2 + off % 2, off)] + ([(max(1, h // 4), off + 2)] if STAGE >= 2 and h >= 6 else [])
    for y0, ph in lines:
        for x in range(w):
            y = y0 + (0, 1, 0, -1)[((x + ph * 3) // 3) % 4]
            y = max(1, min(h - 1, y))
            out[y][x] = 'e' if STAGE >= 1 and 1 <= x < w - 1 else 'k'
            if out[y - 1][x] == '.':
                out[y - 1][x] = 'a'
    return [''.join(r) for r in out]


def char_faces(b, faces=('up', 'east', 'west'), off=0):
    for f in faces:
        w, h = face(b, f)
        b.art[f] = (charred(w, h, off), P, 'e' if STAGE >= 1 else '')
    return b


def check(boxes):
    for b in boxes:
        for f, (lines, _p, _g) in b.art.items():
            if MATS[b.mat].get('pat') == 'clear':
                continue
            w, h = face(b, f)
            assert len(lines) == h and all(len(ln) == w for ln in lines), f'絵の大きさ違い {b.name}.{f}: {len(lines[0])}x{len(lines)} != {w}x{h}'


FLAKES = [  # 背の灰の欠片の列（透ける板。左が前）
    '..a.....a......a..',
    '.aA....aA.....aA..',
    '.gaA..gaa....gaa..',
    'ggaaAggaaA..ggaaA.',
    'gggaaggggaagggggaa',
]
WISP = [  # 尻からたなびく灰の尾（透ける板。左が付け根）
    'ggaa.......',
    'gaaAAa.....',
    'ggaaaAAa...',
    '.ggaaaaAA..',
    '..gg.gaaaAa',
    '......ggaa.',
]
MASK_N = [  # 7 x 5（仮面の前）: 割れ目と暗い目の穴
    'AAAkAAA',
    'aoo.ooa',
    'aoo.ooa',
    'aa.k.aa',
    '.a.k.a.',
]
MASK_N1 = [  # 段 1・2: 縦の割れ目が熾で光る
    'AAAeAAA',
    'aoo.ooa',
    'aoo.ooa',
    'aa.e.aa',
    '.a.e.a.',
]
HAND = [  # 床の手形（透ける板の上の面。上が前）
    '.a.a.a..',
    '.a.a.a.a',
    'aa.a.aa.',
    'aaaaaaa.',
    'gaddda g.'.replace(' ', ''),
    '.gadag..',
    '..gaa...',
    '...g....',
]
FOOT = [
    '.a.a.',
    'aaaa.',
    'gadag',
    '.gag.',
]


def body():
    b = [
        char_faces(Box('chest', 'body', [-2.6, 1.6, -2.8], [2.6, 5.4, 1.6], 'ch', rot=[-8, 0, 0], pivot=[0, 3, 1.6])),
        char_faces(Box('belly', 'body', [-2.2, 1.2, 1.0], [2.2, 4.4, 5.2], 'ch', rot=[6, 0, 0], pivot=[0, 4, 1.0]), off=1),
        char_faces(Box('rump', 'body', [-1.8, 1.0, 4.6], [1.8, 3.4, 7.2], 'ch', rot=[12, 0, 0], pivot=[0, 3.2, 4.6]), off=2),
        Box('flakes', 'body', [0, 4.6 + 1.4 * (STAGE >= 2), -2.6], [0, 7.6 + 1.4 * (STAGE >= 2), 6.4], 'cl', rim=False,
            rot=[2 + 8 * (STAGE >= 2), 0, 0], pivot=[0, 4.6, 0],
            art={'east': (FLAKES, P, ''), 'west': ([ln[::-1] for ln in FLAKES], P, '')}),
        Box('wisp', 'body', [0, 0.6, 6.6], [0, 4.2, 12.8], 'cl', rim=False, rot=[16, 0, 0], pivot=[0, 2.4, 6.6],  # 12/02 Blockbench: 尾をもっと垂らした
            art={'east': (WISP, P, ''), 'west': ([ln[::-1] for ln in WISP], P, '')}),
    ]
    return b


def head():
    b = [char_faces(Box('skull', 'head', [-1.6, 2.4, -5.4], [1.6, 4.8, -2.4], 'ch'), faces=('up',))]
    if STAGE < 2:
        mask = Box('mask', 'head', [-1.8, 2.2, -6.2], [1.8, 4.8, -5.2], 'as', art={'north': (MASK_N if STAGE == 0 else MASK_N1, P, 'e')})
        if STAGE == 1:      # 歪み: 仮面が割れ目から傾く
            mask.rot, mask.pivot = [0, 0, -9], [0, 3.5, -5.7]
        b.append(mask)
    else:               # 崩れ: 仮面が割れ目で二つに分かれ、左の半分は顔から離れて浮く
        b.append(Box('mask_r', 'head', [-1.8, 2.2, -6.2], [0.0, 4.8, -5.2], 'as', art={'north': ([ln[:4][:4] for ln in MASK_N1][:5], P, 'e')}))
        b.append(Box('mask_l', 'head', [0.6, 2.8, -7.4], [2.4, 5.4, -6.4], 'as', rot=[-12, 0, 18], pivot=[1.5, 4.0, -6.9],
                     art={'north': ([ln[3:][:4] for ln in MASK_N1][:5], P, 'e')}))
    if STAGE < 1:
        b.append(Box('chin', 'head', [-1.2, 1.6, -5.8], [1.2, 2.4, -3.0], 'ch'))
    return b


def ext(a, b, d=0.5):
    """a→b の先を d だけ伸ばす（次の節に沈める）"""
    v = [b[i] - a[i] for i in range(3)]
    ln = math.sqrt(sum(x * x for x in v))
    return tuple(b[i] + v[i] / ln * d for i in range(3))


def arm(sx):
    t = 'l' if sx > 0 else 'r'
    bone = f'arm_{t}'
    sh, el, wr = (sx * 2.0, 3.6, -2.0), (sx * 4.4, 7.4, -2.8), (sx * 5.5, 0.9, -7.0)
    b = [
        seg(f'ua_{t}', bone, sh, ext(sh, el), 1.4, 1.4, 'ch'),
        seg(f'fa_{t}', bone, el, wr, 1.0, 1.0, 'ch'),
    ]
    # 床に広げた手: 掌（下の面が燻る）と、前へ扇に開く指 4 本と横の親指。爪は灰白
    palm = Box(f'palm_{t}', bone, [sx * 5.6 - 1.4, 0.1, -8.2], [sx * 5.6 + 1.4, 0.9, -5.8], 'ch')
    w, h = face(palm, 'down')
    palm.art['down'] = (['k' * w] + ['k' + 'e' * (w - 2) + 'k'] * (h - 2) + ['k' * w], P, 'e')
    b.append(palm)
    for i, (dx, ry) in enumerate(((-0.9, 18), (-0.3, 6), (0.3, -6), (0.9, -18))):
        if STAGE >= 2 and i == 3:
            continue
        x = sx * 5.6 + dx
        piv = [x, 0.5, -8.0]
        b.append(Box(f'fin{i}_{t}', bone, [x - 0.3, 0.15, -10.2], [x + 0.3, 0.75, -7.9], 'ch', rot=[0, ry, 0], pivot=piv))
        b.append(Box(f'nail{i}_{t}', bone, [x - 0.3, 0.1, -11.0], [x + 0.3, 0.7, -10.1], 'as', rot=[0, ry, 0], pivot=piv))
    tx = sx * (5.6 + 1.3)
    b.append(Box(f'thumb_{t}', bone, [min(tx, tx + sx * 1.6), 0.15, -7.2], [max(tx, tx + sx * 1.6), 0.75, -6.6], 'ch',
                 rot=[0, -sx * 30, 0], pivot=[tx, 0.5, -6.9]))
    return b


def leg(sx, n, z):
    t = 'l' if sx > 0 else 'r'
    bone = f'leg_{t}{n}'
    hip, knee, foot = (sx * 1.6, 2.2, z), (sx * 3.2, 3.0, z + 0.8), (sx * 3.6, 0.3, z + 1.6)
    return [seg(f'th_{t}{n}', bone, hip, ext(hip, knee, 0.4), 1.0, 1.0, 'ch'),
            seg(f'sh_{t}{n}', bone, knee, foot, 0.8, 0.8, 'ch'),
            Box(f'toe_{t}{n}', bone, [sx * 3.6 - 0.5, 0.0, z + 0.6], [sx * 3.6 + 0.5, 0.5, z + 2.0], 'as')]


def prints():
    b = []
    for i, (x, z, ry, kind) in enumerate(((2.4, -11.0, -8, 'h'), (-2.6, -6.0, 10, 'h'), (1.6, 0.6, 4, 'f'), (-1.8, 3.4, -6, 'f'),
                                           (2.8, 6.0, -12, 'h'), (-2.2, 9.6, 8, 'h'))):
        s = 1.8 if kind == 'h' else 1.2
        art = HAND if kind == 'h' else FOOT
        if x < 0:
            art = [ln[::-1] for ln in art]
        b.append(Box(f'print{i}', 'prints', [x - s, 0.05, z - s], [x + s, 0.05, z + s], 'cl', rim=False,
                     rot=[0, ry, 0], pivot=[x, 0.05, z], art={'up': (art, P, '')}))
    return b


def model():
    b = body() + head() + arm(1) + arm(-1)
    for sx in (1, -1):
        b += leg(sx, 1, -2.0) + leg(sx, 2, 2.0)
    b += prints()
    check(b)
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    P0 = dict(P)
    for st, sfx in ((0, ''), (1, '_s1'), (2, '_s2')):
        STAGE = st
        mats, pal = darken(MATS, P0, (1.0, 0.82, 0.66)[st], keep='eE')
        P.clear(); P.update(pal)
        r = build(model(), mats, BONES, out / f'ash_trail{sfx}_F.geo.json', out / f'ash_trail{sfx}_F.png', PPU,
                  f'geometry.ash_trail{sfx}_lowpoly', glow_png=out / f'ash_trail{sfx}_glow.png')
        print(sfx or 'base', r)
