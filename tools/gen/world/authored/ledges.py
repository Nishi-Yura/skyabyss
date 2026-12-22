# -*- coding: utf-8 -*-
"""斜面の段のそろいを崩す (polish.py の heights の最後に使う)。

1 段ずつの坂にそろえただけの斜面は、上下左右の向きにそろった平らな板 (棚田のような等高線) に見える。そこで:
1. 沢と尾根筋・こぶを足し、急な所は高さも幅もまちまちの岩棚にする (棚の線は場所でずらし、長く続かせない)
2. とくに急な所は、3〜4 ブロックの岩のかたまりごとに高さを決める (1 列ずつ違うと柱が並んで見える)
3. 曲がりくねった細い登り道だけは、岩棚を切って 1 段ずつの坂のまま残す
道・町・巨神の居場所・水辺・建物は動かさない。木は幹のかたまりごとに同じだけ動かす。
"""
from multiprocessing import Pool

import numpy as np
from scipy import ndimage as nd

B, M = 1000, 80  # 1 つの仕事の大きさと、重ねる縁 (縁の計算が中へ届かない幅)


def chunk(X, Z, c):
    """列ごとに、いちばん近い (ゆらした格子の) 点の番号 = 岩のかたまり"""
    h, w = X.shape
    rg = np.random.default_rng(831)
    n = 512
    jx, jz = (rg.random((n, n)) * .9).astype(np.float32), (rg.random((n, n)) * .9).astype(np.float32)
    gx, gz = np.floor(X / c).astype(np.int32), np.floor(Z / c).astype(np.int32)
    best = np.full((h, w), 1e9, np.float32)
    bx, bz = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            i, k = (gz + b) % n, (gx + a) % n
            px, pz = (gx + a + jx[i, k]) * c, (gz + b + jz[i, k]) * c
            d = (px - X) ** 2 + (pz - Z) ** 2
            m = d < best
            best, bx, bz = np.where(m, d, best), np.where(m, px, bx), np.where(m, pz, bz)
    return np.clip(np.rint(bz - Z[0, 0]), 0, h - 1).astype(np.int32), np.clip(np.rint(bx - X[0, 0]), 0, w - 1).astype(np.int32)


def _block(job):
    import polish as P
    N, smooth, cross = P.N, P.smooth, P.cross
    x0, z0, H, land, fix, trunk = job
    Z, X = np.mgrid[z0:z0 + H.shape[0], x0:x0 + H.shape[1]].astype(np.float32)
    fl, m = np.where(land, H, 0).astype(np.float32), land.astype(np.float32)
    gb = lambda s: nd.gaussian_filter(fl, s) / np.maximum(nd.gaussian_filter(m, s), 1e-3)  # noqa: E731
    f = lambda sc, salt, o=2: (N.fbm(X, Z, sc, salt, o) - 0.5) * 2  # noqa: E731
    h = gb(1.6)
    gz, gx = np.gradient(gb(5))
    sl = np.hypot(gx, gz)
    t = smooth((nd.distance_transform_edt(~fix).astype(np.float32) - 1) / 6)
    k = smooth((sl - 0.22) / 0.35)
    crag = smooth((sl - 0.8) / 0.4)
    bump = 5.5 * f(26, 801) + 3.2 * f(11, 802) * (1 - 0.6 * crag) + 1.8 * f(5, 803, 1) * (1 - crag)
    # 登り道。とくに急な所 (もともと登れない) には通さない
    way = np.abs(N.fbm(X, Z, 44, 807, 2) - 0.5)
    way = np.maximum(smooth((way - 0.010) / 0.012), smooth((sl - 1.1) / 0.2))
    keep = smooth((N.fbm(X, Z, 24, 804, 2) - 0.36) / 0.08)  # ゆるい坂には、棚のない草の斜面も残す
    L = way * smooth((sl - 0.24) / 0.14) * np.maximum(keep, smooth((sl - 0.50) / 0.15))
    L = smooth((L - 0.25) / 0.3)
    st = np.clip(3.4 + 3.4 * f(30, 805), 1.8, 6.0) * (1 + 0.6 * crag)
    ph = 8 * N.fbm(X, Z, 20, 806, 2) * (1 - crag) + 9 * N.fbm(X, Z, 34, 809, 1) * crag
    hb = h + bump * k
    hb = hb + (gb(3) + bump * k - hb) * crag
    q = (hb + ph) / st
    fq = q - np.floor(q)
    terr = (np.floor(q) + 0.10 * fq + 0.90 * smooth((fq - 0.82) / 0.18)) * st - ph
    want = hb + (terr - hb) * L
    cz, cx = chunk(X, Z, 3.6)
    pick = want[cz, cx]
    want = np.where((sl > 0.95) & (np.abs(pick - want) < 7), pick, want)
    out = np.where(fix, H, np.rint(H + (want - H) * t)).astype(np.int16)
    out = np.where(fix, H, np.maximum(out, np.minimum(H, 66))).astype(np.int16)  # 海の高さより掘らない
    soft = ~fix & (L < 0.35)
    for _ in range(40):
        dn = cross(np.where(land, out, np.int16(999)), np.minimum, 999) + 1
        up = cross(np.where(land, out, np.int16(-999)), np.maximum, -999) - 1
        nx = np.where(soft & (up > dn), (dn + up) >> 1, np.where(soft, np.clip(out, np.minimum(up, dn), np.maximum(up, dn)), out)).astype(np.int16)
        if not np.count_nonzero(nx != out):
            break
        out = nx
    # 幹のかたまりは同じだけ動かす (列ごとにずれると太い幹が割れる)
    lab, n = nd.label(trunk & ~fix, np.ones((3, 3)))
    if n:
        d = np.zeros(n + 1, np.int16)
        d[1:] = np.rint(nd.mean((out - H).astype(np.float32), lab, np.arange(1, n + 1)))
        out = np.where(lab > 0, H + d[lab], out).astype(np.int16)
    free = ~fix & ~trunk
    for _ in range(4):  # 1 列の穴を埋め、1 列の突き出しを取る
        for fill, sign in ((999, 1), (-999, -1)):
            A = np.pad(np.where(land, out, fill), 1, mode="edge")
            nb = np.stack([A[1:-1, 2:], A[1:-1, :-2], A[2:, 1:-1], A[:-2, 1:-1]])
            e = nb.min(0) if sign > 0 else nb.max(0)
            out = np.where(free & ((out < e) if sign > 0 else (out > e)) & (np.abs(e) < 900), e, out).astype(np.int16)
    return out


def ledges(H, land, fix, trunk, org, procs=4):
    n = H.shape[0]
    H = H.astype(np.int16)
    P_ = lambda a, v: np.pad(a, M, constant_values=v)  # noqa: E731
    h, l, f, t = P_(H, 0), P_(land, False), P_(fix, True), P_(trunk, False)
    cells = [(z, x) for z in range(0, n, B) for x in range(0, n, B)]
    jobs = []
    for z, x in cells:
        s = (slice(z, z + B + 2 * M), slice(x, x + B + 2 * M))
        jobs.append((x + org - M, z + org - M, h[s], l[s], f[s], t[s]))
    out = H.copy()
    with Pool(procs) as pool:
        for (z, x), r in zip(cells, pool.imap(_block, jobs)):
            out[z:z + B, x:x + B] = r[M:M + B, M:M + B]
    return out


def fill_pits(H, land, free):
    """岩棚のあいだの小さな穴 (3 離れた 4 方向のどれよりも 2 以上低い列) を埋める"""
    H = H.copy()
    for k in range(24):
        A = np.pad(np.where(land, H, 999), 3, mode="edge")
        ring = np.minimum.reduce([A[3:-3, 6:], A[3:-3, :-6], A[6:, 3:-3], A[:-6, 3:-3]])
        m = free & (H <= ring - 2) & (ring < 900)
        if not m.any():
            break
        H[m] = ring[m] - 1
    print("  pits left", int(m.sum()), "after", k + 1, flush=True)
    return H


def reach(H, land, start, parent=False):
    """start (道) から、上りは 1 段まで (下りは自由) で行ける列。parent=True なら、来た列の番号も返す"""
    land = land.copy()
    land[[0, -1]] = False
    land[:, [0, -1]] = False
    w = H.shape[1]
    h, l, seen = H.astype(np.int16).ravel(), land.ravel(), (start & land).ravel().copy()
    front = np.flatnonzero(seen)
    came = np.full(h.size, -1, np.int32) if parent else None
    while len(front):
        new = []
        for d in (1, -1, w, -w):
            j = front + d
            j = j[l[j] & ~seen[j] & (h[j] - h[front] <= 1)]
            seen[j] = True
            if parent:
                came[j] = j - d
            new.append(j)
        front = np.concatenate(new)
    seen = seen.reshape(H.shape)
    return (seen, came) if parent else seen


def reconnect(before, after, land, road, free, least=300):
    """崩したせいで道から登れなくなった広い所 (least 列以上) へ、元の登り道を幅 3 で残す"""
    ok, came = reach(before, land, road, True)
    out, w = after.copy(), after.shape[1]
    for _ in range(4):
        lost = ok & ~reach(out, land, road)
        lab, n = nd.label(lost, np.ones((3, 3)))
        size = np.bincount(lab.ravel(), minlength=n + 1)
        big = [i for i in range(1, n + 1) if size[i] >= least]
        print("  cut off places", len(big), "columns", int(size[big].sum()) if big else 0, flush=True)
        if not big:
            break
        way = np.zeros(lab.size, bool)
        box = nd.find_objects(lab)
        for i in big:
            s = box[i - 1]
            d = nd.distance_transform_edt(np.pad(lab[s] == i, 1))[1:-1, 1:-1]
            z, x = np.unravel_index(np.argmax(d), d.shape)  # いちばん奥まった列まで
            c = (z + s[0].start) * w + x + s[1].start
            while c >= 0 and not way[c]:
                way[c] = True
                c = came[c]
        way = nd.binary_dilation(way.reshape(lab.shape), np.ones((3, 3)))
        out = np.where(way & free, before, out)
    return out
