# -*- coding: utf-8 -*-
"""心臓 12 体へ足す二つ目の大きさの形（12/22）。今の正本を読み、足す（同じ名前なら置き換える）部品だけの .bbmodel を作る。

  python -I tools/models/mob/hearts_1222.py <ember|tide|swh|storm> <段 1-3> <正本.bbmodel> <出力.bbmodel>
出力は Blockbench で開いて手で直し、書き出したものを `lordmesh.py <名前>_p<段> make <正本>,<書き出し> <作業>` に渡す。
余燼: 落ちた板の枠が焦げて残る（段 1 と同じ割り方の線）／潮殻: 殻の萼が芯を下から抱く（段ごとに欠ける）／
岩鯨: 顎の内側の歯と継ぎの輪、殻を回る石の段（段 2 は途切れる）／雷翼: 肋・翼の骨を太く、翼の骨に節の棘。
"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402
import lordmesh as LM  # noqa: E402

FULL = {'ember': 'ember_heart', 'tide': 'tide_heart', 'swh': 'stone_whale_heart', 'storm': 'storm_heart'}


def P(*a):
    return np.array(a, float)


def rings_of(p, n):
    """管（K.tube）の輪の中心と半径。端の点は除く"""
    V = np.asarray(p.V, float)
    m = len(V) // n
    R = [V[i * n:(i + 1) * n] for i in range(m)]
    return [r.mean(0) for r in R], [float(np.linalg.norm(r - r.mean(0), axis=1).mean()) for r in R]


# ---- 余燼 -----------------------------------------------------------------
def ember(G, st, base):
    out = []
    if st == 1:
        return out
    lay = G.plates_layout()
    C, R = (G.HC + P(0, .6, 0), P(9.0, 9.6, 8.8)) if st == 2 else (G.HC, P(8.4, 9.0, 8.2))
    gone = {i for i, c, _ in lay if (st == 2 and (c[1] > .3 or i == 0)) or (st == 3 and (i == 0 or abs(G._h(i, 13)) < .22))}

    def on(d, lift):
        d = K._unit(d)
        t = 1 / math.sqrt(sum((d[k] / R[k]) ** 2 for k in range(3)))
        return G.heartify(C + d * (t + lift))
    done, node = set(), {}
    for i, c, poly in lay:
        if i not in gone:
            continue
        for j in range(len(poly)):
            a, b = poly[j], poly[(j + 1) % len(poly)]
            key = tuple(sorted((tuple(np.round(a, 2)), tuple(np.round(b, 2)))))
            if key in done or np.linalg.norm(a - b) < .12:
                continue
            done.add(key)
            # 目の輪にかかる線は置かない
            mid = K._unit(a + b)
            if mid[2] < -.9:
                continue
            h = abs(G._h(len(done), 3, 22))
            f0, f1 = (0.0, 1.0) if h > .25 else (0.0, .55)    # 4 本に 1 本は途中で折れている
            w = (.78 if st == 2 else .72) * (.85 + .3 * abs(G._h(len(done), 5, 22)))
            ts = np.linspace(f0, f1, 4)
            pts = [on(a + (b - a) * t, .55 + .35 * math.sin(math.pi * t)) for t in ts]
            rad = [w, w * .82, w * .82, w] if f1 == 1 else [w, w * .85, w * .6, 0.0]
            mat = 'ba' if st == 2 else 'as'
            out.append(K.tube('frame%d' % len(done), 'heart', 'cu' if st == 2 and False else mat, pts, rad, 5, up=mid, tip1=f1 < 1))
            for q in (a, b):
                node[tuple(np.round(q, 1))] = q
    # 3 本の線が出会う所: 欠けた柱の根（角が立つ）
    for k, q in enumerate(node.values()):
        if q[2] < -.86 or abs(G._h(k, 4, 22)) < .45:      # 全部の角に立てると上がごちゃつく
            continue
        d = K._unit(q)
        L = 1.5 + 1.5 * abs(G._h(k, 9, 22))
        r = 1.05 + .3 * G._h(k, 8, 22)
        mat = 'ba' if st == 2 else 'as'
        out.append(K.tube('fnode%d' % k, 'heart', mat, [on(q, -.6), on(q, L * .75), on(q, L) + P(.3 * G._h(k, 1, 22), .2, 0)], [r, r * .8, r * .42], 5))
    return out


# ---- 潮殻 -----------------------------------------------------------------
def tide(G, st, base):
    """下の尖りから立つ殻の萼。外へ少し開き、先は尖って反る。外の面に肋が 1 本"""
    out = []
    # 前の小さな目 2 つ（真ん前から左右 35 度）は隠さない: 前の 1 枚は細く、隣は目の外へよける
    angs, wide = (-90, -14, 38, 90, 142, 194), (.62, 1.0, .9, 1.0, .9, 1.0)
    keep = {1: range(6), 2: (0, 1, 3, 5), 3: (1, 4)}[st]
    broken = {2: (3,), 3: (4,)}.get(st, ())
    for k in keep:
        a0 = math.radians(angs[k])       # 0 番が真ん前（-Z）
        tall = (.62, 1.12, .92, 1.05, .96, 1.18)[k]
        rows = [(-.985, .1, .50), (-.88, .7, .56), (-.64, 1.1, .50), (-.34, 1.8, .34), (-.02, 3.3, .07)]
        rows = [(y if i < 3 else -.64 + (y + .64) * tall, o, w * wide[k]) for i, (y, o, w) in enumerate(rows)]
        if k in broken:
            rows = rows[:3] + [(-.42, 1.2, .34)]
        rings = []
        for i, (y, o, w) in enumerate(rows):
            c = []
            for u, dep in ((-1, 0), (-.5, .55), (0, 1.0), (.5, .55), (1, 0), (.45, -.55), (-.45, -.55)):
                ang = a0 + u * w * (1.0 if i else 1.25)
                r = math.sqrt(max(.04, 1 - y * y))
                d = P(math.cos(ang) * r, y, math.sin(ang) * r)
                lift = o + dep * (.75 if i < len(rows) - 1 else .35)
                jag = (.6 * G._h(k, int(u * 4), 22) if k in broken and i == len(rows) - 1 else 0)
                c.append(G.on_ell(G.HC, G.HR, d, lift) + P(0, jag, 0))
            rings.append(c)
        out.append(K.loft('calyx%d' % k, 'heart', 'sh', rings))
        # 真ん中の肋: 珊瑚の赤の稜
        rib = [G.on_ell(G.HC, G.HR, P(math.cos(a0) * math.sqrt(1 - y * y), y, math.sin(a0) * math.sqrt(1 - y * y)), o + .85) for y, o, w in rows[1:]]
        out.append(K.tube('crib%d' % k, 'heart', 'co', rib, [.42, .6, .5, .16][:len(rib)], 4))
    return out


# ---- 岩鯨 -----------------------------------------------------------------
def swh(G, st, base):
    out = []
    # 1) 顎の内側の歯と、継ぎの輪
    for nm, p in base.items():
        jaw = nm in ('jawc0', 'jawc1', 'jaw0', 'jaw1')
        if not jaw:
            continue
        C, R = rings_of(p, 7)
        C = np.array(C)
        seg = np.linalg.norm(np.diff(C, axis=0), axis=1)
        S = np.r_[0, np.cumsum(seg)]

        def at(s):
            i = min(len(seg) - 1, max(0, int(np.searchsorted(S, s) - 1)))
            t = (s - S[i]) / seg[i]
            return C[i] + (C[i + 1] - C[i]) * t, R[i] + (R[i + 1] - R[i]) * t, K._unit(C[i + 1] - C[i])
        ctr = P(0, 13.5, 0) if st < 3 else P(0, 16.0, 0)
        L = S[-1]
        m = 7 if st < 3 else 5
        for j in range(m):
            s = L * (.16 + .66 * j / (m - 1))
            if st == 2 and nm.endswith('1') and j in (2, 5) or st == 3 and j == (1 if nm.endswith('0') else 3):
                continue                                          # 抜けた歯
            c, r, t = at(s)
            inn = ctr - c
            inn[2] = 0
            inn = K._unit(inn - t * float(inn @ t))
            ln = (3.2 - 1.2 * j / m) * (1 + .18 * G._h(j, 3, 22)) * (1.0 if st < 3 else .85)
            b = c + inn * r * .55
            out.append(K.tube('tooth%s_%d' % (nm[-1], j), p.bone, 'bo', [b, b + inn * ln * .55 + t * .12 * ln, b + inn * (r * .4 + ln) + t * .5 * ln], [.85, .62, 0.0], 5, tip1=True))
        for j, f in enumerate((.10, .47, .74) if st < 3 else (.12, .6)):
            c, r, t = at(L * f)
            out.append(K.tube('jband%s_%d' % (nm[-1], j), p.bone, 'ir' if st == 3 else 'st', [c - t * .75, c, c + t * .75], [r * 1.22, r * 1.42, r * 1.22], 7, flat=1.45 if st < 3 else .7, up=(0, 0, 1)))
    # 2) 殻を回る石の段: 板ごとに張り出し、段 2 は途切れる
    if st in (1, 2):
        rf = lambda y: G.r_shell(y, G.VAR)  # noqa: E731
        for k in range(8):
            if st == 2 and k in (4, 5):
                continue
            a = G.bone_rot(st, 'plate_%d' % k)
            for j, y in enumerate((6.0, 18.2)):
                w0, w1 = -20.5, 20.5
                if st == 2 and G._h(k, j, 41) > .1:
                    w0, w1 = ((-20.5, 3.0 + 6 * G._h(k, j, 42)), (-4.0 + 6 * G._h(k, j, 42), 20.5))[k % 2]
                th = .85 + .15 * G._h(k, j, 43)
                rings = []
                xs = np.linspace(w0, w1, 5)
                for i, da in enumerate(xs):
                    d = G.wdir(a + da)
                    e = .55 if i in (0, 4) else 0.0
                    ds = [(rf(y - th) - .9, y - th), (rf(y - th) + .75 - e, y - th * .8), (rf(y) + 1.55 - e, y - th * .1), (rf(y + th) + 1.2 - e, y + th * .8), (rf(y + th) - .9, y + th)]
                    rings.append([d * rr + P(0, yy + .12 * G._h(k * 5 + i, j, 44), 0) for rr, yy in ds])
                out.append(K.loft('hoop%d_%d' % (k, j), 'plate_%d' % k, 'st', rings))
    else:
        for k in range(8):
            a = G.bone_rot(st, 'bowl_%d' % k)
            rf = lambda y: G.r_shell(y, G.VAR)  # noqa: E731
            y, th = 6.4, .8
            rings = []
            for i, da in enumerate(np.linspace(-20.5, 20.5, 5)):
                d = G.wdir(a + da)
                e = .5 if i in (0, 4) else 0.0
                rings.append([d * rr + P(0, yy, 0) for rr, yy in ((rf(y - th) - .9, y - th), (rf(y - th) + .75 - e, y - th * .8), (rf(y) + 1.5 - e, y - .1), (rf(y + th) + 1.15 - e, y + th * .8), (rf(y + th) - .9, y + th))])
            out.append(K.loft('hoop%d_0' % k, 'bowl_%d' % k, 'st', rings))
    return out


# ---- 雷翼 -----------------------------------------------------------------
def storm(G, st, base):
    out = []

    def thick(p, n, f):
        q = p.copy()
        V = np.asarray(q.V, float).copy()
        for i in range(len(V) // n):
            s = slice(i * n, (i + 1) * n)
            c = V[s].mean(0)
            V[s] = c + (V[s] - c) * f
        q.V = V
        return q
    for nm, p in base.items():
        if nm.startswith('rib_'):
            out.append(thick(p, 5, 1.55))
        elif st == 3 and nm[:4] in ('w_l_', 'w_r_') and nm[4:] in ('hum', 'fore', 'hand', 'root'):
            nn = next((n for n in (6, 7, 5, 8) if len(p.V) % n == 2), 6)
            out.append(thick(p, nn, 1.3))
        # 翼の腕の骨の背に立つ節の棘（後ろへ流れる）
        if nm[:4] in ('w_l_', 'w_r_') and nm[4:] in ('hum', 'fore'):
            nn = next((n for n in (6, 7, 5, 8) if len(p.V) % n == 2), 6)
            C, R = rings_of(p, nn)
            C, a, b = np.array(C), C[0], C[-1]
            t = K._unit(b - a)
            up = P(0, 1, 0) - t * t[1]
            up = K._unit(up + P(0, 0, .25))
            for j, f in enumerate((.22, .5, .78)):
                c = a + (b - a) * f
                r = R[min(len(R) - 1, int(f * len(R)))]
                ln = (2.6, 2.1, 1.6)[j] * (1.25 if st == 3 else .9)
                out.append(K.tube('wsp_%s_%s%d' % (nm[2], nm[4:], j), p.bone, 'bo', [c + up * r * .3, c + up * (r + ln * .5) - t * .2 * ln, c + up * (r + ln) - t * .75 * ln], [.62, .42, 0.0], 5, tip1=True))
    # 竜骨の先: 房の中へ沈める（棒のように下へ出ていた）
    k = base.get('keel')
    if k is not None:
        q = k.copy()
        V = np.asarray(q.V, float).copy()
        low = V[:, 1].min()
        s = V[:, 1] < low + 2.2
        V[s] += P(0, .9, 0)
        q.V = V
        out.append(q)
    return out


if __name__ == '__main__':
    h, st, src, dst = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
    G, _ = LM.mods('%s_p%d' % (FULL[h], st))
    base = {p.name: p for p in K.from_bb(src, G.skeleton())}
    F = globals()[h](G, st, base)
    K.to_bb(F, G.skeleton(), dst, name='%s_p%d_form22' % (FULL[h], st))
    print(dst, 'parts', len(F), 'tris', sum(len(p.tris()) for p in F))
