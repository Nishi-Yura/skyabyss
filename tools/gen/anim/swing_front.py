# -*- coding: utf-8 -*-
"""武器や腕を「背中側へ振り下ろす」「振り上げが一瞬」だった技を、前へ・ダメージの時刻に合わせて振るように直す (2026-12-22)。

腕の x の回りの決まり (ゲーム内の絵で確かめた):
  geo の root が [0,180,0] の模型 … + が前・上へ
  それ以外の模型 (王・ボスのほとんど) … - が前・上へ、+ は背中側。体・胸・頭の x は + が前かがみ

土台は BASE のコミットの動き (何度流しても同じ結果)。技ごとの指定 (SPEC):
  neg=骨,…   x をすべて -|x| に (前回りにする)
  inv=骨,…   x の符号を返す
  warp=[(元の時刻, 新しい時刻), …]   指定のない骨も含めて時刻を動かす
  lim={骨: (下限, 上限)}   x をこの幅に収める
  len=秒   動きの長さを変える
  骨名="t:x[/y/z][i|o|l] …" (位置は **{"骨名@pos": …})   鍵を書き直す (i = 速く打ち込む、o = すっと止まる、l = 直線、無印 = なめらか)

    python -X utf8 tools/gen/anim/swing_front.py [名前 …]
そのあと tools/sheets/anim_preview.py の「<技>@<打つ時刻>」で前後を見る。
"""
import copy
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ANIMS = "src/main/resources/assets/skyabyss/animations/entity/"
BASE = "16085847c"
EASE = {"i": "easeInCubic", "o": "easeOutCubic", "l": "linear", "": "easeInOutSine"}

KING_ARMS = "arm_l,arm_r,fore_l,fore_r"
KING = {m: dict(inv=KING_ARMS) for m in (p + s for p in ("windup_", "strike_") for s in ("slam", "charge", "summon", "bolts", "sweep"))}
KING.update({m: dict(neg="arm_l,arm_r,fore_l,fore_r") for m in ("attack", "mirror", "telegraph", "heat")})
# 叩きつけは胸が 50 度前へ倒れるので、腕はその分さらに前へ出して拳を地面へ届かせる
KING["strike_slam"] = dict(inv="fore_l,fore_r", add={"arm_l": (0.12, 0.9, -78), "arm_r": (0.12, 0.9, -78)})

SPEC = {
    "king_ash": KING, "king_bone": KING, "king_salt": KING, "king_shadow": KING, "king_storm": KING,
    "lord_rib": {m: dict(neg="arm_l,arm_r,fore_r") for m in ("phase", "windup_slam", "strike_slam", "windup_bolts", "strike_bolts")},
    "rewinder": {"sweep": dict(arm_r="0:0 .4:-62/48/0 .8:-68/60/0 .92:-70/-12/0 1.05:-66/-58/0 1.18:-58/-48/0 1.4:0",
                                  arm_l="0:0 .4:-14/0/-10 .8:-16/0/-12 .92:6/0/-18 1.05:10/0/-20 1.4:0",
                                  body="0:0 .4:0/20/0 .8:-3/28/0 .92:6/-6/0 1.05:6/-34/0 1.18:3/-26/0 1.4:0"),
                 
        "slam": dict(warp=[(0, 0), (.42, .3), (1.14, .55), (1.20, .95), (1.34, 1.06), (1.53, 1.2), (2, 2)],
                     arm_r="0:0 .22:14 .75:-160o .95:-178 1.06:-184l 1.2:-40i 1.3:-32 1.55:-38 2:0",
                     hammer="0:0 .22:-10 .75:-20 1.06:-34 1.2:-6i 1.3:4 1.55:0 2:0",
                     body="0:0 .22:4 .75:-10 1.06:-15 1.2:24i 1.3:27 1.55:23 2:0"),
        "call": dict(neg="arm_r", hammer="0:0 .21:-30 .54:-20 .60:20 1.6:0 2:0",
                     wheel="0:0 .3:26 .54:40 .7:-30i 1.6:-640l 1.92:-720o 1.9999:-720l 2:0l"),
        "prints": dict(neg="arm_l"),
    },
    "last_bellkeeper": {
        "slam": dict(warp=[(0, 0), (.46, .3), (1.21, .6), (1.30, 1.0), (1.42, 1.16), (1.73, 1.3), (2, 2)],
                     arm_r="0:0 .25:10 .85:-150o 1.05:-162 1.16:-167l 1.3:-46i 1.4:-38 1.65:-43 2:0",
                     staff="0:0 .25:-14 .85:104o 1.05:112 1.16:114l 1.3:142i 1.4:142 1.65:138 2:0",
                     body="0:0 .25:3 .85:-9 1.16:-14 1.3:22i 1.4:25 1.65:21 2:0"),
        "call": dict(neg="arm_r"),
        "silence": dict(neg="arm_l"),
    },
    "pit_foreman": {
        "slam": dict(warp=[(0, 0), (.55, .4), (.88, .84), (.95, 1.0), (1.05, 1.1), (1.7, 1.7)],
                     arm_r="0:0 .2:16 .62:-150o .78:-164 .86:-170l 1.0:-58i 1.1:-48 1.3:-54 1.7:0",
                     torso="0:0 .2:6 .62:-20 .86:-28 1.0:36i 1.1:40 1.3:36 1.7:0"),
        "leap": dict(arm_r="0:0 .5:-24 .64:34 .86:58 .98:-160o 1.06:-168 1.15:-70i 1.25:-52 1.5:-58 2:0",
                     arm_l="0:0 .5:0 .64:30 .86:46/0/-13 .98:-120/0/30o 1.06:-126/0/30 1.15:-50/0/20i 1.25:-38/0/18 1.5:-44/0/18 2:0",
                     **{"body@pos": "0:0 .5:0/-4 .64:0/-8/2 .83:0/-9/3 .96:0/12/-7o 1.05:0/12/-7 1.15:0/-2/-11i 1.25:0/-4/-10 1.5:0/-3/-10 2:0"}),
        "sweep": dict(arm_r="0:0 .21:-17 .56:-26/-13/0 .63:-48/35/0 .73:-50/33/0 .91:-56/-40/0 1.11:-44/-39/0 1.35:0"),
    },
    "ox_smith": {"slam": dict(warp=[(0, 0), (.24, .2), (.63, .45), (.70, .72), (.82, .9), (1.0, 1.05), (1.07, 1.14), (1.8, 1.8)],
                              arm_l="0:0 .2:18 .7:-158o .84:-170 .92:-174l 1.05:-62i 1.14:-50 1.35:-56 1.8:0",
                              arm_r="0:0 .2:18 .7:-158o .84:-170 .92:-174l 1.05:-62i 1.14:-50 1.35:-56 1.8:0")},
    "geode_golem": {"pound": dict(warp=[(0, 0), (.28, .2), (.71, .45), (.80, .72), (.94, .92), (1.10, 1.05), (1.8, 1.8)],
                                  arm_l="0:0 .2:18 .7:-158o .84:-172 .92:-176l 1.05:-66i 1.14:-56 1.37:-60 1.8:0",
                                  arm_r="0:0 .2:18 .7:-158o .84:-172 .92:-176l 1.05:-66i 1.14:-56 1.37:-60 1.8:0")},
    "waning_blade": {
        "slash": dict(neg="arm_r,fore_r"),
        "thrust": dict(warp=[(0, 0), (.99, .82), (1.03, 1.0), (1.8, 1.8)],
                       arm_r="0:0 .4:26 .8:38 .9:41l 1.0:-72/0/8i 1.1:-78/0/8 1.36:-74/0/8 1.8:0",
                       fore_r="0:0 .4:-46 .8:-62 .9:-65l 1.0:-6i 1.1:0 1.36:-4 1.8:0",
                       sword="0:0 .4:20 .8:26 .9:26l 1.0:76i 1.1:78 1.36:76 1.8:0"),
        "wave": dict(warp=[(0, 0), (.69, .35), (.73, .5), (.80, .6), (1.03, .7), (1.4, 1.4)],
                     arm_r="0:0 .12:12 .42:-150o .54:-164 .6:-168l .7:-52i .78:-40 .98:-46 1.4:0"),
    },
    "shore_warden": {"ring": dict(warp=[(0, 0), (1.15, 1.02), (1.23, 1.1), (1.30, 1.2), (1.70, 1.68), (2.1, 2.1)], inv="arm_r,arm_l,forearm_r,forearm_l,body,head,leg_r,leg_l",
                                  socket_main="0:0 .44:-133 1.08:-133 1.2:-180 1.3:-208 1.7:-212 2.1:0"),
                     "thrust": dict(warp=[(0, 0), (1.10, 1.0), (1.20, 1.1), (1.9, 1.9)], inv="body,head,leg_r,leg_l",
                                    socket_main="0:0 .3:-52 .98:-54 1.1:-114 1.15:-69l 1.2:-75 1.35:-36 1.6:-15 1.9:0")},
    "ash_striker": {"slam": dict(inv="arm_r,arm_l,hammer,body,head")},
    "net_caster": {"cast": dict(inv="arm_r,arm_l,body,head"), "strike": dict(inv="arm_r,arm_l,body"),
                   "notice": dict(inv="arm_r,arm_l"), "fidget": dict(inv="arm_r,arm_l")},
    "bell_mourner": {"ring": dict(inv="arm_r,arm_l,body,head")},
    "past_shadow": {"mirror": dict(inv="arm_r"), "fidget": dict(inv="arm_r")},
    "shadow_stitcher": {"attack": dict(inv="arm_l"), "reach": dict(inv="arm_r")},
    "moon_leaper": {"attack": dict(neg="arm_l,arm_r")},
    "moon_scale": {"slam": dict(neg="arm_l,arm_r")},
    "cliff_creeper": {"throw": dict(neg="arm_l,arm_r")},
    "ceiling_walker": {"drop": dict(neg="arm_l,arm_r")},
    "shadow_embracer": {
        "grab": dict(inv="arm_l,arm_r,arm_l2,arm_r2"), "wave": dict(inv="arm_l,arm_r,arm_l2,arm_r2"),
        "sink": dict(neg="arm_l,arm_r,arm_l2,arm_r2"), "rise": dict(neg="arm_l,arm_r,arm_l2,arm_r2"), "roar": dict(neg="arm_l,arm_r,arm_l2,arm_r2"),
        "throw": dict(arm_r2="0:0 .14:14 .44:-150/0/-20o .58:-168/0/-20 .7:-58/0/12i .78:-46/0/12 1:0"),
    },
    "heart_warden": {
        "claw": dict(arm_l="0:0 .62:34/0/-40 .8:38/0/-44 .9:-62/-34/14i 1.02:-54/-30/14 1.2:-38/-12/14 1.3:0",
                     arm_r="0:0 .62:34/0/40 .8:38/0/44 .9:-62/34/-14i 1.02:-54/30/-14 1.2:-38/12/-14 1.3:0", **{"body@pos": "0:0 .9:0/3 1.2:0/2 1.3:0"}),
        "lunge": dict(inv="arm_l,arm_r", **{"body@pos": "0:0 .6:0/2 .95:0/2 1.05:0/3 1.1:0/11 1.4:0/11 1.6:0"}),
        "slam": dict(**{"body@pos": "0:0 .8:0/2 1.25:0/2 1.35:0/3 1.4:0/4 1.7:0/4 1.9:0"}),
        "spikes": dict(inv="arm_l,arm_r", lim={"arm_l": (-74, 180), "arm_r": (-74, 180)}, **{"body@pos": "0:0 .21:0 .55:0 .6:0/7 2:0/7 2.2:0"}),
        "leap": dict(arm_l="0:0 .7:-24/0/20 1:-34/0/20 1.17:-158/0/16o 1.24:-166/0/16 1.3:-66/0/12i 1.42:-54/0/12 1.6:-50/0/12 1.8:0",
                     arm_r="0:0 .7:-24/0/-20 1:-34/0/-20 1.17:-158/0/-16o 1.24:-166/0/-16 1.3:-66/0/-12i 1.42:-54/0/-12 1.6:-50/0/-12 1.8:0", **{"body@pos": "0:0 .7:0/-1 1:0/-2 1.15:0/10 1.25:0/12 1.3:0/4i 1.42:0/4 1.6:0/3 1.8:0"}),
        "pincer": dict(neg="arm_l,arm_r"), "frenzy": dict(inv="arm_l,arm_r", lim={"arm_l": (-70, 180), "arm_r": (-70, 180)}),
    },
    # 連続して回る動きに溜めと一撃の鍵が混ざり、回転が巻き戻っていたもの・別々の道具の鍵が混ざって震えていたもの
    "bell_hermit": {
        "spin": dict(body="0:0 .4:0/-26/0 .55:0/40/0i 1.6:0/960/0l 1.85:0/1080/0o 1.9999:0/1080/0l 2:0l", lim={"claw_r": (-60, 8)}),
        "pinch": dict(lim={"claw_r": (-90, 2)}), "charge": dict(lim={"claw_r": (-90, 0)}, claw_r="0:0 .6:-9 2:-9 2.2:0"),
    },
    "elder_sentinel": {"attack": dict(inv="right_arm,right_forearm"),
                       "stomp": dict(warp=[(0, 0), (.62, .86), (.82, 1.0), (1.0, 1.35)], len=1.35)},
    # ダメージの時刻より早く振り終えていたもの
    # 剣が体の後ろまで抜けていた: 前の低い所で止める
    "bolt_slinger": {"throw": dict(arm_r="0:0 .6:-150/0/20 .78:-46/0/-8i .95:-30/0/-12 1.2:0")},
    "bandit": {"swing": dict(right_arm="0:-20/0/-6 .5:-165/20/0 .6:-165/20/0 .72:-44/-26/0i .86:-36/-32/0 1:-36/-32/0 1.4:-20/0/-6")},
    "elder_thrall": {"crack": dict(warp=[(0, 0), (.45, 1.32), (.61, 1.5), (1.0, 2.0)], len=2.0),
                     "wave": dict(warp=[(0, 0), (.44, .98), (.8, 1.35)], len=1.35)},
    "nameless_shape": {"shoot": dict(warp=[(0, 0), (.42, .92), (.52, 1.02), (.9, 1.45)], len=1.45)},
    "pilgrim_moon": {"sweep": dict(warp=[(0, 0), (.95, 1.15), (1.05, 1.24), (1.4, 1.6)], len=1.6)},
    "elder_sentry": {"attack": dict(right_arm="0:0 .7:-150 .8:-150 .89:-46i .99:-38 1.1:-41 1.25:-32 1.5:0"),
                     "stomp": dict(right_arm="0:0 .3:18 .95:-165o 1.08:-178l 1.2:-52i 1.3:-42 1.5:-46 2:0")},
    "lord_salt": {"strike_sweep": dict(body="0:0/30/0 .3:0/-345/0l .42:0/-370/0o .6:0/-360/0 1.1999:0/-360/0l 1.2:0l"),
                  # 溜めで頭が地面に埋まり、突進で体がひっくり返っていた
                  "windup_charge": dict(inv="tail", body="0:0 .5:-3 1:-2 2:-2", head="0:0 .5:10 1:6 2:8", neck="0:0 .5:-40 1:-32 2:-35",
                                        stalk_l="0:0 .5:34 1:28 2:30", stalk_r="0:0 .5:34 1:28 2:30"),
                  "strike_charge": dict(inv="tail", body="0:-2 .06:5i .24:4 .52:3 1:1 1.2:0", head="0:8 .06:-20i .24:-17 .52:-12 1:-3 1.2:0", neck="0:-35 .06:44i .24:38 .52:26 1:8 1.2:0",
                                        stalk_l="0:30 .06:-60i .24:-54 .52:-36 1:-10 1.2:0", stalk_r="0:30 .06:-60i .24:-54 .52:-36 1:-10 1.2:0"),
                  "strike_slam": dict(inv="tail", body="0:-10 .06:5i .24:4 .52:-5 1:-1 1.2:0", head="0:-24 .06:-6i .24:-4 .52:-10 1:-3 1.2:0", neck="0:-40 .06:52i .24:46 .52:-20 1:-6 1.2:0")},
    "ash_lizard": {"notice": dict(inv="tail,tail2")},
    "lord_storm": {"strike_sweep": dict(body="0:0/81/0 .3:0/-345/0l .42:0/-372/0o .6:0/-360/0 1.1999:0/-360/0l 1.2:0l")},
    "pilgrim_plume": {"mark": dict(halo="0:0 .3:0/0/-16 1.5:0/0/90 2.2:0/0/200 2.5:0/0/360"),
                      "judge": dict(halo="0:0 .35:0/0/-58 1:0/0/120i 4.6:0/0/1280l 4.95:0/0/1440o 4.9999:0/0/1440l 5:0l")},
    "tide_beckoner": {"notice": dict(inv="claw_big,claw_small"), "fidget": dict(inv="claw_big"), "burrow": dict(**{"body@pos": "0:0 .17:0/7 .41:0/11 .52:0/-22i .7:0/-30 1:0/-48"})},
    "tide_heart": {"whirl": {b: "0:0 .6:0/0/24 1.0:0/0/-40i 3.0:0/0/-660l 3.5:0/0/-720o 3.5999:0/0/-720l 3.6:0l"
                             for b in ("spiral", "aperture_lip", "barnacle", "frond")}},
}


def vec(v):
    return v["vector"] if isinstance(v, dict) and "vector" in v else v if isinstance(v, list) else None


def num(x):
    return isinstance(x, (int, float))


def on_x(ch, f):
    for k, v in ch.items():
        w = vec(v)
        if w is not None and num(w[0]):
            w[0] = round(f(float(k), w[0]), 3) + 0.0


def keys(s):
    out = {}
    for w in s.split():
        t, _, v = w.partition(":")
        m = re.match(r"([-\d./]+)([iol]?)$", v)
        xs = [float(x) for x in m[1].split("/")] + [0.0, 0.0]
        out[f"{float(t):.4f}"] = {"vector": xs[:3], "easing": EASE[m[2]]}
    return out


def warp(t, w):
    for (a, b), (c, d) in zip(w, w[1:]):
        if t <= c:
            return b + (t - a) * (d - b) / (c - a)
    return t


def edit(a, spec):
    bones = a["bones"]
    if "warp" in spec:
        for b in bones.values():
            for c, ch in b.items():
                if isinstance(ch, dict) and "vector" not in ch:
                    b[c] = {f"{warp(float(k), spec['warp']):.4f}": v for k, v in ch.items()}
    if "len" in spec:
        a["animation_length"] = spec["len"]
    for b, ch in spec.items():
        if b == "neg":
            for n in ch.split(","):
                if isinstance(bones.get(n, {}).get("rotation"), dict):
                    on_x(bones[n]["rotation"], lambda t, x: -abs(x))
        elif b == "inv":
            for n in ch.split(","):
                if isinstance(bones.get(n, {}).get("rotation"), dict):
                    on_x(bones[n]["rotation"], lambda t, x: -x)
        elif b == "add":  # (始まり, 終わり, x): その間の鍵の x を置き、ほかは前回りに
            for n, (t0, t1, x1) in ch.items():
                on_x(bones[n]["rotation"], lambda t, x: x1 + (x * .1) if t0 <= t <= t1 else -abs(x))
        elif b == "lim":
            for n, (lo, hi) in ch.items():
                on_x(bones[n]["rotation"], lambda t, x: max(lo, min(hi, x)))
        elif b not in ("warp", "len"):
            n, _, c = b.partition("@")
            assert n in bones or n in ("hammer", "sword", "staff", "socket_main"), n
            bones.setdefault(n, {})["position" if c else "rotation"] = keys(ch)


def main(names):
    n = 0
    for name in names or SPEC:
        rel = ANIMS + name + ".animation.json"
        path = ROOT / rel
        base = json.loads(subprocess.run(["git", "show", f"{BASE}:{rel}"], cwd=ROOT, capture_output=True, check=True).stdout.decode("utf8"))["animations"]
        raw = path.read_bytes()
        cur = json.loads(raw.decode("utf8"))
        for k in cur["animations"]:
            s = SPEC[name].get(k.split(".")[-1])
            if s:
                a = copy.deepcopy(base[k])
                edit(a, s)
                cur["animations"][k] = a
                n += 1
        ind = 1 if raw[:4] in (b'{\n "', b'{\r\n ') and raw[2:5] != b'   ' else 2
        txt = json.dumps(cur, ensure_ascii=False, indent=ind)
        path.write_bytes((txt.replace("\n", "\r\n") if b"\r\n" in raw else txt).encode("utf8") + (b"" if not raw.endswith(b"\n") else b"\r\n" if b"\r\n" in raw else b"\n"))
    print("直した動き", n)


if __name__ == "__main__":
    main(sys.argv[1:])
