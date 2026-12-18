# -*- coding: utf-8 -*-
"""骨の王 シルエット 3 案（STYLE.md 手順 2）。単色で前・横・背をプレイヤーと並べて描く。
  python -I tools/models/mob/kb_sil.py <出力.png>
箱は中心 (x,y,z)・大きさ (w,h,d)・回し (rx,ry,rz)。前は -Z。geo の単位（王は x1.6 で出るのでプレイヤーは 18 高）。
"""
import math
import sys

from PIL import Image, ImageDraw, ImageFont

S = 6  # 画素 / 単位


def rotm(rx, ry, rz):
    x, y, z = (math.radians(v) for v in (rx, ry, rz))
    def mm(a, b): return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    RX = [[1, 0, 0], [0, math.cos(x), -math.sin(x)], [0, math.sin(x), math.cos(x)]]
    RY = [[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]]
    RZ = [[math.cos(z), -math.sin(z), 0], [math.sin(z), math.cos(z), 0], [0, 0, 1]]
    return mm(RZ, mm(RY, RX))


def corners(b):
    cx, cy, cz, w, h, d = b[:6]
    r = rotm(*(b[6:9] if len(b) > 6 else (0, 0, 0)))
    out = []
    for sx in (-.5, .5):
        for sy in (-.5, .5):
            for sz in (-.5, .5):
                p = [sx * w, sy * h, sz * d]
                q = [sum(r[i][k] * p[k] for k in range(3)) for i in range(3)]
                out.append((cx + q[0], cy + q[1], cz + q[2]))
    return out


def hull(pts):
    pts = sorted(set(pts))
    if len(pts) < 3:
        return pts
    def cr(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def ring(n, r, y, w, h, d, tilt=0, ph=0.0, out=0):
    """周りに並べる箱（円の上、外向きに tilt 倒す）"""
    res = []
    for i in range(n):
        a = 2 * math.pi * i / n + ph
        res.append((r * math.sin(a), y, -r * math.cos(a), w, h, d, tilt * math.cos(a), -math.degrees(a), -tilt * math.sin(a)))
    return res


def robe(y0, y1, w0, w1, d0, d1, n=5):
    res = []
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        w = w0 + (w1 - w0) * (t0 + t1) / 2
        d = d0 + (d1 - d0) * (t0 + t1) / 2
        res.append((0, y0 + (y1 - y0) * (t0 + t1) / 2, 0, w, (y1 - y0) / n + .3, d))
    return res


def skull(cx, cy, cz, k=1.0, jaw=True):
    b = [(cx, cy + 4 * k, cz, 8 * k, 8 * k, 9 * k),
         (cx, cy + 1.5 * k, cz - 7 * k, 5 * k, 4 * k, 8 * k, -4, 0, 0)]
    if jaw:
        b.append((cx, cy - 1.2 * k, cz - 6 * k, 4 * k, 1.6 * k, 7 * k, 12, 0, 0))
    return b


def arm(sx, y):
    return [(sx * 10, y - 6, 0, 3, 14, 3, 0, 0, sx * -6), (sx * 11.5, y - 15, -1, 3.4, 5, 3.4)]


# ---------------- 案 A 肋の檻の王: 二枚の肋の門が胸の外で開く + 頭上に棘の輪
A_body = (robe(0, 22, 15, 9, 11, 7) + [(0, 29, 0, 12, 14, 7), (0, 36.5, 0, 22, 3, 8)]
          + skull(0, 37, -1) + [(-3.5, 51, -1, 1.6, 8, 1.6, 0, 0, 18), (3.5, 51, -1, 1.6, 8, 1.6, 0, 0, -18)]
          + arm(-1, 35) + arm(1, 35))
A_f1 = []
for s in (-1, 1):
    for i in range(5):
        A_f1.append((s * (14 + (2 - abs(i - 2)) * 1.6), 24 + i * 2.8, -2 + (i - 2) * 1.0, 2, 1.8, 12 - abs(i - 2) * 1.4, 0, s * 18, 0))
A_f2 = ring(8, 7.5, 59, 1.6, 7, 1.6, 0)
A_core = [(0, 30, -3.6, 3, 4, 1)]
# ---------------- 案 B 背骨の蛇王: 脚がなく背骨が S に立つ、背後に肋の扇 + 左右に浮く骨の手
B_body = [(0, 2, 0, 20, 4, 18)]
for i in range(9):
    zz = math.sin(i * 0.7) * 3
    B_body.append((0, 6 + i * 3.4, zz, 6.4 - i * .12, 3.0, 6.4 - i * .12, math.sin(i * .7 + 1.57) * 14, 0, 0))
B_body += [(0, 37, -1, 11, 7, 7)] + skull(0, 38, -2, 1.15) + [(0, 47, -1, 7, 2, 6, 0, 0, 0)]
B_f1 = []
for i in range(9):
    a = -75 + i * 18.75
    B_f1.append((math.sin(math.radians(a)) * 12, 38 + math.cos(math.radians(a)) * 12, 9, 1.8, 24, 1.8, 0, 0, -a))
B_f2 = []
for s in (-1, 1):
    B_f2 += [(s * 22, 26, -2, 6, 8, 4), (s * 20, 19, -2, 1.6, 7, 1.6, 0, 0, s * 12), (s * 22.5, 19, -2, 1.6, 8, 1.6),
             (s * 25, 19, -2, 1.6, 7, 1.6, 0, 0, -s * 12), (s * 22, 33, -2, 3, 5, 3)]
B_core = [(0, 38, 8, 3.6, 4.6, 1)]
# ---------------- 案 C 玉座の骸: どっしり座した大肩の本体 + 頭上に浮く巨大な頭蓋の冠 + 浮く骨の爪
C_body = (robe(0, 24, 20, 14, 16, 10) + [(0, 29, 0, 14, 10, 9), (0, 34, 0, 30, 5, 11), (0, 36.5, -1, 8, 4, 8)]
          + [(-15, 33, 0, 7, 6, 9, 0, 0, 10), (15, 33, 0, 7, 6, 9, 0, 0, -10)]
          + [(-0, 40, -2, 7, 6, 7)])
C_f1 = skull(0, 48, -1, 1.9) + [(-9, 62, -2, 2, 10, 2, 0, 0, 24), (9, 62, -2, 2, 10, 2, 0, 0, -24)]
C_f2 = []
for s in (-1, 1):
    C_f2 += [(s * 25, 32, -2, 7, 8, 7), (s * 22, 23, -4, 2, 9, 2, 0, 0, s * 10), (s * 25, 23, -4, 2, 10, 2),
             (s * 28, 23, -4, 2, 9, 2, 0, 0, -s * 10)]
C_core = [(0, 30, -5, 3, 4, 1)]

OPTS = [('A 肋の檻の王', A_body, A_f1, A_f2, A_core),
        ('B 背骨の蛇王', B_body, B_f1, B_f2, B_core),
        ('C 玉座の骸の王', C_body, C_f1, C_f2, C_core)]
PLAYER = [(0, 6, 0, 6, 12, 3), (0, 14, 0, 7, 8, 3.5), (0, 19.5, 0, 5, 5, 5), (-4.6, 11, 0, 2.5, 10, 2.5), (4.6, 11, 0, 2.5, 10, 2.5)]


def view(boxes_all, which, px, py, im):
    d = ImageDraw.Draw(im)
    for boxes, col in boxes_all:
        for b in boxes:
            pts = []
            for (x, y, z) in corners(b):
                u = {'front': x, 'side': z, 'back': -x}[which]
                pts.append((px + u * S, py - y * S))
            h = hull(pts)
            if len(h) >= 3:
                d.polygon(h, fill=col)


def main(out):
    W, H = 3 * 330, 3 * 440 + 40
    im = Image.new('RGB', (W, H), '#e9e6df')
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for r, (name, bo, f1, f2, core) in enumerate(OPTS):
        y0 = 40 + r * 440
        d.text((8, y0 - 34 + 0), name + '（黒＝本体 / 灰＝浮遊1 / 薄灰＝浮遊2 / 赤＝核。プレイヤー＝左下）', font=f, fill='#222')
        for c, v in enumerate(('front', 'side', 'back')):
            px, py = c * 330 + 175, y0 + 410
            view([(f2, '#9a9a9a'), (f1, '#5c5c5c'), (bo, '#111'), (core, '#d02a1c')], v, px, py, im)
            view([(PLAYER, '#3c6fa8')], v, c * 330 + 30, py, im)
    im.save(out)


if __name__ == '__main__':
    main(sys.argv[1])
