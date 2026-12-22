# -*- coding: utf-8 -*-
"""BGM に lumina-sfx の環境音の層 (風・波・火・虫・鳥) を敷いて書き出し直す。

lumina-sfx は効果音の素材集で、旋律の楽器を持たない。曲そのものは今までどおり楽譜 (tools/gen/music/track_*.py) から
GeneralUser GS で作り、その下に土地の空気の音を、曲と同じ長さのループとして重ねる (つなぎ目は重ね合わせで消す)。

使い方 (リポジトリ直下で): python -I tools/gen/lumina/music_beds.py <lumina-sfx の置き場> [<曲> ...]
  書く: assets/skyabyss/sounds/music/<曲>.ogg (install.py で sounds.json も)
"""
import importlib
import json
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "gen", "music"))
sys.path.insert(0, HERE)
import build as B  # noqa: E402

# 曲 → (層の id, 相対の大きさ) と、曲に対する敷きの大きさ (dB)
BEDS = {
    "title": ([("dry-grass-wind-loop", 1.0), ("howling-wind-loop", 0.35)], -14),
    "capital": ([("sparrows-in-a-garden-hedge-loop", 1.0), ("dry-grass-wind-loop", 0.5)], -16),
    "meadow": ([("robin-singing-over-a-brook-loop", 0.8), ("dry-grass-wind-loop", 1.0)], -15),
    "island": ([("ocean-shore-break-loop", 1.0), ("dry-grass-wind-loop", 0.4)], -14),
    "town_whale": ([("sparrows-in-a-garden-hedge-loop", 1.0), ("horses-shifting-in-loose-straw-loop", 0.4)], -16),
    "town_tide": ([("breakers-beneath-a-timber-jetty-gentle-laps-loop", 1.0), ("geese-resting-at-a-river-bend-loop", 0.3)], -15),
    "town_storm": ([("crosswind-at-a-bridge-flagstaff-sustained-current-loop", 1.0)], -15),
    "town_ember": ([("hearth-fire-behind-an-iron-grate-low-simmer-loop", 1.0), ("campfire-crackle-loop", 0.5)], -16),
    "field_whale": ([("dry-grass-wind-loop", 1.0), ("ravens-above-the-tree-line-loop", 0.3)], -15),
    "field_tide": ([("wave-wash-on-a-shingle-berm-gentle-laps-loop", 1.0), ("crosswind-at-a-bridge-flagstaff-sustained-current-loop", 0.3)], -14),
    "field_storm": ([("mountain-wind-in-an-unlatched-tent-flap-sustained-current-loop", 1.0), ("howling-wind-loop", 0.4)], -14),
    "field_ember": ([("ember-bed-under-damp-kindling-sustained-burn-loop", 1.0), ("howling-wind-loop", 0.3)], -15),
    "back": ([("howling-wind-loop", 1.0), ("mountain-wind-in-an-unlatched-tent-flap-sustained-current-loop", 0.5)], -13),
    "boss": ([("howling-wind-loop", 1.0)], -20),
    "heart": ([("fire-breathing-up-a-stone-chimney-low-simmer-loop", 1.0), ("howling-wind-loop", 0.4)], -19),
    "abyss": ([("howling-wind-loop", 0.7), ("drips-over-an-apartment-fire-escape-individual-drops-loop", 1.0)], -14),
    "moon": ([("crickets-beneath-a-half-open-window-loop", 1.0), ("tawny-owl-beside-a-stream-loop", 0.5)], -16),
    "dungeon": ([("drips-over-an-apartment-fire-escape-individual-drops-loop", 1.0), ("howling-wind-loop", 0.4)], -15),
    "tower": ([("howling-wind-loop", 1.0), ("empty-stable-in-a-light-wind-loop", 0.3)], -17),
    "cloudsea": ([("mountain-wind-in-an-unlatched-tent-flap-sustained-current-loop", 1.0), ("dry-grass-wind-loop", 0.4)], -16),
    "finale": ([("howling-wind-loop", 1.0)], -20),
    "slumber": ([("dry-grass-wind-loop", 0.6), ("crickets-beneath-a-half-open-window-loop", 0.5)], -18),
    "tale": ([("dry-grass-wind-loop", 0.5), ("crickets-beneath-a-half-open-window-loop", 0.3)], -21),
    "epilogue": ([("dry-grass-wind-loop", 1.0), ("robin-singing-over-a-brook-loop", 0.4)], -18),
    "awe": ([("howling-wind-loop", 1.0), ("mountain-wind-in-an-unlatched-tent-flap-sustained-current-loop", 0.5)], -15),
    "meadow_night": ([('crickets-beneath-a-half-open-window-loop', 1.0), ('tawny-owl-beside-a-stream-loop', 0.4)], -16),
    "capital_night": ([('crickets-beneath-a-half-open-window-loop', 1.0), ('dry-grass-wind-loop', 0.3)], -16),
    "island_night": ([('ocean-shore-break-loop', 0.7), ('crickets-beneath-a-half-open-window-loop', 1.0)], -16),
    "field_whale_night": ([('crickets-beneath-a-half-open-window-loop', 1.0), ('tawny-owl-beside-a-stream-loop', 0.4), ('dry-grass-wind-loop', 0.4)], -16),
    "field_tide_night": ([('wave-wash-on-a-shingle-berm-gentle-laps-loop', 0.8), ('crickets-beneath-a-half-open-window-loop', 1.0)], -16),
    "field_storm_night": ([('howling-wind-loop', 0.6), ('crickets-beneath-a-half-open-window-loop', 1.0)], -16),
    "field_ember_night": ([('ember-bed-under-damp-kindling-sustained-burn-loop', 0.7), ('crickets-beneath-a-half-open-window-loop', 1.0)], -16),
    "town_whale_night": ([('crickets-beneath-a-half-open-window-loop', 1.0), ('horses-shifting-in-loose-straw-loop', 0.3)], -16),
    "town_tide_night": ([('breakers-beneath-a-timber-jetty-gentle-laps-loop', 0.8), ('crickets-beneath-a-half-open-window-loop', 1.0)], -16),
    "town_storm_night": ([('crosswind-at-a-bridge-flagstaff-sustained-current-loop', 0.6), ('crickets-beneath-a-half-open-window-loop', 1.0)], -16),
    "town_ember_night": ([('hearth-fire-behind-an-iron-grate-low-simmer-loop', 0.8), ('crickets-beneath-a-half-open-window-loop', 1.0)], -16),
}
PITCH = {"boss": -10, "heart": -12, "abyss": -6, "dungeon": -4, "finale": -10, "awe": -6}  # 低く沈める曲
XF = 2.0
PROCS = 3  # 同時に流す曲の数
REVIEW = os.path.join(B.ROOT, "docs", "review", "music")


def render_bed(lumina, tid, length):
    layers, _ = BEDS[tid]
    jobs = []
    for ch in range(2):  # 左右で種を変えて広がりを出す
        spec = {"id": "bed-%s-%d" % (tid.replace("_", "-"), ch),
                "layers": [B.se_map.L(i, g, 0, length + XF, PITCH.get(tid, 0)) for i, g in layers]}
        jobs.append({"out": os.path.join(B.WORK, "bed_%s_%d.wav" % (tid, ch)), "seed": 11 + ch * 7, "spec": spec})
    p = os.path.join(B.WORK, "bed_jobs_%s.json" % tid)
    os.makedirs(B.WORK, exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(jobs, f)
    r = subprocess.run(["node", "--experimental-strip-types", "--disable-warning=ExperimentalWarning", os.path.join(HERE, "render.mjs"), lumina, p],
                       capture_output=True, text=True, encoding="utf-8")
    if '"bad":0' not in r.stdout:
        sys.exit(r.stdout[-600:] + r.stderr[-600:])
    out = []
    n = int(length * B.SR)
    x = int(XF * B.SR)
    for j in jobs:
        y = B.read_mono(j["out"])
        if len(y) < n + x:
            y = np.concatenate([y, np.zeros(n + x - len(y))])
        body = y[:n].copy()
        r_ = np.linspace(0, 1, x)
        body[:x] = y[:x] * np.sqrt(r_) + y[n:n + x] * np.sqrt(1 - r_)  # 終わりの続きを頭へ溶かす → 切れ目なく回る
        out.append(body)
    return np.stack(out, axis=1)


def one(job):
    """1 曲: 音を作り、伴奏だけで和音との合い方を検め、空気を敷いて ogg に。(id, 書いた所, 検めの文) を返す"""
    lumina, tid = job
    import contextlib
    import io
    import gm
    import synth as S
    import check
    log = io.StringIO()
    with contextlib.redirect_stdout(log):
        gm.use_soundfont()
        mod = importlib.import_module("track_" + tid)
        acc = mod.build(mute=getattr(mod, "MELODY_GROUPS", ("melody",)))
        log.seek(0)
        log.truncate()
        check.harmony_report(acc, mod)
        del acc
        y = mod.build()
        os.makedirs(REVIEW, exist_ok=True)
        S.write_ogg(os.path.join(REVIEW, tid + ".ogg"), y, S.QUALITY)
        y = np.asarray(y, dtype=np.float64)
        if y.ndim == 1:
            y = np.stack([y, y], axis=1)
        bed = render_bed(lumina, tid, len(y) / S.SR)
        bed = bed[: len(y)]
        if len(bed) < len(y):  # 端数で 1 サンプル足りないときは頭から足す (ループなのでつながる)
            bed = np.concatenate([bed, bed[: len(y) - len(bed)]])
        mus = 20 * np.log10(np.sqrt(np.mean(y ** 2)) + 1e-9)
        cur = 20 * np.log10(np.sqrt(np.mean(bed ** 2)) + 1e-9)
        bed *= 10 ** ((mus + BEDS[tid][1] - cur) / 20)
        mix = y + bed
        pk = np.abs(mix).max()
        if pk > 0.98:
            mix *= 0.98 / pk
        out = os.path.join(B.WORK, "music_%s.ogg" % tid)
        S.write_ogg(out, mix.astype(np.float32), S.QUALITY)
        print("%.1f s 曲 %.1f dB / 敷き %.1f dB" % (len(y) / S.SR, mus, mus + BEDS[tid][1]))
        check.level_report(mix, os.path.join(REVIEW, tid + ".png"))
        check.loop_report(mix)
    return tid, out, log.getvalue()


def main(argv):
    if not argv:
        sys.exit(__doc__)
    import install
    from multiprocessing import Pool
    lumina = os.path.abspath(argv[0])
    args = []
    with Pool(PROCS, maxtasksperchild=1) as pool:  # 1 曲ごとに記憶を返す (音源の控えが 1 GB を超える)
        for tid, out, log in pool.imap(one, [(lumina, t) for t in argv[1:] or list(BEDS)]):
            print("== %s\n%s" % (tid, log), flush=True)
            args += [tid, out]
    install.main(args)


if __name__ == "__main__":
    main(sys.argv[1:])
