# -*- coding: utf-8 -*-
"""敵のメッシュの肌の道具（12/04 夜、C 組の作り直し用）。心臓の肌の「面の中の濃淡・縁の線・付け根の陰」を三角のメッシュで出す。

基本の部品だけを持つ（どこに割れ目・縫い目・斑を置くかは体ごとの *_paint.py で手で決める）:
  sk = Skin(parts)            # lordmesh.make が絵のモジュールの prepare(P) から呼ぶ
  lv = sk.level(p, X, fi, steps, bias)   # 滑らかな法線 + 上下の明るさ + 付け根の陰 → 段（float）
  sk.ao(p, X)                 # 別の部品の面までの近さ 0..1（付け根・脇の下の陰）
  rim(d)                      # 鋭い辺から 0.5 単位の内側（縁の線）
  dist_poly(X, pts)           # 折れ線までの距離（割れ目・縫い目・筋）
  tri_uv(X, n)                # 面の向きでえらぶ 2 軸の座標（小さな模様をくり返す）
  tile(u, v, art, s)          # 1 字 = 1 画素の模様を u,v の面に繰り返す（'#' が印、'.' が無地）
ノイズ・ぼかし・ディザは使わない。段は 0..steps-1 の整数へ丸めるだけ。
"""
from __future__ import annotations

import numpy as np
from scipy.spatial import cKDTree

L = np.array([-0.45, 0.8, -0.55])
L = L / np.linalg.norm(L)


def _unit(v):
    n = np.linalg.norm(v, axis=-1, keepdims=True)
    return v / np.maximum(n, 1e-9)


class Skin:
    def __init__(self, parts, ao_r=1.4):
        self.ao_r = ao_r
        self.vn = {}
        pts, ids = [], []
        ys = []
        for i, p in enumerate(parts):
            acc = np.zeros_like(p.V)
            for f in p.F:
                P = p.V[f]
                n = np.zeros(3)
                for k in range(1, len(f) - 1):
                    n += np.cross(P[k] - P[0], P[k + 1] - P[0])
                for j in f:
                    acc[j] += n
                pts.append(P.mean(0))
                ids.append(i)
            self.vn[id(p)] = _unit(acc)
            pts.extend(p.V)
            ids.extend([i] * len(p.V))
            ys.append(p.V[:, 1])
        self.idx = {id(p): i for i, p in enumerate(parts)}
        self.tree = cKDTree(np.array(pts))
        self.pid = np.array(ids)
        y = np.concatenate(ys)
        self.y0, self.y1 = float(y.min()), float(y.max())

    def normal(self, p, X, fi):
        """面の頂点の法線を距離の逆数で混ぜた滑らかな法線（面の中で明るさが変わる）。"""
        f = p.F[fi]
        P = p.V[f]
        N = self.vn[id(p)][f]
        d2 = ((X[:, None, :] - P[None, :, :]) ** 2).sum(-1) + 0.05
        w = 1.0 / d2
        return _unit((w[:, :, None] * N[None, :, :]).sum(1))

    def ao(self, p, X):
        """別の部品の面に近いほど 1（付け根の陰）。"""
        me = self.idx[id(p)]
        dd, ii = self.tree.query(X, k=12, distance_upper_bound=self.ao_r)
        best = np.full(len(X), self.ao_r)
        for j in range(dd.shape[1]):
            ok = np.isfinite(dd[:, j])
            other = np.zeros(len(X), bool)
            other[ok] = self.pid[ii[ok, j]] != me
            best = np.where(other & (dd[:, j] < best), dd[:, j], best)
        return np.clip(1.0 - best / self.ao_r, 0, 1)

    def level(self, p, X, fi, steps, bias=0.0, ao_w=1.6, hgt=0.12, smooth=True):
        """段（float、0 = いちばん暗い）。左上・前の光 + 上を明るく + 付け根を暗く。"""
        n = self.normal(p, X, fi) if smooth else np.repeat(_face_n(p, fi)[None], len(X), 0)
        lum = 0.38 + 0.54 * np.clip(n @ L, 0, None) + 0.10 * n[:, 1] + bias
        lum += hgt * ((X[:, 1] - self.y0) / max(self.y1 - self.y0, 1e-6) - 0.5)
        lv = lum * (steps - 1) - ao_w * self.ao(p, X)
        return lv


def _face_n(p, fi):
    f = p.F[fi]
    P = p.V[f]
    n = np.zeros(3)
    for k in range(1, len(f) - 1):
        n += np.cross(P[k] - P[0], P[k + 1] - P[0])
    return n / max(np.linalg.norm(n), 1e-9)


def q(lv, steps):
    return np.clip(np.round(lv), 0, steps - 1).astype(int)


def rim(d, w=0.5):
    return d < w


def dist_poly(X, pts):
    d = np.full(len(X), 1e9)
    pts = [np.asarray(a, float) for a in pts]
    for a, b in zip(pts[:-1], pts[1:]):
        e = b - a
        t = np.clip(((X - a) @ e) / max(e @ e, 1e-9), 0, 1)
        d = np.minimum(d, np.linalg.norm(X - a - np.outer(t, e), axis=1))
    return d


def tri_uv(X, n):
    """面の向きでえらぶ 2 軸（画素の格子は 0.5 単位 = 1 画素）。"""
    a = np.abs(n)
    if a[1] >= a[0] and a[1] >= a[2]:
        return X[:, 0], X[:, 2]
    if a[0] >= a[2]:
        return X[:, 2], X[:, 1]
    return X[:, 0], X[:, 1]


def tile(u, v, art, s=0.5):
    """art: 行のリスト。'#' の画素が True。u,v を s 単位 = 1 画素で繰り返す。"""
    rows = [r for r in art]
    h, w = len(rows), len(rows[0])
    m = np.array([[c == '#' for c in r] for r in rows])
    iu = np.floor(u / s).astype(int) % w
    iv = np.floor(-v / s).astype(int) % h
    return m[iv, iu]


def rgba(col, k=None):
    col = np.asarray(col)
    if col.ndim == 1:
        col = np.repeat(col[None], k, 0)
    return np.concatenate([col, np.full((len(col), 1), 255)], 1).astype(np.uint8)
