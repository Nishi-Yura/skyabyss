# -*- coding: utf-8 -*-
"""見どころの部品 (opening/poi_*.json) を作り直したあと、組んである土地の区画へ、変わったマスだけを入れ直す。

    python -X utf8 tools/gen/world/authored/restamp.py <区画のフォルダ> <前の部品のフォルダ> <部品の名 (dungeon_bone_pit など)> [...]

地形・道・情景はそのまま。前の部品と同じ石が残っているマスだけを新しい石に替える
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import world as W  # noqa: E402

DATA = Path(__file__).resolve().parents[4] / "src/main/resources/data/skyabyss"


def cells(path):
    d = json.loads(Path(path).read_text(encoding="utf-8"))
    return {(x, y, z): d["palette"][i] for x, y, z, i in d["blocks"]}


def main(folder, old_dir, names):
    pois = json.loads((DATA / "continent/pois.json").read_text(encoding="utf-8"))
    w = W.World(folder, None)
    for land in W.LANDS:
        idx = json.loads((Path(folder) / land / "index.json").read_text(encoding="utf-8"))
        for e in idx["sites"]["entries"]:
            if e["kind"] != "poi":
                continue
            q = pois[e["index"]]
            stem = "poi_" + q["kind"] + ("__" + q["name"] if q.get("name") else "")
            if stem[4:] not in names:
                continue
            old, new = cells(Path(old_dir) / f"{stem}.json"), cells(DATA / "opening" / f"{stem}.json")
            s = W.Site(w, tuple(e["pos"]), e["yaw"], max(max(abs(c[0]), abs(c[2])) for c in new) + 2)
            done = kept = 0
            for c, v in new.items():
                if old.get(c) == v:
                    continue
                was = W.rotate(old[c], e["yaw"] & 3) if c in old else None
                if was is not None and s.get(*c) == was:
                    s.put(*c, v)
                    done += 1
                else:
                    kept += 1
            w.put(s.b)
            print(land, stem, e["pos"], "替えた", done, "そのまま", kept, flush=True)
    print("書いた区画", w.save())


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], set(sys.argv[3:]))
