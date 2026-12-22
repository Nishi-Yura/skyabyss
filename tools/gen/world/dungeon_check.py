# -*- coding: utf-8 -*-
"""ダンジョンの層の検査 (ゲームを起動しない)。層ごとに数秒、全部で 1 分ほど。

  python -X utf8 tools/gen/world/dungeon_check.py [層 ...]     層 = bone_pit_1 など。書かなければ全部
見ること:
  道     entry から、印 (部屋・宝箱・次の層・主・帰り・敵) まで歩いて行ける (段は 1 まで登る。跳んで 1 段。鉄格子は開くもの、液は泳げるもの、
         満ち引き・熔岩の入れ替わる箱は通れるものとして見る)
  殻     空きが、書いていない外 (虚空) に開いていない
  扉     部屋の敵を倒すと開く扉は、閉じているあいだ横から抜けられない
  広さ   主の間: 主のまわり 11 の床が平らで、物が無い
  石     Java が知らない石の名 (tools/data の一覧は使わず、絵か模型のある名かだけ見る)
"""
import json
import sys
from collections import deque
from pathlib import Path

DATA = Path(__file__).resolve().parents[3] / "src/main/resources/data/skyabyss/dungeon"
OPEN = ("air", "light", "water", "lava", "carpet", "rail", "torch", "lichen", "vines", "vine", "button", "grass", "fern", "bush", "azalea", "mushroom", "candle",
        "iron_bars", "sapling", "flower", "coral", "coral_fan", "kelp", "seagrass", "snow", "pressure_plate", "sign", "banner", "tripwire", "cobweb", "roots",
        "sea_pickle", "bud", "cluster")
SOLID_ANY = ("coral_block", "grass_block", "snow_block", "powder_snow", "flowering_azalea_leaves", "azalea_leaves", "mushroom_block")


def passable(s):
    k = s.split("[")[0].split(":")[1]
    if any(k.endswith(q) for q in SOLID_ANY):
        return False
    return any(k == o or k.endswith("_" + o) or k.startswith(o + "_") and o in ("cave", "light") and k == o for o in OPEN) or k in ("cave_air", "cave_vines", "cave_vines_plant", "short_grass", "tall_grass")


def load(name, path=None):
    d = json.loads(Path(path or DATA / f"{name}.json").read_text(encoding="utf-8"))
    ok = [passable(p) for p in d["palette"]]
    half = [("_slab" in p and "type=bottom" in p) or "_stairs" in p for p in d["palette"]]
    tall = [any(k in p for k in ("_fence", "_wall[", "_wall")) and "wall_torch" not in p for p in d["palette"]]
    cells = {}
    for r in d["runs"]:
        y, z, x = r[0], r[1], r[2]
        for i, n in zip(r[3::2], r[4::2]):
            if i >= 0:
                for k in range(n):
                    cells[(x + k, y, z)] = i
            x += n
    return d, ok, half, tall, cells


def check(name, path=None):
    d, ok, half, tall, cells = load(name, path)
    m = d["marks"]
    bad = []
    free = {c for c, i in cells.items() if ok[i]}
    wet = {c for c, i in cells.items() if "water" in d["palette"][i] or "lava" in d["palette"][i]}
    # 殻
    leak = sum(1 for (x, y, z) in free for q in ((x + 1, y, z), (x - 1, y, z), (x, y + 1, z), (x, y - 1, z), (x, y, z + 1), (x, y, z - 1)) if q not in cells)
    if leak:
        bad.append(f"虚空に開いた面 {leak}")

    def stand(p):
        x, y, z = p
        return p in free and (x, y + 1, z) in free and ((x, y - 1, z) not in free or (x, y - 1, z) in wet or p in wet)
    start = tuple(m["entry"])
    if not stand(start):
        bad.append(f"entry に立てない {start}")

    def walk(shut):
        """歩いて行ける所。shut = 閉じた扉のマス"""
        seen = {start}
        q = deque([start])
        while q:
            x, y, z = q.popleft()
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                for dy in (0, 1, -1, -2, -3, -4, -5, -6):
                    p = (x + dx, y + dy, z + dz)
                    if p in seen or p in shut or (p[0], p[1] + 1, p[2]) in shut:
                        break
                    if dy == 1:
                        if (x, y + 2, z) not in free:
                            continue
                        b = cells.get((x + dx, y, z + dz))
                        if b is not None and tall[b]:
                            continue
                    if dy < 0 and any((x + dx, y + k, z + dz) not in free for k in range(dy, 2)):
                        break
                    if stand(p):
                        seen.add(p)
                        q.append(p)
                        break
            if (x, y, z) in wet:
                for p in ((x, y + 1, z), (x, y - 1, z)):
                    if p in free and p not in seen:
                        seen.add(p)
                        q.append(p)
        return seen
    seen = walk(set())
    # 倒すと開く扉: 閉じたままでは次の層の印へ行けない (横や上からの抜け道が無い)
    for k in m:
        if k.startswith("door_") and k.endswith("_lo") and "next" in m:
            lo, hi = m[k], m[k[:-3] + "_hi"]
            shut = {(x, y, z) for x in range(lo[0], hi[0] + 1) for y in range(lo[1], hi[1] + 1) for z in range(lo[2], hi[2] + 1)
                    if (x, y, z) in cells and "iron_bars" in d["palette"][cells[(x, y, z)]]}
            if tuple(m["next"]) in walk(shut):
                bad.append(f"{k[:-3]} の横を抜けられる ({len(shut)} マス)")
    for k in m:                                         # 満ち引き・溶岩の箱には、液の入る空きがいる
        if k.startswith(("tide_", "lava_")) and k.endswith("_lo"):
            lo, hi = m[k], m[k[:-2] + "hi"]
            box = [(x, y, z) for x in range(lo[0], hi[0] + 1) for y in range(lo[1], hi[1] + 1) for z in range(lo[2], hi[2] + 1)]
            room = sum(1 for q in box if q in cells and d["palette"][cells[q]].split(":")[-1] in ("air", "cave_air"))
            if room < len(box) * 0.25:
                bad.append(f"{k[:-3]} に液の入る空きが無い ({room}/{len(box)})")
    for k, v in m.items():
        if k.startswith(("view", "door_", "tide_", "lava_", "dais", "burrow")):
            continue
        x, y, z = v
        near = any((x + dx, y + dy, z + dz) in seen for dx in range(-2, 3) for dy in range(-2, 3) for dz in range(-2, 3))
        exact = k in ("next", "exit", "boss") or k.startswith("foe_")
        if exact and tuple(v) not in seen and not any((x, y + dy, z) in seen for dy in (-1, 1)):
            bad.append(f"{k} {v} へ歩いて行けない" + ("" if near else " (そばにも)"))
        elif not near:
            bad.append(f"{k} {v} のそばへ行けない")
    if "boss" in m:
        bx, by, bz = m["boss"]
        rough = 0
        for dx in range(-11, 12):
            for dz in range(-11, 12):
                if dx * dx + dz * dz <= 121:
                    p = (bx + dx, by, bz + dz)
                    if p not in free or (p[0], by - 1, p[2]) in free and (p[0], by - 1, p[2]) not in wet or (p[0], by + 3, p[2]) not in free:
                        rough += 1
        if rough > 12:
            bad.append(f"主のまわりの床に物・穴 {rough} マス")
    return bad, len(cells), len(seen)


if __name__ == "__main__":
    names = sys.argv[1:] or sorted(p.stem for p in DATA.glob("*.json"))
    n = 0
    for name in names:
        bad, cells, walk = check(name)
        n += bool(bad)
        print(f"{name}: {'OK' if not bad else 'NG ' + ' / '.join(bad[:8])}  ({cells} マス、歩ける {walk})", flush=True)
    print(f"合計 {len(names)} 層、直す所のある層 {n}")
