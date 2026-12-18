# -*- coding: utf-8 -*-
"""淵の羽影（rift_wing）の箱の模型（12/02、手順 1 の設計ファイル）。
  python -I tools/models/mob/rift_wing_final.py <出力フォルダ>
月の淵（六章、doc 46 §4.6）の飛ぶ敵。地面の 5 上を漂って獲物のまわりを回り、線の予告のあと急降下して斬る（RiftWing）。
骨は今の geo のまま（body の下に head・wing_l・wing_r・tail）。前は -Z、左は -X、1 単位 = 2 画素。
形: 影の細い胴・前に左の欠けた銀の輪の仮面（真ん中に星の目一つ）と後ろへ流れる影の冠羽・
三日月の影の翼（前の縁は銀の骨 3 節。後ろの縁は三つに裂け、先へ向けて点々に薄れる）・薄れる扇の尾・銀の鉤爪。
色: 体と翼は影の黒紺（前の縁ほど紫が差す）/ 骨・仮面・爪は銀 / 翼に小さな星の点（銀）。光る所は星の目だけ（物語の印）。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg, face_wh, FACES  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/rift_wing_lowpoly.geo.json'
PPU = 2

MATS = {
    'sh': {'ramp': ['#05050c', '#090914', '#0e0e1c', '#141426', '#1a1a30', '#21213b', '#2a2a48', '#343554'], 'pat': 'plain', 'noise': 0.4},
    'sv': {'ramp': ['#4c5464', '#5f6878', '#737c8d', '#8790a1', '#9ca5b5', '#b4bcca', '#ccd3de', '#edf2f8'], 'pat': 'metal', 'noise': 0.3},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#05050c', 'm': '#0e0e1c', 'n': '#16162a', 'N': '#21213b', 'p': '#343554', 'P': '#4a4a72',
    's': '#848d9d', 'S': '#edf2f8', 'z': '#9fd4ff', 'Z': '#f4fbff', 'c': '#2a2a48',
}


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


def both(b, lines, faces=('east', 'west'), glow=''):
    A(b, faces[0], lines, glow)
    A(b, faces[1], [ln[::-1] for ln in lines], glow)
    return b


def interp(pts, x):
    """折れ線 pts=[(x, z)]（x は減っていく）の x での z"""
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        if min(x0, x1) <= x <= max(x0, x1):
            t = (x - x0) / (x1 - x0) if x1 != x0 else 0
            return z0 + (z1 - z0) * t
    return None


def flat_plate(name, bone, x0, x1, z0, z1, y, paint, tilt=(0, 0), px=0):
    """水平な厚さ 0 の板（北の面を上へ向ける。X -90°）。paint(x, z) で世界の座標ごとに字を返す。
    上下の面（up/down）は絵の左右が返ることがあるので使わない"""
    D = z1 - z0
    bx = Box(name, bone, [x0, y, z0], [x1, y + D, z0], 'cl', rim=False, rot=[-90 + tilt[0], 0, tilt[1]], pivot=[px, y, z0])
    w, h = int(round((x1 - x0) * PPU)), int(round(D * PPU))
    art = []
    for r in range(h):
        z = z1 - (r + 0.5) / PPU          # 北の面の上の行 = +Z の端
        art.append(''.join(paint(x0 + (c + 0.5) / PPU, z, c, r) for c in range(w)))
    A(bx, 'north', art, 'zZ')
    A(bx, 'south', [ln[::-1] for ln in art], 'zZ')
    return bx


# ---- 翼（左 = -X の骨 wing_l。右は鏡） ----
DIH, DIH_SIGN = 12.0, 1   # 上反角と、膜の Z の回しの向き（下見で確かめる）
STAGE = 0                 # 姿の段（0 = 絵 rift_wing、1 = _s1、2 = _s2。MoonMobRenderers が段で絵を替える）
TAIL_TILT = -12           # 尾の扇の先を下げる
LEAD = [(-3.0, -1.6), (-11.0, -3.6), (-18.0, -2.2), (-24.0, 3.4)]
TRAIL = [(-3.0, 6.6), (-9.0, 7.8), (-15.0, 6.4), (-21.0, 4.6), (-24.0, 3.4)]
NOTCH = (-9.0, -14.0, -19.0)


def wing_paint(x, z, c, r):
    lf, tr = interp(LEAD, x), interp(TRAIL, x)
    if lf is None or tr is None:
        return '.'
    for xn in NOTCH:                      # 後ろの縁を三つに裂く
        d = abs(x - xn)
        if d < 1.6:
            tr -= 3.0 * (1 - d / 1.6)
    if not (lf <= z <= tr):
        return '.'
    depth = (z - lf) / max(0.1, tr - lf)
    if tr - z < 1.4:                      # 後ろの縁は点々に薄れる
        return 'n' if (c + r) % 2 == 0 else '.'
    if (c * 7 + r * 13) % (41, 23, 13)[STAGE] == 0 and depth > 0.2:   # 段が進むほど星の割れ目が増え、三段目は光る
        return ('S' if (c + r) % 3 == 0 else 's') if STAGE < 2 else ('Z' if (c + r) % 3 == 0 else 'z')
    if depth < 0.18:
        return 'p'
    if depth < 0.4:
        return 'N'
    return 'n' if depth < 0.75 else 'm'


def tail_paint(x, z, c, r):
    half = 1.6 + (z - 6.0) * 0.42        # 後ろへ開く扇
    if abs(x) > half or z < 6.0:
        return '.'
    if z > 15.0 and abs(abs(x) - half * 0.5) < 0.7:
        return '.'                        # 先を三つに裂く
    if z > 13.0:
        return 'n' if (c + r) % 2 == 0 else '.'
    if abs(x) > half - 0.8:
        return 'p'
    return 'N' if abs(x) < 0.6 else 'n'


CREST = ['......pPS', '....pNNp.', '..pNNnp..', 'pNNnnp...', 'Nnnp.....', 'np.......']


def rift():
    b = []
    # 胴: 細い影の胴と胸、背の稜
    b.append(Box('torso', 'body', [-3.0, 19.8, -5.6], [3.0, 24.8, 0.8], 'sh'))
    b.append(Box('hip', 'body', [-2.2, 20.4, 0.2], [2.2, 24.0, 4.4], 'sh'))
    b.append(Box('chest', 'body', [-2.4, 18.8, -5.2], [2.4, 20.2, 0.8], 'sh'))
    b.append(Box('ridge', 'body', [-1.2, 24.4, -4.8], [1.2, 25.4, 2.6], 'sh'))
    # 脚と銀の鉤爪（左。右は鏡）
    b.append(seg('leg_l', 'body', (-1.6, 20.2, -1.0), (-2.2, 16.6, 0.6), 1.2, 1.2, 'sh'))
    for i, dz in enumerate((-1.4, 0.0)):
        b.append(seg(f'claw{i}_l', 'body', (-2.2 - 0.5 * i, 16.8, 0.6), (-2.4 - 0.6 * i, 15.0, 0.6 + dz - 0.6), 0.6, 0.6, 'sv'))
    b.append(seg('claw2_l', 'body', (-2.2, 16.8, 0.6), (-2.2, 15.4, 2.2), 0.6, 0.6, 'sv'))
    # 頭: 影の頭と、後ろへ流れる冠羽（両脇）
    b.append(Box('skull', 'head', [-2.8, 20.6, -9.6], [2.8, 25.4, -3.8], 'sh'))
    b.append(Box('jaw', 'head', [-2.0, 19.8, -9.2], [2.0, 20.8, -5.0], 'sh'))
    cr = Box('crest_l', 'head', [-2.2, 23.6, -7.0], [-2.2, 27.6, 1.0], 'cl', rim=False, rot=[0, -14, 0], pivot=[-2.2, 24.0, -6.0])
    b.append(both(cr, [ln[::-1] for ln in CREST]))
    b.append(mirror(cr, 'crest_r'))
    # 仮面: 左（-X）の欠けた銀の輪。真ん中に星の目（光る）
    face = Box('mask_face', 'head', [-2.6, 20.8, -10.0], [2.6, 25.2, -9.4], 'sh')
    STAR = ['..........', '....Z.....', '....Z.....', '...zZz....', 'ZZZZZZZZZ.', '...zZz....', '....Z.....', '....Z.....', '..........']
    A(face, 'north', fit(STAR, 10, 9), 'zZ')
    b.append(face)
    # 輪（八角）: 上下・左右の棒と斜めの 4 隅。左下の隅と左の棒の下半分が欠け、欠片が 1 つ浮く
    b.append(Box('ring_top', 'head', [-1.5, 25.0, -10.4], [1.5, 25.9, -9.4], 'sv'))
    b.append(Box('ring_bot', 'head', [-0.6, 20.1, -10.4], [1.5, 21.0, -9.4], 'sv'))
    b.append(Box('ring_r', 'head', [2.5, 21.9, -10.4], [3.4, 24.1, -9.4], 'sv'))
    b.append(Box('ring_l', 'head', [-3.4, 23.2, -10.4], [-2.5, 24.1, -9.4], 'sv'))
    for nm, cx, cy, ang in (('ring_tr', 2.25, 24.8, 45), ('ring_br', 2.25, 21.2, -45), ('ring_tl', -2.25, 24.8, -45)):
        b.append(Box(nm, 'head', [cx - 1.2, cy - 0.45, -10.4], [cx + 1.2, cy + 0.45, -9.4], 'sv', rot=[0, 0, ang], pivot=[cx, cy, -9.9]))
    b.append(Box('ring_chip', 'head', [-3.6, 20.0, -11.0], [-2.6, 20.9, -10.2], 'sv', rot=[0, 0, 30], pivot=[-3.1, 20.4, -10.6]))
    # 翼（左）: 銀の骨 3 節 + 三日月の膜。付け根（x -3）を軸に先を DIH° 上げる（前から見て浅い V）。
    # 骨の断面は正方形なので seg の転がりは見た目に出ない
    def up(pt):
        d = math.radians(DIH)
        r = -(pt[0] + 3.0)
        return (-3.0 - r * math.cos(d), 23.4 + r * math.sin(d), pt[2])
    for i, (a, c) in enumerate(zip(LEAD, LEAD[1:])):
        b.append(seg(f'bone{i}_l', 'wing_l', up((a[0] + (0.6 if i == 0 else 0.4), 23.4, a[1] + 0.3)), up((c[0] - 0.3, 23.4, c[1] + 0.3)),
                     1.0 - 0.15 * i, 1.0 - 0.15 * i, 'sv'))
    b.append(flat_plate('mem_l', 'wing_l', -24.4, -2.6, -4.0, 9.0, 23.4, wing_paint, (0, DIH_SIGN * DIH), -3.0))
    # 尾: 付け根の角材と、薄れる扇の板
    b.append(Box('tail_root', 'tail', [-1.8, 20.6, 3.0], [1.8, 23.4, 7.4], 'sh', rot=[-6, 0, 0], pivot=[0, 22.0, 3.0]))
    b.append(flat_plate('tail_fan', 'tail', -8.0, 8.0, 5.6, 18.6, 21.8, tail_paint, (TAIL_TILT, 0)))
    by = {x.name: x for x in b}
    for nm in ('leg_l', 'claw0_l', 'claw1_l', 'claw2_l', 'bone0_l', 'bone1_l', 'bone2_l', 'mem_l'):
        bone = 'wing_r' if by[nm].bone == 'wing_l' else by[nm].bone
        b.append(mirror(by[nm], nm[:-2] + '_r', bone))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for st, suf in ((1, '_s1'), (2, '_s2'), (0, '')):
        STAGE = st
        geo = out / ('rift_wing_F.geo.json' if st == 0 else f'stage{st}.geo.json')
        png = out / ('rift_wing_F.png' if st == 0 else f'rift_wing{suf}.png')
        r = build(rift(), MATS, BONES, geo, png, PPU, 'geometry.rift_wing_lowpoly', glow_png=out / f'rift_wing{suf}_glow.png')
        if st:
            geo.unlink()
    print(r)
