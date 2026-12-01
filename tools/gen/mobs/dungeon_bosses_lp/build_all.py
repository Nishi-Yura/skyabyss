#!/usr/bin/env python3
"""地下のダンジョンの主の低ポリモデルを作って入れる (docs/design/55 の 1 章の形と、7 章の奥のダンジョンの主 4 体)。

    python -X utf8 -I tools/gen/mobs/dungeon_bosses_lp/build_all.py [id ...] [--no-install]

一体ごとに: <id>.py の build() で形・骨・動きを作り、アトラスを描き、assets へ入れ (blp.install)、
確かめの絵 docs/review/dungeon_bosses/<id>_sheet.png (四方と、動きの姿勢) を書く。
"""
from __future__ import annotations

import importlib
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import blp  # noqa: E402

ORDER = ["bone_centipede", "shell_octopus", "crystal_lizard", "forge_giant", "fort_warlord", "temple_keeper", "ice_lord", "lava_wyrm",
         "bone_lancer", "jelly_priestess", "thunder_owl", "lava_toad"]


def build_one(mid, install=True):
    t0 = time.time()
    mod = importlib.import_module(mid)
    m = mod.build()
    size, atlas, glow = blp.paint_mount(m, m.pal, m.detail, getattr(m, "hint", 512))
    tris = sum(len(f.verts) - 2 for f in m.F)
    info = dict(tris=tris, atlas=size, bones=len(m.bones), glow=int(glow.sum()))
    print(mid, info, f"{time.time() - t0:.1f}s", flush=True)
    # 箱の模型に作り直した主 (tools/models/mob/box_models.txt) へはメッシュを入れ直さない
    box = (HERE.parents[3] / "tools/models/mob/box_models.txt")
    if install and box.exists() and mid in box.read_text(encoding="utf-8").split():
        print(mid, "is a box model now (tools/models/mob); not installed", flush=True)
        install = False
    if install:
        blp.install(m, mid, size, atlas, glow, m.gaits, getattr(mod, "BOUNDS", (8, 6)))
    blp.sheet(m, atlas, glow, m.gaits, mid, info, getattr(mod, "POSES", ()))
    return info


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    for mid in (args or ORDER):
        if (HERE / f"{mid}.py").exists():
            build_one(mid, "--no-install" not in sys.argv)
