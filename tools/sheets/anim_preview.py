# -*- coding: utf-8 -*-
"""敵・心臓の動きを、ゲームを立てずに一枚へ並べる (メッシュ + 骨 + 動きの JSON を直接読む。下見用。最後はゲーム内で見る)。

    python -X utf8 tools/sheets/anim_preview.py <出力.png> <模型>:<動き>[,<動き>...] ... [--size 170] [--frames 7] [--view 35]
    例: python -X utf8 tools/sheets/anim_preview.py out.png ox_smith:slam,idle rewinder:slam
    <動き>@<秒> と書くと、打つ時刻の前後だけを並べる

行 = 動き。列 = 時刻 (一度だけの動きは、いちばん大きく動く打つ瞬間とその直後を必ず入れる)。横の線は地面。
札の「下 n」は、体のいちばん低い点が地面より n/16 ブロック下にあること。"""
import os
import json
import math
import re
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/audit'))
import check_anim_loops as C  # noqa: E402

A = ROOT / 'src/main/resources/assets/skyabyss'
EASE = {'Quad': 2, 'Cubic': 3, 'Quart': 4, 'Quint': 5}


def ease(name, k):
    if not name or name == 'linear':
        return k
    if name == 'step':
        return 0.0 if k < 1 else 1.0
    kind = 'InOut' if 'InOut' in name else 'In' if 'easeIn' in name else 'Out'
    base = name.replace('ease', '').replace(kind, '', 1)

    def f(x):
        if base == 'Sine':
            return 1 - math.cos(x * math.pi / 2)
        if base == 'Expo':
            return 0 if x == 0 else 2 ** (10 * x - 10)
        if base == 'Circ':
            return 1 - math.sqrt(max(0, 1 - x * x))
        if base == 'Back':
            return 2.70158 * x ** 3 - 1.70158 * x * x
        return x ** EASE.get(base, 1)
    if kind == 'In':
        return f(k)
    if kind == 'Out':
        return 1 - f(1 - k)
    return f(2 * k) / 2 if k < 0.5 else 1 - f(2 - 2 * k) / 2


def kv(v, t, side='post'):
    e = None
    if isinstance(v, dict):
        e = v.get('easing')
        v = v.get(side, v.get('vector', v.get('post', v.get('pre'))))
        if isinstance(v, dict):
            v = v.get('vector')
    v = v if isinstance(v, list) else [v] * 3
    return [C.ev(x, t) for x in v], e


def sample(v, t, rest):
    if v is None:
        return rest
    e = C.vector(v)
    if e is not None:
        return [C.ev(x, t) for x in e]
    ks = sorted((k for k in v if k.replace('.', '').isdigit()), key=float)
    if not ks:
        return rest
    if t <= float(ks[0]):
        return kv(v[ks[0]], t)[0]
    for a, b in zip(ks, ks[1:]):
        if t <= float(b):
            p, _ = kv(v[a], t)
            q, en = kv(v[b], t, 'pre')
            k = ease(en, (t - float(a)) / max(1e-6, float(b) - float(a)))
            return [x + (y - x) * k for x, y in zip(p, q)]
    return kv(v[ks[-1]], t)[0]


def rot(r):
    x, y, z = (math.radians(q) for q in r)
    cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    X = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Y = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Z = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Z @ Y @ X


class Model:
    def __init__(self, name):
        geo = A / f'geo/entity/{name}_lowpoly.geo.json'
        geo = geo if geo.exists() else A / f'geo/entity/{name}.geo.json'
        self.bones = json.loads(geo.read_text(encoding='utf-8'))['minecraft:geometry'][0]['bones']
        self.parts = []
        for f in sorted((A / 'lowpoly').glob(f'{name}.json')) + sorted((A / 'lowpoly').glob(f'{name}__*.json')):
            d = json.loads(f.read_text(encoding='utf-8'))
            tex = A / f'textures/lowpoly/{d.get("texture", f.stem)}.png'
            tex = tex if tex.exists() else A / f'textures/lowpoly/{name}.png'
            img = np.asarray(Image.open(tex).convert('RGBA')).astype(np.float32)
            for bn, b in d['bones'].items():
                if b.get('triangles'):
                    at = np.array(b['pivot'], float) if d.get('socket') else 0.0  # 手持ちの武器は受け口からの相対の座標
                    self.parts.append((bn, (np.array(b['vertices'], float) + at) * [-1, 1, 1], np.array(b['uvs'], float), np.array(b['triangles'], int), img))
        fa = A / f'animations/entity/{name}.animation.json'
        if not fa.exists():  # 段のある敵 (心臓 _p1.._p3、王 _c0.._c2) は動きが 1 つ
            fa = A / f"animations/entity/{re.sub(r'_[pcs][0-9]$', '', name)}.animation.json"
        if not fa.exists():  # 深淵の主の _s2・_s3 は _s1 の動きを使う
            fa = A / f"animations/entity/{re.sub(r'_s[23]$', '_s1', name)}.animation.json"
        if name == 'ash_husk':  # 灰の下僕の動きを借りる
            fa = A / 'animations/entity/ash_thrall.animation.json'
        self.anims = {k.split('.')[-1]: a for k, a in json.loads(fa.read_text(encoding='utf-8'))['animations'].items()}

    def pose(self, a, t):
        M = {}
        for b in self.bones:
            ch = (a or {}).get('bones', {}).get(b['name'], {})
            r0 = b.get('rotation', [0, 0, 0])
            r = sample(ch.get('rotation'), t, [0, 0, 0])
            p = sample(ch.get('position'), t, [0, 0, 0])
            s = sample(ch.get('scale'), t, [1, 1, 1])
            pv = np.array(b.get('pivot', [0, 0, 0]), float) * [-1, 1, 1]
            m = np.eye(4)
            m[:3, :3] = rot([-(r0[0] + r[0]), -(r0[1] + r[1]), r0[2] + r[2]]) @ np.diag(s)
            m[:3, 3] = pv + np.array([-p[0], p[1], p[2]]) - m[:3, :3] @ pv
            par = M.get(b.get('parent'))
            M[b['name']] = par @ m if par is not None else m
        return M

    def world(self, a, t):
        M = self.pose(a, t)
        return [(np.c_[v, np.ones(len(v))] @ M.get(bn, np.eye(4)).T)[:, :3] for bn, v, *_ in self.parts]


def draw(m, W, size, cen, span, view):
    yaw, pit = math.radians(view), math.radians(float(os.environ.get('SHEET_PITCH', '12')))
    # ゲームの向き (前 = -Z) を正面にして、少し横・上から
    R = np.array([[1, 0, 0], [0, math.cos(pit), -math.sin(pit)], [0, math.sin(pit), math.cos(pit)]]) @ np.array(
        [[math.cos(yaw), 0, math.sin(yaw)], [0, 1, 0], [-math.sin(yaw), 0, math.cos(yaw)]]) @ np.diag([-1, 1, -1])
    img = np.full((size, size, 3), 236, np.float32)
    zb = np.full((size, size), -1e9)
    k = size / span
    gy = size / 2 - (R @ (np.array([0, 0, 0]) - cen))[1] * k
    if 0 <= gy < size:
        img[int(gy)] = (150, 170, 150)
    for (bn, _, uv, tri, tex), w in zip(m.parts, W):
        p = (w - cen) @ R.T
        s = np.c_[size / 2 + p[:, 0] * k, size / 2 - p[:, 1] * k, p[:, 2]]
        th, tw = tex.shape[:2]
        P, Q = s[tri], uv[tri]
        nrm = np.cross(w[tri[:, 1]] - w[tri[:, 0]], w[tri[:, 2]] - w[tri[:, 0]])
        nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-9
        sh = 0.62 + 0.3 * np.abs(nrm[:, 1]) + 0.12 * np.abs(nrm[:, 2])
        for (a, b, c), q, l in zip(P, Q, sh):
            x0, x1 = max(0, int(min(a[0], b[0], c[0]))), min(size - 1, int(max(a[0], b[0], c[0])) + 1)
            y0, y1 = max(0, int(min(a[1], b[1], c[1]))), min(size - 1, int(max(a[1], b[1], c[1])) + 1)
            d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if x0 > x1 or y0 > y1 or abs(d) < 1e-9:
                continue
            X, Y = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            u = ((b[1] - c[1]) * (X - c[0]) + (c[0] - b[0]) * (Y - c[1])) / d
            v = ((c[1] - a[1]) * (X - c[0]) + (a[0] - c[0]) * (Y - c[1])) / d
            o = 1 - u - v
            z = u * a[2] + v * b[2] + o * c[2]
            sub = zb[y0:y1 + 1, x0:x1 + 1]
            ok = (u >= 0) & (v >= 0) & (o >= 0) & (z > sub)
            if not ok.any():
                continue
            tx = np.clip(((u * q[0, 0] + v * q[1, 0] + o * q[2, 0])[ok] * tw).astype(int), 0, tw - 1)
            ty = np.clip(((u * q[0, 1] + v * q[1, 1] + o * q[2, 1])[ok] * th).astype(int), 0, th - 1)
            col = tex[ty, tx]
            see = col[:, 3] > 20
            yy, xx = np.nonzero(ok)
            yy, xx = yy[see] + y0, xx[see] + x0
            zb[yy, xx] = z[ok][see]
            img[yy, xx] = np.minimum(255, col[see, :3] * l)
    return Image.fromarray(img.astype(np.uint8))


def times(m, a, n):
    L = a.get('animation_length') or 2.0
    if a.get('loop') is True:
        L = min(L, 6.0)
        return [L * i / n for i in range(n)], None
    ks = sorted({round(float(k), 3) for _, _, v in C.channels(a) if C.vector(v) is None for k in v if k.replace('.', '').isdigit()})
    if len(ks) < 2:
        return [L * i / (n - 1) for i in range(n)], None
    P = [np.concatenate(m.world(a, t)) for t in ks]
    move = [float(np.percentile(np.linalg.norm(q - p, axis=1), 95)) / max(0.05, kb - ka) for p, q, ka, kb in zip(P, P[1:], ks, ks[1:])]
    i = int(np.argmax(move))
    hit = ks[i + 1]
    ts = {ks[i], hit, min(L, hit + 0.08)}
    for t in np.linspace(0, max(L, hit), 2 * n):
        if len(ts) >= n:
            break
        if min(abs(t - x) for x in ts) > L / (n + 2):
            ts.add(float(t))
    return sorted(ts), hit


def row(job):
    name, an, size, n, view = job
    m = Model(name)
    an, _, at = an.partition('@')
    a = m.anims.get(an)
    if a is None or not m.parts:
        return job, None
    ts, hit = times(m, a, n)
    if at:  # 打つ時刻 (秒) が分かっている技は、その前後を見る
        hit = float(at)
        ts = [t for t in (0, hit * .4, hit - .3, hit - .12, hit, hit + .1, hit + .25, hit + .5) if t >= 0][:n]
    rest = np.concatenate(m.world(None, 0))
    lo, hi = np.percentile(rest, 1, axis=0), np.percentile(rest, 99, axis=0)
    span = float(np.linalg.norm(hi - lo)) * 1.35
    cen = (lo + hi) / 2
    base = float(rest[:, 1].min())
    im = Image.new('RGB', (size * n + 4, size + 16), 'white')
    dr = ImageDraw.Draw(im)
    ft = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 10)
    deep = 0
    for i, t in enumerate(ts[:n]):
        W = m.world(a, t)
        low = base - float(np.concatenate(W)[:, 1].min())
        deep = max(deep, low)
        im.paste(draw(m, W, size, cen, span, view), (i * size, 16))
        dr.text((i * size + 2, 1), (f'{name} {an} ' if i == 0 else '') + f'{t:.2f}s' + ('*' if hit == t else '') + (f' 下{low:.0f}' if low > 3 else ''), fill=(200, 30, 30) if low > 3 else (0, 0, 0), font=ft)
    return job, im


def main():
    av = sys.argv[1:]
    opt = {}
    for k, d in (('--size', 170), ('--frames', 7), ('--view', 35)):
        opt[k] = int(av[av.index(k) + 1]) if k in av else d
        if k in av:
            i = av.index(k)
            del av[i:i + 2]
    jobs = []
    for s in av[1:]:
        n, _, an = s.partition(':')
        names = an.split(',') if an else list(Model(n).anims)
        jobs += [(n, x, opt['--size'], opt['--frames'], opt['--view']) for x in names]
    with Pool(3) as p:
        got = p.map(row, jobs, chunksize=1)
    ims = [im for _, im in got if im]
    for j, im in got:
        if im is None:
            print('無い', j[:2])
    out = Image.new('RGB', (max(i.width for i in ims), sum(i.height for i in ims)), 'white')
    y = 0
    for i in ims:
        out.paste(i, (0, y))
        y += i.height
    out.save(av[0])
    print(av[0], out.size)


if __name__ == '__main__':
    main()
