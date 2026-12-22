# -*- coding: utf-8 -*-
"""入っている効果音を耳の代わりに検める (sounds.json にあるもの全部。約 1 分)。

1. 組み込み: sounds.json のファイルがあるか、使われない ogg、コードが登録した出来事に音があるか、モノラルか (立体の音はモノラルでないと定位しない)
2. 波形: 割れ、無音、末尾のぷつり (鳴り終わる前に切れる)、頭の遅れ (0.12 秒以上あとで鳴り始める)、大きさの外れ (種類ごとの中央値から 9 dB)
3. 似すぎる音: 別の出来事なのに、帯域の形 (64 帯 × 時間 12) がほとんど同じ組
使い方 (リポジトリ直下で): python -I tools/gen/lumina/check_se.py [--similar 0.985] [--list]
"""
import glob
import json
import os
import re
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import soundfile as sf

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
ASSETS = os.path.join(ROOT, "src", "main", "resources", "assets")


def measure(p):
    y, sr = sf.read(p, always_2d=True)
    ch = y.shape[1]
    m = y.mean(axis=1)
    pk = float(np.abs(y).max()) if len(y) else 0.0
    if pk < 1e-4:
        return dict(p=p, ch=ch, peak=pk, dur=len(m) / sr)
    env = np.abs(m)
    on = np.nonzero(env > pk * 0.05)[0]
    act = m[env > pk * 0.02]
    k = max(1, int(0.004 * sr))
    n = 12
    seg = np.array_split(m, n)
    ed = np.geomspace(60, sr / 2 * 0.95, 65)
    F = []
    for s in seg:
        sp = np.abs(np.fft.rfft(s * np.hanning(len(s)), max(4096, len(s)))) ** 2
        fr = np.fft.rfftfreq(max(4096, len(s)), 1 / sr)
        F.append([sp[(fr >= a) & (fr < b)].sum() for a, b in zip(ed, ed[1:])])
    F = np.log10(np.array(F) + 1e-9)
    F = np.maximum(F, F.max() - 6)
    F = F - F.mean()
    return dict(p=p, ch=ch, peak=pk, clip=int((np.abs(y) > 0.995).sum()), dur=len(m) / sr, start=on[0] / sr,
                tail=float(env[-k:].max() / pk), rms=float(20 * np.log10(np.sqrt(np.mean(act ** 2)) + 1e-9)),
                feat=(F / (np.linalg.norm(F) + 1e-9)).ravel().astype(np.float32))


def main(argv):
    sim = float(argv[argv.index("--similar") + 1]) if "--similar" in argv else 0.985
    use, miss = defaultdict(set), []
    for jp in glob.glob(os.path.join(ASSETS, "*", "sounds.json")):
        ns = os.path.basename(os.path.dirname(jp))
        with open(jp, encoding="utf-8") as f:
            for ev, e in json.load(f).items():
                for s in e["sounds"]:
                    d = s if isinstance(s, dict) else {"name": s}
                    if d.get("type") == "event":
                        continue
                    n, path = d["name"].split(":", 1) if ":" in d["name"] else ("minecraft", d["name"])
                    p = os.path.normpath(os.path.join(ASSETS, n, "sounds", path + ".ogg"))
                    (use[p].add(ns + ":" + ev) if os.path.exists(p) else miss.append(ns + ":" + ev + " → " + d["name"]))
    disk = {os.path.normpath(p) for p in glob.glob(os.path.join(ASSETS, "*", "sounds", "**", "*.ogg"), recursive=True)}
    print("ファイル %d・使っている %d・欠け %d %s・使われない %d %s" % (len(disk), len(use), len(miss), miss[:4], len(disk - set(use)),
                                                         [os.path.basename(x) for x in sorted(disk - set(use))[:6]]))
    evs = {e for v in use.values() for e in v}
    code = set()
    for jf in glob.glob(os.path.join(ROOT, "src", "main", "java", "jp", "revati", "skyabyss", "registry", "*Sounds.java")):
        with open(jf, encoding="utf-8") as f:
            code |= set(re.findall(r'= register\("([a-z0-9_.]+)"\)', f.read()))
    print("コードの出来事 %d・音のないもの %s" % (len(code), sorted(c for c in code if not any(e.split(":", 1)[1] == c for e in evs))[:8]))
    ps = sorted(p for p in use if os.sep + "music" + os.sep not in p)
    with ProcessPoolExecutor(3) as ex:
        R = list(ex.map(measure, ps, chunksize=16))
    name = lambda r: os.path.relpath(r["p"], ASSETS).replace(os.sep, "/").replace("/sounds/se/", ":").replace(".ogg", "")  # noqa: E731
    silent = [name(r) for r in R if "rms" not in r]
    R = [r for r in R if "rms" in r]
    loops = lambda r: any(w in r["p"] for w in ("_loop", "ambient", "presence", "drone"))  # noqa: E731
    med = float(np.median([r["rms"] for r in R]))
    rows = (("無音", silent), ("ステレオ", [name(r) for r in R if r["ch"] > 1]), ("割れ", [name(r) for r in R if r["clip"] > 3]),
            ("末尾のぷつり", ["%s %.2f" % (name(r), r["tail"]) for r in R if r["tail"] > 0.12 and not loops(r)]),
            ("頭の遅れ", ["%s %.2f" % (name(r), r["start"]) for r in R if r["start"] > 0.12 and not loops(r)]),
            ("大きすぎ", ["%s %.0f" % (name(r), r["rms"]) for r in R if r["rms"] > med + 11]), ("小さすぎ", ["%s %.0f" % (name(r), r["rms"]) for r in R if r["rms"] < med - 14]))
    for t, l in rows:
        print("%s %d %s" % (t, len(l), l if "--list" in argv else l[:6]))
    X = np.stack([r["feat"] for r in R])
    C = X @ X.T
    par = list(range(len(R)))

    def find(i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i
    ev = [min(use[r["p"]]) for r in R]
    n = 0
    for i, j in np.argwhere(np.triu(C, 1) > sim):
        if ev[i] != ev[j]:
            n += 1
            par[find(i)] = find(j)
    g = defaultdict(set)
    for i in range(len(R)):
        g[find(i)].add(ev[i])
    big = sorted((sorted(v) for v in g.values() if len(v) > 1), key=len, reverse=True)
    print("似すぎる組 (%.3f): %d 組・まとまり %d・音 %d (大きさの中央値 %.1f dB)" % (sim, n, len(big), sum(map(len, big)), med))
    for v in big if "--list" in argv else big[:14]:
        print("  ", len(v), " ".join(x.split(":", 1)[1] for x in v[:9]))


if __name__ == "__main__":
    main(sys.argv[1:])
