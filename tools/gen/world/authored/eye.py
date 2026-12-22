# -*- coding: utf-8 -*-
"""組んだ立体を、ゲームを起動せずに人の目から見た絵にする (光線を 1 マスずつ進める。1 枚 数秒)。scenes.py --look が使う"""
from __future__ import annotations

import math

import numpy as np
from PIL import Image

import render

TINT = {"leaves": (0.45, 0.72, 0.30), "grass": (0.55, 0.78, 0.36), "vine": (0.4, 0.65, 0.28), "fern": (0.5, 0.75, 0.35)}
FULL = {"cherry_leaves", "azalea_leaves", "flowering_azalea_leaves"}


def colors(d):
    c = render._colors(d).astype(np.float32).copy()
    for i, n in enumerate(d.names):
        s = n.split(":")[1]
        if s in FULL or "block" in s and "grass_block" not in s:
            continue
        for k, t in TINT.items():
            if k in s and n.startswith("minecraft:") and np.ptp(c[i]) < 12:
                c[i] = c[i] * np.array(t) * 1.15
        if s in ("lantern", "sea_lantern", "glowstone", "campfire", "shroomlight"):
            c[i] = (255, 225, 150)
        if s == "magma_block":
            c[i] = (210, 90, 30)
    return c


def view(d, eye, at, w=640, h=400, fov=70, far=170):
    """eye・at は立体の番号の座標 (x, y, z)"""
    solid = ~d.air
    pal = colors(d)
    small = np.array([any(k in n for k in ("short_grass", "tall_grass", "fern", "chain", "flower", "poppy", "daisy", "lantern", "rod", "fence", "bars", "torch", "rail", "sapling")) and "sea_" not in n for n in d.names])[d.ids]
    tree = np.array([any(k in n for k in ("leaves", "_log")) and "stripped" not in n for n in d.names])[d.ids]
    lit = np.array([any(k in n for k in ("lantern", "glowstone", "magma", "lava", "campfire", "shroomlight")) for n in d.names])
    e, a = np.array(eye, float), np.array(at, float)
    f = a - e
    f /= np.linalg.norm(f)
    r = np.cross(f, (0, 1, 0))
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    t = math.tan(math.radians(fov) / 2)
    X, Y = np.meshgrid((np.arange(w) + 0.5) / w * 2 - 1, 1 - (np.arange(h) + 0.5) / h * 2)
    D = (f + X[..., None] * t * r + Y[..., None] * t * h / w * u).reshape(-1, 3)
    D /= np.linalg.norm(D, axis=1, keepdims=True)
    D[D == 0] = 1e-9
    n = len(D)
    sy, sz, sx = d.ids.shape
    size = np.array([sx, sy, sz])
    step = np.sign(D).astype(int)
    inv = 1 / np.abs(D)
    p = np.floor(e).astype(int) + np.zeros((n, 1), int)
    tm = np.where(step > 0, np.floor(e) + 1 - e, e - np.floor(e)) * inv
    out = np.zeros((n, 3), np.float32)
    sky = np.clip(D[:, 1:2], 0, 1)
    out[:] = np.array([188, 214, 240]) * (1 - sky) + np.array([110, 160, 225]) * sky
    live = np.arange(n)
    sun = np.array([0.45, 0.8, 0.4])
    sun /= np.linalg.norm(sun)
    for _ in range(far * 2):
        ax = np.argmin(tm[live], 1)
        dist = tm[live, ax]
        p[live, ax] += step[live, ax]
        tm[live, ax] += inv[live, ax]
        q = p[live]
        ok = ((q >= 0) & (q < size)).all(1)
        hit = np.zeros(len(live), bool)
        hit[ok] = solid[q[ok, 1], q[ok, 2], q[ok, 0]]
        if hit.any():
            # 細い物は真ん中を通った光線だけ当たる
            hi = np.nonzero(hit)[0]
            sm = small[q[hi, 1], q[hi, 2], q[hi, 0]]
            pos = e + D[live[hi]] * dist[hi, None]
            near = np.abs(pos + D[live[hi]] * 0.5 - (q[hi] + 0.5))
            hit[hi[sm & (np.maximum(near[:, 0], near[:, 2]) > 0.24)]] = False
            hit[hi[tree[q[hi, 1], q[hi, 2], q[hi, 0]] & (dist[hi] < 26)]] = False  # 手前の木は抜く (見たい物が隠れるため)
        hi = np.nonzero(hit)[0]
        if len(hi):
            l = live[hi]
            c = q[hi]
            b = d.ids[c[:, 1], c[:, 2], c[:, 0]]
            col = pal[b].copy()
            side = ax[hi]
            sh = np.where(side == 1, np.where(step[l, 1] < 0, 1.0, 0.5), np.where(side == 0, 0.62, 0.8))
            g = np.array([((x * 73856093) ^ (y * 19349663) ^ (z * 83492791)) & 255 for x, y, z in c.tolist()]) / 255 * 0.14 + 0.93
            # 日かげ: 太陽の方へ進んでふさがれていれば暗い
            s = c + 0.5
            s[np.arange(len(s)), side] -= step[l, side] * 0.6
            shade = np.zeros(len(c), bool)
            for k in np.arange(0.8, 40, 0.9):
                m = np.floor(s + sun * k).astype(int)
                o = ((m >= 0) & (m < size)).all(1)
                shade[o] |= solid[m[o, 1], m[o, 2], m[o, 0]] & ~small[m[o, 1], m[o, 2], m[o, 0]]
            sh = sh * np.where(shade, 0.62, 1.05)
            sh = np.where(lit[b], 1.0, sh)
            fog = np.clip((dist[hi] - 40) / 200, 0, 0.6)[:, None]
            out[l] = col * (sh * g)[:, None] * (1 - fog) + np.array([188, 214, 240]) * fog
        alive = ~hit & (dist < far)
        live = live[alive]
        if not len(live):
            break
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8).reshape(h, w, 3))
