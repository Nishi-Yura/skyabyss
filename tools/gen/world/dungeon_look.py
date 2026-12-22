# -*- coding: utf-8 -*-
"""ダンジョンの層を、ゲームを起動せずに中から見た絵にする (灯りの届く所だけ明るい)。

  python -X utf8 tools/gen/world/dungeon_look.py <出す jpg> <層> [見る所...]
    層 = ch1_bone_pit_1 など。見る所 = 立つ印>見る印。書かなければ view_* (>*_to) と部屋の並びから選ぶ
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "authored"))
sys.path.insert(0, str(HERE.parents[1] / "structure"))
import eye  # noqa: E402

DATA = HERE.parents[2] / "src/main/resources/data/skyabyss/dungeon"
LIT = {"lantern": 15, "soul_lantern": 10, "sea_lantern": 15, "glowstone": 15, "shroomlight": 15, "torch": 14, "wall_torch": 14, "lava": 15,
       "crying_obsidian": 10, "glow_lichen": 7, "ochre_froglight": 15, "pearlescent_froglight": 15, "verdant_froglight": 15, "end_rod": 14,
       "amethyst_cluster": 5, "sea_pickle": 9, "soul_fire": 10, "fire": 15, "jack_o_lantern": 15}
SMALL = ("chain", "lantern", "rod", "fence", "bars", "torch", "candle", "bud", "cluster", "pointed", "dead_bush", "button", "mushroom", "pickle")
THIN = SMALL + ("water", "carpet", "coral", "stairs", "slab", "glass", "rail", "wall", "light", "lichen")


class Room:
    def __init__(self, name, path=None):
        d = json.loads(Path(path or DATA / f"{name}.json").read_text(encoding="utf-8"))
        self.marks = d["marks"]
        ys = [r[0] for r in d["runs"]]
        zs = [r[1] for r in d["runs"]]
        x0, x1 = d["rect"][0], d["rect"][2]
        self.o = (x0 - 1, min(ys) - 1, min(zs) - 1)
        self.states = ["", ""] + d["palette"]
        self.names = ["minecraft:air", "minecraft:black_concrete"] + [p.split("[")[0] for p in d["palette"]]
        ids = np.ones((max(ys) - min(ys) + 3, max(zs) - min(zs) + 3, x1 - x0 + 3), np.int32)
        for r in d["runs"]:
            y, z, x = r[0], r[1], r[2]
            for i, n in zip(r[3::2], r[4::2]):
                if i >= 0:
                    ids[y - self.o[1], z - self.o[2], x - self.o[0]:x - self.o[0] + n] = i + 2
                x += n
        self.ids = ids
        self.air = np.array([n in ("minecraft:air", "minecraft:light", "minecraft:cave_air") for n in self.names])[ids]
        level = np.zeros(len(self.names), np.float32)
        for i, s in enumerate(self.states):
            k = self.names[i].split(":")[1]
            if k == "light":
                level[i] = int(s.split("level=")[1].split(",")[0].rstrip("]"))
            elif "lit=true" in s:
                level[i] = 14
            elif "lit=false" not in s:
                level[i] = LIT.get(k, 0)
        lv = level[ids]
        open_ = self.air | np.array([any(k in n for k in THIN) for n in self.names])[ids] | (lv > 0)
        for _ in range(14):
            up = lv
            for ax in (0, 1, 2):
                up = np.maximum(up, np.maximum(np.roll(lv, 1, ax), np.roll(lv, -1, ax)) - 1)
            lv = np.where(open_, up, lv)
        self.light = ndimage.maximum_filter(lv, 3)
        self.colors = np.zeros((len(self.names), 3), np.uint8)
        names, self.names = self.names, [n.replace("waxed_", "").replace("_wood", "_log") for n in self.names]   # 蝋を引いた銅・皮だけの木は絵が同じ
        self.pal = eye.colors(self)
        self.names = names
        for i, n in enumerate(self.names):
            if n.endswith(":water"):
                self.pal[i] = (50, 95, 170)
            elif n.endswith(":magma_block"):
                self.pal[i] = (235, 110, 30)
            elif n.endswith(":lava"):
                self.pal[i] = (230, 110, 25)

    def at(self, m, up=1.6):
        if isinstance(m, str):
            m = self.marks[m]
        return m[0] - self.o[0] + 0.5, m[1] - self.o[1] + up, m[2] - self.o[2] + 0.5


def view(d, e, a, w=640, h=400, fov=80):
    e, a = np.array(e, float), np.array(a, float)
    f = a - e
    f /= np.linalg.norm(f)
    r = np.cross(f, (0, 1, 0))
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    t = math.tan(math.radians(fov) / 2)
    X, Y = np.meshgrid((np.arange(w) + 0.5) / w * 2 - 1, 1 - (np.arange(h) + 0.5) / h * 2)
    D = (f + X[..., None] * t * r + Y[..., None] * t * h / w * u).reshape(-1, 3)
    D /= np.linalg.norm(D, axis=1, keepdims=True)
    D[D == 0] = 1e-9
    n = len(D)
    sy, sz, sx = d.ids.shape
    size = np.array([sx, sy, sz])
    step = np.sign(D).astype(int)
    inv = 1 / np.abs(D)
    p = np.floor(e).astype(int) + np.zeros((n, 1), int)
    tm = np.where(step > 0, np.floor(e) + 1 - e, e - np.floor(e)) * inv
    out = np.zeros((n, 3), np.float32)
    live = np.arange(n)
    solid = ~d.air
    small = np.array([any(k in x for k in SMALL + ("coral",)) and not any(k in x for k in ("block", "sea_lantern")) for x in d.names])[d.ids]
    flat = np.array([any(k in x for k in ("carpet", "rail", "slab")) and "type=top" not in s and "double" not in s for x, s in zip(d.names, d.states)])[d.ids]
    glow = np.array([x.split(":")[1] in LIT for x in d.names])
    for _ in range(320):
        ax = np.argmin(tm[live], 1)
        dist = tm[live, ax]
        p[live, ax] += step[live, ax]
        tm[live, ax] += inv[live, ax]
        q = p[live]
        ok = ((q >= 0) & (q < size)).all(1)
        hit = np.zeros(len(live), bool)
        hit[ok] = solid[q[ok, 1], q[ok, 2], q[ok, 0]]
        hi = np.nonzero(hit)[0]
        if len(hi):
            c = q[hi]
            pos = e + D[live[hi]] * dist[hi, None]
            mid = np.abs(pos + D[live[hi]] * 0.5 - (c + 0.5))
            miss = small[c[:, 1], c[:, 2], c[:, 0]] & (np.maximum(mid[:, 0], mid[:, 2]) > 0.24)
            miss |= flat[c[:, 1], c[:, 2], c[:, 0]] & (pos[:, 1] - c[:, 1] > 0.5) & (pos[:, 1] + D[live[hi], 1] - c[:, 1] > 0.5)
            hit[hi[miss]] = False
            hi = np.nonzero(hit)[0]
        if len(hi):
            ll = live[hi]
            c = q[hi]
            b = d.ids[c[:, 1], c[:, 2], c[:, 0]]
            side = ax[hi]
            sh = np.where(side == 1, np.where(step[ll, 1] < 0, 1.0, 0.55), np.where(side == 0, 0.65, 0.82))
            g = ((c[:, 0] * 73856093) ^ (c[:, 1] * 19349663) ^ (c[:, 2] * 83492791)) % 256 / 255 * 0.14 + 0.93
            lv = d.light[c[:, 1], c[:, 2], c[:, 0]] / 15
            k = np.where(glow[b], 1.15, sh * g * (0.10 + 0.95 * lv ** 1.6))
            out[ll] = d.pal[b] * k[:, None] * np.array([1.05, 1.0, 0.92])
        live = live[~hit & (dist < 160) & ok]
        if not len(live):
            break
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8).reshape(h, w, 3))


def picks(r):
    v = [f"{k}>{k}_to" for k in sorted(r.marks) if k.startswith("view") and k + "_to" in r.marks]
    if "view_dais" in r.marks:
        v.append("view_dais>dais")
    rooms = [k for k in sorted(r.marks) if k.startswith("room_")]
    if "boss" in r.marks:
        v.append("entry>boss")
    return v or [f"entry>{rooms[0]}"] + [f"{a}>{b}" for a, b in zip(rooms, rooms[1:] + ["next"])]


def sheet(out, jobs, cols=3, w=640, h=400):
    """jobs = [(題, Room, 立つ所, 見る先)]"""
    rows = (len(jobs) + cols - 1) // cols
    o = Image.new("RGB", (w * cols, h * rows))
    dr = ImageDraw.Draw(o)
    for i, (t, r, a, b) in enumerate(jobs):
        x, y = i % cols * w, i // cols * h
        o.paste(view(r, a, b, w, h), (x, y))
        dr.text((x + 6, y + 4), t, fill=(255, 220, 120))
    o.save(out, quality=86)


if __name__ == "__main__":
    jobs = []
    room = None
    name = ""
    args = sys.argv[2:]
    for i, a in enumerate(args):
        if ">" in a:
            s, t = a.split(">")
            jobs.append((f"{name} {a}", room, room.at(s), room.at(t, 1.2)))
        else:
            name, room = a, Room(a)
            if i + 1 == len(args) or ">" not in args[i + 1]:
                for v in picks(room):
                    s, t = v.split(">")
                    jobs.append((f"{name} {v}", room, room.at(s), room.at(t, 1.2)))
    sheet(sys.argv[1], jobs)
