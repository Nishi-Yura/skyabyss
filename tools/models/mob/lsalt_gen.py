# -*- coding: utf-8 -*-
"""白殻の主 lord_salt のメッシュの出発点（12/04、docs/STYLE.md。道具は lordmesh.py）。

  python -I tools/models/mob/lsalt_gen.py sil [<出力.png>]        # シルエット 3 案（殻の作りが違う 3 つ）
  python -I tools/models/mob/lsalt_gen.py bb <案> <出力.bbmodel>
モチーフ（15_high_poly 9.7「巻貝の巨殻（渦の管の殻）」・36「白い貝守」）: 白い塩の巻貝を背負う大きな蝸牛。
殻が閉じると首を引っこめる（closed）。人の顔にしない: 頭は蝸牛の頭（2 本の眼の柄・口の触角・下の口）。
殻の渦の継ぎ目（縫合線）が光る。塩は立方体の岩塩の結晶（塩の王の六角の晶とは別）。
骨の名前と支点は今の geo と同じ（前 = -Z）。
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
SKEL = json.loads((ROOT / 'tools/sources/lord_salt_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (-2, 28, 0)
PICK_V = 'B'


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def box(name, bone, mat, c, s, rot=None):
    """岩塩の立方体（s は半分の辺、数か 3 つ）。"""
    s = np.array([s] * 3, float) if np.isscalar(s) else np.asarray(s, float)
    V = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float) * s
    if rot is not None:
        V = V @ np.asarray(rot).T
    V = V + np.asarray(c, float)
    F = [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]
    return K.Part(name, bone, mat, V, F).orient()


# ---------------------------------------------------------------- 殻
SHELLS = {
    # 渦の軸 w・中心 c・巻きの半径 R0・管の半径 r0・縮み k・尖りの高さ H・巻き数
    'A': dict(w=(0, 0.82, 0.57), c=(0, 15.5, 9.0), u=(0, -0.2, -1), R0=6.5, r0=9.6, k=0.075, H=52.0, turns=4.6),
    'B': dict(w=(0.62, 0.05, 0.78), c=(-3.0, 31.0, 8.5), u=(0, -1, 0), R0=13.0, r0=8.6, k=0.17, H=-15.0, turns=3.4),
    'C': dict(w=(0, 1, 0.3), c=(0, 15.0, 8.0), u=(0, 0, -1), R0=12.5, r0=8.6, k=0.14, H=19.0, turns=3.2),
}


def shell_axis(v):
    """殻の芯の線（殻頂 → 口）と半径。絵（縫合線・帯）もこれを使う。"""
    s = SHELLS[v]
    w = K._unit(s['w'])
    u = np.asarray(s['u'], float)
    u = K._unit(u - w * np.dot(u, w))
    vv = np.cross(w, u)
    c = P(*s['c'])
    A = s['turns'] * 2 * math.pi
    n = int(s['turns'] * 18)
    pts, rad = [], []
    for i in range(n + 1):
        a = A * (1 - i / n)  # 殻頂から
        e = math.exp(-s['k'] * a)
        R = s['R0'] * e
        pts.append(c + R * (math.cos(a) * u + math.sin(a) * vv) + s['H'] * (1 - e) * w)
        rad.append(max(s['r0'] * e, 0.35))
    # 口: 足の上の前寄りへ下りて開く（体の出口）
    p0 = pts[-1]
    mouth = P(0, 10.0, -2.5)
    for t, rr in ((0.45, 1.04), (1.0, 1.12)):
        pts.append(p0 + (mouth - p0) * t)
        rad.append(s['r0'] * rr)
    return np.array(pts), np.array(rad)


def shell(k):
    v = k['v']
    pts, rad = shell_axis(v)
    rr = [r * (1.09 if (i % 3 == 0 and i < len(rad) - 3) else 1.0) for i, r in enumerate(rad)]  # 成長の筋（管の節）
    sp = K.tube('shell', 'shell', 'sh', pts, rr, 10, tip0=True, up=SHELLS[v]['w'])
    # 口は内へ凹む漏斗（暗い奥）
    T = K._unit(pts[-1] - pts[-2])
    sp.V[-1] = pts[-1] - T * rad[-1] * 1.1
    out = [sp]
    # 口の縁: 外へ反る唇
    T, N, B = K.frames(pts[-3:], SHELLS[v]['w'])
    ring = [pts[-1] + (N[-1] * math.cos(a) + B[-1] * math.sin(a)) * rad[-1] * 0.98 for a in np.linspace(0, 2 * math.pi, 15)]
    ring.append(ring[1])
    out.append(K.tube('lip', 'shell', 'lp', ring, 1.15, 5, up=T[-1]))
    # 岩塩の結晶: 外の巻きの外周に房 3 つ（上の房が最大、大小の階層、半分は殻に沈む）
    rng = np.random.RandomState(7)
    T2, N2, B2 = K.frames(pts, SHELLS[v]['w'])
    w = K._unit(SHELLS[v]['w'])
    c0 = P(*SHELLS[v]['c'])
    outer = range(len(pts) - 21, len(pts) - 3)  # 外の巻き
    top = max(outer, key=lambda i: pts[i][1] + rad[i])
    back = max(outer, key=lambda i: pts[i][2] - 0.3 * pts[i][1])
    side_i = min(outer, key=lambda i: pts[i][0] * 1.0 - 0.2 * pts[i][1])
    CL = [(top, 2.0, 7), (back, 1.35, 6), (side_i, 0.95, 5)]  # 位置・大きさ・数
    SZ = [3.0, 2.2, 1.7, 1.3, 1.0, 0.8, 0.6]
    OFF = [(0, 0), (1.0, 0.8), (-0.9, 0.9), (1.7, -0.5), (-1.6, -0.7), (0.3, 1.8), (-0.4, -1.7)]
    for ci, (i, scl, cnt) in enumerate(CL):
        r = pts[i] - c0
        o = K._unit(r - w * np.dot(r, w))  # 外周の向き
        side = np.cross(T2[i], o)
        for j in range(cnt):
            sz = SZ[j] * scl * (rad[i] / 8.0) ** 0.3
            ox, oy = OFF[j]
            c = pts[i] + o * (rad[i] * 0.9 + sz * 0.35) + T2[i] * ox * 2.2 * scl + side * oy * 1.8 * scl
            out.append(box('salt%d%d' % (ci, j), 'shell', 'ha', c, sz,
                           K.rot_m(rng.uniform(-35, 35), rng.uniform(0, 90), rng.uniform(-35, 35))))
    if v == 'C':  # 骨貝の棘: 体層から外へ反る長い棘、先に岩塩
        for j, a in enumerate(np.linspace(0.3, 1.0, 6)):
            i = int(a * (len(pts) - 4))
            out_dir = K._unit(np.cross(T2[i], SHELLS[v]['w']) * -1 + P(0, 0.55, 0))
            b = pts[i] + out_dir * rad[i] * 0.7
            L = 7.0 + 6.0 * a
            out.append(K.tube('spine%d' % j, 'shell', 'sh', [b, b + out_dir * L * 0.55 + P(0, 1.2, 0), b + out_dir * L + P(0, 3.4, 0)], [1.5, 0.9, 0.0], 5, tip1=True))
    return out


# ---------------------------------------------------------------- 足と首
def foot_ring(z, w, h, sk, y0=0.0):
    pts = [P(w * 0.72, y0, z), P(w + sk, y0 + 0.9, z)]
    for a in np.linspace(12, 168, 9):
        r = math.radians(a)
        pts.append(P(w * math.cos(r), y0 + 1.4 + h * math.sin(r) ** 0.75, z))
    pts += [P(-w - sk, y0 + 0.9, z), P(-w * 0.72, y0, z)]
    return pts


def body(k):
    v = k['v']
    out = []
    zs = [(-22.0, 6.0, 4.6, 0.6), (-17.0, 9.0, 7.0, 1.4), (-9.0, 10.6, 8.2, 2.0), (0.0, 11.0, 8.4, 2.2), (8.0, 10.4, 7.6, 2.0), (14.5, 8.4, 6.0, 1.6)]
    rings = [foot_ring(z, w, h, sk) for z, w, h, sk in zs]
    out.append(K.loft('foot', 'body', 'fl', rings, tip0=P(0, 2.4, -24.0)))
    tz = [(13.5, 8.6, 6.0, 1.6), (20.0, 6.6, 4.4, 1.2), (26.0, 4.2, 2.8, 0.8), (31.0, 1.8, 1.4, 0.3)]
    out.append(K.loft('tailf', 'tail', 'fl', [foot_ring(z, w, h, sk) for z, w, h, sk in tz], tip1=P(0, 0.8, 34.5)))
    # 尾の背の竜骨（低い鰭）
    out.append(K.tube('keel', 'tail', 'fl', [P(0, 7.0, 14.0), P(0, 5.6, 22.0), P(0, 3.4, 29.0)], [1.0, 0.8, 0.3], 4, flat=0.4, phase=math.pi / 2, up=(0, 0, 1), tip1=True))
    # 首（殻の口から前へ立ち上がる）
    nk = [P(0, 7.0, -8.0), P(0, 12.0, -14.0), P(0, 19.0, -19.5), P(0, 25.5, -23.0), P(0, 28.5, -24.2)]
    out.append(K.tube('neckb', 'neck', 'fl', nk, [6.6, 6.2, 5.6, 5.0, 4.6], 10, flat=0.9))
    # 外套の襟（殻の口と首の継ぎ目を隠す厚い襞）
    _, rad = shell_axis(v)
    out.append(K.blob('mantle', 'shell', 'mn', P(0, 10.5, -3.6), [rad[-1] * 0.95, 3.4, rad[-1] * 0.8], 10, 4,
                      fn=lambda p, d: p + P(0, 0.9, 0) * math.sin(d[0] * 5.0 + d[2] * 3.0)))
    # 首の背の疣（塩の粒が固まった）
    for j, t in enumerate(np.linspace(0.2, 0.9, 6)):
        q = nk[1] * (1 - t) + nk[3] * t
        r = 6.2 * (1 - t) + 5.0 * t
        out.append(K.blob('tub%d' % j, 'neck', 'cr', q + P(0.8 * (-1) ** j, 0.4, r * 0.82), [1.3 - 0.1 * j, 1.0, 1.1], 6, 3))
    # 足の縁のひだ
    for s in (-1, 1):
        for j, z in enumerate(np.linspace(-17.0, 12.0, 8)):
            w = 9.6 + 1.4 * math.cos((z + 2.0) / 14.0)
            out.append(K.blob('fr%d%d' % (s > 0, j), 'body', 'cr', P(s * w, 1.5 + 0.3 * (j % 2), z), [1.5, 0.9 + 0.3 * (j % 2), 1.9], 6, 3))
    return out


def head(k):
    h = PIV['head']
    out = []
    c = h + P(0, 1.6, -1.6)
    out.append(K.blob('hcap', 'head', 'fl', c, [7.4, 5.0, 7.8], 10, 5,
                      fn=lambda p, d: p + P(0, -1.6, -1.0) * max(0, -d[2]) ** 2))  # 頭は前へ垂れる
    out.append(K.blob('snout', 'head', 'fl', c + P(0, -2.6, -6.6), [6.0, 3.2, 3.4], 8, 4))
    out.append(K.blob('mouth', 'head', 'sk', c + P(0, -5.0, -7.4), [3.4, 0.8, 1.7], 8, 3))  # 下の口（横の裂け目）
    for s in (-1, 1):
        out.append(K.blob('lipf%d' % (s > 0), 'head', 'mn', c + P(s * 2.7, -4.6, -8.4), [1.9, 1.1, 1.3], 6, 3))
        # 口の触角（短く下へ）
        b = c + P(s * 4.2, -3.4, -8.2)
        out.append(K.tube('oral%d' % (s > 0), 'head', 'fl', [b, b + P(s * 1.6, -1.6, -2.4), b + P(s * 2.6, -3.4, -3.0)], [1.0, 0.75, 0.0], 6, tip1=True))
    for j, (y, r) in enumerate(((-5.6, 5.2), (-9.6, 5.8))):  # 首の皺
        out.append(K.blob('wr%d' % j, 'neck', 'mn', h + P(0, y + 0.8, 1.4 + 1.6 * j), [r, 0.6, r * 0.95], 10, 3))
    # 頭の上の岩塩（小さく）
    for j, (o, s_) in enumerate((((0.6, 3.8, 0.8), 1.0), ((-1.4, 3.4, 2.0), 0.7), ((1.8, 3.2, 2.4), 0.55))):
        out.append(box('hsalt%d' % j, 'head', 'ha', c + P(*o), s_, K.rot_m(18 * j, 30 + 25 * j, -12 * j)))
    # 眼の柄: 左は長く外へ曲がる、右は短く前へ
    for s, bone, tip, mid in ((-1, 'stalk_l', P(-8.0, 46.5, -26.0), P(-4.6, 39.0, -27.6)),
                              (1, 'stalk_r', P(5.2, 42.0, -30.5), P(3.8, 37.0, -28.2))):
        b = PIV[bone] + P(0, -1.2, 0.4)
        out.append(K.tube(bone + '_t', bone, 'fl', [b, mid, tip], [1.5, 1.15, 0.95], 6))
        for j, t in enumerate((0.35, 0.62)):
            q = b + (mid - b) * (t * 2) if t < 0.5 else mid + (tip - mid) * ((t - 0.5) * 2)
            out.append(K.blob('%s_r%d' % (bone, j), bone, 'mn', q, [1.45 - 0.2 * j, 0.45, 1.45 - 0.2 * j], 6, 3))
        eb = tip + K._unit(tip - mid) * 1.0
        out.append(K.blob(bone + '_bulb', bone, 'fl', eb, [1.9, 1.7, 1.9], 8, 4))
        # 眼は横に長い光る筋ひとつ（瞳の形にしない）
        out.append(K.blob(bone + '_eye', bone, 'gl', eb + P(0, 0.1, -1.55), [1.3, 0.38, 0.5], 6, 3))
    return out


def build(v=None):
    v = v or PICK_V
    k = dict(v=v)
    return shell(k) + body(k) + head(k)


def tri_count(F):
    return sum(len(f) - 2 for p in F for f in p.F)


NAMES = {'A': 'A 塩の塔（高い尖塔の巻貝が後ろ上へ伸びる）',
         'B': 'B 白い渦の円盤（前を向く平たい渦巻き・口は足の上へ）',
         'C': 'C 棘の骨貝（低く広い巻き・外へ反る長い棘と岩塩）'}


def sil_sheet(out):
    views = [('前', 0, 0), ('横', 90, 0), ('後ろ', 180, 0)]
    W, H = 340, 400
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    res = []
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            im = K.render(F, yaw, pit, (W, H), 4.6, VIEW_C, flat=(214, 206, 190))
            pl = K.render([], 0, 0, (W, H), 4.6, VIEW_C, bg=(0, 0, 0, 0), extra=[(p, (90, 130, 200)) for p in K.player_box(-36, 0)])
            im.alpha_composite(pl)
            sheet.paste(im, (i * W, y + 30))
        res.append((v, tri_count(F)))
    sheet.save(out)
    print(out, res)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/lord_salt_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='lord_salt_' + sys.argv[2])
        print('parts', len(F), 'tris', tri_count(F))
