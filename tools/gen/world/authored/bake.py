# -*- coding: utf-8 -*-
"""見どころの部品 (data/skyabyss/opening/poi_*.json) を、組み上がった区画へ直に焼き込む (scenes.py の始めに流れる)。

ゲームの中で建てる SiteJob と同じ置き方 (向き = yaw & 3、y 0 = 立つ高さ、台は rect の円、まわり 10 で地面へなじませる)。
区画の index.json の sites.entries にも書くので、ゲームは仕上げ (書き付け・宝箱の中身・印) だけをする。
場所を移した見どころの古い建物は erase で片付ける"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

import world as W

ROOT = Path(__file__).resolve().parents[4]
DATA = ROOT / "src/main/resources/data/skyabyss"
ORG = W.ORG

# 名前 (種類か名の id) -> (x, z, 向き[, 立つ高さ])。高さを書かなければ、まわりの地面の真ん中の値。向き 0 = 前が南 (+z)、1 = 西、2 = 北、3 = 東
BAKE = {
    "dungeon_deep_temple": (1676, 574, 0, 74), "drip_cave": (411, 556, 1), "twins_house": (501, 433, 2),
    "titan_anvil": (946, 1456, 2), "listening_ears": (656, -452, 1), "fallen_tower": (882, -764, 1), "calf_rest": (1018, -912, 2),
    "anchor_hill": (1430, 830, 2), "spiral_frost": (512, -1516, 2), "ash_hourglass": (506, 1326, 0), "lone_wing": (-1284, -442, 3),
    "moon_shell": (796, 782, 0), "stair_to_sky": (-1252, 906, 3), "ship_tree": (-1478, 1152, 1), "giant_torch": (1490, -1160, 2),
}


def blueprint(q):
    f = DATA / "opening" / ("poi_" + q["kind"] + ("__" + q["name"] if q.get("name") else "") + ".json")
    return json.loads(f.read_text(encoding="utf-8"))


def turn(x, z, rot):
    for _ in range(rot & 3):
        x, z = -z, x
    return x, z


def spot(H, x, z, r, reach=44, busy=None):
    """(x, z) の近くで、半径 r の円の高低差がいちばん小さい所 (海・道・ほかの建物は避ける)"""
    best = None
    yy, xx = np.ogrid[-r:r + 1, -r:r + 1]
    disk = xx * xx + yy * yy <= r * r
    for dz in range(-reach, reach + 1, 2):
        for dx in range(-reach, reach + 1, 2):
            X, Z = x + dx, z + dz
            h = H[Z - r - ORG:Z + r + 1 - ORG, X - r - ORG:X + r + 1 - ORG][disk]
            if h.min() < 65 or (busy is not None and busy[Z - r - ORG:Z + r + 1 - ORG, X - r - ORG:X + r + 1 - ORG][disk].any()):
                continue
            c = (h.max() - h.min()) + 0.02 * math.hypot(dx, dz) + h.std()
            if best is None or c < best[0]:
                best = (c, X, Z, int(h.max() - h.min()), int(np.median(h)))
    return best


def facing(H, x, z, y, deep):
    """前 (8〜26 先) がいちばん平らで、地下のある物は背の側が埋まっている向き"""
    out = []
    for rot in range(4):
        def g(lx, lz):
            a, c = turn(lx, lz, rot)
            return int(H[z + c - ORG, x + a - ORG]) + 1 - y
        f = [abs(g(a, k)) / (1 + k / 8) for k in range(8, 27, 3) for a in (-3, 0, 3)]
        s = sum(f) / len(f)
        if deep:
            lo = min(g(a, -k) for k in range(12, 62, 4) for a in (-12, 0, 12))
            s += max(0, -4 - lo) * 3
        out.append((s, rot))
    return min(out)[1]


def level(w, x, z, y, r, ring):
    """円 (半径 r) を高さ y - 1 の地面に、まわり ring でもとの地面へなじませる。地表の土や草の重なりはそのまま上下させる"""
    R = r + ring
    s = W.Site(w, (x, y, z), 0, R + 8)
    s.clear_trees(lambda a, b: math.hypot(a, b) <= r + 2)
    a, air = s.b.a, w.air
    c = s.r
    for dz in range(-R, R + 1):
        for dx in range(-R, R + 1):
            d = math.hypot(dx, dz)
            if d > R or not s.b.have[dz + c, dx + c]:
                continue
            old = int(w.H[z + dz - ORG, x + dx - ORG])
            t = min(1.0, max(0.0, (d - r) / ring))
            t = t * t * (3 - 2 * t)
            new = int(round((y - 1) * (1 - t) + old * t))
            if new == old:
                continue
            col = a[:, dz + c, dx + c]
            i, j = old - W.Y0, new - W.Y0
            skin, over = col[i - 3:i + 1].copy(), col[i + 1:i + 3].copy()
            deep = col[i - 5]
            if j > i:
                col[i - 3:j - 3] = deep
            else:
                col[j + 1:i + 1] = air
            col[j - 3:j + 1] = skin
            top = [q if W.Site.empty(w.names[q]) else air for q in over]
            col[j + 1:j + 3] = top
            if j < i:
                col[j + 3:i + 3] = air
            w.H[z + dz - ORG, x + dx - ORG] = new
    w.put(s.b)


def stamp(w, q, x, z, rot, y=None):
    bp = blueprint(q)
    x0, z0, x1, z1 = bp["meta"]["rect"]
    r = max(abs(v) for v in (x0, z0, x1, z1))
    yy, xx = np.ogrid[-r:r + 1, -r:r + 1]
    h = w.H[z - r - ORG:z + r + 1 - ORG, x - r - ORG:x + r + 1 - ORG][xx * xx + yy * yy <= r * r]
    y = y or int(np.median(h)) + 1
    low = min(c[1] for c in bp["blocks"])
    if rot < 0:
        rot = facing(w.H, x, z, y, low < -4)
    level(w, x, z, y, r + 1, 10)
    pal = bp["palette"]
    R = max(max(abs(c[0]), abs(c[2])) for c in bp["blocks"]) + 2
    s = W.Site(w, (x, y, z), rot, R)
    # 部品の草と土は、その土地の地表に合わせる (ゲームの SiteJob と同じ)
    soil = {"minecraft:grass_block", "minecraft:dirt", "minecraft:grass_block[snowy=false]"}
    green = "grass_block" in (s.get(0, -1, r) or "")
    for bx, by, bz, i in bp["blocks"]:
        if by < 0 and by > -4 and pal[i] in soil:
            continue
        if not green and by >= 0 and W.Site.empty(pal[i]) and pal[i] != "minecraft:air" and "carpet" not in pal[i]:
            continue
        s.put(bx, by, bz, pal[i])
    s.connect()
    w.put(s.b)
    return (x, y, z), rot


def erase(w, q, pos, yaw):
    """場所を移した見どころの古い建物を消し、地面を埋め戻す"""
    bp = blueprint(q)
    R = max(max(abs(c[0]), abs(c[2])) for c in bp["blocks"]) + 2
    s = W.Site(w, tuple(pos), yaw, R)
    a, air = s.b.a, w.air
    grass, dirt, stone = (w.id("minecraft:" + n) for n in ("grass_block[snowy=false]", "dirt", "stone"))
    for bx, by, bz, _ in sorted(bp["blocks"], key=lambda c: c[1]):
        p = s._at(bx, by, bz)
        if p:
            a[p[:3]] = air if by >= 0 else grass if by == -1 else dirt if by > -4 else stone
    w.put(s.b)


def owner(w, folder, x, z):
    for t, X, Z in w.each(x, z, x + 1, z + 1):
        if t.cols[(z - Z) * W.T + x - X] is not None:
            return t.path.parent.name
    return None


def run(w, folder, only=None, lands=None):
    """lands を渡すと、その土地の分だけ (土地ごとに別のプロセスで流せる。ファイルは土地ごとに分かれている)"""
    folder = Path(folder)
    pois = json.loads((DATA / "continent/pois.json").read_text(encoding="utf-8"))
    idx = {land: json.loads((folder / land / "index.json").read_text(encoding="utf-8")) for land in W.LANDS}
    for k, q in enumerate(pois):
        name = q.get("name") or q["kind"]
        if name not in BAKE or (only and name not in only):
            continue
        x, z, rot, *y = BAKE[name]
        for land in lands or W.LANDS:  # 古い建物
            for e in [e for e in idx[land]["sites"]["entries"] if e["kind"] == "poi" and e["index"] == k]:
                if math.hypot(e["pos"][0] - x, e["pos"][2] - z) > 200:
                    erase(w, q, e["pos"], e["yaw"])
                    print("  bake: erased the old", name, e["pos"])
                idx[land]["sites"]["entries"].remove(e)
        land = owner(w, folder, x, z)
        if land is None:
            continue
        pos, rot = stamp(w, q, x, z, rot, *y)
        idx[land]["sites"]["entries"].append({"kind": "poi", "index": k, "pos": list(pos), "yaw": rot})
        print(f"  bake {name}: {land} {pos} yaw {rot}")
    return idx


def save_index(folder, idx, lands=None):
    for land, d in idx.items():
        if lands and land not in lands:
            continue
        (Path(folder) / land / "index.json").write_bytes((json.dumps(d, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
