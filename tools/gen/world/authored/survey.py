# -*- coding: utf-8 -*-
"""組んだ土地 (authored) 全体を、ゲームを立てずに 2 次元の図にする (4000 × 4000、1 ブロック 1 点)。

    python -I tools/gen/world/authored/survey.py <出力の .npz>

ゲームの ContinentAuthored.merge と同じ決まりで、二つの土地にまたがる区画は、列ごとにその地域の土地の列を使う。
図: ground 地面の上面の Y (組んでいない列は -9999)・surf 地面の上面のブロック (names の番号)・water 水面の Y (無ければ -9999)・
made 人の作ったブロックの数・madelo その一番下の Y・tree 木の部品の有無・head 地面のすぐ上の空き (最大 60)・
owner どの土地の列か・biome / region (図の升を近い升で)。
"""
import gzip
import json
import struct
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import alib  # noqa: E402
import check_land as C  # noqa: E402

ROOT = Path(__file__).resolve().parents[4]
RES = ROOT / "src/main/resources/data/skyabyss/continent"
T = 256
SIZE = 4000
ORG = -2000
NONE = -9999
LANDS = ("meadow", "outskirts", "whale", "tide", "storm", "ember")  # region の番号の並び

MADE = ("brick", "plank", "slab", "stairs", "_wall", "fence", "lantern", "torch", "sign", "door", "glass", "wool", "carpet",
        "barrel", "chest", "bed", "campfire", "chain", "banner", "candle", "hay_block", "composter", "cauldron", "smithing",
        "anvil", "loom", "table", "furnace", "smoker", "bell", "ladder", "scaffolding", "stripped_", "polished_", "chiseled",
        "smooth_stone", "smooth_quartz", "quartz", "copper", "iron_block", "gold_block", "bookshelf", "lectern", "skyabyss:", "concrete")
NOT_MADE = ("bedrock", "_ore", "moss_carpet", "copper_ore", "concrete_powder")  # concrete_powder は灰の砂丘
TREE = ("_leaves", "_log", "_wood", "wart_block", "shroomlight", "_stem", "vine", "mushroom_block")


def grid(name):
    b = gzip.decompress((RES / f"{name}.bin").read_bytes())
    size, scale, ox, oz = struct.unpack(">4i", b[4:20])
    g = np.frombuffer(b[20:], dtype=np.uint8).reshape(size, size)
    i = np.clip((np.arange(SIZE) + scale // 2) // scale, 0, size - 1)
    return g[np.ix_(i, i)]


def flags(pal, words, no=()):
    out = []
    for s in pal:
        n = s.split("[")[0]
        out.append(any(w in n for w in words) and not any(w in n for w in no))
    return out


def scan(job):
    land, tx, tz = job
    y0, pal, cols = alib.read_tile(land, tx, tz)
    gnd = [C.is_ground(s) for s in pal]
    air = [s.endswith(":air") for s in pal]
    wat = [s.startswith("minecraft:water") for s in pal]
    tree = flags(pal, TREE)
    made = [m and not t for m, t in zip(flags(pal, MADE, NOT_MADE), tree)]
    a = {k: np.full(T * T, NONE, dtype=np.int16) for k in ("ground", "surf", "water", "madelo")}
    a["made"] = np.zeros(T * T, dtype=np.int16)
    a["tree"] = np.zeros(T * T, dtype=bool)
    a["head"] = np.full(T * T, 60, dtype=np.int16)
    a["cave"] = np.zeros(T * T, dtype=bool)
    # 1 度目: 地面 (張り出しの下) と、いちばん上の固い所の両方を取る
    low = np.full(T * T, NONE, dtype=np.int32)
    upp = np.full(T * T, NONE, dtype=np.int32)
    for c, runs in enumerate(cols):
        if runs is None:
            continue
        # 地面: 下から数えて、4 以上の空きの上に乗った 24 未満の岩 (張り出し) は地面と見ない (check_land と同じ)
        y = y0
        last, below, gap_from, air_n = y0 - 1, 0, None, 0
        for ln, p in runs:
            if gnd[p]:
                if air_n >= 4 and last >= y0:
                    below, gap_from = last, y
                last, air_n = y + ln - 1, 0
            elif air[p]:
                air_n += ln
            elif made[p]:
                a["made"][c] += ln
                if a["madelo"][c] == NONE:
                    a["madelo"][c] = y
            if tree[p]:
                a["tree"][c] = True
            if wat[p]:
                a["water"][c] = y + ln - 1
            y += ln
        upp[c] = last
        low[c] = below if gap_from is not None and last - gap_from < 24 else last
    # 下のほうを選んだ列でも、上のほうがまわりの地面の高さなら、そこは地下の広間の屋根 (地面は上)
    m = np.where(low == NONE, 0, low).reshape(T, T)[::4, ::4]
    around = np.repeat(np.repeat(nd.median_filter(m, 25, mode="nearest"), 4, 0), 4, 1).reshape(-1)
    roof = (low != upp) & (np.abs(upp - around) < np.abs(low - around)) & (around - low > 6)
    gy = np.where(roof, upp, low)
    # 下が道の土なら、道をまたぐ岩の門・張り出し (地面は下の道)
    lowp = np.zeros(T * T, dtype=bool)
    road = np.array([s.split("[")[0].endswith("dirt_path") for s in pal])
    for c in np.nonzero(roof)[0]:
        y = y0
        for ln, p in cols[c]:
            if y <= low[c] < y + ln:
                lowp[c] = road[p]
                break
            y += ln
    roof &= ~nd.binary_dilation(lowp.reshape(T, T), np.ones((3, 3), bool), 7).reshape(-1)
    gy = np.where(roof, upp, low)
    a["roof"] = roof
    for c, runs in enumerate(cols):
        if runs is None:
            continue
        last = int(gy[c])
        lp, y = -1, y0
        for ln, p in runs:
            if y <= last <= y + ln - 1:
                lp = p
            # 地面のすぐ下 (3〜45) に空き・水があれば地下の部屋
            if (air[p] or wat[p]) and y + ln - 1 < last - 2 and y + ln - 1 > last - 46 and ln >= 2:
                a["cave"][c] = True
            y += ln
        a["ground"][c], a["surf"][c] = last, lp
        y = y0
        for ln, p in runs:
            if y > last and not air[p] and not wat[p] and ("leaves" not in pal[p]):
                a["head"][c] = min(60, y - last - 1)
                if y > last + 1 or made[p] or gnd[p]:
                    break
            y += ln
    return job, pal, {k: v.reshape(T, T) for k, v in a.items()}


def survey(procs=10):
    region, biome = grid("region"), grid("biome")
    jobs = []
    for land in LANDS:
        jobs += [(land, *t) for t in json.loads((alib.OUT_DIR / land / "index.json").read_text(encoding="utf-8"))["tiles"]]
    out = {k: np.full((SIZE, SIZE), NONE, dtype=np.int16) for k in ("ground", "surf", "water", "madelo")}
    out["made"] = np.zeros((SIZE, SIZE), dtype=np.int16)
    out["tree"] = np.zeros((SIZE, SIZE), dtype=bool)
    out["head"] = np.full((SIZE, SIZE), 60, dtype=np.int16)
    owner = np.full((SIZE, SIZE), 255, dtype=np.uint8)
    names, index = [], {}
    with Pool(procs) as pool:
        for (land, tx, tz), pal, a in pool.imap_unordered(scan, jobs, chunksize=2):
            li = LANDS.index(land)
            remap = np.zeros(len(pal), dtype=np.int16)
            for i, s in enumerate(pal):
                n = s.split("[")[0].replace("minecraft:", "")
                if n not in index:
                    index[n] = len(names)
                    names.append(n)
                remap[i] = index[n]
            X, Z = tx * T - ORG, tz * T - ORG
            x0, x1, z0, z1 = max(X, 0), min(X + T, SIZE), max(Z, 0), min(Z + T, SIZE)
            if x0 >= x1 or z0 >= z1:
                continue
            s = (slice(z0, z1), slice(x0, x1))
            q = (slice(z0 - Z, z1 - Z), slice(x0 - X, x1 - X))
            cov = a["ground"][q] != NONE
            take = cov & ((region[s] == li) | (owner[s] == 255))
            for k in out:
                v = a[k][q]
                if k == "surf":
                    v = np.where(v >= 0, remap[np.maximum(v, 0)], NONE)
                out[k][s] = np.where(take, v, out[k][s])
            owner[s] = np.where(take, li, owner[s])
    out.update(owner=owner, region=region, biome=biome, names=np.array(names))
    return out


if __name__ == "__main__":
    r = survey()
    np.savez_compressed(sys.argv[1], **r)
    print("covered", round(float((r["owner"] != 255).mean()), 3), "names", len(r["names"]))
