# -*- coding: utf-8 -*-
"""灯喰い（lamp_eater）のラフ（12/02、手順 1 の箱の設計、組 moon01）。
  python -I tools/models/mob/lamp_eater_final.py <出力フォルダ>
深淵だけの敵（doc 36 の 4「黒い口の球」）。灯りへ寄って消し、光の術の灯りも食う。前は -Z、1 単位 = 2 画素。骨は今の geo のまま（neck・head は空の骨のまま）。
形: 煤の黒い球（箱を十字に重ねて丸く）の前の下半分が大きな口（骨 jaw。下あごの殻が X +40 で下へ開く）・上下の白い牙が噛み合う・
口の上に小さな灰の目・左右に高く掲げた破れた煤の翼（骨の指と膜の板）・背と尾に垂れる煤の房（厚さ 0 の板）。
色: 煤の黒（青みの黒）/ 唇と牙は骨の白 / 翼の膜は暗い灰紫 / 光る所は口の奥の呑んだ灯（桃色の暖かい光。閉じても牙の隙から漏れる）だけ。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg  # noqa: E402
from ash_kit import draw, check  # noqa: E402
from geo_preview import rot_about, bb_rot, bb_piv  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/lamp_eater_lowpoly.geo.json'


def tr(p, rot, piv):
    """geo の点を箱と同じ回し方で回す（板の縁に骨の角材を沿わせる）"""
    q = rot_about([-p[0], p[1], p[2]], bb_rot(rot), bb_piv(piv))
    return (-q[0], q[1], q[2])


MATS = {
    'sk': {'ramp': ['#06060a', '#0b0b12', '#11111a', '#181823', '#20202d', '#2a2a39', '#353546', '#424256'], 'noise': 0.4},
    'lp': {'ramp': ['#6e6458', '#887d6e', '#a19684', '#b8ae9a', '#ccc3ae', '#ddd5c1', '#ebe5d4', '#f6f2e6'], 'noise': 0.2},
    'mb': {'ramp': ['#120f18', '#19151f', '#211b28', '#2a2232', '#332a3c', '#3d3247', '#483b53', '#54455f'], 'noise': 0.3},
    'lt': {'ramp': ['#c8583e', '#de6c4c', '#f0845e', '#ffa689', '#ffbb98', '#ffcfa6', '#ffddae', '#fff0d6'], 'noise': 0.2, 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#06060a', 'K': '#181823', 's': '#2a2a39', 'S': '#424256', 'a': '#5c5c70', 'A': '#8a8a9c',
    'w': '#f6f2e6', 'W': '#ccc3ae', 'm': '#2a2232', 'M': '#483b53', 'n': '#5e4e6c',
    'o': '#ffa689', 'O': '#ffddae', 'r': '#c8583e',
}


def fangs_up(x, y, w, h):
    """上の牙（下向きの三角を 4 画素おきに。真ん中の 2 本は長い）"""
    k = x % 4
    c = x // 4
    n = w // 4
    long_ = c in (n // 2 - 1, n // 2)
    tip = h if long_ else h * 0.65
    half = 1.5 * (1 - y / tip) if y < tip else -1
    if half < 0:
        return '.'
    if abs(k - 1.5) <= half + 0.01:
        return 'w' if k < 2 else 'W'
    return '.'


def fangs_lo(x, y, w, h):
    """下の牙（上向き。上の牙と 2 画素ずらして噛み合う）"""
    return fangs_up((x + 2) % w, h - 1 - y, w, h)


def wing_art(x, y, w, h):
    """翼の膜（up の面は列 0 が根）: 前の縁はまっすぐ、後ろの縁は指の間で破れた弧"""
    s = x / (w - 1)
    t = y / (h - 1)
    # 指 3 本の後ろの縁: 指の所で深く、間で浅い（破れ）
    import math
    fing = abs(math.sin(s * math.pi * 2.5))
    back = 0.55 + 0.45 * (1 - fing) * (1 - 0.3 * s) - 0.25 * s
    if t > back or t < 0.02:
        return '.'
    if (x * 7 + y * 3) % 23 == 0 and t > 0.3:
        return '.'   # 小さな穴
    if back - t < 0.08:
        return 'n'
    if (x + y) % 6 == 0:
        return 'M'
    return 'm'


def wisp(x, y, w, h):
    """煤の房（垂れる煙の舌）"""
    c = (w - 1) / 2
    import math
    off = math.sin(y * 0.6) * w * 0.12
    half = (w * 0.45) * (1 - y / h) ** 0.7
    d = abs(x - c - off)
    if d > half:
        return '.'
    return 'S' if d > half - 1.2 else ('s' if (x + y) % 3 else 'K')


def curl(x, y, w, h):
    """脇の煙の渦（煤の主題）: 少し明るい黒の渦巻き"""
    import math
    cx, cy = w * 0.5, h * 0.45
    dx, dy = x - cx, y - cy
    r = math.hypot(dx, dy)
    a = math.atan2(dy, dx)
    k = (r - 1.6 * (a + math.pi)) % (2 * math.pi * 1.6)
    if r < w * 0.42 and k < 1.3 and r > 1:
        return 'S'
    return '.'


def eater():
    b = []
    B = 'body'
    # 球: 十字に重ねた箱（前の下は口なので開けておく）
    xw = Box('belt', B, [-5.8, 5.0, -3.2], [5.8, 11.2, 3.4], 'sk')
    for f in ('east', 'west'):
        draw(xw, f, curl, P)
    b += [
        Box('core', B, [-5.2, 3.6, -4.0], [5.2, 12.6, 4.4], 'sk'),
        xw,
        Box('deep', B, [-4.0, 4.4, -3.6], [4.0, 11.2, 5.6], 'sk'),
        Box('tall', B, [-4.0, 2.4, -3.0], [4.0, 13.6, 3.6], 'sk'),
        Box('cap', B, [-2.8, 13.4, -2.2], [2.8, 14.4, 2.6], 'sk'),
        Box('oct_y', B, [-3.9, 4.2, -3.1], [3.9, 11.8, 4.7], 'sk', rot=[0, 45, 0], pivot=[0, 8.0, 0.8]),
        Box('oct_z', B, [-3.9, 4.2, -3.2], [3.9, 12.0, 4.0], 'sk', rot=[0, 0, 45], pivot=[0, 8.1, 0.4]),
        Box('oct_x', B, [-3.6, 4.4, -3.0], [3.6, 12.2, 4.8], 'sk', rot=[45, 0, 0], pivot=[0, 8.3, 1.0]),
        Box('face', B, [-4.6, 8.6, -5.4], [4.6, 11.6, -3.4], 'sk'),
        Box('brow', B, [-3.6, 11.4, -4.8], [3.6, 12.4, -3.4], 'sk'),
    ]
    # 上の唇（骨の白の縁）と上の牙。口の奥は呑んだ灯（閉じても牙の隙から見える）
    th = Box('throat', B, [-4.4, 5.4, -4.8], [4.4, 8.8, -2.2], 'lt')
    draw(th, 'north', lambda x, y, w, h: 'r' if y >= h - 2 or x in (0, w - 1) else ('O' if abs(x - w / 2) < w * 0.25 and 1 < y < h - 3 else 'o'), P, 'oOr')
    b += [Box('lip_up', B, [-4.9, 8.4, -5.7], [4.9, 9.2, -4.0], 'lp'), th]
    # 口の端は少し上がる（笑う口）: 唇の端の短い板
    for sx in (-1, 1):
        nm = 'l' if sx < 0 else 'r'
        b.append(Box('grin_' + nm, B, [-0.5, -0.4, -0.8], [0.5, 0.4, 0.8], 'lp', rot=[0, 0, -sx * 30], pivot=[0, 0, 0]))
        g = b[-1]
        g.frm = [sx * 5.0 - 0.6, 8.6, -5.5]
        g.to = [sx * 5.0 + 0.6, 9.4, -4.2]
        g.pivot = [sx * 5.0, 9.0, -4.8]
    fu = Box('fangs_up', B, [-4.4, 6.6, -5.5], [4.4, 8.4, -5.5], 'cl', rim=False)
    draw(fu, 'north', fangs_up, P)
    draw(fu, 'south', fangs_up, P)
    b.append(fu)
    # 目: 口の上の小さな灰の目（光らない）。背の灰の筋
    eye = Box('eye_l', B, [-3.6, 10.0, -5.7], [-1.8, 10.8, -5.2], 'sk')
    draw(eye, 'north', lambda x, y, w, h: 'A' if y == 0 else 'a', P)
    b += [eye, mirror(eye, 'eye_r')]
    # 煤の房（背と下に垂れる。左右と後ろ）
    for i, (x0, z0, ln, rz) in enumerate(((0.0, 5.6, 7.0, 0), (-3.0, 4.4, 5.0, 18))):
        wp = Box(f'wisp{i}_l' if i else 'wisp_tail', B, [x0 - 1.6, 6.0 - ln, z0], [x0 + 1.6, 6.0, z0], 'cl', rim=False,
                 rot=[28, 0, rz], pivot=[x0, 6.0, z0])
        draw(wp, 'north', lambda x, y, w, h: wisp(x, y, w, h), P)
        draw(wp, 'south', lambda x, y, w, h: wisp(x, y, w, h), P)
        b.append(wp)
        if i:
            b.append(mirror(wp, 'wisp1_r'))
    # 下あご（骨 jaw）: 球の前の下の殻・下の唇・下の牙
    J = 'jaw'
    b += [
        Box('jaw_shell', J, [-4.8, 3.0, -5.4], [4.8, 5.6, -2.4], 'sk'),
        Box('chin', J, [-3.8, 2.2, -4.8], [3.8, 3.2, -2.6], 'sk'),
        Box('lip_lo', J, [-4.9, 5.0, -5.7], [4.9, 5.8, -4.0], 'lp'),
    ]
    fl = Box('fangs_lo', J, [-4.4, 5.8, -5.4], [4.4, 7.2, -5.4], 'cl', rim=False)
    draw(fl, 'north', fangs_lo, P)
    draw(fl, 'south', fangs_lo, P)
    b.append(fl)
    # 翼（左 = -X）: 高く掲げた膜の板、前の縁の腕の骨、指の骨 2 本
    W = 'wing_l'
    WR, WP = [0, 26, 44], [-4.0, 10.0, 0.0]
    mem = Box('membrane_l', W, [-14.0, 10.0, -2.6], [-4.0, 10.0, 5.0], 'cl', rim=False, rot=WR, pivot=WP)
    draw(mem, 'up', wing_art, P)
    draw(mem, 'down', wing_art, P)
    arm0, arm1 = tr((-3.6, 10.3, -2.4), WR, WP), tr((-14.0, 10.3, -2.4), WR, WP)
    f1 = tr((-9.6, 10.2, 4.0), WR, WP)
    f2 = tr((-13.2, 10.2, 2.0), WR, WP)
    elbow = tr((-8.6, 10.3, -2.4), WR, WP)
    wing = [
        mem,
        seg('arm_l', W, arm0, arm1, 0.9, 0.9, 'sk'),
        seg('finger1_l', W, elbow, f1, 0.5, 0.5, 'sk'),
        seg('finger2_l', W, arm1, f2, 0.5, 0.5, 'sk'),
        seg('claw_l', W, arm1, tr((-15.2, 10.3, -3.4), WR, WP), 0.5, 0.5, 'lp'),
        Box('shoulder_l', W, [-6.0, 8.6, -2.4], [-4.4, 11.6, 1.6], 'sk'),
    ]
    for x in wing:
        b.append(x)
        b.append(mirror(x, x.name[:-2] + '_r', 'wing_r'))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    bx = eater()
    check(bx, MATS)
    r = build(bx, MATS, BONES, out / 'lamp_eater_F.geo.json', out / 'lamp_eater_F.png', 2,
              'geometry.lamp_eater_lowpoly', glow_png=out / 'lamp_eater_glow.png')
    print(r)
