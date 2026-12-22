# -*- coding: utf-8 -*-
"""効果音を lumina-sfx で作り直してゲームに入れる。

使い方 (リポジトリ直下で):
  python -I tools/gen/lumina/build.py <lumina-sfx の置き場> [--only 名前の一部 ...] [--dry]
    lumina-sfx: https://github.com/LuminaBench/lumina-sfx (tools/README.md の「lumina-sfx の効果音」に版を書く)

すること:
  1. assets/*/sounds.json の出来事を全部読む (music.* と skyabyss_cinematic の台詞は除く)
  2. se_map.py で出来事ごとの重ね合わせを決め、render.mjs でまとめて WAV に書く
  3. 1 本ずつ整える: モノラル・頭の無音を切る・長さ・ループのつなぎ・元の音の大きさに合わせる → .ogg
     置き場: assets/skyabyss/sounds/se/<名前空間>/<出来事>_<n>.ogg
  4. sounds.json の各出来事を自分の音に書き換える (借り物の音・バニラの音をなくす)。volume・attenuation_distance・stream・subtitle は残し、
     pitch は spec の高さに移す
  5. 使われなくなった古い .ogg を消し、docs/review/sound_lumina/ に新旧の聞き比べページを書く
"""
import glob
from pathlib import Path
import json
import math
import os
import re
import shutil
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import soundfile as sf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fx  # noqa: E402
import se_map  # noqa: E402
import vanilla_map  # noqa: E402

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
ASSETS = os.path.join(ROOT, "src", "main", "resources", "assets")
SR = 44100
SKIP_NS = {"skyabyss_cinematic"}
PROCS = 3  # 同時に流す数 (多くすると記憶が足りなくなる)
WORK = os.path.join(ROOT, "build", "lumina_se")
STRICT = os.environ.get("LUMINA_STRICT") == "1"  # 1 なら録音のない素材があると止める
REVIEW = os.path.join(ROOT, "docs", "review", "sound_lumina")


def ns_short(ns):
    return "main" if ns == "skyabyss" else ns[len("skyabyss_"):]


def load_all():
    data = {}
    for p in sorted(glob.glob(os.path.join(ASSETS, "*", "sounds.json"))):
        ns = os.path.basename(os.path.dirname(p))
        with open(p, encoding="utf-8") as f:
            data[ns] = json.load(f)
    return data


def file_of(name):
    """"skyabyss:mobs/x" → 実ファイルのパス"""
    ns, path = name.split(":", 1) if ":" in name else ("minecraft", name)
    return os.path.join(ASSETS, ns, "sounds", path + ".ogg")


def resolve_src(data, ns, ev, depth=0):
    """出来事の最初の音の実ファイル (別名をたどる)。バニラなら None"""
    if depth > 5 or ev not in data.get(ns, {}):
        return None, {}
    for s in data[ns][ev]["sounds"]:
        d = s if isinstance(s, dict) else {"name": s}
        n = d["name"]
        if d.get("type") == "event":
            ens, en = n.split(":", 1) if ":" in n else ("minecraft", n)
            if ens == "minecraft":
                return None, d
            r, _ = resolve_src(data, ens, en, depth + 1)
            return r, d
        p = file_of(n)
        if os.path.exists(p):
            return p, d
    return None, {}


def active_rms_db(y):
    if len(y) < 64:
        return -90.0
    w = 2205
    n = max(1, len(y) // w)
    fr = np.sqrt(np.mean(y[: n * w].reshape(n, w) ** 2, axis=1) + 1e-12)
    top = fr.max()
    act = fr[fr > top * 10 ** (-30 / 20)]
    return float(20 * np.log10(np.sqrt(np.mean(act ** 2)) + 1e-12))


def looks_loop(y, dur):
    if dur < 4.5:
        return False
    k = int(0.05 * SR)
    a = np.sqrt(np.mean(y[:k] ** 2)) + 1e-12
    b = np.sqrt(np.mean(y[-k:] ** 2)) + 1e-12
    return 20 * math.log10(a) > -42 and 20 * math.log10(b) > -42


def read_mono(p):
    y, sr = sf.read(p, always_2d=True)
    y = y.mean(axis=1)
    if sr != SR:
        from scipy import signal
        y = signal.resample_poly(y, SR, sr)
    return y


def shift_spec(spec, semis):
    if not semis:
        return spec
    out = []
    for lay in spec["layers"]:
        m = dict(lay.get("macros", {}))
        m["pitchShift"] = round(max(-24, min(24, m.get("pitchShift", 0) + semis)), 2)
        out.append(dict(lay, macros=m))
    return dict(spec, layers=out)


def limit_pitch(spec, lo, hi=9):
    """録音を下げすぎるとこもった「作り物の低音」になるので、下げ幅に底を置く"""
    out = []
    for lay in spec["layers"]:
        m = lay.get("macros", {})
        if "pitchShift" in m:
            lay = dict(lay, macros=dict(m, pitchShift=round(max(lo, min(hi, m["pitchShift"])), 2)))
        out.append(lay)
    return dict(spec, layers=out)


def add_fx(y, spec, v):
    """fx.py の層を重ねる。lumina の層のいちばん大きい gain を基準に、gain の比で混ぜる"""
    if spec.get("lead"):
        y = np.concatenate([np.zeros(int(spec["lead"] * SR)), y])
    top = max([lay.get("gain", 1.0) for lay in spec["layers"]] or [1.0])
    ry = (np.sqrt(np.mean(y[np.abs(y) > np.abs(y).max() * 0.02] ** 2)) + 1e-9) if len(y) else 1.0
    for f in spec["fx"]:
        x = fx.render(f["kind"], f["T"], f["name"], v, f["ps"]) * ry * f["gain"] / (top if spec["layers"] else 1.0)
        a = int(f["at"] * SR)
        if len(y) < a + len(x):
            y = np.concatenate([y, np.zeros(a + len(x) - len(y))])
        y[a:a + len(x)] += x
    return y


TARGETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "targets.json")
MC_ASSETS = os.path.join(os.path.expanduser("~"), ".gradle", "caches", "neoformruntime", "assets")


def mc_assets():
    """バニラの sounds.json と、音の名前 → 実ファイル (Gradle の取り置き)"""
    idx = sorted(glob.glob(os.path.join(MC_ASSETS, "indexes", "*.json")))[-1]
    with open(idx, encoding="utf-8") as f:
        objs = json.load(f)["objects"]
    obj = lambda k: os.path.join(MC_ASSETS, "objects", objs[k]["hash"][:2], objs[k]["hash"])  # noqa: E731
    with open(obj("minecraft/sounds.json"), encoding="utf-8") as f:
        snd = json.load(f)
    return snd, objs, obj


def java_vanilla():
    cs = set()
    for p in glob.glob(os.path.join(ROOT, "src", "main", "java", "**", "*.java"), recursive=True):
        with open(p, encoding="utf-8") as f:
            cs |= set(re.findall(r"SoundEvents\.([A-Z0-9_]+)", f.read()))
    for p in glob.glob(os.path.join(ROOT, "src", "main", "resources", "data", "**", "*.json"), recursive=True):
        with open(p, encoding="utf-8") as f:
            cs |= {x.replace(".", "_").upper() for x in re.findall(r'"minecraft:(ambient\.[a-z_.]+)"', f.read())}
    return cs - vanilla_map.SKIP


def vanilla_event_of(c, snd):
    for k in snd:
        if k.replace(".", "_").upper() == c or k.split(".", 1)[-1].replace(".", "_").upper() == c:
            return k
    return None


def targets(data, only):
    """出来事ごとの目安 (長さ・大きさ・ループ・高さ)。初めの 1 回だけ古い音から測って targets.json に残す (作り直しても同じ目安)"""
    t = {}
    if os.path.exists(TARGETS):
        with open(TARGETS, encoding="utf-8") as f:
            t = json.load(f)
    snd = None
    for ns, evs in data.items():
        if ns in SKIP_NS:
            continue
        for ev in evs:
            key = ns + ":" + ev
            if ev.startswith("music") or ev.startswith("se.") or key in t:
                continue
            src, d = resolve_src(data, ns, ev)
            pitch = float(d.get("pitch", 1.0) or 1.0)
            act = se_map.action_of(ev)
            rec = dict(semis=round(12 * math.log2(pitch), 2) if pitch > 0 else 0, T=se_map.DEFAULT_LEN.get(act, 1.2),
                       rms=se_map.DEFAULT_RMS.get(act, -20), loop=False, old=None, name=ev)
            if src:
                y = read_mono(src)
                rec.update(T=round(len(y) / SR / pitch, 3), rms=round(active_rms_db(y), 1), loop=looks_loop(y, len(y) / SR),
                           old=os.path.relpath(src, ASSETS).replace(os.sep, "/"))
                rel = os.path.relpath(src, os.path.join(ASSETS, "skyabyss", "sounds")).replace(os.sep, "/")[:-4]
                rec["name"] = se_map.ALIAS.get(rel, ev)
            t[key] = rec
    for c in sorted(java_vanilla()):
        key = "vanilla:" + c
        if key in t:
            continue
        if snd is None:
            snd, objs, obj = mc_assets()
        k = vanilla_event_of(c, snd)
        rec = dict(T=0.8, rms=-20, loop=False, old=None, name=c, event=k, subtitle=snd.get(k, {}).get("subtitle") if k else None, semis=0)
        if k:
            s0 = snd[k]["sounds"][0]
            n = s0 if isinstance(s0, str) else s0["name"]
            if isinstance(s0, dict) and s0.get("type") == "event":
                n = snd[n.split(":")[-1]]["sounds"][0]
                n = n if isinstance(n, str) else n["name"]
            o = "minecraft/sounds/" + n.split(":")[-1] + ".ogg"
            if o in objs:
                y = read_mono(obj(o))
                rec.update(T=round(len(y) / SR, 3), rms=round(active_rms_db(y), 1), loop=looks_loop(y, len(y) / SR), old="vanilla:" + o)
        rec["loop"] = rec["loop"] or c.endswith("_LOOP")
        t[key] = rec
    with open(TARGETS, "w", encoding="utf-8", newline="\n") as f:
        json.dump(t, f, ensure_ascii=False, indent=0, sort_keys=True)
    return t


def plan(data, only):
    t = targets(data, only)
    jobs = []
    todo = []
    for ns, evs in data.items():
        if ns in SKIP_NS:
            continue
        for ev in evs:
            if not ev.startswith("music") and not ev.startswith("se."):
                todo.append((ns, ev, t[ns + ":" + ev]))
    for key, rec in t.items():
        if key.startswith("vanilla:"):
            todo.append(("skyabyss", "se." + rec["name"].lower(), rec))
    uses = {}
    for jf in Path("src/main/java").rglob("*.java"):
        for c in re.findall(r"SeSounds\.([A-Z0-9_]+)", jf.read_text(encoding="utf-8", errors="ignore")):
            uses[c] = uses.get(c, 0) + 1
    for ns, ev, rec in todo:
        if only and not any(o == "=" + ns + ":" + ev or o in ns + ":" + ev for o in only):  # "=名前空間:出来事" はちょうど同じ名前だけ
            continue
        T, semis = rec["T"], rec["semis"]
        vanilla = ev.startswith("se.")
        name = rec["name"]
        if vanilla:
            act, loop = "vanilla", rec["loop"]
            n = 3 if uses.get(name, 0) >= 10 else 2 if uses.get(name, 0) >= 5 else 1
            if re.match(r"^(AMETHYST_BLOCK_(CHIME|RESONATE)|BELL_|NOTE_BLOCK_|EXPERIENCE_ORB|PLAYER_LEVELUP|UI_TOAST)", name):
                n = 1  # pitched as melodies in code: keep one tuned file
        else:
            key = name if name in se_map.SPECIAL else ev
            _, act2, loop = se_map.spec_for(ns, key, 0, T)
            act = se_map.action_of(ev) if act2 != "special" else "special"
            n = 1 if act2 == "special" else se_map.VARIANTS.get(act, 1)
            loop = loop or rec["loop"]
        for v in range(n):
            TT = T + (1.0 if loop else 0)
            if vanilla:
                lv = vanilla_map.layers_for(name, v, TT)
                spec = dict(lv, macros=lv.get("macros", {})) if isinstance(lv, dict) else {"layers": lv, "macros": {}}
            else:
                spec, _, _ = se_map.spec_for(ns, key, v, TT)
            spec = se_map.clean_spec(spec, "%s:%s:%d" % (ns, ev, v), rec["T"])
            if act != "special" and not vanilla:  # 前の借り物の音の高さなので、声の高さ (PROFILES の vp) を決めた今は少しだけ残す
                semis = max(-2.0, min(2.0, semis))
            spec = shift_spec(spec, semis + ((0, -1, 1)[v] if vanilla else 0))
            spec = limit_pitch(spec, -18 if act == "special" or se_map.PROFILES[se_map.owner_of(ns, ev)]["big"] >= 0.85 else -11)
            stem = ev[3:] if vanilla else ev
            sub = "vanilla" if vanilla else ns_short(ns)
            spec["id"] = re.sub(r"[^a-z0-9]+", "-", ("%s-%s-%d" % (sub, stem, v)).lower()).strip("-")
            rel = "se/%s/%s_%d" % (sub, stem, v + 1)
            jobs.append(dict(ns=ns, ev=ev, v=v, rel=rel, spec=spec, T=T, loop=loop, act=act, rms=rec["rms"], old=rec["old"],
                             subtitle=rec.get("subtitle")))
    return jobs


def finish(y, T, loop, rms_target):
    y = y.astype(np.float64)
    if loop:
        L = int(T * SR)
        xf = int(min(1.0, T * 0.25) * SR)
        if len(y) < L + xf:
            y = np.concatenate([y, np.zeros(L + xf - len(y))])
        head = y[:xf].copy()
        tail = y[L:L + xf]
        r = np.linspace(0, 1, xf)
        y = y[:L].copy()
        y[:xf] = head * np.sqrt(r) + tail * np.sqrt(1 - r)
    else:
        env = np.abs(y)
        thr = env.max() * 10 ** (-45 / 20)
        nz = np.nonzero(env > thr)[0]
        if len(nz):
            a = max(0, nz[0] - int(0.004 * SR))
            b = min(len(y), nz[-1] + int(0.02 * SR))
            y = y[a:b]
        lim = int((T * 1.3 + 0.25) * SR)
        if len(y) > lim:
            y = y[:lim]
            f = min(len(y), int(0.25 * SR))
            y[-f:] *= np.linspace(1, 0, f) ** 2
        fi = min(len(y), int(0.003 * SR))
        y[:fi] *= np.linspace(0, 1, fi)
        fo = min(len(y), int(0.03 * SR))
        y[-fo:] *= np.linspace(1, 0, fo)
    g = 10 ** ((rms_target - active_rms_db(y)) / 20)
    y = y * g
    pk = np.abs(y).max()
    if pk > 0.85:  # Vorbis で頭が少し伸びるので余白を残す
        y = y * (0.85 / pk)
    return y.astype(np.float32)


def write_ogg(path, y, q=0.0):
    """モノラルの Vorbis。書いた後に読み直し、頭が 0.98 を超えたら下げて書き直す (Vorbis は強い打撃の頭を少し伸ばす)"""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    y = np.ascontiguousarray(y.reshape(-1, 1)).astype(np.float32)
    for _ in range(3):
        with sf.SoundFile(path, "w", SR, 1, subtype="VORBIS", format="OGG", compression_level=1 - q) as f:
            for i in range(0, len(y), 4096):
                f.write(y[i:i + 4096])
        pk = float(np.abs(sf.read(path)[0]).max())
        if pk <= 0.98:
            return
        y = y * (0.93 / pk)


_SF = []


def add_notes(y, notes, db):
    """楽器の音 (tools/gen/music の音源 GeneralUser GS) を重ねる。notes: [(役, MIDI の音, 始まり 秒, 長さ 秒, 強さ)]。
    鐘・チェレスタ・ハープなどで、ゲームの動機 (都の鐘の 4 音・タイトルの上がり) を短く鳴らすのに使う"""
    if not _SF:
        sys.path.insert(0, os.path.join(ROOT, "tools", "gen", "music"))
        import gm  # noqa
        import arrange  # noqa
        gm.use_soundfont()
        _SF.append(arrange)
    arrange = _SF[0]
    parts = []
    for role, m, t0, dur, vel in notes:
        n = np.asarray(arrange.play(role, m, dur, vel), dtype=float)
        if n.ndim == 2:
            n = n.mean(axis=1)
        parts.append((int(t0 * SR), n))
    end = max(a + len(n) for a, n in parts)
    z = np.zeros(end)
    for a, n in parts:
        z[a:a + len(n)] += n
    ry = np.sqrt(np.mean(y ** 2)) + 1e-9
    rz = np.sqrt(np.mean(z ** 2)) + 1e-9
    z *= ry / rz * 10 ** (db / 20)
    out = np.zeros(max(len(y), len(z)))
    out[:len(y)] += y
    out[:len(z)] += z
    return out


def check_ids(jobs, lumina):
    """id があるかを確かめ、一度きりの音 (ループでない) の durationSec を元の長さまでに詰める"""
    with open(os.path.join(lumina, "catalog.json"), encoding="utf-8") as f:
        cat = {x["id"]: x for x in json.load(f)["sounds"]}
    bad = sorted({lay["id"] for j in jobs for lay in j["spec"]["layers"]} - set(cat))
    if bad:
        sys.exit("lumina-sfx にない id: " + " ".join(bad))
    # 録音のない (合成だけの) 素材は使わない (12/21。ありきたりの AI っぽい音になるため)
    synth = sorted({lay["id"] for j in jobs for lay in j["spec"]["layers"] if not cat[lay["id"]].get("recording")})
    if synth:
        print("録音のない素材 %d 種: %s" % (len(synth), " ".join(synth[:12])))
        if STRICT:
            sys.exit("録音のない素材は使わない")
    for j in jobs:
        for lay in j["spec"]["layers"]:
            if lay["id"] == "mechanical-warning-bell-sharp-trip":
                # 警報ベルは鳴り続けるので、最初の 1 打だけを切り出して鐘の 1 打にする (低くし、残響で余韻を作る)
                lay["durationSec"] = 0.25
                lay.get("macros", {}).pop("speed", None)
                j["spec"].setdefault("macros", {}).setdefault("space", "canyon_echo")
                j["spec"]["macros"].setdefault("wetness", 0.8)
            c = cat[lay["id"]]
            if "durationSec" in lay and not c.get("loopable"):
                sp = lay.get("macros", {}).get("speed", 1.0)
                lim = c["durationSec"] / sp * 0.97
                if lay["durationSec"] > lim:
                    lay["durationSec"] = round(lim, 3)


def finish_job(j):
    """1 本: lumina の書き出しに fx・楽器を重ね、長さ・大きさをそろえて ogg に"""
    wav = os.path.join(WORK, j["rel"].replace("/", "__") + ".wav")
    if j["spec"]["layers"] and not os.path.exists(wav):
        return None
    y = read_mono(wav) if j["spec"]["layers"] else np.zeros(0)
    if j["spec"]["fx"]:
        y = add_fx(y, j["spec"], j["v"])
    if j["spec"].get("notes"):
        y = add_notes(y, j["spec"]["notes"], j["spec"].get("notes_db", 0.0))
    y = finish(y, j["T"], j["loop"], j["rms"])
    write_ogg(os.path.join(ASSETS, "skyabyss", "sounds", j["rel"] + ".ogg"), y)
    return dict(ns=j["ns"], ev=j["ev"], rel=j["rel"], act=j["act"], subtitle=j.get("subtitle"), dur=round(len(y) / SR, 2), T=round(j["T"], 2),
                loop=j["loop"], old=j["old"], layers=[lay["id"] for lay in j["spec"]["layers"]] + ["fx:" + f["kind"] for f in j["spec"]["fx"]])


def main(argv):
    if not argv or argv[0].startswith("-"):
        sys.exit(__doc__)
    lumina = os.path.abspath(argv[0])
    only = []
    dry = "--dry" in argv
    if "--only" in argv:
        only = [a for a in argv[argv.index("--only") + 1:] if not a.startswith("--")]
    data = load_all()
    jobs = plan(data, only)
    check_ids(jobs, lumina)
    print("出来事 %d・ファイル %d" % (len({(j["ns"], j["ev"]) for j in jobs}), len(jobs)))
    if dry:
        return
    os.makedirs(WORK, exist_ok=True)
    jl = [dict(out=os.path.join(WORK, j["rel"].replace("/", "__") + ".wav"), seed=j["v"],
               spec={k: v for k, v in j["spec"].items() if k not in ("notes", "notes_db", "fx", "lead")}) for j in jobs if j["spec"]["layers"]]
    os.makedirs(fx.SRC, exist_ok=True)
    jl += [dict(out=os.path.join(fx.SRC, n + ".wav"), seed=0, spec=dict(id=n + "-raw", layers=[dict(id=n)], macros={})) for n in fx.GRAINS
           if not os.path.exists(os.path.join(fx.SRC, n + ".wav"))]
    for x in jl:  # 前の回の書き出しが残っていると、作れなかった音に古い音を使ってしまう
        if os.path.exists(x["out"]):
            os.remove(x["out"])
    ps = []
    for i in range(PROCS):  # 音は 1 つずつ独立なので、分けて同時に書き出す (結果は 1 つずつのときと同じ)
        jp = os.path.join(WORK, "jobs_%d.json" % i)
        with open(jp, "w", encoding="utf-8") as f:
            json.dump(jl[i::PROCS], f)
        log = open(os.path.join(WORK, "jobs_%d.log" % i), "w+", encoding="utf-8")
        ps.append((log, subprocess.Popen(["node", "--experimental-strip-types", "--disable-warning=ExperimentalWarning",
                                          os.path.join(os.path.dirname(os.path.abspath(__file__)), "render.mjs"), lumina, jp], stdout=log, stderr=subprocess.STDOUT)))
    for log, p in ps:
        code = p.wait()
        log.seek(0)
        lines = [x for x in log.read().splitlines() if x.strip()]
        log.close()
        for x in lines[:-1][:20]:
            print("  ", x[:200])
        print(lines[-1][:800] if lines else "node: %d" % code)
    # 整えて書く
    with ProcessPoolExecutor(PROCS) as ex:
        report = [x for x in ex.map(finish_job, jobs, chunksize=8) if x]
    lost = len(jobs) - len(report)
    if lost:
        print("作れなかった: %d 本 (前の音のまま)" % lost)
    # sounds.json を書き換える
    by_ev = {}
    for j in report:
        by_ev.setdefault((j["ns"], j["ev"]), []).append(j)
    old_files = set()
    for (ns, ev), lst in by_ev.items():
        if ev not in data[ns]:
            data[ns][ev] = {"sounds": []}
            if lst[0].get("subtitle"):
                data[ns][ev]["subtitle"] = lst[0]["subtitle"]
        entry = data[ns][ev]
        first = entry["sounds"][0] if entry["sounds"] else {}
        keep = {k: v for k, v in (first.items() if isinstance(first, dict) else []) if k in ("volume", "attenuation_distance", "stream", "weight")}
        for s in entry["sounds"]:
            d = s if isinstance(s, dict) else {"name": s}
            if d.get("type") != "event":
                old_files.add(file_of(d["name"]))
        entry["sounds"] = [dict({"name": "skyabyss:" + j["rel"]}, **keep) for j in sorted(lst, key=lambda x: x["rel"])]
    for ns, evs in data.items():
        if ns in SKIP_NS:
            continue
        with open(os.path.join(ASSETS, ns, "sounds.json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(evs, f, ensure_ascii=False, indent=2)
            f.write("\n")
    with open(os.path.join(WORK, "report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=0)
    # 新旧の聞き比べ用に古い音を写し、使われなくなった古い音を消す
    if not only:
        still = set()
        for ns, evs in data.items():
            for ev, entry in evs.items():
                for s in entry["sounds"]:
                    d = s if isinstance(s, dict) else {"name": s}
                    if d.get("type") != "event":
                        still.add(os.path.normcase(file_of(d["name"])))
        os.makedirs(os.path.join(REVIEW, "old"), exist_ok=True)
        gone = 0
        for p in sorted(old_files):
            if os.path.exists(p) and os.path.normcase(p) not in still and "/se/" not in p.replace(os.sep, "/"):
                rel = os.path.relpath(p, ASSETS).replace(os.sep, "__")
                shutil.copy(p, os.path.join(REVIEW, "old", rel))
                os.remove(p)
                gone += 1
        print("古い音を外した: %d" % gone)
    print("書いた: %d 本" % len(report))


if __name__ == "__main__":
    main(sys.argv[1:])
