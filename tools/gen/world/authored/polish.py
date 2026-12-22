# -*- coding: utf-8 -*-
"""組んだ土地 (authored) 全体の仕上げ: 起伏を大きくし、土地の境目の地面を混ぜる (land.py のあとに流す)。

    python -X utf8 tools/gen/world/authored/polish.py plan  <作業フォルダ> [--base <git の版>]   # 高さを決める (after.png に絵)
    python -X utf8 tools/gen/world/authored/polish.py ground <作業フォルダ>                      # 地面の皮と岩の面を決める
    python -X utf8 tools/gen/world/authored/polish.py apply <作業フォルダ> [--base <git の版>]   # 区画を書き直す

元の区画は git の版 (--base、既定 BASE) から取り出す。直した区画をもう一度直すことはない (何度流しても同じ結果)。
1. 高さ: 道・町・建った場所・巨神の居場所・水辺は動かさない。そのあいだの野だけ、同じ大きさのこぶをならして、
   山なみ・谷・崖の帯・低いうねりを大きな模様で置く。動かさない所から離れるほど大きく動かせる
2. 列の動かし方: 地面の皮 (上の 4 段) はそのまま、その下の石を足し引きする。木は幹の列の高さで一本まるごと動かす。
   宙に浮いた岩・岩の門は塊ごと同じ高さで動かす
   最後に ledges.py で、斜面の段のそろいを岩棚と岩のかたまりに崩す
3. 地面の混ぜ: 土地の境のそばでは、地面の皮を少し離れた列から写す。離れ方は境に近いほど大きく、混ざり方がなだらかに変わる
"""
from __future__ import annotations

import gzip
import io
import json
import math
import subprocess
import sys
import tarfile
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import alib  # noqa: E402
import lairs as LAIRS  # noqa: E402
import ledges as LEDGES  # noqa: E402
import shapes as S  # noqa: E402
import survey as V  # noqa: E402
import touch as TOUCH  # noqa: E402

ROOT = Path(__file__).resolve().parents[4]
REL = "src/main/resources/data/skyabyss/continent/authored"
BASE = "1aa3f78e7"
SIZE, ORG, NONE, T = V.SIZE, V.ORG, V.NONE, V.T
SEA = 63
SKIN = 4
MEADOW, OUTSKIRTS, WHALE, TIDE, STORM, EMBER = range(6)
PLANTS = ("short_grass", "tall_grass", "fern", "bush", "dandelion", "poppy", "azure_bluet", "daisy", "cornflower", "allium", "orchid",
          "lily", "tulip", "petals", "moss_carpet", "peony", "lilac", "rose", "sunflower", "torchflower", "pitcher", "mushroom", "sapling",
          "roots", "sprouts", "fungus", "eyeblossom", "leaf_litter", "wildflowers", "firefly")
AQUATIC = ("seagrass", "tall_seagrass", "kelp", "kelp_plant", "sea_pickle")
TRUNKS = ("mangrove_roots", "mushroom_stem", "mushroom_block")  # 名前は草でも木の幹や根
SOIL = ("grass_block", "podzol", "dirt", "moss_block", "mud", "mycelium", "farmland", "clay")
ROCK_WORDS = ("stone", "andesite", "diorite", "granite", "tuff", "calcite", "basalt", "terracotta", "deepslate", "sandstone")


class N:
    """なめらかな揺らぎ (値は 0..1)。格子の乱数を表から引き、横の帯に分けて並列で計算する"""
    pool = None
    tables = {}

    @staticmethod
    def _table(salt):
        if salt not in N.tables:
            N.tables[salt] = np.random.default_rng(salt * 7919 + 11).random((1024, 1024), dtype=np.float32)
        return N.tables[salt]

    @staticmethod
    def _part(xs, zs, scale, salt, octaves):
        out, amp, tot = np.zeros(xs.shape, np.float32), 1.0, 0.0
        for o in range(octaves):
            tab = N._table(salt * 10 + o)
            s = np.float32(2 ** o / scale)
            fx, fz = xs * s, zs * s
            ix, iz = np.floor(fx).astype(np.int32), np.floor(fz).astype(np.int32)
            tx, tz = fx - ix, fz - iz
            tx, tz = tx * tx * (3 - 2 * tx), tz * tz * (3 - 2 * tz)
            x0, z0, x1, z1 = ix & 1023, iz & 1023, (ix + 1) & 1023, (iz + 1) & 1023
            a, b = tab[z0, x0], tab[z1, x0]
            a = a + (tab[z0, x1] - a) * tx
            b = b + (tab[z1, x1] - b) * tx
            out += np.float32(amp) * (a + (b - a) * tz)
            tot += amp
            amp *= 0.5
        return out / np.float32(tot)

    @staticmethod
    def fbm(xs, zs, scale, salt, octaves=4):
        from concurrent.futures import ThreadPoolExecutor
        if N.pool is None:
            N.pool = ThreadPoolExecutor(6)
        for o in range(octaves):
            N._table(salt * 10 + o)
        xs, zs = xs.astype(np.float32), zs.astype(np.float32)
        parts = [slice(i, i + 100) for i in range(0, xs.shape[0], 100)]
        return np.concatenate(list(N.pool.map(lambda s: N._part(xs[s], zs[s], scale, salt, octaves), parts)))

    @staticmethod
    def _eroded(xs, zs, scale, salt, octaves):
        """尾根と谷筋: 急な所ほど細かい揺らぎを弱める (傾きを足し込みながら重ねる)。尾根は鋭く、谷底はなめらか。0..1"""
        out, amp, tot = np.zeros(xs.shape, np.float32), 1.0, 0.0
        dx = np.zeros(xs.shape, np.float32)
        dz = np.zeros(xs.shape, np.float32)
        ca, sa = np.float32(0.8), np.float32(0.6)
        x, z = xs / np.float32(scale), zs / np.float32(scale)
        for o in range(octaves):
            tab = N._table(salt * 10 + o)
            ix, iz = np.floor(x).astype(np.int32), np.floor(z).astype(np.int32)
            fx, fz = x - ix, z - iz
            ux, uz = fx * fx * (3 - 2 * fx), fz * fz * (3 - 2 * fz)
            vx, vz = 6 * fx * (1 - fx), 6 * fz * (1 - fz)
            x0, z0, x1, z1 = ix & 1023, iz & 1023, (ix + 1) & 1023, (iz + 1) & 1023
            a, b, c, d = tab[z0, x0], tab[z0, x1], tab[z1, x0], tab[z1, x1]
            k = a - b - c + d
            n = a + (b - a) * ux + (c - a) * uz + k * ux * uz
            s = np.sign(n - 0.5)
            r = 1 - np.abs(n * 2 - 1)  # 尾根
            dx += -2 * s * vx * ((b - a) + k * uz) * np.float32(0.8)
            dz += -2 * s * vz * ((c - a) + k * ux) * np.float32(0.8)
            out += np.float32(amp) * r / (1 + dx * dx + dz * dz)
            tot += amp
            amp *= 0.5
            x, z = 2 * (ca * x - sa * z) + 17.3, 2 * (sa * x + ca * z) + 5.1
        return out / np.float32(tot)

    @staticmethod
    def eroded(xs, zs, scale, salt, octaves=5):
        N.fbm(xs[:1], zs[:1], scale, salt, octaves)  # 表を先に作る
        xs, zs = xs.astype(np.float32), zs.astype(np.float32)
        parts = [slice(i, i + 100) for i in range(0, xs.shape[0], 100)]
        return np.concatenate(list(N.pool.map(lambda s: N._eroded(xs[s], zs[s], scale, salt, octaves), parts)))

    @staticmethod
    def ridged(xs, zs, scale, salt, octaves=3):
        return 1.0 - np.abs(N.fbm(xs, zs, scale, salt, octaves) * 2 - 1)


def smooth(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def cross(a, fn, fill):
    """上下左右と自分の最小・最大 (ずらして重ねるので速い)"""
    r = a.copy()
    fn(r[1:], a[:-1], out=r[1:])
    fn(r[:-1], a[1:], out=r[:-1])
    fn(r[:, 1:], a[:, :-1], out=r[:, 1:])
    fn(r[:, :-1], a[:, 1:], out=r[:, :-1])
    return r


def grow(m, r):
    """真偽の図を半径 r の四角で広げる"""
    return nd.maximum_filter(m.view(np.uint8), 2 * r + 1).astype(bool)


_T0 = [time.time()]


def tick(s):
    print(f"  {s} {time.time() - _T0[0]:.1f}s", flush=True)
    _T0[0] = time.time()


# ---------------------------------------------------------------- 元の区画
def fetch_base(work, base):
    """git の版の区画を作業フォルダへ取り出し、alib の読み先をそこにする"""
    out = Path(work) / "base"
    if not (out / "ok").exists():
        raw = subprocess.run(["git", "-C", str(ROOT), "archive", base, REL], capture_output=True, check=True).stdout
        with tarfile.open(fileobj=io.BytesIO(raw)) as t:
            for m in t.getmembers():
                if m.isfile():
                    p = out / Path(m.name).relative_to(REL)
                    p.parent.mkdir(parents=True, exist_ok=True)
                    p.write_bytes(t.extractfile(m).read())
        (out / "ok").write_text(base)
    return out


def jobs_of(base):
    r = []
    for land in V.LANDS:
        r += [(land, *t) for t in json.loads((base / land / "index.json").read_text(encoding="utf-8"))["tiles"]]
    return r


def _init(base):
    alib.OUT_DIR = Path(base)


def scan(job):
    """survey.scan に加えて: 地面の皮 (上の 4 段の状態)・深い所の石・幹のある列・宙に浮いた物"""
    (land, tx, tz), pal, a = V.scan(job)
    y0, _, cols = alib.read_tile(land, tx, tz)
    g = a["ground"].reshape(-1)
    skin = np.full((T * T, SKIN), -1, dtype=np.int32)
    deep = np.full(T * T, -1, dtype=np.int32)
    trunk = np.zeros(T * T, dtype=bool)
    over = np.zeros(T * T, dtype=bool)
    tree = V.flags(pal, V.TREE)
    log = [("_log" in s or "_wood" in s or "_stem" in s) for s in pal]
    air = [s.endswith(":air") for s in pal]
    gnd = [V.C.is_ground(s) for s in pal]
    for c, runs in enumerate(cols):
        if runs is None:
            continue
        gy = int(g[c])
        y = y0
        for ln, p in runs:
            y1 = y + ln - 1
            for k in range(SKIN):
                if y <= gy - k <= y1:
                    skin[c, k] = p
            if y <= gy - 7 <= y1:
                deep[c] = p
            if y1 > gy:
                if log[p] and y <= gy + 2:
                    trunk[c] = True
                elif not air[p] and not tree[p] and gnd[p] and y > gy + 1:
                    over[c] = True
            y += ln
    a.update(skin=skin.reshape(T, T, SKIN), deep=deep.reshape(T, T), trunk=trunk.reshape(T, T), over=over.reshape(T, T))
    return (land, tx, tz), pal, a


def gather(base, procs=6):
    region, biome = V.grid("region"), V.grid("biome")
    kinds = {"ground": NONE, "water": NONE, "made": 0, "deep": -1}
    out = {k: np.full((SIZE, SIZE), v, dtype=np.int16) for k, v in kinds.items()}
    out["skin"] = np.full((SIZE, SIZE, SKIN), -1, dtype=np.int16)
    for k in ("tree", "trunk", "over", "cave", "roof"):
        out[k] = np.zeros((SIZE, SIZE), dtype=bool)
    owner = np.full((SIZE, SIZE), 255, dtype=np.uint8)
    names, index = [], {}
    with Pool(procs, _init, (str(base),)) as pool:
        for (land, tx, tz), pal, a in pool.imap_unordered(scan, jobs_of(base), chunksize=2):
            li = V.LANDS.index(land)
            remap = np.full(len(pal) + 1, -1, dtype=np.int16)
            for i, s in enumerate(pal):
                if s not in index:
                    index[s] = len(names)
                    names.append(s)
                remap[i] = index[s]
            X, Z = tx * T - ORG, tz * T - ORG
            x0, x1, z0, z1 = max(X, 0), min(X + T, SIZE), max(Z, 0), min(Z + T, SIZE)
            if x0 >= x1 or z0 >= z1:
                continue
            s = (slice(z0, z1), slice(x0, x1))
            q = (slice(z0 - Z, z1 - Z), slice(x0 - X, x1 - X))
            take = (a["ground"][q] != NONE) & ((region[s] == li) | (owner[s] == 255))
            for k in out:
                v = a[k][q]
                if k in ("skin", "deep"):
                    v = remap[v]
                tk = take[..., None] if k == "skin" else take
                out[k][s] = np.where(tk, v, out[k][s])
            owner[s] = np.where(take, li, owner[s])
    out.update(owner=owner, region=region, biome=biome, names=np.array(names))
    return out


# ---------------------------------------------------------------- 動かさない所
# 途切れた道のつなぎ: (地面のブロック, (x0, z0, x1, z1), 上を空ける高さ)。書き出した世界で道が切れていた所
PAVE = [("minecraft:dirt_path", (-591, -1, -558, 2), 4),       # 都の西門の前の墓地: 西の壁に門を開けて、道を中の通路へ通す
        ("minecraft:dirt_path", (-949, -535, -941, -525), 5),
        ("minecraft:dirt_path", (-923, -549, -909, -537), 5),
        # 鯨の道 (苔むした石の細い道) が鯨見の町の台の角 2 つで消えていた
        ("trail", (-86, -834, -46, -802), 3), ("trail", (-72, -708, -40, -684), 3)]  # 嵐の高地の道: 雪で 6 ほど途切れていた
# 四つの町の門の外: 町の石畳と外の道のあいだの 1 列 (町の台の縁、中心から 70) が草のままだった
for _cx, _cz in ((-120, -760), (1330, 160), (-1180, -100), (-300, 1100)):
    PAVE += [("cobble" if _cz == -760 else "minecraft:dirt_path", (_cx + ax - 3 * bool(az), _cz + az - 3 * bool(ax), _cx + ax + 3 * bool(az), _cz + az + 3 * bool(ax)), 4)
             for ax, az in ((0, -70), (0, 70), (-70, 0), (70, 0))]
# 鯨見の町だけは、もう 1 列外 (71) に土の道の帯が残っていた
PAVE += [("cobble", (-120 + ax - 6 * bool(az), -760 + az - 6 * bool(ax), -120 + ax + 6 * bool(az), -760 + az + 6 * bool(ax)), 4)
         for ax, az in ((0, -71), (0, 71), (-71, 0), (71, 0))]
# 門の柱など、置くブロック (x, 地面からの高さ, z, ブロック)
PUT = [(-586, h, z, b) for z in (-2, 3) for h, b in ((1, "minecraft:stone_bricks"), (2, "minecraft:mossy_stone_bricks"), (3, "minecraft:stone_bricks"),
                                                     (4, "minecraft:lantern[hanging=false,waterlogged=false]"))]
FIXED = ("town", "hamlet", "ferry", "shelter", "outskirts", "camp", "footprint")


def fixed_poi(kind):
    """地下のある見どころ (地下の部屋が隣の列とずれないように動かさない)"""
    return kind.startswith("dungeon") or any(w in kind for w in ("mine", "cave", "barrow", "crypt", "tomb", "ship", "pier", "fisher", "dock", "bridge", "ferry"))


def holds(w):
    g, ok = w["ground"].astype(int), w["ground"] != NONE
    res = ROOT / "src/main/resources/data/skyabyss/continent"
    lay = json.loads((res / "layout.json").read_text(encoding="utf-8"))
    names = [s.split("[")[0].replace("minecraft:", "") for s in w["names"]]
    path = np.isin(w["skin"][..., 0], [i for i, n in enumerate(names) if n == "dirt_path"])
    zs, xs = np.mgrid[0:SIZE, 0:SIZE]
    xs, zs = xs + ORG, zs + ORG
    line = np.zeros((SIZE, SIZE), dtype=bool)
    for road in lay["roads"]:
        for (ax, az), (bx, bz) in zip(road, road[1:]):
            n = max(1, int(math.hypot(bx - ax, bz - az) * 2))
            t = np.linspace(0, 1, n + 1)
            x = np.floor(ax + (bx - ax) * t).astype(int) - ORG
            z = np.floor(az + (bz - az) * t).astype(int) - ORG
            m = (x >= 0) & (z >= 0) & (x < SIZE) & (z < SIZE)
            line[z[m], x[m]] = True
    d_line = nd.distance_transform_edt(~line)
    road = (d_line <= 5.5) | (path & (nd.uniform_filter(path.astype(np.float32), 9) > 0.25))
    # 人の作った物: 塊ごとに。野の小さな飾り (塊が 24 列まで) は地面といっしょに動かす
    made = (w["made"] > 0) & ok
    lab, n = nd.label(grow(made, 2))
    size = np.bincount(lab.ravel(), weights=made.ravel(), minlength=n + 1)
    big = size > 24
    big[0] = False
    small = made & ~big[lab]
    site = np.zeros((SIZE, SIZE), dtype=bool)  # 動かさない場所
    ride = grow(big[lab] & made, 4)            # 建物ごと地面といっしょに上下させる場所

    def disc(x, z, r, to=None):
        to = site if to is None else to
        i, k = z - ORG, x - ORG
        a, b, c, d = max(0, i - r), min(SIZE, i + r + 1), max(0, k - r), min(SIZE, k + r + 1)
        if a < b and c < d:
            to[a:b, c:d] |= (xs[a:b, c:d] - x) ** 2 + (zs[a:b, c:d] - z) ** 2 <= r * r

    for land in V.LANDS:
        for e in json.loads((res / "authored" / land / "index.json").read_text(encoding="utf-8"))["sites"]["entries"]:
            if e["kind"].startswith("ch:") or e["kind"] in FIXED:
                disc(e["pos"][0], e["pos"][2], 14 if e["kind"].startswith("ch:") else 24)
            else:
                disc(e["pos"][0], e["pos"][2], 14, ride)
    for e in json.loads((res / "pois.json").read_text(encoding="utf-8")):
        if e["kind"] != "gone":
            disc(e["x"], e["z"], *((30,) if fixed_poi(e["kind"]) else (16, ride)))
    for f, k in (("secrets.json", "secrets"), ("camps.json", "camps")):
        for e in json.loads((res / f).read_text(encoding="utf-8"))[k]:
            disc(e["x"], e["z"], 12, ride)
    for e in lay["frontier"]:
        disc(e["x"], e["z"], 40)
    disc(*lay["capital"], 178)
    disc(*lay["start"], 34)
    disc(*lay["dock"], 28)
    for p in lay["towns"].values():
        disc(*p, 104)
    for p in lay["sites"].values():
        disc(*p, 162)
    for f in lay["ferry_docks"]:
        for p in f:
            disc(*p, 28)
    disc(230, -1000, 130)
    site |= LAIRS.zone(ORG, ORG, SIZE, SIZE)
    wet = ok & (w["water"] != NONE) & (w["water"] >= g)
    # 地下の部屋の上は動かさない (広間・階段の屋根を切らない)。1 列だけの空きは数えない
    cave = nd.uniform_filter((w["cave"] & ok).astype(np.float32), 5) > 0.3
    site |= grow(cave, 5)
    for (x0, z0, x1, z1) in [q[1] for q in PAVE]:
        site[z0 - ORG - 6:z1 - ORG + 7, x0 - ORG - 6:x1 - ORG + 7] = True
    # 動かさない所・道・水に触れる塊は、まるごと動かさない
    lab, n = nd.label(ride)
    pin = np.zeros(n + 1, dtype=bool)
    pin[np.unique(lab[grow(site | road | wet, 2)])] = True
    pin[0] = False
    site |= pin[lab]
    ride &= ~pin[lab]
    return road, site, wet, small, d_line, ride


# ---------------------------------------------------------------- 1. 高さ
#          山の高さ 山なみの幅 山のある割合 うねり 崖の強さ
SHAPE = {MEADOW: (122, 230, 0.56, 14, 0.55), OUTSKIRTS: (40, 130, 0.50, 7, 0.30), WHALE: (108, 280, 0.62, 12, 0.60),
         TIDE: (112, 200, 0.58, 11, 0.95), STORM: (88, 220, 0.62, 11, 0.70), EMBER: (100, 250, 0.60, 11, 0.95)}
TOP = 292


def up2(a):
    """半分の細かさの図を 2 倍に (双一次)"""
    a = np.pad(a, ((0, 1), (0, 1)), mode="edge").astype(np.float32)
    r = np.empty((SIZE, a.shape[1]), np.float32)
    r[0::2], r[1::2] = a[:-1], (a[:-1] + a[1:]) * 0.5
    o = np.empty((SIZE, SIZE), np.float32)
    o[:, 0::2], o[:, 1::2] = r[:, :-1], (r[:, :-1] + r[:, 1:]) * 0.5
    return o


def prep(w, work):
    """守る所・守る所からの距離・ならした地面・土地ごとの形 (形を選び直しても変わらない物。一度だけ計算する)"""
    p = Path(work) / "prep.npz"
    if p.exists():
        return dict(np.load(p))
    g, ok = w["ground"].astype(np.float32), w["ground"] != NONE
    road, site, wet, small, d_line, ride = holds(w)
    land = ok & ~wet
    d_road = nd.distance_transform_edt(~(road & land)).astype(np.float32)
    d_site = nd.distance_transform_edt(~(site & land)).astype(np.float32)
    d_wet = nd.distance_transform_edt(land).astype(np.float32)
    m = land.astype(np.float32)
    h2 = lambda a: a.reshape(SIZE // 2, 2, SIZE // 2, 2).mean((1, 3))  # noqa: E731
    base = up2(nd.gaussian_filter(h2(np.where(land, g, 0)), 11) / np.maximum(nd.gaussian_filter(h2(m), 11), 1e-3))
    mix = np.stack([nd.gaussian_filter((w["region"][::2, ::2] == r).astype(np.float32), 12) for r in range(6)])
    f = dict(road=road, site=site, wet=wet, small=small, ride=ride, land=land, d_line=d_line.astype(np.float32), d_road=d_road, d_site=d_site, d_wet=d_wet, base=base, mix=mix)
    np.savez(p, **f)
    return f


def heights(w, work):
    g, ok = w["ground"].astype(np.float32), w["ground"] != NONE
    f = prep(w, work)
    road, site, wet, small, ride, d_line, land = (f[k] for k in ("road", "site", "wet", "small", "ride", "d_line", "land"))
    hold = ~land | road | site
    d_wet, base = f["d_wet"], f["base"]
    d_hold = np.minimum(np.minimum(f["d_road"] - 4, f["d_site"]), d_wet - 3).clip(0)
    zs, xs = np.mgrid[0:SIZE:2, 0:SIZE:2].astype(np.float32)  # 大きな模様は半分の細かさで
    xs, zs = xs + ORG, zs + ORG
    # 守る所の縁が円や四角に見えないように、縁からの距離をゆらす
    d_hold = (d_hold - 16 * up2(N.fbm(xs, zs, 44, 430, 2)) * smooth(d_hold / 6)).clip(0)
    tot = np.maximum(f["mix"].sum(0), 1e-6)
    M, L, share, roll, cliff = (sum(f["mix"][r] * p[i] for r, p in SHAPE.items()) / tot for i in range(5))
    base2 = base[::2, ::2]
    tick("prep")
    # 座標をゆがめて、山なみを川の筋のように曲げる
    wx = xs + 70 * (N.fbm(xs, zs, 190, 401) - 0.5) + 22 * (N.fbm(xs, zs, 60, 402) - 0.5)
    wz = zs + 70 * (N.fbm(xs, zs, 190, 403) - 0.5) + 22 * (N.fbm(xs, zs, 60, 404) - 0.5)

    big = np.where(L > 215, N.eroded(wx, wz, 300, 411, 6), N.eroded(wx, wz, 215, 412, 6))
    lo, hi = np.percentile(big[::8, ::8], (10, 98))
    big = ((big - lo) / (hi - lo)).clip(0, 1.15)
    where = N.fbm(xs, zs, 430, 415, 3)  # 山のある所とない所
    # 地域ごとに順位へ直す (どの土地にも、決めた割合だけ山が立つ)。海べりの細い所より内側を選びやすく
    where = where + 0.10 * smooth(d_wet[::2, ::2] / 160)
    rank = np.zeros_like(where)
    for r in range(6):
        v = np.sort(where[(w["region"][::2, ::2] == r) & land[::2, ::2]][::16])
        rank += f["mix"][r] / tot * np.interp(where, v, np.linspace(0, 1, len(v))).astype(np.float32)
    where = smooth((rank - (1 - share) + 0.13) / 0.26)
    peak = 0.10 + 0.90 * big ** 1.15
    swell = roll * ((N.fbm(wx, wz, 120, 416, 3) - 0.5) * 2.4 + 0.5 * (N.fbm(wx, wz, 36, 417, 2) - 0.5))
    valley = -9.0 * (1 - where) * smooth((N.ridged(wx, wz, 230, 418, 2) - 0.80) / 0.16)
    rel = M * where * peak + swell * (1 - 0.6 * where) + valley

    # 崖の帯: 山の中の決まった帯だけ、高さを段に寄せる。帯と帯のあいだは坂のまま残す (必ず登る道がある)
    band = smooth((N.fbm(xs, zs, 95, 419, 2) - 0.50) / 0.10) * cliff * smooth((M * where * peak - 6) / 10)
    want = base2 + rel
    step = 11 + 4 * (N.fbm(xs, zs, 160, 420, 2) - 0.5) * 2
    off = 6 * N.fbm(xs, zs, 45, 421, 2)
    q = (want + off) / step
    fq = q - np.floor(q)
    terr = (np.floor(q) + smooth((fq - 0.72) / 0.28)) * step - off
    want, band = up2(want + (terr - want) * band), up2(band)

    # もとの峰は削らない: 岩と雪の山では、今の高さの上に新しい山なみを足す
    alp = nd.gaussian_filter(np.isin(w["biome"][::2, ::2], (11, 12, 14)).astype(np.float32), 8)
    want = np.where(g > want, want + (g - want) * up2(smooth(alp * 1.6)), want)
    want = np.maximum(want, g + 0.45 * up2(rel) - 14 * (1 - up2(smooth(alp * 1.6))) - 200 * (1 - smooth((g - 120) / 40)))
    tick("noise")
    # 動かせる大きさ: 動かさない所の縁から坂で広がる。崖の帯では急に
    # (同じ角度の一枚の斜面にならないよう、ゆるい所と急な所のむらを付ける)
    reach = d_hold * (up2(0.34 + 0.72 * N.fbm(xs, zs, 64, 431, 3)) + 0.7 * band)
    ease = smooth(d_hold / 20)
    lift = (want - g) * ease
    lift = np.sign(lift) * np.minimum(np.abs(lift), reach)
    # 斜面の細かな凹凸 (尾根筋と浅い沢)
    lift = lift + up2((N.fbm(xs, zs, 26, 432, 2) - 0.5) * 9 + (N.fbm(xs, zs, 11, 433, 1) - 0.5) * 3.4) * smooth(np.abs(lift) / 14)
    # 1 段ずつの坂に収まらない急な所は、山のほうを横へ広げてゆるめる (坂の上限にそろった平らな斜面にしない)
    gz, gx = np.gradient(nd.gaussian_filter((np.where(ok, g, 0) + lift).astype(np.float32), 3))
    steep = smooth((nd.gaussian_filter(np.hypot(gx, gz), 5) - 0.5) / 0.4) * (1 - band)
    wide = np.where(land, lift, 0).astype(np.float32)
    wide = 0.6 * nd.gaussian_filter(wide, 14, truncate=2.5) + 0.4 * nd.gaussian_filter(wide, 26, truncate=2.5)
    wide = np.sign(wide) * np.minimum(np.abs(wide), reach * 0.85)
    lift = lift + (wide - lift) * steep * 0.8
    # 海と水のそばは下げない。低い野は 66 より下げない
    floor_ = np.maximum(66, SEA + 3)
    lift = np.where(lift < 0, np.maximum(lift, np.minimum(0, floor_ - g)), lift)
    lift = np.where((lift < 0) & (d_wet < 14), lift * smooth((d_wet - 4) / 10), lift)
    cap = np.maximum(TOP, g)
    lift = np.minimum(lift, cap - g)
    lift[hold] = 0

    # 見どころ・宙に浮いた岩・岩の門・小さな飾りは、塊ごとに同じ高さで。まわりは塊の高さへなじませる
    comp, n = nd.label((ride | grow((w["over"] | small) & ~hold, 3)) & land)
    if n:
        idx = np.arange(1, n + 1)
        val = np.zeros(n + 1, np.float32)
        val[1:] = np.rint(nd.mean(lift, comp, idx))
        val[1:][nd.maximum(hold.view(np.uint8), comp, idx) > 0] = 0
        inn = comp > 0
        d = nd.distance_transform_edt(~inn).astype(np.float32)
        k = nd.gaussian_filter(inn.astype(np.float32), 9, truncate=3)
        near = nd.gaussian_filter(val[comp] * inn, 9, truncate=3) / np.maximum(k, 1e-6)
        t = smooth(d / 24)
        lift = np.where(inn, val[comp], lift * t + near * (1 - t))
        lift[hold] = 0
    tick("lift")
    H = np.floor(np.where(ok, g, 0) + lift + 0.5).astype(np.int32)
    free = ~hold
    rigid = comp > 0

    # 坂は 1 段ずつに: 崖の帯の外の 2 段以上を、動かせる列だけで合わせる
    soft = free & ~rigid & (band < 0.35)
    H = H.astype(np.int16)
    for _ in range(40):
        dn = cross(np.where(land, H, np.int16(999)), np.minimum, 999) + 1
        up = cross(np.where(land, H, np.int16(-999)), np.maximum, -999) - 1
        nxt = np.where(soft & (up > dn), (dn + up) >> 1, np.where(soft, np.clip(H, np.minimum(up, dn), np.maximum(up, dn)), H)).astype(np.int16)
        if np.count_nonzero(nxt != H) < 50:
            break
        H = nxt
    tick("slopes")
    # 小さな穴 (3 離れた 4 方向のどれよりも 2 以上低い列) と、囲まれた 1 列の窪みを埋める
    for _ in range(4):
        P = np.pad(np.where(land, H, 999), 3, mode="edge")
        ring = np.minimum.reduce([P[3:-3, 6:], P[3:-3, :-6], P[6:, 3:-3], P[:-6, 3:-3]])
        H = np.where(free & (H <= ring - 2) & (ring < 900), ring - 1, H)
        P = np.pad(np.where(land, H, 999), 1, mode="edge")
        near = np.minimum.reduce([P[1:-1, 2:], P[1:-1, :-2], P[2:, 1:-1], P[:-2, 1:-1]])
        H = np.where(free & (H < near) & (near < 900), near, H)
    H = np.where(free, H, w["ground"]).astype(np.int32)
    H = np.where(rigid & free, (g + np.rint(lift)).astype(np.int32), H)
    # 動かさない所にも、自然の地面の小さな穴 (深さ 6 まで) と、道のそばの 1 列だけの飛び出しはならす
    tidy = hold & land & ~wet & ~grow(w["made"] > 0, 1) & ~grow(w["cave"], 1) & ~w["trunk"] & ~w["over"]
    for _ in range(3):
        P = np.pad(np.where(land, H, 999), 3, mode="edge")
        ring = np.minimum.reduce([P[3:-3, 6:], P[3:-3, :-6], P[6:, 3:-3], P[:-6, 3:-3]])
        H = np.where(tidy & (H <= ring - 2) & (H >= ring - 6) & (ring < 900), ring - 1, H)
    P = np.pad(np.where(land, H, -999), 1, mode="edge")
    peak1 = np.maximum.reduce([P[1:-1, 2:], P[1:-1, :-2], P[2:, 1:-1], P[:-2, 1:-1]])
    H = np.where(tidy & (d_line < 8) & (H >= peak1 + 1) & (peak1 > -900), peak1, H)
    # 斜面を岩棚と岩のかたまりに崩す。見どころの台は、建物から 6 より外の丸い縁だけ動かす
    ring = ride & (nd.distance_transform_edt(w["made"] == 0) > 6) & ~grow(w["over"] | w["cave"], 3)
    before = H
    fix = ~land | hold | (rigid & ~ring)
    # 都の部品は四角い敷地 (角が holds の円から出る)
    cx, cz = json.loads((ROOT / "src/main/resources/data/skyabyss/continent/layout.json").read_text(encoding="utf-8"))["capital"]
    fix[cz - ORG - 154:cz - ORG + 155, cx - ORG - 154:cx - ORG + 155] = True
    H = LEDGES.ledges(H, land, fix, w["trunk"], ORG).astype(np.int32)
    # 幹の列は木と一緒に動くので、埋めない
    can = ~fix & ~w["trunk"]
    H = LEDGES.fill_pits(H, land, can)
    H, tarn = TOUCH.tarns(H, land, ~fix, w, d_line, wet, ORG)
    pond = grow(tarn > NONE, 2)
    can &= ~pond
    fix |= pond
    H = TOUCH.despike(TOUCH.pads(H, land & ~pond, w, d_line, wet, ORG, N.fbm), land & ~pond, w, wet)
    H = LEDGES.fill_pits(LEDGES.reconnect(before, H, land, road & land, ~fix), land, can)
    tick("ledges")
    see = land & free
    for n_, a in (("before", before), ("after", H)):
        print(f"  climb {n_}: {100 * LEDGES.reach(a, land, road & land)[see].mean():.1f}% of the free land from the roads by 1-steps", flush=True)
    tick("climb")
    return H, dict(hold=hold, whole=ride & free, road=road, site=site, wet=wet, land=land, band=band, d_hold=d_hold, d_line=d_line, tarn=tarn)


# ---------------------------------------------------------------- 3. 地面の混ぜ
def material(names):
    """皮のいちばん上の見た目の組 (境目を探す用)"""
    out = np.zeros(len(names) + 1, dtype=np.int16)
    for i, s in enumerate(names):
        n = s.split("[")[0].replace("minecraft:", "")
        out[i] = (1 if n in ("grass_block", "podzol", "dirt", "coarse_dirt", "moss_block", "rooted_dirt", "mud") else 8 if "concrete_powder" in n else 2 if n in ("sand", "sandstone")
                  else 3 if n in ("snow_block", "powder_snow") else 9 if n in ("packed_ice", "blue_ice") else 4 if "terracotta" in n or n in ("red_sand", "red_sandstone")
                  else 5 if n in ("basalt", "smooth_basalt", "blackstone", "magma_block") else 6 if n == "gravel" else 7)
    out[-1] = 0
    return out


def skins(w, H, f):
    """列ごとに、地面の皮をどの列から写すか (src_z, src_x) と、岩の面にするか (rock)"""
    names = list(w["names"])
    mat = material(names)[w["skin"][..., 0]]
    natural = f["land"] & (w["made"] == 0) & ~f["road"]
    path = np.isin(w["skin"][..., 0], [i for i, s in enumerate(names) if "dirt_path" in s])
    skin_ok = natural & ~grow(w["made"] > 0, 2) & (mat > 0) & ~path
    # 町と都の中 (敷石・庭) は混ぜない。縁の 10 だけはまわりの土地となじませる
    lay = json.loads((ROOT / "src/main/resources/data/skyabyss/continent/layout.json").read_text(encoding="utf-8"))
    for (cx, cz), r in [(lay["capital"], 104)] + [(p, 58) for p in lay["towns"].values()]:
        skin_ok[cz - ORG - r:cz - ORG + r + 1, cx - ORG - r:cx - ORG + r + 1] = False
    zs, xs = np.mgrid[0:SIZE, 0:SIZE]
    # 広く見た地面の組 (小さなまだらは境目と見ない)
    best, arg = np.zeros((SIZE, SIZE), dtype=np.float32), np.zeros((SIZE, SIZE), dtype=np.int16)
    for k in range(1, 10):
        v = nd.uniform_filter((skin_ok & (mat == k)).astype(np.float32), 13)
        arg = np.where(v > best, k, arg)
        best = np.maximum(best, v)
    # 生物群系の境も、地面の組が違う所だけ
    edge = np.zeros((SIZE, SIZE), dtype=bool)
    for ax in (0, 1):
        a = np.take(arg, range(SIZE - 1), ax)
        b = np.take(arg, range(1, SIZE), ax)
        e = (a != b) & (a > 0) & (b > 0)
        if ax == 0:
            edge[:-1] |= e
            edge[1:] |= e
        else:
            edge[:, :-1] |= e
            edge[:, 1:] |= e
    # 町の台の縁 (中心から 70) も境目 (町の地面の混ぜと外の地面が、同じ組の石どうしでもまっすぐ切り替わるため)
    for cx, cz in lay["towns"].values():
        b = np.zeros_like(edge)
        b[cz - ORG - 70:cz - ORG + 71, cx - ORG - 70:cx - ORG + 71] = True
        b[cz - ORG - 69:cz - ORG + 70, cx - ORG - 69:cx - ORG + 70] = False
        edge |= b
    d = nd.distance_transform_edt(~edge)
    amp = 2.4 + 13.0 * smooth(1 - d / 24)  # 境から離れた所も、土や石のまだらの縁を少しだけ散らす
    amp *= smooth((nd.distance_transform_edt(natural) - 0.5) / 3)
    # 向き: 大きなゆらぎ (指のように入り組む) + 中くらい + 列ごとのちらし
    X, Z = xs + ORG, zs + ORG

    def off(salt):
        q = np.random.default_rng(salt)
        r = q.random((SIZE, SIZE), np.float32) + q.random((SIZE, SIZE), np.float32) - 1.0
        return 0.9 * (up2(N.fbm(X[::2, ::2], Z[::2, ::2], 21, salt + 2, 2)) - 0.5) * 2 + 0.45 * (N.fbm(X, Z, 6, salt + 3, 1) - 0.5) * 2 + 0.75 * r

    # 氷の原は 48 の格子の値で切られていて、縁が長くまっすぐ。大きくうねらせて形ごと崩す
    ice = arg == 9
    far = np.where(ice, nd.distance_transform_edt(ice), nd.distance_transform_edt(~ice)) if ice.any() else np.full(arg.shape, 1e3)
    wave = (46 * smooth(1 - far / 60) * (amp > 2)).astype(np.float32)
    bend = [wave * (up2(N.fbm(X[::2, ::2], Z[::2, ::2], 52, k, 2)) - 0.5) * 2 for k in (581, 582)]
    sx = np.clip(np.rint(xs + amp * off(501) + bend[0]), 0, SIZE - 1).astype(np.int32)
    sz = np.clip(np.rint(zs + amp * off(511) + bend[1]), 0, SIZE - 1).astype(np.int32)
    good = skin_ok & skin_ok[sz, sx] & ~w["trunk"]
    # 写す元が建物や道に当たった列は、ほかの向きで選び直す (町の門の脇など、建物の多い縁)
    for salt in (541, 551, 561):
        q = np.random.default_rng(salt)
        bz, bx = np.nonzero(skin_ok & ~good & (amp > 3) & ~w["trunk"])
        tz = np.clip(np.rint(bz + amp[bz, bx] * (q.random(len(bz)) * 2.4 - 1.2)), 0, SIZE - 1).astype(np.int32)
        tx = np.clip(np.rint(bx + amp[bz, bx] * (q.random(len(bz)) * 2.4 - 1.2)), 0, SIZE - 1).astype(np.int32)
        hit = skin_ok[tz, tx]
        sz[bz[hit], bx[hit]], sx[bz[hit], bx[hit]] = tz[hit], tx[hit]
        good[bz[hit], bx[hit]] = True
    # 町の台の縁は、内と外の地面を縁の向こうからも写して散らす (建物が多い側だけ、まっすぐな線が残っていた)
    q = np.random.default_rng(571)
    for cx, cz in lay["towns"].values():
        x0, z0, r = cx - ORG, cz - ORG, 84
        dz, dx = np.mgrid[-r:r + 1, -r:r + 1]
        m = np.maximum(abs(dx), abs(dz))
        box = (slice(z0 - r, z0 + r + 1), slice(x0 - r, x0 + r + 1))
        far = np.where(m >= 70, (m - 70) / 14, (69 - m) / 11).clip(0, 1)
        clump = 0.55 * N.fbm(X[box], Z[box], 5, 572, 2) + 0.45 * q.random(m.shape)
        want = (m >= 59) & skin_ok[box] & ~w["trunk"][box] & (clump < 0.26 + 0.27 * (1 - far) ** 1.2)
        for _ in range(8):
            iz, ix = np.nonzero(want)
            if not len(iz):
                break
            a, b = dx[iz, ix], dz[iz, ix]
            depth = np.where(m[iz, ix] >= 70, q.integers(59, 70, len(iz)), q.integers(71, 84, len(iz)))
            side = q.integers(-26, 27, len(iz))
            onx = abs(a) >= abs(b)
            tx = x0 + np.where(onx, np.sign(a) * depth, np.clip(a + side, -depth, depth))
            tz = z0 + np.where(onx, np.clip(b + side, -depth, depth), np.sign(b) * depth)
            hit = skin_ok[tz, tx]
            sz[iz[hit] + z0 - r, ix[hit] + x0 - r], sx[iz[hit] + z0 - r, ix[hit] + x0 - r] = tz[hit], tx[hit]
            good[iz[hit] + z0 - r, ix[hit] + x0 - r] = True
            want[iz[hit], ix[hit]] = False
    # 皮を写した先の岩の面 (元の崖) は、坂がゆるければ写さない
    sz, sx = np.where(good, sz, zs), np.where(good, sx, xs)

    tick("mix")
    # 坂の急さ: 新しい地面で 3 段以上は岩の面。元が岩の面で、新しくゆるくなった所は近くの土の皮を写す
    def slope(h):
        P = np.pad(np.where(f["land"], h, NONE), 1, mode="edge").astype(np.int32)
        c = P[1:-1, 1:-1]
        s = np.zeros_like(c)
        for q in (P[1:-1, 2:], P[1:-1, :-2], P[2:, 1:-1], P[:-2, 1:-1]):
            s = np.maximum(s, np.where((q != NONE) & (c != NONE), np.abs(c - q), 0))
        return s

    g = w["ground"].astype(np.int32)
    old, new = slope(g), slope(H)
    moved = H != g
    near_move = grow(moved, 1)
    streak = N.fbm(X, Z, 7, 531, 2) + 0.35 * N.fbm(X, Z, 40, 532, 2)
    high = smooth((H - g - 14) / 26)
    rock = skin_ok & near_move & ((new >= 3) | ((new == 2) & (streak > 0.62)) | (moved & (high > 0) & (new >= 1) & (streak > 0.98 - 0.22 * high)))
    rock &= ~w["trunk"]
    rocky_old = np.isin(w["skin"][..., 0], [i for i, s in enumerate(names) if any(k in s for k in ROCK_WORDS) and "sandstone" not in s and "terracotta" not in s])
    fix = skin_ok & rocky_old & (old >= 2) & (new <= 1) & moved & ~rock
    src_ok = skin_ok & ~(rocky_old & (old >= 2))
    _, (iz, ix) = nd.distance_transform_edt(~src_ok, return_indices=True)
    bad = fix | (skin_ok & (rocky_old & (old >= 2))[sz, sx] & ~rock & (new <= 1) & moved)
    # 野に散った道のかけら (どの道にもつながらず、人の物のそばでもない) は、まわりの地面に戻す
    comp, n = nd.label(path, np.ones((3, 3)))
    few = np.bincount(comp.ravel(), minlength=n + 1) < 30
    few[0] = False
    near_big = grow(path & ~few[comp], 6) | grow(w["made"] > 0, 8)
    keep = np.zeros(n + 1, bool)
    keep[np.unique(comp[near_big & few[comp]])] = True
    bad |= few[comp] & ~keep[comp] & f["land"]
    sz, sx = np.where(bad, iz, sz), np.where(bad, ix, sx)
    return sz.astype(np.int16), sx.astype(np.int16), rock, new, edge


def rock_table(w, H):
    """崖の面の石: 地域 × 生物群系ごとに、元の世界の急な所に出ている石を多い順に (新しい山の石がまわりと同じ組になる)"""
    names = list(w["names"])
    ok = [i for i, s in enumerate(names) if any(k in s.split("[")[0] for k in ROCK_WORDS) and "skyabyss" not in s
          and not any(k in s for k in ("brick", "slab", "stairs", "wall", "button", "polished", "smooth_stone", "chiseled", "cut_", "infested", "pressure"))]
    m = np.zeros((SIZE, SIZE), dtype=bool)
    g = w["ground"].astype(np.int32)
    for ax in (0, 1):
        m |= (np.abs(g - np.roll(g, 1, ax)) >= 2) & (np.abs(g) < 400) & (np.abs(np.roll(g, 1, ax)) < 400)
    m &= (w["made"] == 0) & (w["ground"] > 64)
    table = {}
    for r in range(6):
        for b in np.unique(w["biome"][w["region"] == r]):
            s = m & (w["region"] == r) & (w["biome"] == b)
            v = w["skin"][s][:, :2].ravel()
            v = v[np.isin(v, ok)]
            if len(v) < 60:
                continue
            c = np.bincount(v, minlength=len(names))
            top = np.argsort(-c)[:6]
            top = [int(t) for t in top if c[t] > 0.04 * len(v)]
            table[f"{r},{b}"] = [[names[t] for t in top], [round(float(c[t] / c[top].sum()), 3) for t in top]]
        s = m & (w["region"] == r)
        v = w["skin"][s][:, :2].ravel()
        v = v[np.isin(v, ok)]
        c = np.bincount(v, minlength=len(names))
        top = [int(t) for t in np.argsort(-c)[:5] if c[t] > 0]
        table[str(r)] = [[names[t] for t in top], [round(float(c[t] / c[top].sum()), 3) for t in top]]
    # 白い石は横の層になると遠くから帯に見えるので、割合を下げる
    for ns, ws in table.values():
        ws[:] = [round(k * (0.35 if ("calcite" in s or "diorite" in s) else 1), 3) for s, k in zip(ns, ws)]
        ws[:] = [round(k / sum(ws), 3) for k in ws]
    return table


def preview(w, H, f, path):
    from PIL import Image
    ok = w["ground"] != NONE
    G = nd.gaussian_filter(np.where(ok, H, 40).astype(np.float32), 0.6)
    dy, dx = np.gradient(G)
    sh = np.clip(0.62 + 0.17 * (-dx - dy), 0.12, 1.15)
    t = np.clip((G - 60) / 190, 0, 1)
    col = np.stack([85 + 150 * t, 135 + 85 * t, 75 + 150 * t], -1) * sh[..., None]
    col[f["wet"] | ~ok] = (40, 70, 120)
    col[(w["made"] > 0) & ok] = (225, 70, 60)
    col[f["road"] & f["land"]] = (255, 230, 120)
    Image.fromarray(col.clip(0, 255).astype(np.uint8)).resize((1300, 1300), Image.BOX).save(path)


def report(w, H, f):
    g = w["ground"].astype(np.int32)
    q = (slice(None, None, 4), slice(None, None, 4))
    cell = lambda a, fn: fn(a.reshape(SIZE // 4, 4, SIZE // 4, 4), axis=(1, 3))  # noqa: E731
    spread = lambda a: nd.maximum_filter(cell(np.where(f["land"], a, -64), np.max), 17) - nd.minimum_filter(cell(np.where(f["land"], a, 400), np.min), 17)  # noqa: E731
    new, old = spread(H), spread(g)
    Hm = np.where(f["land"], H, 0)
    s = np.maximum(np.abs(np.diff(Hm, axis=0, append=Hm[-1:])), np.abs(np.diff(Hm, axis=1, append=Hm[:, -1:])))
    for r, name in enumerate(V.LANDS):
        m = f["land"] & (w["region"] == r)
        c = m[q]
        print(name, "free", round(float((m & ~f["hold"]).sum() / m.sum()), 2), "top", int(g[m].max()), "->", int(H[m].max()), "| relief 64: p50", int(np.median(old[c])), "->",
              int(np.median(new[c])), "p90", int(np.percentile(old[c], 90)), "->", int(np.percentile(new[c], 90)),
              "| slope 0/1/2/3+ %", [round(100 * float((s[m] == k).mean()), 1) for k in (0, 1, 2)], round(100 * float((s[m] >= 3).mean()), 1))


def plan(work, base_rev):
    t0 = time.time()
    base = fetch_base(work, base_rev)
    raw = Path(work) / "raw.npz"
    if raw.exists():
        w = {k: v for k, v in np.load(raw).items()}
    else:
        w = gather(base)
        np.savez(raw, **w)
    print("gathered", round(time.time() - t0, 1))
    H, f = heights(w, work)
    print("heights", round(time.time() - t0, 1))
    preview(w, H, f, Path(work) / "after.png")
    report(w, H, f)
    np.savez(Path(work) / "H.npz", H=H.astype(np.int16), **{k: f[k] for k in ("land", "hold", "road", "whole", "tarn")})
    print("shape done", round(time.time() - t0, 1))


def plan2(work):
    """2 段目: 地面の皮と岩の面 (高さが決まったあと)"""
    t0 = time.time()
    w = dict(np.load(Path(work) / "raw.npz"))
    f = dict(np.load(Path(work) / "H.npz"))
    H = f["H"].astype(np.int32)
    sz, sx, rock, slope, edge = skins(w, H, f)
    np.savez(Path(work) / "plan.npz", H=H.astype(np.int16), sz=sz, sx=sx, rock=rock, land=f["land"], tarn=f["tarn"], hold=f["hold"], whole=f["whole"], slope=slope.astype(np.int16), edge=edge)
    (Path(work) / "rock.json").write_text(json.dumps(rock_table(w, H), ensure_ascii=False, indent=1), encoding="utf-8")
    print("done", round(time.time() - t0, 1))


# ---------------------------------------------------------------- 2. 列を動かして書く
_W = None
_LINES = None


def dress(raw, p, out):
    """草の土手の茶色い横縞を切る: 段の縁の草を、まだらに苔と荒れた土にする"""
    names = [str(s) for s in raw["names"]]
    H = np.where(p["land"], p["H"], 9999).astype(np.int32)
    low = np.where(p["land"], H, -9999) - cross(H, np.minimum, 9999)
    grass = np.isin(out["skin"][..., 0], [i for i, n in enumerate(names) if n.startswith("minecraft:grass_block")]) & ~p["rock"] & p["land"] & ~p["hold"] & (raw["made"] == 0)
    zs, xs = np.mgrid[ORG:ORG + SIZE, ORG:ORG + SIZE].astype(np.float32)
    a = N.fbm(xs, zs, 9, 822, 2) + 0.30 * (np.random.default_rng(821).random((SIZE, SIZE), np.float32) - 0.5)
    edge = grass & (low >= 1)
    for m, s in ((edge & (a > 0.44), "minecraft:moss_block"), (edge & (a < 0.33), "minecraft:coarse_dirt")):
        out["skin"][..., 0][m] = names.index(s)
        out["moved"] |= m


def share(work):
    """区画ごとの処理が読む図を .npy に (プロセスどうしで写さずに読む)"""
    work = Path(work)
    raw, p = np.load(work / "raw.npz"), np.load(work / "plan.npz")
    g = raw["ground"].astype(np.int32)
    lift = np.where(p["land"], p["H"].astype(np.int32) - g, 0)
    # 木のかかった列は、いちばん近い幹の高さで動かす
    d, (iz, ix) = nd.distance_transform_edt(~raw["trunk"], return_indices=True)
    canopy = np.where((d <= 16) & raw["tree"], lift[iz, ix], lift)
    sz, sx = p["sz"].astype(np.int32), p["sx"].astype(np.int32)
    out = dict(g=g.astype(np.int16), lift=lift.astype(np.int16), canopy=canopy.astype(np.int16), skin=raw["skin"][sz, sx], owner=raw["owner"], biome=raw["biome"],
               region=raw["region"], roof=raw["roof"], made=raw["made"], rock=p["rock"], land=p["land"], whole=p["whole"], moved=(sz != np.arange(SIZE)[:, None]) | (sx != np.arange(SIZE)[None]))
    dress(raw, p, out)
    # 陸になった海底の土は岩の面に。池の底は砂と砂利
    names = [str(s) for s in raw["names"]]
    out["rock"] = out["rock"] | TOUCH.sea_soil(names, out["skin"][..., 0], p["H"].astype(np.int32), p["land"], raw["made"], raw["owner"], (MEADOW, OUTSKIRTS, WHALE, STORM))
    out["tarn"] = p["tarn"]
    bed = p["tarn"] > NONE
    out["rock"] &= ~bed
    pick = np.random.default_rng(871).random((SIZE, SIZE))
    for m, s in ((bed & (pick < 0.55), "minecraft:sand"), (bed & (pick >= 0.55) & (pick < 0.85), "minecraft:gravel"), (bed & (pick >= 0.85), "minecraft:clay")):
        out["skin"][m] = names.index(s)
    (work / "share").mkdir(exist_ok=True)
    for k, v in out.items():
        np.save(work / "share" / f"{k}.npy", v)
    np.save(work / "share" / "names.npy", raw["names"])


def _load(work):
    global _W
    alib.OUT_DIR = Path(work) / "base"
    _W = {p.stem: np.load(p, mmap_mode="r") for p in (Path(work) / "share").glob("*.npy")}
    _W["table"] = json.loads((Path(work) / "rock.json").read_text(encoding="utf-8"))


def _near_line(x, z, r=4.0):
    """道の線 (layout.json) から r 以内か"""
    global _LINES
    if _LINES is None:
        _LINES = json.loads((ROOT / "src/main/resources/data/skyabyss/continent/layout.json").read_text(encoding="utf-8"))["roads"]
    for road in _LINES:
        for (ax, az), (bx, bz) in zip(road, road[1:]):
            if min(ax, bx) - r <= x <= max(ax, bx) + r and min(az, bz) - r <= z <= max(az, bz) + r:
                k = max(0.0, min(1.0, ((x - ax) * (bx - ax) + (z - az) * (bz - az)) / max(1e-6, (bx - ax) ** 2 + (bz - az) ** 2)))
                if math.hypot(x - ax - (bx - ax) * k, z - az - (bz - az) * k) <= r:
                    return True
    return False


def rocks(X, Z, Y, reg, bio, pid):
    """崖の石 (配列)。横の層は 3 段ごとで、層の高さは場所でゆっくりずれ、ところどころ隣の層の石が混じる"""
    out = np.zeros(X.shape, np.int32)
    wob = 2.6 * np.sin(X * 0.055 + 1.3) + 2.2 * np.cos(Z * 0.067 - 0.7)
    layer = np.floor((Y + wob) / 3).astype(np.int64)
    X, Z, Y = X.astype(np.int64), Z.astype(np.int64), Y.astype(np.int64)
    h = S._hash2(layer, reg.astype(np.int64) * 7 + 3, 91)
    h = np.where(S._hash2(X * 3 + Y, Z * 5 - Y, 93) < 0.12, (h + 0.37) % 1.0, h)
    code = reg.astype(np.int32) * 64 + bio
    for c in np.unique(code):
        r, b = int(c) // 64, int(c) % 64
        ns, ws = _W["table"].get(f"{r},{b}") or _W["table"][str(r)]
        pal = np.array([pid(s) for s in ns], np.int32)
        m = code == c
        out[m] = pal[np.minimum(len(pal) - 1, np.searchsorted(np.cumsum(ws), h[m]))]  # 層の割合は、元の崖に出ている割合
    return out


def apply_tile(job):
    land, tx, tz, out = job
    y0, pal, cols = alib.read_tile(land, tx, tz)
    pal = list(pal)
    index = {s: i for i, s in enumerate(pal)}

    def pid(s):
        s = str(s)
        if s not in index:
            index[s] = len(pal)
            pal.append(s)
        return index[s]

    air = pid("minecraft:air")
    base = [s.split("[")[0].replace("minecraft:", "") for s in pal]
    n0 = len(base)
    # 列を立体に広げる
    have = np.array([r is not None for r in cols])
    lens = np.array([sum(n for n, _ in r) if r else 0 for r in cols])
    X0, Z0 = tx * T - ORG, tz * T - ORG
    x0, x1, z0, z1 = max(0, X0), min(SIZE, X0 + T), max(0, Z0), min(SIZE, Z0 + T)
    q = (slice(z0, z1), slice(x0, x1))
    pad = ((z0 - Z0, Z0 + T - z1), (x0 - X0, X0 + T - x1))
    w = {k: np.pad(np.asarray(_W[k][q]), pad + (((0, 0),) if k == "skin" else ())) for k in ("g", "lift", "canopy", "skin", "owner", "biome", "region", "rock", "land", "whole", "moved", "tarn", "roof", "made")}
    w = {k: v.reshape(T * T, *v.shape[2:]) for k, v in w.items()}
    mine = have & (w["owner"] == V.LANDS.index(land)) & w["land"]
    g, d, cd = w["g"].astype(np.int32) - y0, w["lift"].astype(np.int32), w["canopy"].astype(np.int32)
    todo = mine & ((d != 0) | (cd != 0) | w["rock"] | w["moved"] | (w["tarn"] > SEA))
    # 陸になった列に残った海の草 (水を含むので、崖に水が張り付いて見える)
    aqua = {i for i, s in enumerate(base) if s in AQUATIC}
    if aqua:
        todo |= mine & np.array([bool(r) and any(i in aqua for _, i in r) for r in cols])
    c = np.nonzero(todo)[0]
    new = list(cols)
    SY = int(max(lens.max(), 1) + max(0, d[todo].max(initial=0), cd[todo].max(initial=0)) + 2)

    def dense(ids):
        a = np.full((len(ids), SY), air, dtype=np.int32)
        for i, k in enumerate(ids):
            y = 0
            row = a[i]
            for n, p in cols[k]:
                row[y:y + n] = p
                y += n
        return a

    if len(c):
        old = dense(c)
        Y = np.arange(SY)[None]
        gg, dd, cc, H = g[c, None], d[c, None], cd[c, None], (g[c] + d[c])[:, None]
        X, Z = (c % T + tx * T)[:, None], (c // T + tz * T)[:, None]
        reg, bio = w["region"][c, None], w["biome"][c, None]
        take = lambda src: np.where((src >= 0) & (src < SY), np.take_along_axis(old, np.clip(src, 0, SY - 1), 1), air)  # noqa: E731
        plant = np.array([(any(k in s for k in PLANTS) and not any(k in s for k in TRUNKS)) or s == "snow" for s in base] + [False] * (len(pal) - n0))
        # 地面より上: 木は幹の高さで、草・飾りは地面といっしょに
        up = take(Y - cc)
        up = np.where(Y - cc <= gg, air, up)
        low = take(Y - dd)
        # 地面から生えた草花 (地面のすぐ上から続く分) は地面とだけ動く。木といっしょに運ぶと宙に残る
        root = np.where(Y > gg, ~plant[old], False)
        root = plant[old] & (Y > gg) & (np.cumsum(root, axis=1) == 0)
        rooted = lambda src: (src >= 0) & (src < SY) & np.take_along_axis(root, np.clip(src, 0, SY - 1), 1)  # noqa: E731
        up = np.where(rooted(Y - cc), air, up)
        up = np.where((Y > H) & rooted(Y - dd), low, up)
        res = np.where(Y > H, up, old)
        # 皮の下を足す (上の 6 段は崖の石、その下は元の深い所の石)
        fill = (Y > gg - SKIN) & (Y <= H - SKIN)
        if fill.any():
            i, y = np.nonzero(fill)
            deep = old[np.arange(len(c)), np.maximum(gg[:, 0] - 7, 0)]
            # 張り出しの下だった列は、元の深い所が草や空のことがある。その列は岩で詰める
            bad = np.array([not any(k in s.split("[")[0] for k in ROCK_WORDS + ("dirt", "gravel", "sand", "bone_block", "ore", "ice")) for s in pal])[deep]
            res[i, y] = np.where((y > H[i, 0] - SKIN - 6) | bad[i], rocks(X[i, 0], Z[i, 0], y + y0, reg[i, 0], bio[i, 0], pid), deep[i])
        # 皮
        names = _W["names"]
        look = {int(s): pid(names[int(s)]) for s in np.unique(w["skin"][c]) if s >= 0}
        rk = w["rock"][c]
        for k in range(SKIN):
            y = H[:, 0] - k
            s = np.array([look.get(int(v), -1) for v in w["skin"][c, k]], np.int32)
            keep = old[np.arange(len(c)), np.maximum(gg[:, 0] - k, 0)]
            v = np.where(s >= 0, s, keep)
            if rk.any():
                v = np.where(rk, rocks(X[:, 0], Z[:, 0], y + y0, reg[:, 0], bio[:, 0], pid), v)
            # 薄い岩の下が空だった列を持ち上げたとき、皮の中に 1〜3 段のすき間を残さない
            # (高さがそのままの列も、写した皮に空が混じっていて元が空でないなら埋める)
            hole = (v == air) & ((dd[:, 0] > 0) | (keep != air)) & (k > 0)
            if hole.any():
                v = np.where(hole, rocks(X[:, 0], Z[:, 0], y + y0, reg[:, 0], bio[:, 0], pid), v)
            ok = y >= 0
            res[np.nonzero(ok)[0], y[ok]] = v[ok]
        # 草の生えない地面の上の草花は取る
        topn = res[np.arange(len(c)), H[:, 0]]
        soil = np.array([any(k in s.split("[")[0] for k in SOIL) for s in pal])[topn]
        # 元と同じ種類の地面なら、元から生えていた物はそのまま (骨の床の苔のじゅうたんなど)
        kind = np.unique([s.split("[")[0] for s in pal], return_inverse=True)[1]
        soil |= kind[topn] == kind[old[np.arange(len(c)), np.clip(gg[:, 0], 0, SY - 1)]]
        green = np.array([any(k in s.split("[")[0] for k in PLANTS) and not any(k in s for k in TRUNKS) for s in pal])
        run = np.ones(len(c), bool)
        for k in range(1, 16):
            y = np.minimum(H[:, 0] + k, SY - 1)
            v = res[np.arange(len(c)), y]
            run &= green[v]
            # 1 段の草が何段も積まれている所は 1 段だけ残す
            tall = np.array([any(k2 in s for k2 in ("tall", "large", "half=", "sugar_cane", "bamboo", "vine")) for s in pal])[v]
            res[np.arange(len(c)), y] = np.where(run & (~soil | ((k > 1) & ~tall)), air, v)
        # 薄い岩の屋根の下の空きが、皮の厚みで 1〜2 段に狭まったら埋める (元からその幅だった所はそのまま)
        ra, oa = res == air, old == air
        solid = ~ra & ~green[res]
        slit = np.zeros_like(ra)
        slit[:, 1:-1] = ra[:, 1:-1] & solid[:, :-2] & solid[:, 2:]
        two = ra[:, 1:-2] & ra[:, 2:-1] & solid[:, :-3] & solid[:, 3:]
        slit[:, 1:-2] |= two
        slit[:, 2:-1] |= two
        was = np.zeros_like(oa)
        was[:, 1:-1] = oa[:, 1:-1] & ~oa[:, :-2] & ~oa[:, 2:]
        two = oa[:, 1:-2] & oa[:, 2:-1] & ~oa[:, :-3] & ~oa[:, 3:]
        was[:, 1:-2] |= two
        was[:, 2:-1] |= two
        i, y = np.nonzero(slit & ~was & (Y < H) & (Y > H - 24))
        if len(i):
            res[i, y] = rocks(X[i, 0], Z[i, 0], y + y0, reg[i, 0], bio[i, 0], pid)
        # 建物ごと動かす列: 列をまるごと上下 (地下もいっしょに)
        wh = np.nonzero(w["whole"][c])[0]
        if len(wh):
            stone = pid("minecraft:stone")
            src = Y - dd[wh]
            res[wh] = np.where(src < 0, stone, np.take_along_axis(old[wh], np.clip(src, 0, SY - 1), 1))
        if aqua:
            res[np.isin(res, list(aqua)) & (Y > H)] = air
        # 池: 地面の上から水面まで水、その上の草花は取る
        tn = w["tarn"][c].astype(np.int32) - y0
        pd = np.nonzero(w["tarn"][c] > SEA)[0]
        if len(pd):
            a = res[pd]
            a = np.where((Y > H[pd]) & (Y <= tn[pd, None]), pid("minecraft:water[level=0]"), a)
            a = np.where((Y > tn[pd, None]) & (Y <= tn[pd, None] + 3) & np.isin(a, [i for i, s in enumerate(pal) if any(k in s for k in PLANTS)]), air, a)
            res[pd] = a
        _write(res, c, new, air)
    # 道のつなぎと門
    fx = [(k, p) for p in PAVE for k in range(T * T) if mine[k] and p[1][0] <= k % T + tx * T <= p[1][2] and p[1][1] <= k // T + tz * T <= p[1][3]] \
        if any(p[1][0] < (tx + 1) * T and p[1][2] >= tx * T and p[1][1] < (tz + 1) * T and p[1][3] >= tz * T for p in PAVE) else []
    fix = {}
    for k, (s, _, h) in fx:
        if s == "trail":
            # 幅 3、縁はところどころ欠ける。建物・木・道のある列は触らない
            n = (k * 2654435761 >> 11) % 10
            if w["made"].reshape(-1)[k] > 0 or not _near_line(k % T + tx * T, k // T + tz * T, 1.4 if n < 3 else 2.1):
                continue
            # 道の上の小さな岩 (まわりより 2 以上高い) は取る
            kx, kz = k % T, k // T
            med = int(np.median(g.reshape(T, T)[max(0, kz - 4):kz + 5, max(0, kx - 4):kx + 5]))
            top = int(g[k]) - med
            if top >= 2:
                fix.setdefault(k, []).append((-top, s))
                fix[k] += [(i, "minecraft:air") for i in range(1 - top, h + 1)]
                continue
        if h == 4 or _near_line(k % T + tx * T, k // T + tz * T):
            fix.setdefault(k, []).append((0, s))
            fix[k] += [(i, "minecraft:air") for i in range(1, h + 1)]
    for x, h, z, s in PUT:
        if x // T == tx and z // T == tz and mine[(z % T) * T + x % T]:
            fix.setdefault((z % T) * T + x % T, []).append((h, s))
    if fix:
        ks = np.array(sorted(fix))
        a = dense(ks)
        for i, k in enumerate(ks):
            for h, s in fix[k]:
                if s in ("cobble", "trail"):  # 鯨見の町の外の道は苔むした石畳
                    s = "minecraft:" + ("cobblestone", "mossy_cobblestone", "stone_bricks", "mossy_stone_bricks")[(int(k) * 2654435761 >> 13) % 4]
                a[i, g[k] + h] = pid(s)
        _write(a, ks, new, air)
    used = sorted({p for r in new if r is not None for _, p in r})
    remap = {p: i for i, p in enumerate(used)}
    new = [None if r is None else [(n, remap[p]) for n, p in r] for r in new]
    total = sum(1 + 2 * len(r) for r in new if r is not None)
    rf = np.flatnonzero(np.diff(np.concatenate(([0], (w["roof"] & mine).astype(np.int8), [0]))))
    info = {"tile": [tx, tz], "y0": y0, "palette": [pal[p] for p in used]}
    if len(rf):  # 地下の広間の屋根が地面の列 (ContinentAuthored.Tile.roofs): [始まり, 数, ...]
        info["roofs"] = np.stack([rf[::2], rf[1::2] - rf[::2]], 1).ravel().tolist()
    head = json.dumps(info, ensure_ascii=False).encode("utf-8")
    p = Path(out) / land / f"{tx}_{tz}.bin"
    p.parent.mkdir(parents=True, exist_ok=True)
    data = gzip.compress(alib.encode_tile(head, new, total), 9, mtime=0)
    for k in range(20):  # 検査や索引づくりが一時つかんでいると開けないので、待ってやり直す
        try:
            p.write_bytes(data)
            break
        except OSError:
            if k == 19:
                raise
            time.sleep(0.5)
    alib._TILE_CACHE.clear()
    return len(c)


def _write(a, ids, new, air):
    """立体の列 → (数, パレット) の並び"""
    n = a.shape[1] - np.argmax(a[:, ::-1] != air, axis=1)
    cut = np.ones(a.shape, bool)
    cut[:, 1:] = a[:, 1:] != a[:, :-1]
    cut &= np.arange(a.shape[1])[None] < n[:, None]
    i, y = np.nonzero(cut)
    v = a[i, y].tolist()
    ends = np.where(np.append(i[1:] == i[:-1], False), np.append(y[1:], 0), n[i])
    ln = (ends - y).tolist()
    s = np.searchsorted(i, np.arange(len(ids) + 1))
    for j, k in enumerate(ids):
        new[k] = list(zip(ln[s[j]:s[j + 1]], v[s[j]:s[j + 1]]))


def apply(work, out, procs=3):
    base = Path(work) / "base"
    jobs = [(*j, str(out)) for j in jobs_of(base)]
    t0 = time.time()
    share(work)
    tick("share")
    with Pool(procs, _load, (str(work),)) as pool:
        n = sum(pool.imap_unordered(apply_tile, jobs, chunksize=3))
    # 建った場所の記録の高さも、動かした分だけ直す
    p, raw = np.load(Path(work) / "plan.npz"), np.load(Path(work) / "raw.npz")
    lift = p["H"].astype(int) - raw["ground"]
    moved = 0
    for land in V.LANDS:
        idx = json.loads((base / land / "index.json").read_text(encoding="utf-8"))
        for e in idx["sites"]["entries"]:
            x, z = e["pos"][0] - ORG, e["pos"][2] - ORG
            if 0 <= x < SIZE and 0 <= z < SIZE and p["land"][z, x]:
                e["pos"][1] += int(lift[z, x])
                moved += int(lift[z, x] != 0)
        (Path(out) / land / "index.json").write_text(json.dumps(idx, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("sites moved", moved)
    print("columns rewritten", n, "tiles", len(jobs), round(time.time() - t0, 1), "s")


if __name__ == "__main__":
    a = sys.argv[1:]
    rev = BASE
    if "--base" in a:
        i = a.index("--base")
        rev = a[i + 1]
        del a[i:i + 2]
    if a[0] == "plan":
        plan(a[1], rev)
    elif a[0] == "ground":
        plan2(a[1])
    elif a[0] == "apply":
        apply(a[1], Path(a[2]) if len(a) > 2 else ROOT / REL)
    else:
        print(__doc__)
