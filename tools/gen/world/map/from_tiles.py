# -*- coding: utf-8 -*-
"""旅の地図の元 (.smap) を、前もって組んだ土地の区画から作り直す (ゲームを立てない。約 1 分)。

使い方: python -X utf8 tools/gen/world/map/from_tiles.py [--check]
  海 (組んでいない列) と生物群系は前の書き出し (run/shots/map_dump/dumps/map_*_*.smap) のまま、組んだ列だけ区画の中身に置き換える。
  そのあと render_map.py --tiles で絵にする。--check は書かずに、前の書き出しと同じ列の割合だけを出す。
"""
import gzip
import json
import re
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve()
ROOT = HERE.parents[4]
sys.path[:0] = [str(HERE.parent), str(HERE.parents[1] / "authored")]
import alib  # noqa: E402
import render_map  # noqa: E402

DUMPS = ROOT / "run/shots/map_dump/dumps"
LANDS = ("meadow", "outskirts", "whale", "tide", "storm", "ember")
T = 256
# 真上から見て飛ばすブロック (MapDump.skip と同じ考え: 置き換えられる草・地図の色の無い物)
SKIP = re.compile(r"^(air|cave_air|void_air|short_grass|tall_grass|fern|large_fern|dead_bush|vine|glow_lichen|hanging_roots|light|structure_void|"
                  r"(.*_)?glass|(.*_)?glass_pane|(.*)?torch|(.*)?wall_torch|ladder|(.*_)?rail|rail|lever|(.*)?_button|tripwire|tripwire_hook|"
                  r"redstone_wire|repeater|comparator|flower_pot|potted_.*|(.*_)?candle|(.*_)?head|(.*_)?skull|chain|iron_bars|barrier|cake|end_rod)$")
WATER = re.compile(r"^(water|bubble_column|kelp|kelp_plant|seagrass|tall_seagrass)$")


def regions():
    b = gzip.decompress((ROOT / "src/main/resources/data/skyabyss/continent/region.bin").read_bytes())
    n = int.from_bytes(b[4:8], "big")
    return np.frombuffer(b[20:], dtype=np.uint8).reshape(n, n)


def tile(job):
    """区画 → (上の面の名前の番号, 高さ, 水の深さ, 底, 名前, 組んだ列)"""
    land, tx, tz = job
    y0, pal, cols = alib.read_tile(land, tx, tz)
    names = [s.split("[")[0] for s in pal]
    short = [s.replace("minecraft:", "") for s in names]
    skip = [bool(SKIP.match(s)) for s in short]
    wat = [bool(WATER.match(s)) for s in short]
    top = np.zeros(T * T, np.int32)
    y = np.zeros(T * T, np.int16)
    depth = np.zeros(T * T, np.uint8)
    floor = np.zeros(T * T, np.int32)
    have = np.zeros(T * T, bool)
    for c, runs in enumerate(cols):
        if not runs:
            continue
        have[c] = True
        yy = y0 + sum(n for n, _ in runs)
        i = len(runs) - 1
        while i > 0 and skip[runs[i][1]]:
            yy -= runs[i][0]
            i -= 1
        top[c], y[c] = runs[i][1], yy - 1
        if wat[runs[i][1]]:
            d = 0
            while i > 0 and wat[runs[i][1]]:
                d += runs[i][0]
                i -= 1
            depth[c], floor[c] = min(255, d), runs[i][1]
    alib._TILE_CACHE.clear()
    return land, tx, tz, names, [a.reshape(T, T) for a in (top, y, depth, floor, have)]


def main():
    check = "--check" in sys.argv
    maps = {p: render_map.load_smap(p) for p in sorted(DUMPS.glob("map_*_*.smap")) if p.stem.count("_") == 2}
    for m in maps.values():
        for k in ("top", "y", "depth", "floor", "biome"):
            m[k] = m[k].copy()
        m["ids"] = {b: i for i, b in enumerate(m["blocks"])}
    reg = regions()
    jobs = []
    for land in LANDS:
        for p in sorted((alib.OUT_DIR / land).glob("*.bin")):
            tx, tz = map(int, p.stem.split("_"))
            jobs.append((land, tx, tz))
    same = total = near = 0
    with Pool(3) as pool:
        for land, tx, tz, names, (top, y, depth, floor, have) in pool.imap_unordered(tile, jobs):
            x0, z0 = tx * T, tz * T
            zi = np.clip((np.arange(T) + z0 + 2000) // 4, 0, 999)
            xi = np.clip((np.arange(T) + x0 + 2000) // 4, 0, 999)
            mine = have & (reg[zi][:, xi] == LANDS.index(land))
            for m in maps.values():
                ax, bx = max(x0, m["x0"]), min(x0 + T, m["x0"] + m["w"])
                az, bz = max(z0, m["z0"]), min(z0 + T, m["z0"] + m["h"])
                if ax >= bx or az >= bz:
                    continue
                s = (slice(az - z0, bz - z0), slice(ax - x0, bx - x0))
                d = (slice(az - m["z0"], bz - m["z0"]), slice(ax - m["x0"], bx - m["x0"]))
                k = mine[s]
                ids = np.array([m["ids"].setdefault(n, len(m["ids"])) for n in names], np.uint16)
                t = ids[top[s]]
                same += int((m["top"][d][k] == t[k]).sum())
                near += int((abs(m["y"][d][k].astype(int) - y[s][k]) <= 1).sum())
                total += int(k.sum())
                m["top"][d] = np.where(k, t, m["top"][d])
                m["y"][d] = np.where(k, y[s], m["y"][d])
                m["depth"][d] = np.where(k, depth[s], m["depth"][d])
                m["floor"][d] = np.where(k, ids[floor[s]], m["floor"][d])
    print(f"columns {total}: same block {same / total:.3f}, same height {near / total:.3f}")
    if check:
        return
    for p, m in maps.items():
        head = {k: m[k] for k in ("name", "x0", "z0", "w", "h", "biomes")}
        head["blocks"] = list(m["ids"])
        hb = json.dumps(head).encode("utf-8")
        body = b"".join(np.ascontiguousarray(m[k]).astype(t).tobytes() for k, t in (("top", "<u2"), ("y", "<i2"), ("depth", "u1"), ("floor", "<u2"), ("biome", "u1")))
        p.write_bytes(gzip.compress(b"SKYMAP01" + len(hb).to_bytes(4, "big") + hb + body, 6, mtime=0))
    print("wrote", len(maps), "smap")


if __name__ == "__main__":
    main()
