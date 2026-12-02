# -*- coding: utf-8 -*-
"""箱の geo と絵を、ゲームも Blockbench も使わずに 5 方向から描く（下見用。12/02）。
  python -I tools/models/mob/geo_preview.py <geo.json> <絵.png> <出力.png> [--title 題] [--scale 8]
向き: 前・前斜め・横・背・背斜め（少し上から）。Blockbench と同じ座標の直し（x を反転、回転は -x,-y,z、ZYX の順）で置く。
面の明るさはゲームに近く上 1.0・前後 0.8・横 0.6・下 0.5。透明の画素は描かない。最後の確認は必ずゲーム内の絵で行う。
"""
import argparse
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FONT = 'C:/Windows/Fonts/meiryo.ttc'


def mat_mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def euler_zyx(r):
    x, y, z = (math.radians(v) for v in r)
    rx = [[1, 0, 0], [0, math.cos(x), -math.sin(x)], [0, math.sin(x), math.cos(x)]]
    ry = [[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]]
    rz = [[math.cos(z), -math.sin(z), 0], [math.sin(z), math.cos(z), 0], [0, 0, 1]]
    return mat_mul(rz, mat_mul(ry, rx))


def apply(m, p):
    return [sum(m[i][k] * p[k] for k in range(3)) for i in range(3)]


def rot_about(p, r, pivot):
    if not r or not any(r):
        return p
    q = apply(euler_zyx(r), [p[i] - pivot[i] for i in range(3)])
    return [q[i] + pivot[i] for i in range(3)]


def bb_rot(r):
    return [-r[0], -r[1], r[2]] if r else None


def bb_piv(p):
    return [-p[0], p[1], p[2]] if p else [0, 0, 0]


LIGHT = {'up': 1.0, 'down': 0.5, 'north': 0.8, 'south': 0.8, 'east': 0.6, 'west': 0.6}


def faces_of(c):
    o, s = c['origin'], c['size']
    x1 = -(o[0] + s[0]); y1, z1 = o[1], o[2]
    dx, dy, dz = s
    x2, y2, z2 = x1 + dx, y1 + dy, z1 + dz
    return {
        'north': ((x2, y2, z1), (-dx, 0, 0), (0, -dy, 0)),
        'south': ((x1, y2, z2), (dx, 0, 0), (0, -dy, 0)),
        'east': ((x2, y2, z2), (0, 0, -dz), (0, -dy, 0)),
        'west': ((x1, y2, z1), (0, 0, dz), (0, -dy, 0)),
        'up': ((x1, y2, z1), (dx, 0, 0), (0, 0, dz)),
        'down': ((x1, y1, z2), (dx, 0, 0), (0, 0, -dz)),
    }


def collect(geo, tex):
    g = json.load(open(geo, encoding='utf-8'))['minecraft:geometry'][0]
    bones = {b['name']: b for b in g['bones']}
    img = Image.open(tex).convert('RGBA')
    desc = g.get('description', {})
    tw, th = desc.get('texture_width', img.width), desc.get('texture_height', img.height)
    sx, sy = img.width / tw, img.height / th
    px = img.load()

    def to_world(p, bone):
        b = bone
        while b is not None:
            p = rot_about(p, bb_rot(b.get('rotation')), bb_piv(b.get('pivot')))
            b = bones.get(b.get('parent'))
        return p

    quads = []
    for b in g['bones']:
        for c in b.get('cubes', []):
            cr, cp = bb_rot(c.get('rotation')), bb_piv(c.get('pivot'))
            for fname, (p0, U, V) in faces_of(c).items():
                f = c.get('uv', {}).get(fname) if isinstance(c.get('uv'), dict) else None
                if not f:
                    continue
                (u, v), (w, h) = f['uv'], f['uv_size']
                if w < 0:
                    u, w = u + w, -w
                if h < 0:
                    v, h = v + h, -h
                nw, nh = int(round(w * sx)), int(round(h * sy))
                if nw <= 0 or nh <= 0:
                    continue
                u0, v0 = int(round(u * sx)), int(round(v * sy))
                for j in range(nh):
                    for i in range(nw):
                        if not (0 <= u0 + i < img.width and 0 <= v0 + j < img.height):
                            continue
                        col = px[u0 + i, v0 + j]
                        if col[3] < 8:
                            continue
                        pts = []
                        for a, bb in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                            p = [p0[k] + U[k] * a / nw + V[k] * bb / nh for k in range(3)]
                            p = rot_about(p, cr, cp)
                            pts.append(to_world(p, b))
                        quads.append((pts, col, LIGHT[fname]))
    return quads


def view(quads, yaw, pitch, scale):
    my = euler_zyx([0, yaw, 0])
    mp = euler_zyx([-pitch, 0, 0])
    m = mat_mul(mp, my)
    out = []
    for pts, col, li in quads:
        q = [apply(m, p) for p in pts]
        e1 = [q[1][k] - q[0][k] for k in range(3)]
        e2 = [q[3][k] - q[0][k] for k in range(3)]
        nz = e1[0] * e2[1] - e1[1] * e2[0]
        if abs(nz) < 1e-9:
            continue
        depth = sum(p[2] for p in q) / 4
        out.append(([(-p[0] * scale, -p[1] * scale) for p in q], col, li, depth, nz))
    if not out:
        return Image.new('RGBA', (64, 64), (0, 0, 0, 0))
    xs = [x for o in out for x, _ in o[0]]
    ys = [y for o in out for _, y in o[0]]
    W, H = int(max(xs) - min(xs)) + 8, int(max(ys) - min(ys)) + 8
    ox, oy = -min(xs) + 4, -min(ys) + 4
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for poly, col, li, depth, nz in sorted(out, key=lambda o: -o[3]):
        # 裏を向いた面は描かない（厚さ 0 の板は両面あるので見える方だけ残る）
        if nz < 0:
            continue
        c = tuple(int(col[k] * li) for k in range(3)) + (255,)
        d.polygon([(x + ox, y + oy) for x, y in poly], fill=c, outline=c)
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('geo'); ap.add_argument('tex'); ap.add_argument('out')
    ap.add_argument('--title', default=''); ap.add_argument('--scale', type=float, default=8)
    a = ap.parse_args()
    quads = collect(a.geo, a.tex)
    views = [('前', 0, 15), ('前斜め', 35, 20), ('横', 270, 10), ('背', 180, 15), ('背斜め', 215, 20)]
    ims = [(n, view(quads, y, p, a.scale)) for n, y, p in views]
    H = max(im.height for _, im in ims) + 40
    W = sum(im.width for _, im in ims) + 20 * (len(ims) + 1)
    sheet = Image.new('RGBA', (W, H + 30), (58, 62, 70, 255))
    d = ImageDraw.Draw(sheet)
    try:
        f = ImageFont.truetype(FONT, 16)
    except OSError:
        f = ImageFont.load_default()
    d.text((10, 4), a.title or Path(a.geo).stem, fill=(235, 235, 235), font=f)
    x = 20
    for n, im in ims:
        sheet.alpha_composite(im, (x, 30 + H - 40 - im.height + 10))
        d.text((x, H + 6), n, fill=(200, 200, 200), font=f)
        x += im.width + 20
    sheet.save(a.out)


if __name__ == '__main__':
    main()
