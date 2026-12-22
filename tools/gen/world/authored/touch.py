# -*- coding: utf-8 -*-
"""地形の細部の手直し (polish.py の heights の最後と share から呼ぶ)。

- pads    : 見どころのまわりの丸く平らな台に、低いこぶを足す (上げるだけ。地下の部屋・入口・道の前は触らない)
- despike : 1 列だけ飛び出した柱を、まわりの高さへ下げる
- tarns   : 水辺の無い釣り小屋のそばに、山の池を作る
- sea_soil: 陸になった元の海底 (高い所の砂・粘土・砂利の段) を、岩の面にする
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

ROOT = Path(__file__).resolve().parents[4]
RES = ROOT / "src/main/resources/data/skyabyss/continent"
NONE = -9999
# 人が平らにした土地 (畑・集落・道しるべ) と、地下の入口がある所は、こぶを足さない
KEEP_FLAT = ("gone", "signpost", "farm", "hamlet", "dungeon", "town")
WATER_HUTS = "fishing_huts"
SEA_SOIL = ("sand", "gravel", "clay")


def _pois():
    return json.loads((RES / "pois.json").read_text(encoding="utf-8"))


def _around(H, land, fn, fill):
    P = np.pad(np.where(land, H, fill), 1, mode="edge")
    return fn.reduce([P[1:-1, 2:], P[1:-1, :-2], P[2:, 1:-1], P[:-2, 1:-1]])


def pads(H, land, w, d_line, wet, org, fbm):
    """平らな台の輪 (建物から 3 より外、中心から 26 まで) に、高さ 1〜3 のこぶ"""
    H = H.copy()
    ok = land & ~wet & (w["made"] == 0) & ~w["trunk"] & ~w["over"] & ~w["cave"] & (d_line > 5)
    n = 0
    for q in _pois():
        if any(q["kind"].startswith(k) for k in KEEP_FLAT):
            continue
        x, z, r = q["x"] - org, q["z"] - org, 30
        s = (slice(max(0, z - r), z + r + 1), slice(max(0, x - r), x + r + 1))
        zz, xx = np.mgrid[s]
        d = np.hypot(zz - z, xx - x)
        h, k = H[s], ok[s]
        mid = int(np.median(h[d < 8]))
        far = nd.distance_transform_edt(w["made"][s] == 0)
        # 道から建物の前までの通り道 (幅 5) は平らなまま
        dl = np.where(d < 28, d_line[s], 999)
        i, j = np.unravel_index(np.argmin(dl), dl.shape)
        bz, bx = zz[i, j] - z, xx[i, j] - x
        t = np.clip(((zz - z) * bz + (xx - x) * bx) / max(1.0, float(bz * bz + bx * bx)), 0, 1)
        lane = np.hypot(zz - z - t * bz, xx - x - t * bx)
        a = fbm((xx + org).astype(np.float32), (zz + org).astype(np.float32), 11, 861, 2)
        up = (a - 0.42) * 13 * np.clip((far - 3) / 5, 0, 1) * np.clip((27 - d) / 5, 0, 1) * np.clip((lane - 2.5) / 3, 0, 1)
        up = np.clip(np.floor(up + 0.35), 0, 3).astype(H.dtype)
        up[~k | (np.abs(h - mid) > 1)] = 0
        # 1 段ずつ登れるように、まわりより 2 段以上高い所は下げる
        for _ in range(4):
            low = _around(h + up, land[s], np.minimum, 999)
            up = np.where((up > 0) & (h + up > low + 1), up - 1, up)
        h += up
        n += int((up > 0).sum())
    print("  pads: raised columns", n, flush=True)
    return H


def despike(H, land, w, wet):
    H = H.copy()
    ok = land & ~wet & (w["made"] == 0) & ~w["trunk"] & ~w["over"] & ~w["cave"] & ~w["tree"]
    n = 0
    for _ in range(3):
        top = _around(H, land, np.maximum, NONE)
        m = ok & (top > 0) & (H >= top + 2)
        n += int(m.sum())
        H[m] = top[m] + 1
    print("  spikes cut", n, flush=True)
    return H


def tarns(H, land, free, w, d_line, wet, org):
    """釣り小屋から 13〜34 の、いちばん平らな所に池。戻り: 高さ, 水面 (無い列は NONE)"""
    H, level = H.copy(), np.full(H.shape, NONE, np.int16)
    sea = nd.distance_transform_edt(~(wet & (w["water"] == 62)))
    bad = ~(land & free) | (w["made"] > 0) | w["trunk"] | w["over"] | w["cave"] | wet
    for n, q in enumerate(p for p in _pois() if p["kind"] == WATER_HUTS):
        x, z = q["x"] - org, q["z"] - org
        best = None
        for k in range(48):
            for r in range(15, 35, 2):
                cx, cz = int(round(x + r * math.cos(k * math.pi / 24))), int(round(z + r * math.sin(k * math.pi / 24)))
                zz, xx = np.mgrid[cz - 12:cz + 13, cx - 12:cx + 13]
                e = np.hypot(zz - cz, xx - cx)
                s = (slice(cz - 12, cz + 13), slice(cx - 12, cx + 13))
                if d_line[s][e < 11].min() < 5 or w["made"][s][e < 10].any():
                    continue
                h = H[s]
                score = float(bad[s][e < 10].mean() * 40 + (np.percentile(h[e < 11], 90) - np.percentile(h[e < 11], 10)) + abs(np.median(h[e < 11]) - H[z, x]) + r * 0.15)
                if best is None or score < best[0]:
                    best = (score, cx, cz)
        if best is None:
            print("  tarn: no room near", q["x"], q["z"])
            continue
        _, cx, cz = best
        s = (slice(cz - 14, cz + 15), slice(cx - 14, cx + 15))
        zz, xx = np.mgrid[s]
        ang, e = np.arctan2(zz - cz, xx - cx), np.hypot(zz - cz, xx - cx)
        edge = 8.2 + 1.5 * np.sin(2 * ang + n) + 0.9 * np.sin(3 * ang + 2.1 * n) + 0.5 * np.sin(7 * ang)
        h, no = H[s], bad[s]
        pond = (e < edge) & ~no
        lab, _ = nd.label(pond)
        pond &= lab == lab[14, 14]
        rim = nd.binary_dilation(pond, iterations=2) & ~pond
        wl = int(np.percentile(h[rim], 30))
        deep = np.clip(np.floor((edge - e) * 0.7), 1, 4).astype(H.dtype)
        h[pond] = wl - deep[pond]
        m = rim & ~no & (h < wl)
        h[m] = wl
        # 動かせない低い縁があれば、水面をそこまで下げる
        low = rim & no & (h < wl)
        if low.any():
            wl = int(h[low].min())
            h[pond] = np.minimum(h[pond], wl - 1)
        level[s][pond] = wl
        print("  tarn", q["x"], q["z"], "at", cx + org, cz + org, "level", wl, "columns", int(pond.sum()), "from sea", int(sea[cz, cx]), flush=True)
    return H, level


def sea_soil(names, skin0, H, land, made, owner, owners):
    """高い所の段に残った海底の土の列"""
    s = np.isin(skin0, [i for i, n in enumerate(names) if n.replace("minecraft:", "") in SEA_SOIL])
    drop = np.where(land, H, NONE) - _around(H, land, np.minimum, 9999)
    return s & land & (H > 70) & (drop >= 2) & (made == 0) & np.isin(owner, owners)
