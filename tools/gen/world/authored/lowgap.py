# -*- coding: utf-8 -*-
"""灰の地の岩の下の、くぐれない 1〜2 段のすき間を岩で埋める (ゲームの自己テスト "continent overhangs" と同じ見方)。scenes.py の最後が呼ぶ。

    python -X utf8 tools/gen/world/authored/lowgap.py <区画のフォルダ>      一つで流すとき
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import world as W  # noqa: E402

ROCKS = {"minecraft:" + k for k in ("basalt", "blackstone", "tuff", "smooth_basalt", "stone", "andesite", "deepslate", "magma_block")}
KEEP = {"poi": 48, "secret": 48, "town": 130, "hamlet": 75}


def run(w, land, idx, keys=None):
    """見どころ・町の近くは、建てた屋根や庇があるので触らない"""
    near = [(e["pos"][0], e["pos"][2], KEEP.get(e["kind"], 40)) for d in idx.values() for e in d["sites"]["entries"]]
    n = 0
    for key in keys or [k for k, v in w.owner.items() if v[0] == land]:
        tx, tz = (int(q) * W.T for q in key.split("_"))
        b = w.box(tx, tz, tx + W.T, tz + W.T)
        a = b.a
        rock = np.array([s.split("[")[0] in ROCKS for s in w.names])[a]
        air = a == w.air
        solid = np.array([not W.Site.empty(s) for s in w.names])[a]
        free = np.ones(a.shape[1:], bool)
        X, Z = np.meshgrid(np.arange(tx, tx + W.T), np.arange(tz, tz + W.T))
        for x, z, r in near:
            free &= np.maximum(np.abs(X - x), np.abs(Z - z)) > r
        top = a.shape[0] - 1 - np.argmax(solid[::-1], 0)
        Y = np.arange(a.shape[0])[:, None, None]
        under = np.zeros_like(rock)
        under[3:] = rock[3:] & air[2:-1] & (solid[1:-2] | (air[1:-2] & solid[:-3]))
        under &= free & (Y > top - 16)
        for y, z, x in np.argwhere(under):
            a[y - 1, z, x] = a[y, z, x]
            if air[y - 2, z, x]:
                a[y - 2, z, x] = a[y, z, x]
            n += 1
        w.put(b)
    return n


def part(args):
    """区画をいくつか (区画ごとに別のファイルなので、別のプロセスで流せる)"""
    folder, keys = args
    w = W.World(folder, None)
    idx = {n: json.loads((folder / n / "index.json").read_text(encoding="utf-8")) for n in W.LANDS}
    n = run(w, "ember", idx, keys)
    w.save()
    return n


if __name__ == "__main__":
    from multiprocessing import Pool
    folder = Path(sys.argv[1])
    keys = [k for k, v in W.World(folder, None).owner.items() if v == ["ember"]]
    with Pool(4) as pool:
        print("埋めた所", sum(pool.imap_unordered(part, [(folder, [k]) for k in keys])))
