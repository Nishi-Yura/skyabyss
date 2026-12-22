# -*- coding: utf-8 -*-
"""動きの中の「がくつき」を探す: 0.12 秒以内に大きく行って戻る鍵 (別々の道具が足した鍵が混ざった跡)、0.1 秒未満で 300 度以上の逆回り。
    python -X utf8 tools/audit/check_anim_jitter.py [--list]
溜めの震え (小さい往復) は数えない: 回転 25 度・位置 5 単位 (1/16 ブロック) 以上の往復だけを見る。
"""
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_anim_loops as C  # noqa: E402

LIM = {"rotation": 25.0, "position": 5.0}


def scan(a):
    out = []
    for b, c, ch in C.channels(a):
        if c not in LIM or C.vector(ch) is not None:
            continue
        ks = []
        for k, v in ch.items():
            w = v if isinstance(v, list) else C.vector(v)
            if w is not None and all(isinstance(x, (int, float)) for x in w):
                ks.append((float(k), w))
        ks.sort(key=lambda q: q[0])
        for i in range(1, len(ks) - 1):
            (t0, p), (t1, q), (t2, r) = ks[i - 1:i + 2]
            for ax in range(3):
                d1, d2 = q[ax] - p[ax], r[ax] - q[ax]
                if t2 - t0 <= 0.121 and d1 * d2 < 0 and min(abs(d1), abs(d2)) >= LIM[c]:
                    out.append((round(min(abs(d1), abs(d2)), 1), b, c, "xyz"[ax], t0, t1, t2, "往復"))
        if c == "rotation":
            for (t0, p), (t1, q) in zip(ks, ks[1:]):
                for ax in range(3):
                    turn = abs(q[ax] - p[ax])
                    if t1 - t0 <= 0.011 and min(turn % 360, 360 - turn % 360) < 1:
                        continue  # 一周ぶんの戻し (見た目は同じ姿)
                    if t1 - t0 < 0.1 and turn >= 300:
                        out.append((round(abs(q[ax] - p[ax])), b, c, "xyz"[ax], t0, t1, t1, "逆回り"))
    return out


def main():
    n = 0
    for f in sorted(glob.glob("src/main/resources/assets/skyabyss/animations/**/*.json", recursive=True)):
        for an, a in json.load(open(f, encoding="utf8"))["animations"].items():
            got = scan(a)
            if got:
                n += 1
                if "--list" in sys.argv:
                    m = max(got)
                    print(f"{os.path.basename(f)[:-15]}:{an.split('.')[-1]} {len(got)} か所 最大 {m[0]} {m[1]}.{m[2]}.{m[3]} {m[4]:.2f}→{m[5]:.2f}→{m[6]:.2f} {m[7]}")
    print("がくつく動き", n)


if __name__ == "__main__":
    main()
