# -*- coding: utf-8 -*-
"""押し石（push_stone）の箱の模型（12/02、手順 1 のラフ）。
  python -I tools/models/mob/push_stone_final.py <出力フォルダ>
月の崖（doc 46 の 4.4）の敵「目のある輪石」。地面の少し上に縦に浮いて漂い、近づくと輪が速く回って押しの波で人を崖の外へ押す。
前は -Z。骨は今の geo のまま（輪 ring は Z の軸で回るので、輪の箱は支点 (0,14,0) のまわりに 8 回対称に置く）。
形: 縦に立つ平たい八角の岩の輪（外の縁に 4 つの小さな瘤が回るのを見せる）と、その真ん中に浮く銀の芯（十字に角を落とした塊）。
芯の前と後ろの両面に星の目。色: 輪は月の玄武岩の青い灰（暗い割れ目と銀の点の刻み）/ 芯は銀の白。光る所は星の目だけ（両面）。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, build, seg, face_wh, darken  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/push_stone_lowpoly.geo.json'
PPU = 2
C = (0.0, 14.0)

MATS = {
    'rk': {'ramp': ['#26283a', '#2e3145', '#373a50', '#40445b', '#4a4e66', '#555971', '#61657c', '#6d7187'], 'pat': 'plain', 'noise': 0.3},
    'sv': {'ramp': ['#7a7f8c', '#8b909c', '#9ca1ac', '#adb2bc', '#bec2cb', '#ced2d9', '#dee1e6', '#eceef2'], 'pat': 'plain', 'noise': 0.3},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#14151f', 'r': '#22243a', 'R': '#7d8196', 's': '#dee1e6', 'S': '#adb2bc', 'v': '#7a7f8c',
    'e': '#8fd8ff', 'E': '#e8fbff', 'b': '#3a6c9c', 'g': '#f4cf6a', 'G': '#fff3c4',
}


def T(box, faces, rows, y0=0, gl=''):
    box.tiles.append((tuple(faces), rows, P, gl, y0))
    return box


def A(box, face, rows, gl=''):
    i = ('north', 'south', 'east', 'west', 'up', 'down').index(face)
    w, h = face_wh(box, PPU)[i]
    assert len(rows) == h and all(len(r) == w for r in rows), f'{box.name}.{face}: 面 {w}x{h} / 絵 {len(rows[0])}x{len(rows)}'
    box.art[face] = (rows, P, gl)
    return box


# 輪の前後の面: 外の縁の明るい線と内の縁の暗い線だけ（12/02 手順 2: 散らした点をやめた）。割れ目は決めた節にだけ描く
RING_NS = ['R', 'R']
RING_IN = ['r']
CRACK_NS = ['....r.......', '.....r......', '....rr......', '......r.....', '......rr....', '.......r....']

# 星の目（12 x 12。芯の前と後ろの面）: 銀の縁の中に暗い瞳の四つの影、四方へ伸びる光の星
EYE = [
    'SSSSSSSSSSSS',
    'SssssEEssssS',
    'SsssbeebsssS',
    'SssbkeekbssS',
    'SsbkkeekkbsS',
    'SEeeeEEeeeES',
    'SEeeeEEeeeES',
    'SsbkkeekkbsS',
    'SssbkeekbssS',
    'SsssbeebsssS',
    'SssssEEssssS',
    'SSSSSSSSSSSS',
]


def ring():
    b = []
    R0 = 8.4           # 八角の角までの半径（輪の中心線）
    for k in range(8):
        a0 = math.radians(22.5 + 45 * k)
        a1 = math.radians(22.5 + 45 * (k + 1))
        p0 = (C[0] + R0 * math.cos(a0), C[1] + R0 * math.sin(a0))
        p1 = (C[0] + R0 * math.cos(a1), C[1] + R0 * math.sin(a1))
        # 両端を少し延ばして隣と重ねる（角に隙間を作らない）
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        ln = math.hypot(dx, dy)
        e = 1.6 / ln
        q0 = (p0[0] - dx * e, p0[1] - dy * e, 0.0)
        q1 = (p1[0] + dx * e, p1[1] + dy * e, 0.0)
        x = seg(f'ring{k}', 'ring', q0, q1, (4.6, 3.6, 4.2, 3.4)[k % 4], (5.6, 4.6, 5.0, 4.2)[k % 4], 'rk')
        T(x, ('north', 'south'), RING_NS, 0)
        T(x, ('north', 'south'), RING_IN, -1)
        if k in (1, 5):
            x.art = {f: (['.....' + ln for ln in CRACK_NS], P, '') for f in ('north', 'south')}
        b.append(x)
    # 外の縁の岩の瘤（大きさと角度をばらす。回るのが見える）
    for k, (ang, r1, hh, ww) in enumerate(((40, 11.6, 3.8, 4.4), (128, 11.0, 3.0, 3.6), (215, 11.4, 4.2, 4.0), (300, 10.8, 3.0, 3.2))):
        a = math.radians(ang)
        p0 = (C[0] + 8.8 * math.cos(a), C[1] + 8.8 * math.sin(a), 0.0)
        p1 = (C[0] + r1 * math.cos(a + 0.12), C[1] + r1 * math.sin(a + 0.12), 0.0)
        b.append(T(seg(f'knob{k}', 'ring', p0, p1, hh, ww, 'rk'), ('north', 'south'), ['R']))
    # 輪の前と後ろに貼りついた岩の板（両面・向かい合わせの 2 か所）
    for k, ang in enumerate((100, 280)):
        a = math.radians(ang)
        cx, cy = C[0] + 8.4 * math.cos(a), C[1] + 8.4 * math.sin(a)
        for side, z0, z1 in (('n', -3.6, -2.0), ('s', 2.0, 3.6)):
            b.append(Box(f'slab{k}{side}', 'ring', [cx - 2.6, cy - 2.2, z0], [cx + 2.6, cy + 2.2, z1], 'rk',
                         rot=[0, 0, {'0n': -150, '0s': -140}.get(f'{k}{side}', ang + 90 + 12)], pivot=[cx, cy, 0]))  # 12/02 Blockbench: 上の板を前後で違えて傾ける
    return b


def core():
    # 芯: 平たい銀の円盤 = 芯の箱と横・縦の 2 箱（整数の座標。12/02 手順 2）
    b = [
        Box('core_c', 'core', [-3, 11, -2], [3, 17, 2], 'sv'),
        Box('core_h', 'core', [-4, 12, -1], [4, 16, 1], 'sv'),
        Box('core_v', 'core', [-2, 10, -1], [2, 18, 1], 'sv'),
    ]
    A(b[0], 'north', EYE, 'eE')
    A(b[0], 'south', EYE, 'eE')
    return b


def model():
    return ring() + core()


def lift(bx, dx=0.0, dy=0.0, dz=0.0, rot=None):
    """部品を割って浮かせる: 箱と支点をずらし、回しを変える"""
    bx.frm = [bx.frm[0] + dx, bx.frm[1] + dy, bx.frm[2] + dz]
    bx.to = [bx.to[0] + dx, bx.to[1] + dy, bx.to[2] + dz]
    if bx.pivot:
        bx.pivot = [bx.pivot[0] + dx, bx.pivot[1] + dy, bx.pivot[2] + dz]
    if rot is not None:
        bx.rot = rot


GLOW_CRACK = ['..g.........', '...gg.......', '....G.......', '....gg..g...', '......gGg...', '.......g....', '......g.....']


def staged(stage=0):
    """stage 0〜2 = 形 1 元・2 歪み・3 崩れ（doc 36 §4.2。12/02 手順 2）。
    歪み: 暗く、輪の割れ目が光る。崩れ: さらに暗く、割れ目が 4 節に増え、瘤が 1 つ外へ割れて浮き、輪の右下の節が外へずれる"""
    b = model()
    if stage == 0:
        return b
    by = {x.name: x for x in b}
    for k in ((1, 5) if stage == 1 else (1, 3, 5, 7)):
        by[f'ring{k}'].art = {f: (['.....' + ln for ln in GLOW_CRACK], P, 'gG') for f in ('north', 'south')}  # 節の真ん中（端は隣と重なる）
        by[f'ring{k}'].tiles = []  # 縁の線を外して割れ目を端から端まで見せる
    if stage >= 2:
        a = math.radians(40)
        lift(by['knob0'], dx=1.6 * math.cos(a), dy=1.6 * math.sin(a))
        a = math.radians(292.5)
        lift(by['ring6'], dx=0.9 * math.cos(a), dy=0.9 * math.sin(a))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    P0 = dict(P)
    for st, sfx in ((0, ''), (1, '_s1'), (2, '_s2')):
        mats, pal = darken(MATS, P0, (1.0, 0.82, 0.66)[st], keep='eEkgG')
        P.clear(); P.update(pal)
        r = build(staged(st), mats, BONES, out / f'push_stone{sfx}_F.geo.json', out / f'push_stone{sfx}_F.png', PPU,
                  f'geometry.push_stone{sfx}_lowpoly', glow_png=out / f'push_stone{sfx}_glow.png')
        print(sfx or 'base', r)
