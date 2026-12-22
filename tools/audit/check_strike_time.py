# -*- coding: utf-8 -*-
"""技のダメージの時刻 (Java の <技>_WARN / _TELL / _WINDUP) と、動きがいちばん速い瞬間のずれを見る。
    python -X utf8 tools/audit/check_strike_time.py [しきい値の秒 (既定 0.18)]
ずれの向き: + は動きが遅い (当たったあとに振る)、- は早い (振り終えてから当たる)。
光線・地割れのように体の動きと関係なく出る技も出るので、最後は tools/sheets/anim_preview.py の「<技>@<秒>」で見る。
"""
import glob
import json
import os
import re
import sys
from multiprocessing import Pool

import numpy as np

sys.path[:0] = ["tools/sheets", "tools/audit"]
import anim_preview as P  # noqa: E402

A = "src/main/resources/assets/skyabyss/"


def cues():
    C = {}
    for f in glob.glob("src/main/java/jp/revati/skyabyss/**/*.java", recursive=True):
        x = open(f, encoding="utf8").read()
        K = dict(re.findall(r"\bint ([A-Z_0-9]+) *= *(\d+)", x))
        i = re.sub(r"(?<!^)(?=[A-Z])", "_", os.path.basename(f)[:-5]).lower()
        p = A + f"animations/entity/{i}.animation.json"
        if not K or not os.path.exists(p):
            continue
        m = i if os.path.exists(A + f"lowpoly/{i}.json") else i + "_c0"
        if not os.path.exists(A + f"lowpoly/{m}.json"):
            continue
        for an, a in json.load(open(p, encoding="utf8"))["animations"].items():
            s = an.split(".")[-1]
            c = next((s.upper() + z for z in ("_WARN", "_TELL", "_WINDUP") if s.upper() + z in K), None)
            if c and a.get("loop") is not True:
                C[m, s] = int(K[c]) / 20
    return C


def job(q):
    (n, an), hit = q
    m = P.Model(n)
    a = m.anims[an]
    L = a.get("animation_length") or 1
    T = np.arange(0, L + .001, .05)
    c = np.array([[w.mean(0) for w in m.world(a, t)] for t in T])
    v = np.sort(np.linalg.norm(np.diff(c, axis=0), axis=2), axis=1)[:, -3:].mean(1)
    k = int(v.argmax())
    near = [i for i in range(len(v)) if abs(T[i] + .025 - hit) <= .15]
    share = float(v[near].max() / v.max()) if near else 0.0
    return n, an, hit, round(float(L), 2), round(float(T[k] + .025), 2), round(share, 2)


if __name__ == "__main__":
    lim = float(sys.argv[1]) if len(sys.argv) > 1 else .18
    with Pool(3) as p:
        R = p.map(job, list(cues().items()), chunksize=4)
    bad = [r for r in R if abs(r[4] - r[2]) > lim and r[5] < .6]
    print("合図のある技", len(R), "ずれ", len(bad))
    for n, an, hit, L, t, s in sorted(bad, key=lambda r: r[5]):
        print(f"{n}:{an} 当たり {hit:.2f} 最速 {t:.2f} (長さ {L}) 当たりの速さ {s:.0%}")
