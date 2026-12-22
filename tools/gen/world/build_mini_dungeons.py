# -*- coding: utf-8 -*-
"""章の跡地の小ダンジョン (docs/design/55 の 6 章。dungeon/MiniDungeons)。彫って data/skyabyss/dungeon/<id>_<1|boss>.json に書く。

  python -X utf8 tools/gen/world/build_mini_dungeons.py [ch1_bone_pit ch1_cleft_shell_cave ch2_salt_vault storm_ruin ch3_scorched_watch ch4_dead_forge_pit]

道中 (層 1) は dungeon_minis.py、主の間は dungeon_halls.py に一つずつ別の建物として書いてある。ここは出る敵の割り当てと書き出しだけ。
座標は層の手元 (y 0 が立つ高さ)。印の意味は build_dungeons.py の頭と同じ。foe_<部屋>_<n>_<種> の種は Dungeon.java の対応表
"""
import sys
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dungeon_kit as K  # noqa: E402

OUT = K.ROOT / "src/main/resources/data/skyabyss/dungeon"
NOTE = "tools/gen/world/build_mini_dungeons.py が書く。手で直さない"

# 部屋 a・b・c に出る敵の種
THEMES = {
    "ch1_bone_pit": dict(foes={"a": ["crawler"] * 4, "b": ["beetle"] * 3 + ["archer"] * 2, "c": ["hauler"] * 2 + ["crawler"] * 2 + ["archer"] * 2}),
    "ch1_cleft_shell_cave": dict(foes={"a": ["beetle"] * 4, "b": ["hare"] * 3 + ["archer"] * 2, "c": ["beetle"] * 2 + ["archer"] * 2 + ["crawler"] * 2}),
    "ch2_salt_vault": dict(foes={"a": ["clam"] * 4, "b": ["burrower"] * 3 + ["scuttler"] * 2, "c": ["scuttler"] * 3 + ["thrall"] * 2}),
    "storm_ruin": dict(foes={"a": ["puff"] * 4, "b": ["fledgling"] * 3 + ["puff"] * 2, "c": ["gleaner"] * 3 + ["fledgling"] * 2 + ["puff"]}),
    "ch3_scorched_watch": dict(foes={"a": ["fledgling"] * 4, "b": ["puff"] * 3 + ["fledgling"] * 2, "c": ["gleaner"] * 3 + ["puff"] * 2 + ["fledgling"]}),
    "ch4_dead_forge_pit": dict(foes={"a": ["mite"] * 5, "b": ["husk"] * 3 + ["mite"] * 2, "c": ["husk"] * 3 + ["mite"] * 3}),
}


def one(job):
    import dungeon_halls
    import dungeon_minis
    name, part = job
    cv = dungeon_minis.FLOORS[name](THEMES[name]) if part == "1" else dungeon_halls.build(name)
    return f"{name}_{part}", cv.write(OUT / f"{name}_{part}.json", NOTE), len(cv.marks)


if __name__ == "__main__":
    with Pool(4) as pool:
        for n, (kb, cells, runs), marks in pool.imap(one, [(n, p) for n in sys.argv[1:] or THEMES for p in ("1", "boss")]):
            print(n, kb, "KB", cells, "cells", runs, "runs", marks, "marks", flush=True)
