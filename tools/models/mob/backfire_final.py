# -*- coding: utf-8 -*-
"""戻り火（backfire）の箱の模型（12/02、手順 1 のラフ）。
  python -I tools/models/mob/backfire_final.py <出力フォルダ>
炉の島（雲の海の 3 つ目の島・doc 50 の 4.2.3）の敵。灰の荒野ではない（兄弟は灰の打ち手 ash_striker）。炉から漏れた火の霊が
小さな火の籠に入って宙を漂い、離れた人の足もとへ火の玉を落とす。前は -Z。骨 core は投げと死ぬときに大きくなるので、籠の面から離す。
形: 吊り下げの鉄の火籠（上に吊り輪のついた笠、8 本の格子、下に皿と尖り）。中に顔のある炎の塊（芯）。籠の下から後ろへ、
  煤に変わりながら垂れる火の尾。縦長の提灯の影で、灰の渦（壺と逆さの渦）とは別の形。
色: 籠は黒い鉄（縁の明るい線）、帯と吊り輪は真鍮（差し色）/ 尾は橙から暗い赤、先は煤の灰 / 光る所は籠の中の芯（炎の顔）だけ。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, build, face_wh, darken  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/backfire_lowpoly.geo.json'
PPU = 2
ZS = -1  # Z の回しの向き（下見で確かめる）
STAGE = 0  # 段: 0 形 1 元・1 歪み・2 崩れ（doc 36 §4.2。暗くし、光る割れ目を足し、部品を欠いて浮かせる）

MATS = {
    'ir': {'ramp': ['#141418', '#1c1c21', '#25252b', '#2f2f36', '#3a3a42', '#46464f', '#53535d', '#62626c'], 'pat': 'plain', 'noise': 0.3},
    'br': {'ramp': ['#3e2a10', '#523816', '#68481c', '#7e5a24', '#946c2e', '#a9803a', '#bd9448', '#cfa85a'], 'pat': 'plain', 'noise': 0.3},
    'em': {'ramp': ['#c74a12', '#e0661a', '#f08328', '#ffa040', '#ffc262', '#ffd98a', '#ffe9b0', '#fff6dc'], 'pat': 'plain', 'noise': 0.3, 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}
P = {'o': '#5a1a08', 'O': '#8a2a0c', 'k': '#0e0e10', 'b': '#cfa85a', 'B': '#7e5a24',
     'r': '#9a2a10', 'R': '#d2501a', 'y': '#f08328', 'Y': '#ffb050', 's': '#3a3436', 'S': '#5e5658', 'g': '#26211f'}


def face(b, f):
    return dict(zip(('north', 'south', 'east', 'west', 'up', 'down'), face_wh(b, PPU)))[f]


def check(boxes):
    for b in boxes:
        for f, (lines, _p, _g) in b.art.items():
            if MATS[b.mat].get('pat') == 'clear':
                continue
            w, h = face(b, f)
            assert len(lines) == h and all(len(ln) == w for ln in lines), f'絵の大きさ違い {b.name}.{f}: {len(lines[0])}x{len(lines)} != {w}x{h}'


FIRE_FACE = [  # 9 x 13（芯の前）: 目は帯の上の細い暗い三日月、口は帯の下の開いた暗い穴
    '.........',
    'oOO...OOo',
    '.ooo.ooo.',
    '.........',
    '.........',
    '.........',
    '.........',
    '..ooooo..',
    '.oOOOOOo.',
    '..oOOOo..',
    '...ooo...',
    '.........',
    '.........',
]
TAIL = [  # 透ける板（左が付け根の籠の下、右へ後ろへ垂れる）。橙 → 赤 → 煤
    'YyyR........',
    'YyyRRr......',
    '.yyRRrro....',
    '..RRrroos...',
    '...rroossS..',
    '....ooossSS.',
    '.....ossSS..',
    '......sSS...',
    '.......S....',
]


def crack_art(w, h, ph):
    """光る割れ目（段 1 から）: 面を横に走る 1 本の折れ線"""
    rows = [['.'] * w for _ in range(h)]
    for x in range(w):
        rows[(x // 3 + ph) % h][x] = 'R' if x % 5 else 'Y'
    return [''.join(r) for r in rows]


def cage():
    b = [
        # 笠（上）と吊り輪
        Box('cap', 'body', [-3.4, 15.4, -3.4], [3.4, 16.6, 3.4], 'ir', rot=[0, 0, 7 * (STAGE >= 1)], pivot=[0, 15.4, 0],
            art={f: (crack_art(14, 2, i), P, 'RY') for i, f in enumerate(('north', 'east', 'south', 'west'))} if STAGE >= 1 else {}),
        Box('ring_top', 'body', [-1.4, 19.6, -0.4], [1.4, 20.4, 0.4], 'br'),
        Box('ring_l', 'body', [0.8, 17.4, -0.4], [1.6, 20.4, 0.4], 'br'),
        # 皿（下）と尖り
        Box('pan', 'body', [-3.4, 5.4, -3.4], [3.4, 6.6, 3.4], 'ir'),
        Box('pan_lo', 'body', [-2.2, 4.4, -2.2], [2.2, 5.6, 2.2], 'ir'),
        Box('spike', 'body', [-0.8, 1.6, -0.8], [0.8, 4.6, 0.8], 'br'),  # 12/02 Blockbench: 尖りを下へ伸ばした
    ]
    if STAGE < 2:
        b += [Box('cap_top', 'body', [-2.4, 16.4, -2.4], [2.4, 17.6, 2.4], 'ir'),
              Box('ring_r', 'body', [-1.6, 17.4, -0.4], [-0.8, 20.4, 0.4], 'br')]
    else:   # 崩れ: 笠の上が割れて浮き、吊り輪の右が欠ける
        b.append(Box('cap_top', 'body', [-2.4, 18.0, -2.4], [2.4, 19.2, 2.4], 'ir', rot=[10, 0, -16], pivot=[0, 18.6, 0],
                     art={'down': (['R' * 10] * 10, P, 'R')}))
    # 真鍮の帯（中ほど、四方に鋲。格子の外に巻く）
    for nm, frm, to in (('band_n', [-4.3, 10.8, -4.3], [4.3, 11.8, -3.7]), ('band_s', [-4.3, 10.8, 3.7], [4.3, 11.8, 4.3]),
                        ('band_e', [3.7, 10.8, -3.7], [4.3, 11.8, 3.7]), ('band_w', [-4.3, 10.8, -3.7], [-3.7, 11.8, 3.7])):
        bd = Box(nm, 'body', frm, to, 'br')
        for f in ('north', 'south', 'east', 'west'):
            w, h = face(bd, f)
            if w > 4:   # 12/02 無地に: 鋲の点の列をやめ、上の縁の明るい線だけ
                bd.art[f] = (['b' * w, '.' * w][:h], P, '')
        b.append(bd)
    # 格子 8 本（各面 2 本）: 下は皿から帯へ外へ開き、上は帯から笠へすぼむ（ふくらんだ籠）。1 軸だけで傾ける
    import math
    for side in ('n', 's', 'e', 'w'):
        for k, off in enumerate((-2.0, 2.0)):
            for part, (y0, r0, y1, r1) in (('lo', (6.2, 2.9, 11.2, 3.9)), ('up', (11.2, 3.9, 15.8, 2.9))):
                ln = math.hypot(y1 - y0, r1 - r0)
                lean = math.degrees(math.atan2(r1 - r0, y1 - y0))  # 外へ開く角
                nm = f'bar_{side}{k}{part}'
                if (STAGE >= 1 and nm == 'bar_s1up') or (STAGE >= 2 and nm in ('bar_e0lo', 'bar_n0up')):
                    continue    # 歪み: 後ろの格子が 1 本欠け、崩れ: さらに 2 本
                if STAGE >= 1 and nm == 'bar_w1lo':
                    lean += 14  # 歪み: 横の格子が 1 本外へ曲がる
                if side in ('n', 's'):
                    sz = -1 if side == 'n' else 1
                    b.append(Box(nm, 'body', [off - 0.35, y0, sz * r0 - 0.35], [off + 0.35, y0 + ln, sz * r0 + 0.35], 'ir',
                                 rot=[round(-sz * lean, 2), 0, 0], pivot=[off, y0, sz * r0]))
                else:
                    sx = 1 if side == 'e' else -1
                    b.append(Box(nm, 'body', [sx * r0 - 0.35, y0, off - 0.35], [sx * r0 + 0.35, y0 + ln, off + 0.35], 'ir',
                                 rot=[0, 0, round(-sx * lean * ZS, 2)], pivot=[sx * r0, y0, off]))
    return b


def core():
    f = Box('fire', 'core', [-2.2, 6.6, -2.2], [2.2, 13.2, 2.2], 'em', art={'north': (FIRE_FACE, P, '')})
    assert face(f, 'north') == (9, 13), face(f, 'north')
    return [f, Box('fire_tip', 'core', [-1.2, 13.0, -1.2], [1.2, 15.0, 1.2], 'em')]


def tail():
    b = []
    for nm, ry in (('flame_a', 0), ('flame_b', 28), ('flame_c', -28)):
        b.append(Box(nm, 'tail', [0, 0.4, 0.0], [0, 6.0, 7.4], 'cl', rim=False, rot=[0, ry, 0], pivot=[0, 6.0, 0.0],
                     art={'east': (TAIL, P, ''), 'west': ([ln[::-1] for ln in TAIL], P, '')}))
    return b


def model():
    b = cage() + core() + tail()
    check(b)
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    P0 = dict(P)
    for st, sfx in ((0, ''), (1, '_s1'), (2, '_s2')):
        STAGE = st
        mats, pal = darken(MATS, P0, (1.0, 0.82, 0.66)[st], keep='rRyYoO')
        P.clear(); P.update(pal)
        r = build(model(), mats, BONES, out / f'backfire{sfx}_F.geo.json', out / f'backfire{sfx}_F.png', PPU,
                  f'geometry.backfire{sfx}_lowpoly', glow_png=out / f'backfire{sfx}_glow.png')
        print(sfx or 'base', r)
