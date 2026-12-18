# -*- coding: utf-8 -*-
"""Flight Recorder の記録 (.jfr) から、重い所を短く並べる。

    python -X utf8 -I tools/dev/jfr_top.py <file.jfr> [件数]

スレッドの組 (描く = Render thread、サーバー = Server thread、地形 = Worker-Main など) ごとに
- 標本の数 (10 ms ごとの採り)
- 自分の中で時間を使った関数 (self) の上位
- この mod (jp.revati) の関数で、呼び出しの中に入っていた数 (inclusive) の上位
を出す。最後に、鍵 (synchronized) の取り合いで待った時間の合計を、鍵のクラスと待った所 (この mod の関数) ごとに出す。
native: GL ドライバーなど Java の外にいた標本 (jdk.NativeMethodSample) の数。JDK の jfr コマンドが要る。
"""
import json
import subprocess
import sys
from collections import Counter, defaultdict


def group(thread):
    t = thread or "?"
    if t.startswith("Render thread"):
        return "render"
    if t.startswith("Server thread"):
        return "server"
    if t.startswith("Worker-Main") or t.startswith("Worker-"):
        return "worker"
    if "IO" in t or "Download" in t:
        return "io"
    return "other"


def name(frame):
    m = frame.get("method", {})
    cls = m.get("type", {}).get("name", "?").replace("/", ".")
    return cls.split(".")[-1] if not cls.startswith("jp.revati") else cls.replace("jp.revati.skyabyss.", ""), m.get("name", "?")


def main(argv):
    path = argv[0]
    top = int(argv[1]) if len(argv) > 1 else 12
    raw = subprocess.run(["jfr", "print", "--json", "--stack-depth", "256", "--events",
                          "jdk.ExecutionSample,jdk.NativeMethodSample,jdk.JavaMonitorEnter", path],
                         capture_output=True, check=True).stdout
    every = json.loads(raw.decode("utf-8", "replace"))["recording"]["events"]
    # Java の外 (GL ドライバーなど) にいた標本も、そこへ入った Java の呼び出しの形で数える
    events = [e for e in every if e["type"] in ("jdk.ExecutionSample", "jdk.NativeMethodSample")]
    native = Counter(group((e["values"].get("sampledThread") or {}).get("javaName")) for e in every if e["type"] == "jdk.NativeMethodSample")
    # 眠って待つだけのスレッドの標本は除く
    idle = ("Thread.sleep", "Object.wait", "Unsafe.park", "LockSupport.park", "awaitWork", "WindowsSelectorImpl", "nglfwWaitEvents", "Thread.yield", "socketAccept", "Net.poll", "Net.accept")
    events = [e for e in events if not any(k in ".".join(name(((e["values"].get("stackTrace") or {}).get("frames") or [{}])[0])) for k in idle)]
    locks = Counter()
    for e in every:
        if e["type"] != "jdk.JavaMonitorEnter":
            continue
        v = e["values"]
        frames = (v.get("stackTrace") or {}).get("frames") or []
        where = next((".".join(name(f)) for f in frames if f.get("method", {}).get("type", {}).get("name", "").replace("/", ".").startswith("jp.revati")), "-")
        cls = (v.get("monitorClass") or {}).get("name", "?").replace("/", ".").split(".")[-1]
        locks[cls + " @ " + where] += dur_ms(v.get("duration"))
    count = Counter()
    self_t = defaultdict(Counter)
    incl = defaultdict(Counter)
    for e in events:
        v = e["values"]
        g = group((v.get("sampledThread") or {}).get("javaName"))
        frames = (v.get("stackTrace") or {}).get("frames") or []
        if not frames:
            continue
        count[g] += 1
        c, m = name(frames[0])
        self_t[g][c + "." + m] += 1
        seen = set()
        for f in frames:
            c, m = name(f)
            if f.get("method", {}).get("type", {}).get("name", "").replace("/", ".").startswith("jp.revati"):
                k = c + "." + m
                if k not in seen:
                    seen.add(k)
                    incl[g][k] += 1
    for g, n in count.most_common():
        print(f"== {g}: {n} samples (native {native.get(g, 0)})")
        print("  self:", "; ".join(f"{k} {v * 100 // n}%" for k, v in self_t[g].most_common(top)))
        print("  mod :", "; ".join(f"{k} {v * 100 // n}%" for k, v in incl[g].most_common(top)))
    if locks:
        print("== lock waits (ms):", "; ".join(f"{k} {v:.0f}" for k, v in locks.most_common(6)))


def dur_ms(d):
    # jfr の json の duration は "PT0.0123S" の形
    if not d:
        return 0.0
    d = str(d)
    try:
        return float(d.replace("PT", "").replace("S", "")) * 1000 if d.startswith("PT") and "M" not in d else 0.0
    except ValueError:
        return 0.0


if __name__ == "__main__":
    main(sys.argv[1:])
