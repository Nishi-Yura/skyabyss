# -*- coding: utf-8 -*-
"""効果音の対応表: 音の出来事 (名前空間, 名前) → lumina-sfx の重ね合わせ。

決め方は 3 段:
  1. SPECIAL … 名前そのものに書いた 1 本ずつの設計 (世界の音・技・画面・心臓の大技など)
  2. 種の性格 (PROFILES: 声・材質・属性・大きさ・足もと) × 動きの型 (ACTIONS: 鳴く・被弾・倒れる・振る…)
  3. 名前空間ごとの持ち主 (NS_OWNER: 名前に種がない出来事。例 storm_heart の "roar")
layer は lumina-sfx の spec の 1 層 (id・gain・offsetSec・durationSec・macros)。
id が "fx:<名>" の層は fx.py が作る (録音の素材集にない電気・光・月・影・時・鐘・癒やし・鼓動。12/23)。
"""
import re

# ---------------------------------------------------------------- 素材 (lumina-sfx の id)
VOICE = {
    "beast": ["lion-calls-into-the-dark", "two-lions-call-across-an-enclosure", "lion-heard-through-a-viewing-shelter"],
    "bear": ["grizzly-grumbles-under-brush", "grizzly-heard-across-a-creek", "grizzly-shifts-while-feeding"],
    "hiss": ["cat-hisses-and-springs-away", "goose-hissing-in-warning", "gander-hisses-before-a-honk"],
    "bird": ["raven-caw", "crow-scolds-from-a-rooftop", "two-ravens-trade-calls"],
    "gull": ["goose-single-honk", "gander-hisses-before-a-honk", "geese-warning-flock"],
    "owl": ["owl-double-hoot", "tawny-owl-begins-its-night-call", "owl-answers-from-across-a-field"],
    "wolf": ["wolf-howl-behind-the-treeline", "wolf-replies-over-moving-water", "wolf-pack-joins-a-valley-call"],
    "dog": ["dog-double-bark", "dog-barks-from-behind-a-door", "dog-catches-breath-by-the-gate"],
    "boar": ["pig-grunts", "pig-sniffing-straw", "pigs-jostle-at-a-feed-trough"],
    "goat": ["goat-double-bleat", "goat-calls-across-the-pen", "goat-kids-calling-together"],
    "horse": ["horse-snorting-in-a-stall", "horse-exhales-over-a-stable-door", "horse-contact-nicker"],
    "bray": ["donkey-bray", "donkey-brays-across-a-paddock"],
    "moo": ["cow-moo", "calf-calling-under-a-barn-roof", "cow-calls-over-a-closing-rail"],
    # 12/21: 大きなものの声。遅く低くした狼の遠吠えは鯨の歌に、群れの遠吠えと梟と岩の隙間の風は異界の声になる
    "whale": ["wolf-howl-behind-the-treeline", "wolf-replies-over-moving-water", "wolf-pack-joins-a-valley-call"],
    "divine": ["wolf-pack-joins-a-valley-call", "owl-answers-from-across-a-field", "wind-pushing-through-a-narrow-rock-slot-gust-front-arriving"],
    "insect": ["bee-briefly-checks-a-flower", "hive-lid-lifted-to-a-swarm", "swarm-recedes-into-blossom"],
    "click": ["porcelain-lid-skitter", "joint-crack-with-tendon-release", "cracking-dry-bread-crust"],  # 殻のある虫・蟹 (脚と顎のカチカチ)
    "rat": ["chicks-peeping", "sparrows-quarrel-on-a-sill", "piglet-calling-to-the-litter"],
    "frog": ["frogs-audible-through-reeds", "frog-chorus-below-a-footbridge", "frogs-subside-after-a-splash"],
    "turkey": ["turkey-gobble", "turkeys-answering", "turkey-wing-rustle"],
    "cat": ["cat-meow", "cat-calls-at-a-kitchen-door", "cat-hisses-and-springs-away"],
    "chick": ["chicks-peeping", "hen-warning-call", "chicken-clucks"],
    "breath": ["horse-exhales-over-a-stable-door", "horse-snorting-in-a-stall", "dog-catches-breath-by-the-gate"],
    # 声のない種: 体の材質の音と属性の音だけで鳴く
    "shadow": ["fx:shadow_voice"],
    "hum": ["fx:hum"],  # 体の属性の声 (fx:light_voice・fx:moon_voice・fx:arc_voice …) に読み替える
    "bell": ["fx:bell_voice"],
    "wind": ["howling-wind-loop", "alpine-treeline-gust-peaks-over-camera", "gust-under-a-balcony"],
    "gear": ["leather-strap-flex", "padded-sling-strap-and-swivel-creak", "knife-pass-by-the-sleeve"],
}

MAT = {  # hit / break / rattle / fall
    "bone": ["bone-crunch", "brittle-double-bone-snap", "joint-crack-with-tendon-release", "heavy-crunch-under-falling-weight"],
    "stone": ["rock-pile-impact", "stone-cairn-first-piece-gives-way", "masonry-rubble-settling", "stone-cairn-progressive-collapse"],
    "shell": ["ceramic-pot-cracked-under-pressure", "jar-shatter-on-tile", "porcelain-lid-skitter", "ceramic-roof-tiles-fragments-land-below"],
    "flesh": ["flesh-impact", "soft-tissue-pull-and-snap", "body-dragged-one-length", "heavy-fall-into-wet-leaves"],
    "cloth": ["dull-torso-hit-followed-by-cloth", "raincoat-sleeve-takes-a-body-blow", "leather-strap-flex", "heavy-fall-into-wet-leaves"],
    "metal": ["blacksmith-anvil-strike", "armor-break-dry-crack-and-scrape", "chain-rattle-short", "armor-plate-dropped-on-a-padded-mat"],
    "glass": ["glass-jars-nudged-on-a-shelf", "window-glass-shatter", "arcade-glass-cluster-scattering", "glass-wall-collapse"],
    "wood": ["hardwood-panel-hit-by-arcade-projectile", "dry-branch-snap", "barn-timber-creak", "charred-wood-trestle-progressive-collapse"],
    "ash": ["raking-ash-out-of-a-hearth", "cracking-dry-bread-crust", "handful-of-sand-on-stone", "dust-fallout"],
    "energy": ["bright-energy-impact-on-armor", "energy-shield-collapse", "electrical-arc-snap", "energy-shield-overload-collapse"],
    "water": ["close-palm-slap-with-wet-tail", "heavy-puddle-stomp", "bubbles-rising-beside-a-submerged-wall-water-surging-in", "dive-breaks-the-surface"],
    "feather": ["dull-torso-hit-followed-by-cloth", "hen-bursts-off-a-perch", "duck-flapping-after-a-bath", "heavy-fall-into-wet-leaves"],
    "ice": ["icicle-drop-onto-stone", "crevasse-ice-break", "ice-chip-fallout", "frosted-pond-ice-progressive-collapse"],
}

ELEM = {  # texture(loop) / charge / burst / fade
    "fire": ["ember-bed-under-damp-kindling-low-simmer-loop", "fire-in-a-sheltered-outdoor-brazier-flames-catching",
             "cinematic-petrol-flare-and-falling-cinders", "ember-bed-under-damp-kindling-fire-settling"],
    "elec": ["fx:arc_loop", "fx:arc_charge", "fx:arc_burst", "fx:arc_fade"],
    "water": ["bubbles-rising-beside-a-submerged-wall-gentle-laps-loop", "bubbles-rising-beside-a-submerged-wall-water-surging-in",
              "geyser-lifts-then-rains-back", "bubbles-rising-beside-a-submerged-wall-water-receding"],
    "shadow": ["fx:shadow_loop", "fx:shadow_charge", "fx:shadow_burst", "fx:shadow_fade"],
    "moon": ["fx:moon_loop", "fx:moon_charge", "fx:moon_burst", "fx:moon_fade"],
    "light": ["fx:light_loop", "fx:light_charge", "fx:light_burst", "fx:light_fade"],
    "wind": ["coastal-gale-loop", "alpine-treeline-gust-peaks-over-camera", "gust-under-a-balcony",
             "crosswind-at-a-bridge-flagstaff-wind-dying-away"],
    "earth": ["masonry-rubble-settling", "stone-rubble-slide-after-collapse", "dirt-mound-eruption", "dust-fallout"],
    "time": ["fx:time_loop", "fx:time_charge", "fx:time_burst", "fx:time_fade"],
    "bell": ["fx:bell_loop", "fx:bell_charge", "fx:bell_burst", "fx:bell_fade"],
    "spore": ["dry-grass-wind-loop", "garden-mist-trigger", "potion-bottle-fizz", "dust-fallout"],
}

STEP = {
    "stone": "brick-rubble-careful-toe-placement", "gravel": "gravel-footstep", "sand": "dry-sand-footstep",
    "grass": "grass-footstep", "metal": "metal-deck-footstep", "wood": "hardwood-footstep", "water": "shallow-water-footstep",
    "mud": "mud-squelch-footstep", "snow": "packed-snow-footstep", "ash": "dune-sand-careful-toe-placement",
    "leaf": "dry-leaves-footstep", "tile": "ceramic-tile-footstep", "ice": "icy-crust-footstep", "rubble": "mixed-rubble-footstep",
}

SWING = ["melee-swing", "duel-air-whistle", "light-blade-swish", "staff-sweep"]
BOOM = ["close-concussion-wave", "compact-blast", "deep-quarry-explosion-rock-slap", "distant-blast-roll"]
RISE = ["velvet-title-rise", "low-pass-title-rise", "soft-air-title-rise", "glass-edge-title-rise"]
WHOOSH = ["soft-air-panel-reveal", "low-sweep-into-black", "brushed-metal-whip-cut", "velvet-panel-reveal"]
LAUNCH = ["pneumatic-dart-launch", "bullet-whiz", "arcade-pulse-launcher-world-space-charge-release", "fictional-coil-bolt-open-air-departure"]


# 12/21: 合成だけの素材 (録音のないもの) と、動画の見出し・場面転換の決まりきった「シュッ」はありきたりに聞こえるので使わない。
# 録音の素材 (物の音・生き物・天気) に置きかえる。L() を通るすべての層に効く
# 12/23: 電気・魔法・鼓動は似た録音がなく、蜂の巣・納屋のきしみ・山羊の鈴で代えると合わなかった → fx.py (実録の粒の放電・生の楽器)
REPLACE = {
    "arcade-pulse-launcher-world-space-charge-release": "staff-sweep",
    "blink-teleport": "fx:blink",
    "brushed-metal-whip-cut": "light-blade-swish",
    "bullet-whiz": "duel-air-whistle",
    "capacitor-charge-up": "fx:arc_charge",
    "ceramic-shield-frame-loses-power": "armor-break-dry-crack-and-scrape",
    "cinematic-chapter-card-thump": "drive-fence-stake",
    "coastal-gale-loop": "crosswind-at-a-bridge-flagstaff-sustained-current-loop",
    "coin-pickup-chime": "coin-counter-coin-index",
    "critical-hit-hard-ceramic-doublet": "armor-break-dry-crack-and-scrape",
    "crystal-pickup-tick": "fingertip-on-display-glass",
    "dust-fallout": "handful-of-sand-on-stone",
    "electrical-arc-loop": "fx:arc_loop",
    "electrical-arc-snap": "fx:arc_burst",
    "energy-blade-hum-loop": "fx:light_loop",
    "frost-spell-cast": "crevasse-ice-break",
    "garden-mist-trigger": "watering-can-rose",
    "gravity-implosion-pop": "fx:shadow_burst",
    "healing-spell-bloom": "fx:heal",
    "hose-nozzle-short-spray": "watering-garden-soak",
    "ice-chip-fallout": "frosted-pond-ice-fragments-land-below",
    "industrial-warning-pulse-loop": "mechanical-warning-bell-sharp-trip",
    "low-sweep-into-black": "alpine-treeline-gust-peaks-over-camera",
    "masonry-rubble-settling": "brick-rubble-drop-landing-and-recovery",
    "melee-swing": "staff-sweep",
    "menu-blocked-double-tap": "key-fumbled-against-a-lock",
    "menu-cancel-felt-stop": "book-cover-shut",
    "menu-confirm-pluck": "chisel-tapping-soft-wood",
    "menu-focus-tap": "cards-dealt-onto-a-wooden-counter",
    "menu-tab-snap": "a-page-corner-unfolded",
    "optical-pulse-snap": "fx:light_burst",
    "plasma-vent-hiss": "water-hissing-on-stove-coals-low-simmer-loop",
    "pneumatic-dart-launch": "staff-sweep",
    "potion-bottle-fizz": "bottle-cork-pull",
    "portal-unfold": "fx:swell",
    "power-core-spool-up": "fx:time_charge",
    "prism-repeater-depleted-fizzle": "fx:arc_fade",
    "quest-accepted-chime": "fx:rune",
    "quest-completed-chime": "fx:heal",
    "rune-puzzle-solved": "fx:rune",
    "shadow-spell-cast": "fx:shadow_charge",
    "sharpen-garden-blade": "blade-checks-on-timber",
    "shield-power-cycling-loop": "fx:moon_loop",
    "soft-air-panel-reveal": "alpine-treeline-gust-peaks-over-camera",
    "thin-shield-dissolve": "fx:light_fade",
    "wide-product-reveal-swell": "alpine-treeline-gust-peaks-over-camera",
    "arcade-glass-cluster-scattering": "frosted-pond-ice-fragments-land-below",
    "hardwood-panel-hit-by-arcade-projectile": "drive-fence-stake",
}
# 名前の形で避けるもの (動画の転換・見出しの音、ゲームセンター風に加工した音)
CLICHE = re.compile(r"(title-rise|panel-reveal|page-wipe|match-cut|whip-cut|swipe|pull-away)")


POOLS = {
    "gust": ["alpine-treeline-gust-peaks-over-camera", "autumn-meadow-edge-gust-peaks-over-camera", "cold-reed-shore-gust-peaks-over-camera", "narrow-sandstone-canyon-gust-peaks-over-camera", "crosswind-at-a-bridge-flagstaff-gust-front-arriving", "wind-pushing-through-a-narrow-rock-slot-gust-front-arriving"],
    "swing": ["staff-sweep", "light-blade-swish", "duel-air-whistle", "climber-swings-a-pack-over-a-ledge"],
    "dust": ["sifting-flour-into-a-bowl", "handful-of-sand-on-stone", "frosted-pond-ice-fragments-land-below", "raking-ash-out-of-a-hearth"],
}
for k, v in list(REPLACE.items()):
    if v == "alpine-treeline-gust-peaks-over-camera":
        REPLACE[k] = "gust"
    elif v == "staff-sweep" or k in ("brushed-metal-whip-cut", "bullet-whiz"):
        REPLACE[k] = "swing"
    elif k == "dust-fallout":
        REPLACE[k] = "dust"


REPLACE["low-health-heartbeat-loop"] = "fx:heart"
# 場面に合わない置きかえを、出来事の名前で決め打ちにする (空の目に炉の火、火に鈴、など)
PINS = [
    (r"(sky_eye|watcher|presence)", {"shield-power-cycling-loop": "mountain-wind-in-an-unlatched-tent-flap-intermittent-lulls-loop",
                                     "energy-blade-hum-loop": "mountain-wind-in-an-unlatched-tent-flap-intermittent-lulls-loop"}),
    (r"(ember|scorch|cinder|ash_|hearth)", {"rune-puzzle-solved": "fire-breathing-up-a-stone-chimney-low-simmer-loop",
                                           "healing-spell-bloom": "fire-breathing-up-a-stone-chimney-low-simmer-loop",
                                           "shield-power-cycling-loop": "hearth-fire-behind-an-iron-grate-low-simmer-loop",
                                           "energy-blade-hum-loop": "hearth-fire-behind-an-iron-grate-low-simmer-loop"}),
    (r"(moss|spore)", {"rune-puzzle-solved": "sifting-flour-into-a-bowl", "healing-spell-bloom": "watering-can-rose"}),
]


def clean_spec(spec, ctx, T):
    """clean_layers に加え、"fx:" の層を spec["fx"] に分ける (build.py が fx.py で作って重ねる)。
    lumina の層が残らないときは layers は空 (node には渡さない)"""
    key = _mob_key(ctx.split(":")[1]) if ":" in ctx else ctx
    lay, fxs = [], []
    for x in clean_layers(spec["layers"], ctx):
        if x["id"].startswith("fx:"):
            fxs.append(dict(kind=x["id"][3:], gain=x.get("gain", 1.0), at=x.get("offsetSec", 0.0), T=x.get("durationSec") or max(0.35, T or 1.0),
                            ps=x.get("macros", {}).get("pitchShift", 0.0), name=key))
        else:
            lay.append(x)
    lead = min([x.get("offsetSec", 0.0) for x in lay] or [0.0])
    if lead > 0:  # lumina は 0 秒から鳴る層がないと書き出せない。詰めて書き出し、build.py が頭に戻す
        lay = [dict(x, offsetSec=round(x.get("offsetSec", 0.0) - lead, 4)) for x in lay]
    return dict(spec, layers=lay, fx=fxs, lead=lead)


def clean_layers(layers, ctx):
    """合成・決まりきった素材を録音に置きかえる。役ごとの組 (POOLS) からは出来事の名前で選ぶ (同じ素材ばかりにしない)"""
    import zlib
    out = []
    pins = {}
    for rx, m in PINS:
        if re.search(rx, ctx):
            pins.update(m)
    for lay in layers:
        id = lay["id"]
        r = pins.get(id) or REPLACE.get(id)
        if r is None and CLICHE.search(id):
            r = "swing" if re.search(r"(whip|swipe|cut)", id) else "gust"
        if r is not None:
            if r in POOLS:
                pool = POOLS[r]
                r = pool[zlib.crc32((ctx + "|" + id).encode()) % len(pool)]
            lay = dict(lay, id=r)
        out.append(lay)
    return out


def L(id, g=1.0, t=0.0, dur=None, ps=0.0, speed=None, grit=None, size=None, punch=None, distance=None):
    lay = {"id": id}
    if g != 1.0:
        lay["gain"] = round(g, 3)
    if t:
        lay["offsetSec"] = round(t, 3)
    if dur:
        lay["durationSec"] = round(dur, 3)
    m = {}
    if ps:
        m["pitchShift"] = round(max(-24, min(24, ps)), 2)
    for k, v in (("speed", speed), ("grit", grit), ("size", size), ("punch", punch), ("distance", distance)):
        if v is not None:
            m[k] = v
    if m:
        lay["macros"] = m
    return lay


# ---------------------------------------------------------------- 種の性格
# voice: VOICE の鍵 / vp: 声の高さ (半音) / mat: 材質 / elem: 属性 / big: 0 小〜1 巨 / surf: 足もと
def P(voice, vp=0, mat="flesh", elem=None, big=0.4, surf="stone"):
    return dict(voice=voice, vp=vp, mat=mat, elem=elem, big=big, surf=surf)


PROFILES = {
    # 第 1 章 岩鯨の背と大陸
    "bone_sentinel": P("bear", -3, "bone", None, 0.5, "gravel"),
    "elder_sentry": P("bear", -6, "bone", "earth", 0.75, "gravel"),
    "bone_soldier": P("hiss", -6, "bone", None, 0.45, "gravel"),
    "bone_bowman": P("hiss", -4, "bone", None, 0.4, "gravel"),
    "bone_standard": P("whale", -10, "bone", "earth", 0.7, "gravel"),
    "rib_archer": P("hiss", -3, "bone", None, 0.4, "gravel"),
    "spine_hare": P("rat", -4, "bone", None, 0.2, "grass"),
    "moss_crawler": P("frog", -8, "flesh", "spore", 0.3, "grass"),
    "rock_shell_beetle": P("click", -4, "stone", None, 0.35, "stone"),
    "bone_hauler": P("boar", -8, "bone", None, 0.55, "gravel"),
    "whalebone_captain": P("beast", -7, "bone", "earth", 0.85, "gravel"),
    "captain": P("beast", -7, "bone", "earth", 0.85, "gravel"),
    "stone_whale_heart": P("whale", -14, "stone", "earth", 1.0, "stone"),
    "stone_heart": P("whale", -14, "stone", "earth", 1.0, "stone"),
    "elder_sentinel": P("bear", -8, "bone", "earth", 0.8, "gravel"),
    "ch1back_elder": P("bear", -8, "bone", "earth", 0.8, "gravel"),
    "bone_mortar": P("boar", -9, "bone", "earth", 0.65, "gravel"),
    "ch1back_mortar": P("boar", -9, "bone", "earth", 0.65, "gravel"),
    "bone_gull": P("gull", -2, "bone", "wind", 0.3, "gravel"),
    "ch1back_gull": P("gull", -2, "bone", "wind", 0.3, "gravel"),
    "grain_rat": P("rat", -2, "flesh", None, 0.15, "grass"),
    "stray_wisp": P("hum", 5, "energy", "light", 0.15, "grass"),
    "feral_dog": P("dog", -2, "flesh", None, 0.35, "grass"),
    "moss_dead": P("bear", -10, "flesh", "spore", 0.55, "mud"),
    "mist_angler": P("frog", -10, "flesh", "water", 0.5, "mud"),
    "bandit": P("gear", 0, "cloth", None, 0.4, "gravel"),
    "bandit_archer": P("gear", 0, "cloth", None, 0.4, "gravel"),
    "bandit_chief": P("gear", -2, "metal", None, 0.55, "gravel"),
    "rock_boar": P("boar", -5, "stone", "earth", 0.6, "stone"),
    "heart_warden": P("breath", -10, "bone", "shadow", 1.0, "stone"),
    "rare_beast": P("goat", 3, "metal", "light", 0.3, "grass"),
    # 乗り物 (12/23)
    "mount_horn_beast": P("moo", -3, "flesh", None, 0.5, "gravel"),
    "mount_ash_deer": P("goat", -6, "flesh", None, 0.2, "leaf"),
    "mount_great_lizard": P("hiss", -5, "flesh", None, 0.3, "gravel"),
    "mount_whale_calf": P("whale", -3, "flesh", None, 0.6, "mud"),
    "mount_shell_tortoise": P("breath", -5, "shell", None, 0.5, "sand"),
    "mount_storm_chick": P("chick", -5, "feather", None, 0.1, "leaf"),
    "mount_ember_fox": P("dog", 5, "flesh", None, 0.1, "leaf"),
    "mount_abyss_gecko": P("frog", 1, "flesh", None, 0.2, "tile"),
    "mount_star_lynx": P("cat", -5, "flesh", None, 0.2, "grass"),
    "mount_sky_ray": P("whale", 5, "flesh", "wind", 0.4, "snow"),
    "mount_carriage": P("horse", 0, "wood", None, 0.4, "gravel"),
    # 潮
    "coral_thrall": P("frog", -9, "shell", "water", 0.45, "sand"),
    "reef_scuttler": P("click", 2, "shell", "water", 0.2, "sand"),
    "bubble_puffer": P("frog", 2, "water", "water", 0.25, "water"),
    "bubble": P("frog", 4, "water", "water", 0.1, "water"),
    "reef_nest": P("click", -4, "shell", "water", 0.5, "sand"),
    "tide_beckoner": P("whale", -12, "water", "water", 0.95, "water"),
    "tidepool_clam": P("click", -2, "shell", "water", 0.3, "sand"),
    "sand_burrower": P("hiss", -8, "flesh", "earth", 0.45, "sand"),
    "drift_hermit": P("click", 0, "shell", "water", 0.25, "sand"),
    "shore_warden": P("bear", -6, "shell", "water", 0.7, "sand"),
    "tide_crab": P("click", -5, "shell", "water", 0.5, "sand"),
    "tide_heart": P("bear", -14, "water", "water", 1.0, "water"),
    "tide": P("bear", -12, "water", "water", 0.9, "water"),
    "salt_husk": P("hiss", -6, "ash", "water", 0.45, "sand"),
    "tide_hands": P("frog", -8, "water", "water", 0.45, "water"),
    "white_shell_keeper": P("bear", -7, "shell", "water", 0.7, "sand"),
    "conch": P("whale", -10, "shell", "water", 0.6, "sand"),
    "ebb": P("frog", -8, "water", "water", 0.5, "water"),
    # 嵐
    "feather_warden": P("bird", -6, "feather", "wind", 0.6, "stone"),
    "static_moth": P("insect", 0, "energy", "elec", 0.2, "stone"),
    "static_puff": P("insect", 4, "energy", "elec", 0.15, "stone"),
    "charged_moth": P("insect", 0, "energy", "elec", 0.2, "stone"),
    "thunder_supplicant": P("breath", -4, "cloth", "elec", 0.55, "stone"),
    "raiju": P("beast", -3, "flesh", "elec", 0.8, "stone"),
    "peak_fledgling": P("bird", 3, "feather", "wind", 0.25, "stone"),
    "lightning_gleaner": P("bird", -2, "feather", "elec", 0.35, "metal"),
    "lightning_idol": P("hum", -8, "stone", "elec", 0.55, "stone"),
    "scorched_warden": P("bird", -8, "feather", "elec", 0.65, "stone"),
    "scorched_bird": P("bird", -3, "feather", "fire", 0.3, "stone"),
    "thunder_wolf": P("wolf", -3, "flesh", "elec", 0.5, "stone"),
    "storm_ram": P("goat", -6, "flesh", "wind", 0.55, "stone"),
    "storm_heart": P("beast", -12, "energy", "elec", 1.0, "stone"),
    "storm": P("bird", -10, "feather", "wind", 0.9, "stone"),
    # 熾
    "ash_thrall": P("bear", -6, "ash", "fire", 0.5, "ash"),
    "cinder_roller": P("boar", -4, "stone", "fire", 0.35, "ash"),
    "cinder_mite": P("insect", -2, "ash", "fire", 0.15, "ash"),
    "ember_moth": P("insect", 2, "ash", "fire", 0.15, "ash"),
    "ash_smith": P("beast", -9, "metal", "fire", 0.9, "metal"),
    "ember_heart": P("breath", -13, "stone", "fire", 1.0, "ash"),
    "ember": P("beast", -12, "stone", "fire", 1.0, "ash"),
    "ash_lizard": P("hiss", -6, "flesh", "fire", 0.45, "ash"),
    "ember_jackal": P("dog", -3, "flesh", "fire", 0.4, "ash"),
    "ash_dragger": P("boar", -6, "ash", "fire", 0.4, "ash"),
    "ash_striker": P("hiss", -4, "ash", "fire", 0.45, "ash"),
    "ash_trail": P("hiss", -2, "ash", "fire", 0.3, "ash"),
    "backfire": P("boar", -8, "metal", "fire", 0.55, "ash"),
    "ember_keeper": P("bear", -8, "stone", "fire", 0.65, "ash"),
    "soot_child": P("cat", 2, "ash", "fire", 0.2, "ash"),
    "elder_thrall": P("bear", -10, "ash", "fire", 0.8, "ash"),
    "forge": P("beast", -10, "metal", "fire", 0.8, "metal"),
    "keeper": P("bear", -9, "stone", "fire", 0.8, "ash"),
    "striker": P("hiss", -4, "ash", "fire", 0.45, "ash"),
    # 淵・深み
    "bone_picker": P("bird", -6, "bone", "shadow", 0.35, "gravel"),
    "rib_guard": P("bear", -7, "bone", "shadow", 0.6, "gravel"),
    "bone_flute": P("owl", -5, "bone", "wind", 0.35, "gravel"),
    "ceiling_walker": P("insect", -10, "flesh", "shadow", 0.45, "stone"),
    "ceiling": P("insect", -10, "flesh", "shadow", 0.45, "stone"),
    "heartbeat_mimic": P("breath", -8, "flesh", "shadow", 0.45, "mud"),
    "heartbeat": P("breath", -8, "flesh", "shadow", 0.45, "mud"),
    "lamp_eater": P("hiss", -8, "flesh", "shadow", 0.5, "stone"),
    "lamp_eye": P("hum", -6, "glass", "light", 0.4, "stone"),
    "lamp_moth": P("insect", 1, "glass", "light", 0.2, "stone"),
    "lamp": P("hum", -2, "glass", "light", 0.3, "stone"),
    "nameless_shape": P("shadow", -6, "flesh", "shadow", 0.5, "stone"),
    "past_shadow": P("shadow", -3, "cloth", "shadow", 0.45, "stone"),
    "rope_hanger": P("breath", -6, "wood", "shadow", 0.45, "wood"),
    "rope": P("breath", -6, "wood", "shadow", 0.45, "wood"),
    "bell_mourner": P("bell", -10, "metal", "bell", 0.5, "stone"),
    "mourner": P("bell", -10, "metal", "bell", 0.5, "stone"),
    "last_bellkeeper": P("bell", -14, "metal", "bell", 0.85, "stone"),
    "mist_bird": P("owl", 0, "feather", "wind", 0.3, "stone"),
    "bird": P("owl", 0, "feather", "wind", 0.3, "stone"),
    "net_caster": P("frog", -6, "cloth", "water", 0.45, "mud"),
    "caster": P("frog", -6, "cloth", "water", 0.45, "mud"),
    "stake": P("hum", -10, "wood", "shadow", 0.4, "wood"),
    "beam": P("hum", 0, "energy", "light", 0.3, "stone"),
    "moth": P("insect", 1, "glass", "light", 0.2, "stone"),
    "eye": P("hum", -10, "glass", "light", 0.7, "stone"),
    "echo": P("shadow", 0, "glass", "time", 0.4, "stone"),
    # 月・雲 (終章)
    "founder": P("divine", -12, "stone", "light", 0.9, "stone"),
    "full_keeper": P("bear", -10, "stone", "moon", 0.85, "stone"),
    "fallen_plume": P("bird", -4, "feather", "wind", 0.45, "stone"),
    "plume_warden": P("bird", -8, "feather", "wind", 0.65, "stone"),
    "pilgrim_plume": P("bird", -10, "feather", "wind", 0.9, "stone"),
    "pilgrim_hand": P("divine", -12, "stone", "light", 0.9, "stone"),
    "pilgrim_eye": P("hum", -12, "glass", "light", 0.9, "stone"),
    "pilgrim_moon": P("divine", -14, "stone", "moon", 1.0, "stone"),
    "pilgrim": P("divine", -12, "stone", "light", 0.95, "stone"),
    "plume": P("bird", -8, "feather", "wind", 0.65, "stone"),
    "warden": P("bird", -8, "feather", "wind", 0.65, "stone"),
    "wing": P("bird", -10, "feather", "wind", 0.9, "stone"),
    "seat": P("hum", -12, "stone", "light", 0.9, "stone"),
    "hand": P("divine", -12, "stone", "light", 0.9, "stone"),
    "self": P("shadow", -2, "cloth", "shadow", 0.5, "stone"),
    "rewinder": P("bear", -8, "metal", "time", 0.7, "stone"),
    "rewind": P("hum", -4, "metal", "time", 0.4, "stone"),
    "mirror_bearer": P("hum", -6, "glass", "moon", 0.55, "stone"),
    "bearer": P("hum", -6, "glass", "moon", 0.55, "stone"),
    "mirror": P("hum", -2, "glass", "moon", 0.4, "stone"),
    "moon_core": P("divine", -14, "glass", "moon", 1.0, "stone"),
    "core": P("divine", -14, "glass", "moon", 1.0, "stone"),
    "moon_leaper": P("rat", -6, "flesh", "moon", 0.3, "stone"),
    "leaper": P("rat", -6, "flesh", "moon", 0.3, "stone"),
    "moon_scale": P("bear", -10, "metal", "moon", 0.85, "stone"),
    "scale": P("bear", -10, "metal", "moon", 0.85, "stone"),
    "moon": P("divine", -14, "stone", "moon", 1.0, "stone"),
    "dust_crawler": P("insect", -8, "ash", "earth", 0.3, "sand"),
    "crawler": P("insect", -8, "ash", "earth", 0.3, "sand"),
    "shell_hare": P("rat", -4, "shell", None, 0.2, "grass"),
    "hare": P("rat", -4, "shell", None, 0.2, "grass"),
    "cliff_creeper": P("click", -5, "stone", "earth", 0.45, "stone"),
    "creeper": P("click", -5, "stone", "earth", 0.45, "stone"),
    "push_stone": P("bear", -12, "stone", "earth", 0.7, "stone"),
    "stone": P("bear", -12, "stone", "earth", 0.7, "stone"),
    "shadow_stitcher": P("hiss", -6, "cloth", "shadow", 0.4, "stone"),
    "stitcher": P("hiss", -6, "cloth", "shadow", 0.4, "stone"),
    "shadow_embracer": P("bear", -12, "flesh", "shadow", 0.85, "stone"),
    "embracer": P("bear", -12, "flesh", "shadow", 0.85, "stone"),
    "light_swarm": P("insect", 2, "energy", "light", 0.3, "stone"),
    "swarm": P("insect", 2, "energy", "light", 0.3, "stone"),
    "light": P("hum", 2, "energy", "light", 0.4, "stone"),
    "shade_strider": P("horse", -8, "cloth", "shadow", 0.6, "stone"),
    "strider": P("horse", -8, "cloth", "shadow", 0.6, "stone"),
    "rift_wing": P("bird", -6, "feather", "time", 0.5, "stone"),
    "rift_armor": P("bear", -8, "metal", "time", 0.65, "metal"),
    "armor": P("bear", -8, "metal", "time", 0.65, "metal"),
    "rift_serpent": P("hiss", -8, "flesh", "time", 0.55, "stone"),
    "serpent": P("hiss", -8, "flesh", "time", 0.55, "stone"),
    "waning_blade": P("hum", -6, "metal", "moon", 0.6, "metal"),
    "blade": P("hum", -6, "metal", "moon", 0.6, "metal"),
    "remnant": P("shadow", -4, "stone", "moon", 0.5, "stone"),
    # 月の仕掛け (石の台・扉・星の灯・影の橋・時を止める)
    "star_lamp": P("hum", 4, "glass", "light", 0.2, "stone"),
    "shadow_bridge": P("shadow", -4, "stone", "shadow", 0.5, "stone"),
    "ledge": P("bear", -14, "stone", "earth", 0.8, "stone"),
    "plate": P("bear", -12, "stone", "earth", 0.6, "stone"),
    "weight": P("bear", -12, "stone", "earth", 0.6, "stone"),
    "door": P("bear", -14, "stone", "earth", 0.8, "stone"),
    "moment": P("hum", -8, "glass", "time", 0.6, "stone"),
}

# 名前に種がない出来事の持ち主 (名前空間ごと)
NS_OWNER = {
    "skyabyss_storm_heart": "storm_heart",
    "skyabyss_finale": "pilgrim",
    "skyabyss_moon": "moon",
    "skyabyss_abyss_a": "nameless_shape",
    "skyabyss_abyss_b": "nameless_shape",
    "skyabyss_ch4": "ash_thrall",
    "skyabyss_ch2": "tide",
    "skyabyss_story": "pilgrim",
    "skyabyss": "stone_heart",
}

# 動きの型 (名前の最後の語・含まれる語)。上から順に当てる
ACTIONS = [
    # 語尾がほかの型に似ていて取り違えるもの (12/23: rain・chain が "in"、discharge が "charge" に当たっていた)
    ("creak", r"(^|_)chain$"),
    ("rain", r"_rain$"),
    ("burst", r"discharge$"),
    ("beam", r"_(beam|rail|beam_fire)$"),
    ("stone_move", r"^(door_(open|close)|plate_(move|on)|ledge_(back|shake)|stone_push|weight_set|pilgrim_close|stone_heart_plate_lock)$"),
    ("tick", r"(_tick|_clock|echo_record|echo_stored|moment_stop)$"),
    ("hop", r"_(hop|jump)$"),
    ("pull", r"_(pull|caught)$"),
    ("wave", r"_wave$"),
    ("ambient", r"(ambient|idle|hum|presence|sway)$"),
    ("hurt", r"(hurt|struck|stagger|exposed)$"),
    ("death", r"(death|topple)$"),
    ("step", r"(step|prints)$"),
    ("tell", r"(tell|telegraph|warn|charge|raise|stance|crouch|inhale|draw|aim|rise|lift|heat|kneel|ring|(?<![a-z])in|align|weight|tilt|summon|key_form)$"),
    ("swing", r"(swing|sweep|slash|thrust|cleave|claw|rake|scrape|attack|strike|pierce|lunge|riposte|hit|reach|grab|blade|judge|touch)$"),
    ("slam", r"(slam|stomp|land|quake|thud|bonk|plant|fall|drop|plunge|ground|floor|shockwave|push|rock|hop|jump)$"),
    ("shoot", r"(shoot|fire|spit|spray|throw|volley|barrage|cast|beam|shot|pellet|orb|rail|spear|feather|web|net)$"),
    ("burst", r"(burst|blast|discharge|shatter|break|explode|flare|ignite|release|crack|split|flash|petrify|sparks|stun)$"),
    ("roar", r"(roar|shout|cry|howl|call|horn|flute|beckon|song|rage|taunt|bell|whisper)$"),
    ("flap", r"(wing_?beat|flap|flutter)$"),
    ("dive", r"(dive|rush|pounce|leap|dash|roll|backstep|plunge|swallow)$"),
    ("bite", r"(bite|snap|caught|pull)$"),
    ("guard", r"(open|close|hide|curl|flip|guard|block|shield|lock|fold|join|on|place|set|move|turn|wake|tap)$"),
    ("fade", r"(lamp_out|_fade)$"),
    ("breath", r"(breath|out|hiss|snuff|mirror|lure|sink|emerge|burrow|dig|bulge|deflate|inflate)$"),
    ("pulse", r"(pulse|beat|heartbeat|tick|clock|resonance|echo|record|stored|stop)$"),
    ("fade", r"(fade|fading|silence|recede|dim|out|veil|depart|rewind|back|return|allies)$"),
    ("mark", r"(mark|stare|lit|bright|reveal|chill|embers|body|light_body)$"),
    ("water", r"(wave|flood|rain|whirl|current|ebb|tide|surf|bubble|pop|pearl|shell|waves)$"),
    ("creak", r"(creak|chain|scrape|grind|gale|wind|shake|rumble|far|scorch|frozen)$"),
]

DEFAULT_LEN = {"ambient": 1.4, "hurt": 0.45, "death": 1.6, "step": 0.3, "tell": 1.4, "swing": 0.6, "slam": 1.4, "shoot": 0.9,
               "burst": 1.4, "roar": 2.2, "dive": 0.9, "bite": 0.5, "guard": 0.6, "breath": 1.5, "flap": 0.7, "pulse": 1.4,
               "fade": 2.0, "mark": 1.2, "water": 2.0, "creak": 1.6, "rain": 1.8, "beam": 1.6, "stone_move": 1.6, "tick": 1.0,
               "hop": 0.4, "pull": 0.7, "wave": 1.4}
DEFAULT_RMS = {"ambient": -24, "hurt": -17, "death": -19, "step": -25, "tell": -21, "swing": -19, "slam": -16, "shoot": -19,
               "burst": -17, "roar": -18, "dive": -20, "bite": -18, "guard": -21, "breath": -23, "flap": -22, "pulse": -21,
               "fade": -24, "mark": -21, "water": -21, "creak": -22, "rain": -20, "beam": -18, "stone_move": -20, "tick": -23,
               "hop": -24, "pull": -19, "wave": -18}
VARIANTS = {"ambient": 2, "hurt": 3, "step": 3, "swing": 2, "bite": 2, "flap": 2, "death": 2}


def action_of(name):
    for act, rx in ACTIONS:
        if re.search(rx, name):
            return act
    return "mark"


def owner_of(ns, name):
    best = None
    for k in PROFILES:
        if name == k or name.startswith(k + "_"):
            if best is None or len(k) > len(best):
                best = k
    return best or NS_OWNER.get(ns, "stone_heart")


def pick(lst, v):
    return lst[v % len(lst)]


# 12/21: 敵ごとの手ざわり (材質・属性から選ぶ録音の層)。同じ動物の声を元にしても敵ごとに違って聞こえるように
TEXTURE = {
    "bone": ["barn-timber-creak", "cupboard-door-creak", "chain-pulled-slowly-through-a-ring", "key-left-swinging-in-a-door"],
    "stone": ["wind-pushing-through-a-narrow-rock-slot-intermittent-lulls-loop", "dry-stone-wall-in-farmland-loop", "handful-of-sand-on-stone", "armored-crawler-slow-pivot-on-stone"],
    "shell": ["porcelain-lid-skitter", "bilge-water-sloshing-beneath-floorboards-gentle-laps-loop", "cupboard-door-creak"],
    "flesh": ["dog-catches-breath-by-the-gate", "horse-exhales-over-a-stable-door", "barn-timber-creak", "body-dragged-one-length"],
    "metal": ["chain-pulled-slowly-through-a-ring", "padded-sling-strap-and-swivel-creak", "paddock-gate-swing"],
    "water": ["bilge-water-sloshing-beneath-floorboards-gentle-laps-loop", "eddy-in-a-rocky-culvert-gentle-laps-loop", "bubbles-rising-beside-a-submerged-wall-gentle-laps-loop"],
    "fire": ["fire-breathing-up-a-stone-chimney-low-simmer-loop", "water-hissing-on-stove-coals-low-simmer-loop", "hearth-fire-behind-an-iron-grate-low-simmer-loop"],
    "elec": ["fx:arc_fade", "fx:arc_voice"],
    "wind": ["wind-pushing-through-a-narrow-rock-slot-intermittent-lulls-loop", "crosswind-at-a-bridge-flagstaff-intermittent-lulls-loop", "howling-wind-loop"],
    "shadow": ["cupboard-door-creak", "fx:shadow_loop", "wind-pushing-through-a-narrow-rock-slot-intermittent-lulls-loop"],
    "moon": ["fx:moon_voice", "porcelain-lid-skitter"],
    "light": ["fx:light_voice", "glass-jars-nudged-on-a-shelf"],
    "time": ["fx:time_voice", "fx:time_loop"],
    "bell": ["fx:bell_voice", "chain-pulled-slowly-through-a-ring"],
    "ice": ["crevasse-ice-break", "frosted-pond-ice-debris-shifted-under-load", "icy-crust-footstep"],
    "earth": ["handful-of-sand-on-stone", "dry-grass-wind-loop", "armored-crawler-slow-pivot-on-stone"],
}


def _mob_key(name):
    for k in ("_ambient", "_hurt", "_death", "_step", "_roar", "_tell", "_swing", "_slam", "_shoot", "_burst"):
        if name.endswith(k):
            return name[: -len(k)]
    return name.rsplit("_", 1)[0]


# 同じ敵の、同じ型の技どうしを聞き分けるための一枚 (12/23)。技の名前の言葉 → (素材, gain, 高さ, 始まり)。上から順に、当たった 1 つだけ
ACCENT = [
    (r"(slam_tell|crouch|weight|lift|drop_tell|fall_tell)$", ("dry-rope-drawn-over-a-beam", 0.7, -6, 0)),
    (r"(wave_tell|scrape_tell|judge_tell|beat_tell|sweep_tell)$", ("gust-under-a-balcony", 0.8, 0, 0)),
    (r"rain_tell$", ("a-sudden-burst-of-rain", 0.45, 3, 0.1)),
    (r"kneel$", ("dull-torso-hit-followed-by-cloth", 1.0, -5, 0.05)),
    (r"telegraph$", ("wrought-iron-hook-against-stone", 0.8, -3, 0)),
    (r"(inhale|heat|_charge)$", ("horse-exhales-over-a-stable-door", 0.6, -6, 0)),
    (r"(chain|chain_break)$", ("chain-pulled-slowly-through-a-ring", 0.9, -3, 0)),
    (r"(shatter|_crack|shell_break)$", ("ceramic-pot-cracked-under-pressure", 0.9, -3, 0)),
    (r"flame_(burst|charge)$", ("fire-in-a-sheltered-outdoor-brazier-flames-catching", 1.0, -3, 0)),
    (r"spike_(burst|charge)$", ("bone-crunch", 0.9, -4, 0)),
    (r"shockwave$", ("stone-rubble-slide-after-collapse", 0.9, -4, 0.05)),
    (r"plate_(fall|lock)$", ("armor-plate-dropped-on-a-padded-mat", 0.8, -6, 0)),
    (r"(stomp|thud|plant)$", ("drive-fence-stake", 0.9, -7, 0)),
    (r"(thrust|plunge|pounce)$", ("duel-air-whistle", 0.6, 4, 0)),
    (r"(reach|grab|_cast)$", ("dry-rope-drawn-over-a-beam", 0.6, 2, 0)),
    (r"snuff$", ("fx:shadow_fade", 0.9, 3, 0)),
    (r"(pearl|_bubble)$", ("bubbles-rising-beside-a-submerged-wall-gentle-laps-loop", 0.9, 4, 0)),
    (r"_whirl$", ("eddy-in-a-rocky-culvert-gentle-laps-loop", 1.0, 0, 0)),
    (r"_ebb$", ("bubbles-rising-beside-a-submerged-wall-water-receding", 0.9, -2, 0)),
    (r"tide_heart_shell$", ("porcelain-lid-skitter", 0.8, -3, 0)),
    (r"tilt$", ("cupboard-door-creak", 0.8, -4, 0)),
    (r"(allies|summon|_join)$", ("fx:rune", 0.6, -3, 0)),
    (r"(rewind|rewind_back)$", ("fx:time_charge", 0.7, 0, 0)),
    (r"echo_record$", ("fx:bell_burst", 0.6, 4, 0)),
    (r"echo_stored$", ("fx:rune", 0.6, 2, 0)),
    (r"rewind_tick$", ("joint-crack-with-tendon-release", 0.7, 4, 0)),
    (r"(veil|_impact)$", ("fx:light_fade", 0.7, 0, 0.03)),
    (r"heart_pulse$", ("ember-bed-under-damp-kindling-fire-settling", 0.8, -2, 0)),
    (r"emerge$", ("stone-rubble-slide-after-collapse", 0.8, -1, 0.05)),
    (r"grind$", ("millstone-first-turn", 1.0, -2, 0)),
]
RISE_DOWN = [(r"(open|_on|_call|_light)$", 4), (r"(close|_off)$", -3)]  # 対になる動き (開く・閉じる、呼ぶ・吠える) は高さで分ける


def _mob_layers0(prof, act, v, T, name):
    """種の性格と動きの型から層を組む。v は変種の番号 (0..)。T は長さの目安 (秒)"""
    vo = VOICE[prof["voice"]]
    vp = prof["vp"] + (v * 0.7 - 0.7 if v else 0)  # 変種ごとに少し高さを変える
    mat = MAT[prof["mat"]]
    el = ELEM.get(prof["elem"]) if prof["elem"] else None
    big = prof["big"]
    low = -round(big * 5)  # 大きいほど材質の音を下げる
    under = 0.25 if el and el[0].startswith("fx:") else 0.04  # 声の下に敷く属性の音
    lay = []
    if act == "ambient":
        lay.append(L(pick(vo, v), 1.0, 0, max(0.6, T), vp, grit=0.25 + big * 0.3))
        if el:
            lay.append(L(el[0], under, 0, max(0.6, T)))
    elif act == "hurt":
        soft = prof["mat"] in ("flesh", "cloth", "feather")
        lay.append(L(pick([mat[0], "flesh-impact" if soft else mat[1], mat[0]], v), 0.9, 0, None, low + 2))
        lay.append(L(pick(vo, v + 1), 0.75, 0.02, max(0.3, T * 0.9), vp + 2, grit=0.35))
    elif act == "death":
        lay.append(L(pick(vo, v), 1.0, 0, max(0.9, T * 0.8), vp - 3, speed=0.85, grit=0.3))
        lay.append(L(mat[3], 0.7, min(0.5, T * 0.3), None, low))
        if el:
            lay.append(L(el[3], 0.3, min(0.6, T * 0.35), None))
    elif act == "step":
        lay.append(L(STEP[prof["surf"]], 1.0, 0, None, low * 1.2 + (v - 1) * 0.8))
        if prof["mat"] in ("bone", "shell", "metal", "stone"):
            lay.append(L(mat[2], 0.18, 0.01, 0.25, low))
    elif act == "tell":
        # 予兆は、その敵の属性の溜めと体の材質の音と声で聞き分けられるようにする (前は全員が同じ風の音で始まっていた)
        lay.append(L(el[1] if el else mat[2], 0.9, 0, max(0.5, T), low))
        lay.append(L(mat[2] if el else mat[0], 0.45, T * 0.15, max(0.4, T * 0.6), low - 2))
        lay.append(L(pick(vo, v), 0.35 + big * 0.35, T * 0.25, max(0.5, T * 0.6), vp - 2, grit=0.4))
    elif act == "swing":
        lay.append(L(pick(SWING, v + (2 if big < 0.3 else 0)), 1.0, 0, None, low * 1.5))
        lay.append(L(mat[0], 0.55, 0.12, None, low))
        if big > 0.5:
            lay.append(L(pick(vo, v), 0.35, 0.0, max(0.4, T * 0.6), vp, grit=0.4))
    elif act == "slam":
        if big > 0.55:  # 地を揺らすのは大きな敵だけ。小さな敵の着地に爆発の音を使わない
            lay.append(L(BOOM[0], 0.9, 0, None, low * 1.5, size=0.5 + big * 0.5))
        else:
            lay.append(L("drive-fence-stake", 0.6, 0, None, -6))
        lay.append(L(mat[3] if big > 0.5 else mat[0], 0.8, 0.03, None, low))
        if el:
            lay.append(L(el[2], 0.45, 0.05, None))
    elif act == "shoot":
        lay.append(L(pick(LAUNCH, v), 0.8, 0, None, low))
        if el:
            lay.append(L(el[2], 0.8, 0.04, None))
        else:
            lay.append(L(mat[2], 0.5, 0.05, 0.6))
    elif act == "burst":
        lay.append(L(el[2] if el else mat[1], 1.0, 0, None, low))
        lay.append(L(mat[1], 0.7, 0.04, None, low))
        if big > 0.5:
            lay.append(L(BOOM[0], 0.6, 0.0, None, low * 1.5, size=0.8))
    elif act == "roar":
        lay.append(L(pick(vo, v), 1.0, 0, max(1.0, T), vp - 1, grit=0.35 + big * 0.35, size=0.5 + big * 0.5))
        if el:
            lay.append(L(el[0], under, 0, max(1.0, T)))
    elif act == "dive":
        lay.append(L(pick(WHOOSH, v), 0.9, 0, None, low))
        lay.append(L(pick(vo, v), 0.5, 0.05, max(0.4, T * 0.6), vp + 1, grit=0.3))
    elif act == "bite":
        lay.append(L("bone-crunch", 0.9, 0.04, None, low + 3))
        lay.append(L(pick(VOICE["hiss"], v), 0.6, 0, 0.35, prof["vp"] / 2))
    elif act == "guard":
        if el and el[0].startswith("fx:"):
            lay.append(L(el[3] if re.search(r"(close|hide|fold|block|shield)$", name) else el[1], 0.9, 0, max(0.4, T), low))
        lay.append(L(mat[2], 0.9, 0, max(0.3, T), low))
        lay.append(L(mat[0], 0.5, 0.08, None, low))
    elif act == "breath":
        lay.append(L(pick(VOICE["breath"], v), 0.9, 0, max(0.6, T), vp - 2))
        lay.append(L(el[0] if el else "plasma-vent-hiss", 0.12, 0, max(0.6, T)))
    elif act == "flap":
        lay.append(L(pick(["duck-flapping-after-a-bath", "hen-bursts-off-a-perch", "sparrows-startle-out-of-ivy"], v), 1.0, 0, max(0.4, T), low * 1.4))
    elif act == "pulse":
        if re.search(r"(heart|beat)", name) and not name.endswith("_echo"):
            lay.append(L("fx:heart", 1.0, 0, max(0.8, T), low))
        else:
            lay.append(L(pick(vo, v), 0.9, 0, max(0.6, T * 0.8), vp))
        if el:
            lay.append(L(el[1], 0.2, 0, max(0.8, T)))
    elif act == "fade":
        lay.append(L(el[3] if el else "thin-shield-dissolve", 0.9, 0, max(1.0, T)))
        if prof["elem"] in (None, "wind", "earth"):
            lay.append(L(pick(WHOOSH, v), 0.4, 0, None, -6))
    elif act == "mark":
        lay.append(L(el[1] if el else mat[2], 0.8, 0, max(0.5, T * 0.8), low))
        lay.append(L("fx:rune", 0.5, 0.05, max(0.6, T), low * 2))
    elif act == "water":
        lay.append(L(pick(["ocean-breaker-at-a-rock-ledge", "geyser-lifts-then-rains-back", "a-sudden-burst-of-rain"], v), 1.0, 0, max(0.8, T), low))
        lay.append(L(ELEM["water"][1], 0.5, 0, max(0.8, T)))
    elif act == "rain":  # 降ってくる粒: 属性のはじけを間を空けて 3 つ、下に敷き
        src = el[2] if el else mat[0]
        for i, (t, g, p) in enumerate(((0, 0.9, 0), (0.31, 0.7, 3), (0.74, 0.8, -2))):
            lay.append(L(src, g, t * min(1.0, T / 1.4), 0.7 if src.startswith("fx:") else None, low + p))
        if el and not src.startswith("fx:"):
            lay = lay[:2] + [L("a-sudden-burst-of-rain", 0.5, 0, max(1.0, T))]
    elif act == "beam":  # 伸びる光・雷: 頭のはじけのあと、属性の音が続く
        lay.append(L(el[2] if el else mat[1], 1.0, 0, 0.6, low))
        lay.append(L(el[0] if el else "howling-wind-loop", 0.8, 0.05, max(0.8, T), low / 2))
        lay.append(L("alpine-treeline-gust-peaks-over-camera", 0.25, 0, max(0.8, T), -4))
    elif act == "stone_move":  # 石の扉・台・棚がずれる
        lay.append(L("millstone-first-turn", 1.0, 0, max(0.8, T), low))
        lay.append(L("rock-pile-impact", 0.45, max(0.4, T * 0.7), None, low))
    elif act == "tick":
        lay.append(L(el[0] if el and el[0].startswith("fx:") else "fx:time_loop", 1.0, 0, max(0.6, T)))
    elif act == "hop":
        lay.append(L(STEP[prof["surf"]], 1.0, 0, None, 1))
        lay.append(L("light-blade-swish", 0.3, 0.02, None, -4))
    elif act == "pull":  # 引き寄せ・捕まる: 綱の張りと空気の引き、属性の溜め
        lay.append(L("dry-rope-drawn-over-a-beam" if prof["mat"] in ("wood", "cloth", "flesh") else "gust-under-a-balcony", 0.8, 0, max(0.5, T), low))
        lay.append(L(el[1] if el else mat[2], 0.7, 0, max(0.5, T), low))
    elif act == "wave":  # 地を走る波
        lay.append(L(pick(["ocean-breaker-at-a-rock-ledge", "geyser-lifts-then-rains-back"], v) if prof["elem"] == "water" else "stone-rubble-slide-after-collapse", 0.8, 0, max(0.8, T), low))
        lay.append(L(el[2] if el else BOOM[0], 0.8, 0, max(0.6, T), low))
        lay.append(L("alpine-treeline-gust-peaks-over-camera", 0.4, 0.05, max(0.8, T), -3))
    elif act == "creak":
        lay.append(L(pick(["barn-timber-creak", "chain-pulled-slowly-through-a-ring", "dry-rope-drawn-over-a-beam"], v), 1.0, 0, max(0.8, T), low))
        if el:
            lay.append(L(el[0], 0.1, 0, max(0.8, T)))
    return lay



def mob_layers(prof, act, v, T, name, key=None):
    """敵の音: 型どおりの層に、敵ごとの手ざわりの層・高さ・速さの違いを足す。key は敵の名 (同じ敵の出来事はみな同じ声の癖)"""
    import zlib
    key = key or _mob_key(name)
    h = zlib.crc32(key.encode())
    prof = dict(prof, vp=prof["vp"] + ((h % 5) - 2) * 0.8)
    lay = _mob_layers0(prof, act, v, T, name)
    kin = {"elec": "arc"}.get(prof["elem"], prof["elem"])
    kin = kin if kin in ("arc", "light", "moon", "shadow", "time", "bell") else "light"
    lay = [dict(x, id="fx:%s_voice" % kin) if x["id"] == "fx:hum" else x for x in lay]
    if act not in ("ambient", "hurt", "death", "step"):
        for rx, (src, g, p, at) in ACCENT:
            if re.search(rx, name):
                top = max([x.get("gain", 1.0) for x in lay] or [1.0])
                lay = [dict(x, gain=round(x.get("gain", 1.0) * 0.75, 3)) for x in lay] + [L(src, g * top, at, max(0.5, T * 0.9), p)]
                break
        for rx, p in RISE_DOWN:
            if re.search(rx, name):
                lay = [dict(x, macros=dict(x.get("macros", {}), pitchShift=x.get("macros", {}).get("pitchShift", 0) + p)) for x in lay]
                break
    vo = set(VOICE.get(prof["voice"], []))
    spd = round(0.86 + ((h // 5) % 8) * 0.04, 2)
    if prof["big"] >= 0.95:  # 心臓・巨きなもの: 声はゆっくり (遅く低い遠吠えが鯨の歌に聞こえる)
        spd = round(0.55 + ((h // 5) % 4) * 0.05, 2)
    out = []
    for x in lay:
        if x["id"] in vo and "speed" not in x.get("macros", {}):
            x = dict(x, macros=dict(x.get("macros", {}), speed=spd))
        out.append(x)
    tex_key = prof["elem"] if prof.get("elem") in TEXTURE else prof["mat"]
    pool = TEXTURE.get(tex_key) or TEXTURE["flesh"]
    if act in ("ambient", "roar", "death", "hurt", "tell") and len(out) < 4:
        g = {"hurt": 0.14, "ambient": 0.2, "roar": 0.25, "death": 0.25, "tell": 0.2}[act]
        out.append(L(pool[(h // 40) % len(pool)], g, 0.0, max(0.3, T * 0.9), -3 - prof["big"] * 6))
    return out

def wl(n, T):  # 環境の長い音 (ループ)
    return {"layers": [L(n, 1.0, 0, T)]}


# ---------------------------------------------------------------- 1 本ずつの設計
# 値は {"layers":[...], "macros":{...}} または関数 (v, T) -> 同じ形
SPECIAL = {
    # 雲上の巡礼者・空
    "sky_wingbeat": {"layers": [L("mountain-wind-in-an-unlatched-tent-flap-gust-front-arriving", 1.0, 0, 6.6, -10), L("duck-flapping-after-a-bath", 0.7, 0.4, 1.6, -18, speed=0.5), L("distant-blast-roll", 0.45, 0.5, None, -10)]},
    "sky_drone": {"layers": [L("howling-wind-loop", 0.8, 0, 8.0, -14), L("fx:shadow_loop", 0.45, 0, 8.0, -4)], "loop": True},
    "sky_call": {"layers": [L("cow-moo", 1.0, 0, 5.0, -16, speed=0.5, grit=0.2), L("calf-calling-under-a-barn-roof", 0.7, 4.0, 6.0, -17, speed=0.45), L("howling-wind-loop", 0.3, 0, 10.5, -8)], "macros": {"space": "canyon_echo", "wetness": 0.7}},
    "sky_eye_presence": {"layers": [L("shield-power-cycling-loop", 0.7, 0, 8.0, -12), L("howling-wind-loop", 0.5, 0, 8.0, -10)], "loop": True},
    "peak_scrape": {"layers": [L("stone-rubble-slide-after-collapse", 1.0, 0, 6.0, -8, speed=0.5), L("iron-pan-dragged-on-a-stone-hob", 0.7, 0.5, 6.0, -12, speed=0.5), L("howling-wind-loop", 0.4, 0, 12.5, -6)]},
    "watcher_presence": {"layers": [L("shield-power-cycling-loop", 0.6, 0, 8.0, -14), L("howling-wind-loop", 0.5, 0, 8.0, -12), L("low-health-heartbeat-loop", 0.3, 0, 8.0, -10)], "loop": True},
    "watcher_fade": {"layers": [L("thin-shield-dissolve", 1.0, 0, None, -6), L("crosswind-at-a-bridge-flagstaff-wind-dying-away", 0.7, 0, 4.6, -6)]},
    # 巨人 (旅と歌)
    "titan_song": {"layers": [L("cow-moo", 1.0, 0, 6.0, -15, speed=0.45, grit=0.1), L("calf-calling-under-a-barn-roof", 0.6, 4.5, 6.0, -17, speed=0.5), L("howling-wind-loop", 0.35, 0, 14.0, -8)], "macros": {"space": "canyon_echo", "wetness": 0.8}},
    "titan_wind": {"layers": [L("coastal-gale-loop", 1.0, 0, 24.0), L("howling-wind-loop", 0.45, 0, 24.0, -5)], "loop": True},
    "titan_chain": {"layers": [L("chain-pulled-slowly-through-a-ring", 1.0, 0, 5.5, -9, speed=0.6), L("chain-rattle-short", 0.6, 1.2, None, -10), L("distant-blast-roll", 0.4, 0.2, None, -8)]},
    "titan_call": {"layers": [L("cow-moo", 1.0, 0, 2.8, -12, speed=0.7), L("mechanical-warning-bell-sharp-trip", 0.3, 0, None, -14)], "macros": {"space": "canyon_echo", "wetness": 0.6}},
    "titan_depart": {"layers": [L("low-sweep-into-black", 1.0, 0, None, -6), L("crosswind-at-a-bridge-flagstaff-wind-dying-away", 0.7, 0, 3.6)]},
    "titan_veil": {"layers": [L("portal-unfold", 0.9, 0, None, -8), L("soft-air-title-rise", 0.6, 0, None, -6)]},
    "titan_waymark": {"layers": [L("rune-puzzle-solved", 1.0, 0, None, -5), L("mechanical-warning-bell-sharp-trip", 0.3, 0.05, None, -12)]},
    "tide_call": {"layers": [L("cow-moo", 0.9, 0, 3.0, -10, speed=0.7), L("ocean-breaker-at-a-rock-ledge", 0.6, 0, 3.0)], "macros": {"space": "canyon_echo", "wetness": 0.5}},
    "tide_current": {"layers": [L("eddy-in-a-rocky-culvert-constant-movement-loop", 1.0, 0, 3.0), L("bubbles-rising-beside-a-submerged-wall-gentle-laps-loop", 0.5, 0, 3.0)]},
    "tide_depart": {"layers": [L("wave-wash-on-a-shingle-berm-water-receding", 1.0, 0, 3.5), L("low-sweep-into-black", 0.6, 0, None, -6)]},
    "resonance": {"layers": [L("mechanical-warning-bell-sharp-trip", 0.9, 0, None, -14), L("healing-spell-bloom", 0.6, 0.05, None, -5)], "macros": {"space": "cavern", "wetness": 0.6}},
    # 潮の巨人
    "tide_song": {"layers": [L("cow-moo", 1.0, 0, 6.0, -13, speed=0.5), L("calf-calling-under-a-barn-roof", 0.5, 5.0, 6.0, -15, speed=0.5), L("ocean-shore-break-loop", 0.35, 0, 12.5)], "macros": {"space": "canyon_echo", "wetness": 0.7}},
    "tide_surf": {"layers": [L("ocean-shore-break-loop", 1.0, 0, 10.0)], "loop": True},
    "tide_gate": {"layers": [L("heavy-metal-door-slam", 0.8, 0, None, -10), L("stone-rubble-slide-after-collapse", 0.8, 0.2, 4.0, -6), L("wave-wash-on-a-shingle-berm-water-surging-in", 0.6, 0.6, 4.0)]},
    "tide_step": {"layers": [L("shallow-water-footstep", 1.0, 0, None, -12, speed=0.5), L("heavy-puddle-stomp", 0.8, 0.05, None, -12), L("distant-blast-roll", 0.4, 0.1, None, -8)]},
    "tide_back_waves": {"layers": [L("wave-wash-on-a-shingle-berm-constant-movement-loop", 1.0, 0, 12.0), L("ocean-shore-break-loop", 0.5, 0, 12.0)], "loop": True},
    # 嵐
    "storm_wing_call": {"layers": [L("raven-caw", 1.0, 0, 3.0, -14, speed=0.6, grit=0.4), L("distant-rolling-thunder", 0.6, 1.0, 5.0)], "macros": {"space": "canyon_echo", "wetness": 0.6}},
    "storm_thunder_far": {"layers": [L("distant-rolling-thunder", 1.0, 0, 11.0), L("double-thunder-roll", 0.5, 5.0, 6.0)]},
    "storm_gale": {"layers": [L("coastal-gale-loop", 1.0, 0, 5.0), L("alpine-treeline-gust-peaks-over-camera", 0.6, 0.5, 4.0)]},
    "storm_back_wind": {"layers": [L("coastal-gale-loop", 1.0, 0, 12.0), L("howling-wind-loop", 0.4, 0, 12.0, -3)], "loop": True},
    # 熾の巨人 (体の中)
    "ember_heat_warn": {"layers": [L("fire-in-a-sheltered-outdoor-brazier-flames-catching", 1.0, 0, 1.2, -4), L("plasma-vent-hiss", 0.6, 0, 1.2)]},
    "ember_scorch": {"layers": [L("water-hissing-on-stove-coals-flames-catching", 1.0, 0, 0.6), L("cinematic-petrol-flare-and-falling-cinders", 0.5, 0, 0.6)]},
    "ember_rumble": {"layers": [L("distant-blast-roll", 1.0, 0, 5.0, -10), L("stone-rubble-slide-after-collapse", 0.6, 0.5, 4.5, -8)]},
    "ember_breath_in": {"layers": [L("horse-exhales-over-a-stable-door", 0.9, 0, 6.0, -18, speed=0.4), L("fire-breathing-up-a-stone-chimney-flames-catching", 0.8, 0, 8.0, -4)]},
    "ember_breath_out": {"layers": [L("horse-snorting-in-a-stall", 0.9, 0, 4.0, -18, speed=0.5), L("fire-breathing-up-a-stone-chimney-fire-settling", 0.8, 0, 6.0, -4)]},
    "ember_swallow": {"layers": [L("pouring-milk-into-a-crock", 0.7, 0, 2.5, -14, speed=0.6), L("low-sweep-into-black", 0.8, 0, None, -10)]},
    "ember_wall_scrape": {"layers": [L("iron-pan-dragged-on-a-stone-hob", 1.0, 0, 5.0, -10, speed=0.5), L("stone-rubble-slide-after-collapse", 0.5, 0.5, 4.5, -6)]},
    "ember_far_beat": {"layers": [L("low-health-heartbeat-loop", 1.0, 0, 3.0, -12), L("distant-blast-roll", 0.4, 0, None, -12)], "macros": {"space": "cavern", "wetness": 0.5}},
    "ember_world_turn": {"layers": [L("millstone-first-turn", 1.0, 0, 7.0, -10, speed=0.5), L("stone-rubble-slide-after-collapse", 0.6, 1.0, 6.0, -8), L("distant-blast-roll", 0.5, 0.5, None, -8)]},
    "ember_crust_crack": {"layers": [L("crevasse-ice-break", 0.9, 0, None, -10), L("cinematic-petrol-flare-and-falling-cinders", 0.5, 0.05, 1.0)]},
    "ember_vent_burst": {"layers": [L("plasma-vent-hiss", 1.0, 0, 2.9, -4), L("geyser-lifts-then-rains-back", 0.6, 0, 2.9, -8), L("cinematic-petrol-flare-and-falling-cinders", 0.6, 0.1, 2.5)]},
    # 始まりの場面
    "opening_heartbeat": {"layers": [L("low-health-heartbeat-loop", 1.0, 0, 7.0, -3)], "macros": {"space": "cavern", "wetness": 0.4}},
    "opening_bell": {"layers": [L("mechanical-warning-bell-sharp-trip", 1.0, 0, None, -17, speed=0.3), L("mechanical-warning-bell-sharp-trip", 0.5, 0.02, None, -5, speed=0.4)], "macros": {"space": "canyon_echo", "wetness": 0.85}},
    "opening_step": {"layers": [L("gravel-footstep", 1.0, 0, None, -4), L("gravel-footstep", 0.9, 0.9, None, -5), L("gravel-footstep", 0.8, 1.8, None, -4), L("gravel-footstep", 0.7, 2.7, None, -5)]},
    "opening_rumble": {"layers": [L("distant-blast-roll", 1.0, 0, 6.0, -10), L("stone-rubble-slide-after-collapse", 0.6, 1.0, 5.0, -10)]},
    "opening_wind": {"layers": [L("alpine-treeline-gust-peaks-over-camera", 1.0, 0, 9.0), L("howling-wind-loop", 0.4, 0, 9.0, -4)]},
    "opening_song": {"layers": [L("cow-moo", 0.9, 0, 8.0, -15, speed=0.4), L("calf-calling-under-a-barn-roof", 0.6, 10.0, 8.0, -15, speed=0.45),
                                L("cow-moo", 0.7, 22.0, 8.0, -17, speed=0.4), L("howling-wind-loop", 0.4, 0, 40.0, -8)], "macros": {"space": "canyon_echo", "wetness": 0.8}},
    # 技・育ち・画面
    "growth_level_up": {"layers": [L("wide-product-reveal-swell", 0.9, 0, None, 0), L("quest-completed-chime", 1.0, 0.35, None, 0), L("healing-spell-bloom", 0.6, 0.3, None, 3)]},
    "skill_cleave": {"layers": [L("melee-swing", 1.0, 0, None, -4), L("steel-parry-and-release", 0.6, 0.15, None, -3), L("dull-torso-hit-followed-by-cloth", 0.6, 0.18, None)]},
    "skill_riposte": {"layers": [L("steel-parry-and-release", 1.0, 0, None, 0), L("light-blade-swish", 0.8, 0.2, None, 0)]},
    "skill_lunge": {"layers": [L("brick-rubble-running-push-off", 0.8, 0, None), L("duel-air-whistle", 1.0, 0.1, None, -2), L("flesh-impact", 0.5, 0.35, None)]},
    "skill_sweep": {"layers": [L("staff-sweep", 1.0, 0, None, -3), L("melee-swing", 0.7, 0.1, None, -6), L("dull-torso-hit-followed-by-cloth", 0.4, 0.35, None)]},
    "skill_pierce": {"layers": [L("pneumatic-dart-launch", 0.7, 0, None, -4), L("knife-prop-sinks-into-a-melon", 0.9, 0.15, None, -3)]},
    "skill_backstep": {"layers": [L("concrete-running-push-off", 1.0, 0, None), L("soft-air-panel-reveal", 0.6, 0.05, None, -4), L("concrete-short-hop-landing", 0.8, 0.5, None)]},
    "skill_mark": {"layers": [L("rune-puzzle-solved", 1.0, 0, None, -3), L("optical-pulse-snap", 0.6, 0.05, None, -5)]},
    "skill_rain": {"layers": [L("bullet-whiz", 0.7, 0, None, -6), L("bullet-whiz", 0.6, 0.35, None, -4),
                              L("a-sudden-burst-of-rain", 0.6, 0.5, 4.0), L("knife-prop-sinks-into-a-melon", 0.5, 1.0, None, -4)]},
    "skill_learn": {"layers": [L("book-page-turn", 0.7, 0, None), L("quest-accepted-chime", 1.0, 0.2, None, -2), L("healing-spell-bloom", 0.5, 0.3, None)]},
    "skill_fail": {"layers": [L("menu-blocked-double-tap", 1.0, 0, None, -3)]},
    "quest_main": {"layers": [L("quest-accepted-chime", 1.0, 0, None, -3), L("mechanical-warning-bell-sharp-trip", 0.35, 0.05, None, -12)]},
    "quest_side": {"layers": [L("quest-accepted-chime", 1.0, 0, None, 2)]},
    # 画面 (UiSfx: 音のなかった画面の開け閉め・押し)
    "ui_open": {"layers": [L("field-journal-ribbon-lift", 1.0, 0, None, 0), L("leather-pouch-clasp-opened", 0.45, 0.03, None, 2)]},
    "ui_close": {"layers": [L("field-journal-covers-close", 1.0, 0, None, 0)]},
    "ui_click": {"layers": [L("menu-selection-firm-downclick", 1.0, 0, None, 0)]},
    "ui_confirm": {"layers": [L("menu-confirm-pluck", 1.0, 0, None, 0)]},
    "ui_cancel": {"layers": [L("menu-cancel-felt-stop", 1.0, 0, None, 0)]},
    "ui_tab": {"layers": [L("menu-tab-snap", 1.0, 0, None, 0)]},
    "ui_wheel": {"layers": [L("rotary-selector-crosses-one-stop", 1.0, 0, None, 0)]},
    "ui_slot": {"layers": [L("menu-item-snaps-into-a-slot", 1.0, 0, None, 0)]},
    # 心臓の領域の宣言
    "domain_stone_sea": {"layers": [L("stone-rubble-slide-after-collapse", 1.0, 0, 3.6, -8), L("cow-moo", 0.5, 0.2, 3.0, -16, speed=0.6), L("close-concussion-wave", 0.6, 0, None, -8)], "macros": {"space": "canyon_echo", "wetness": 0.5}},
    "domain_rising_tide": {"layers": [L("wave-wash-on-a-shingle-berm-water-surging-in", 1.0, 0, 3.6), L("cow-moo", 0.5, 0.2, 3.0, -14, speed=0.6), L("geyser-lifts-then-rains-back", 0.5, 0.5, 3.0)], "macros": {"space": "canyon_echo", "wetness": 0.5}},
    "domain_thunder_cage": {"layers": [L("close-lightning-thunder", 1.0, 0, 3.6), L("electrical-arc-loop", 0.5, 0, 3.6, -4), L("capacitor-charge-up", 0.5, 0, None, -6)]},
    "domain_hearth_core": {"layers": [L("fire-breathing-up-a-stone-chimney-flames-catching", 1.0, 0, 3.6, -6), L("lion-calls-into-the-dark", 0.5, 0.3, 3.0, -12, grit=0.6), L("close-concussion-wave", 0.5, 0, None, -10)]},
}
# "whale-like" は使わない (空の層を捨てる)
SPECIAL["sky_call"]["layers"] = [x for x in SPECIAL["sky_call"]["layers"] if x["id"] != "whale-like"]

# 古い sounds.json の別名 (ファイル名と出来事名が違う)
ALIAS = {"sky_ch1/eye_presence": "sky_eye_presence", "sky_ch1/peak_scrape": "peak_scrape"}


def spec_for(ns, name, v, T):
    """1 本の spec。T は目安の長さ。戻り値: (spec dict, action, loop?)"""
    s = SPECIAL.get(name) if ns == "skyabyss" else None
    if s is not None:
        layers = s["layers"]
        if v:  # 変種: 高さを少しずらす
            layers = [dict(x, macros=dict(x.get("macros", {}), pitchShift=round(x.get("macros", {}).get("pitchShift", 0) + (0.6 if v % 2 else -0.6), 2))) for x in layers]
        out = {"layers": layers, "macros": s.get("macros", {})}
        if s.get("notes"):
            out["notes"], out["notes_db"] = s["notes"], s.get("notes_db", 0.0)
        return out, "special", bool(s.get("loop"))
    owner = owner_of(ns, name)
    prof = PROFILES[owner]
    act = action_of(name)
    lay = mob_layers(prof, act, v, T, name, owner_of(ns, name))
    mac = {}
    if prof["big"] >= 0.8 and act in ("roar", "death", "slam", "burst"):
        mac = {"space": "cavern", "wetness": 0.35}
    return {"layers": lay, "macros": mac}, act, False


# 12/21 ありきたりの音の直し (試し): 録音の素材だけで組み、合図の音はゲームの動機を楽器で鳴らす (notes: build.add_notes)
# 都の鐘 F#5-E5-D5-A4 (track_capital)、タイトルの上がり D-A-D (track_title)
BELL4 = [78, 76, 74, 69]
SPECIAL.update({
    "quest_main": {"layers": [L("field-journal-entry-recorded", 0.8, 0.0)],
                   "notes": [("tubular", m, 0.2 * i, 2.2, 0.62 - 0.04 * i) for i, m in enumerate(BELL4)] + [("harp", 50, 0.6, 2.0, 0.5)],
                   "notes_db": 5},
    "growth_level_up": {"layers": [L("leather-strap-flex", 0.4, 0.0)],
                        "notes": [("harp", m, 0.045 * i, 1.8, 0.5) for i, m in enumerate([50, 57, 62, 65, 69, 74, 77, 81])]
                        + [("horn", 62, 0.32, 0.45, 0.7), ("horn", 69, 0.56, 0.45, 0.72), ("horn", 74, 0.8, 1.4, 0.78),
                           ("tubular", 74, 0.8, 2.4, 0.45)],
                        "notes_db": 6},
    "ui_open": {"layers": [L("leather-pouch-clasp-opened", 0.7, 0), L("book-page-turn", 1.0, 0.05)]},
    "ui_close": {"layers": [L("book-cover-shut", 1.0, 0)]},
    "ui_click": {"layers": [L("chisel-tapping-soft-wood", 1.0, 0, None, 3)]},
    "ui_confirm": {"layers": [L("chisel-tapping-soft-wood", 0.8, 0, None, 0)], "notes": [("harp", 69, 0.0, 0.8, 0.55), ("harp", 74, 0.06, 0.8, 0.5)],
                   "notes_db": -2},
    "skill_cleave": {"layers": [L("duel-air-whistle", 1.0, 0, None, -3), L("blade-checks-on-timber", 0.7, 0.12, None, -2),
                                L("dull-torso-hit-followed-by-cloth", 0.5, 0.16, None)]},
    "raiju_roar": {"layers": [L("two-lions-call-across-an-enclosure", 1.0, 0, None, -3),
                              L("thunder-on-an-exposed-alpine-spur-sharp-clap-and-return", 0.45, 0.05, 2.0),
                              L("dry-branch-snap", 0.35, 0.02, None, 5)], "macros": {"space": "cavern", "wetness": 0.3}},
    "tide_heart_roar": {"layers": [L("grizzly-grumbles-under-brush", 1.0, 0, None, -10, speed=0.6),
                                   L("barn-timber-creak", 0.7, 0.1, None, -10, speed=0.5),
                                   L("current-beneath-a-moored-hull-water-surging-in", 0.6, 0, 3.0)],
                        "macros": {"space": "cavern", "wetness": 0.35}},
})

# 12/21 合図の音を楽器の動機に (広げ)
SPECIAL.update({
    "quest_side": {"layers": [L("a-page-corner-unfolded", 0.8, 0)], "notes": [("celesta", 86, 0.0, 1.2, 0.55), ("celesta", 81, 0.16, 1.4, 0.5)],
                   "notes_db": 4},
    "skill_learn": {"layers": [L("book-page-turn", 0.7, 0), L("leather-strap-flex", 0.4, 0.1)],
                    "notes": [("harp", m, 0.05 * i, 1.6, 0.48) for i, m in enumerate([62, 66, 69, 74, 78])]
                    + [("glock", 78, 0.32, 0.8, 0.45), ("glock", 76, 0.46, 0.8, 0.42), ("glock", 74, 0.6, 1.2, 0.45)],
                    "notes_db": 5},
    "skill_fail": {"layers": [L("key-fumbled-against-a-lock", 1.0, 0, None, -2)], "notes": [("contrabass", 45, 0.02, 0.35, 0.55), ("contrabass", 44, 0.2, 0.5, 0.5)],
                   "notes_db": -1},
    "opening_bell": {"layers": [L("mechanical-warning-bell-sharp-trip", 0.6, 0, None, -17, speed=0.3)],
                     "notes": [("tubular", 50, 0.0, 6.0, 0.7), ("tubular", 62, 0.0, 5.0, 0.4)], "notes_db": 6,
                     "macros": {"space": "canyon_echo", "wetness": 0.8}},
})


# 12/22 足した場面の音: ボスを倒した短い勝ちの合図 (表題の「上がる」D-A-D を長調の F# で閉じる)、倒れたときの「下りる」A-G-F-E-D
SPECIAL.update({
    "boss_clear": {"layers": [L("leather-strap-flex", 0.4, 0)],
                   "notes": [("timpani", 38, 0.0, 0.3, 0.5), ("timpani", 38, 0.12, 0.3, 0.55), ("timpani", 38, 0.24, 0.3, 0.6)]
                   + [("trumpet", m, 0.25 * i, 0.28 if i < 3 else 2.2, 0.72 + 0.04 * i) for i, m in enumerate([62, 69, 74, 78])]
                   + [("horn", m, 0.25 * i, 0.28 if i < 3 else 2.2, 0.6) for i, m in enumerate([50, 57, 62, 66])]
                   + [("brass", m, 0.75, 2.2, 0.55) for m in (62, 66, 69)]
                   + [("timpani", 38, 0.75, 1.5, 0.7)]
                   + [("glock", m, 0.75 + 0.08 * i, 1.4, 0.4) for i, m in enumerate([86, 90, 93])],
                   "notes_db": 7},
    "player_fall": {"layers": [L("heavy-fall-into-wet-leaves", 0.35, 0)],
                    "notes": [("cello", m, 0.45 * i, 0.5 if i < 4 else 2.2, 0.6 - 0.03 * i) for i, m in enumerate([57, 55, 53, 52, 50])]
                    + [("oohs", m, 1.8, 2.2, 0.32) for m in (50, 53, 57)] + [("tubular", 38, 1.8, 2.5, 0.45)],
                    "notes_db": 6, "macros": {"space": "cavern", "wetness": 0.5}},
})

# 12/22 場面ごとの合図 (いままでレベルアップと「挑戦の達成」の音を使い回していた所を分ける)
SPECIAL.update({
    "cue_discover": {"layers": [L("a-page-corner-unfolded", 0.6, 0)],
                     "notes": [("harp", m, 0.07 * i, 1.6, 0.5) for i, m in enumerate([62, 66, 69, 74])] + [("celesta", 81, 0.3, 1.6, 0.5), ("celesta", 78, 0.5, 1.6, 0.42)],
                     "notes_db": 4},
    "cue_fish_rare": {"layers": [L("rowboat-at-reed-bank-arrival-splash", 0.5, 0)],
                      "notes": [("glock", m, 0.15 + 0.06 * i, 1.2, 0.45) for i, m in enumerate([84, 88, 91, 96])] + [("harp", 60, 0.15, 1.8, 0.45), ("harp", 67, 0.2, 1.8, 0.4)],
                      "notes_db": 3},
    "cue_loot_epic": {"layers": [L("leather-strap-flex", 0.4, 0)],
                      "notes": [("harp", m, 0.035 * i, 1.4, 0.45) for i, m in enumerate([57, 62, 66, 69, 74, 78, 81])]
                      + [("horn", 62, 0.3, 0.5, 0.62), ("horn", 69, 0.55, 1.4, 0.68), ("glock", 86, 0.55, 1.2, 0.4)],
                      "notes_db": 5},
    "cue_loot_heroic": {"layers": [L("leather-strap-flex", 0.4, 0)],
                        "notes": [("oohs", m, 0.0, 3.2, 0.42) for m in (62, 66, 69, 74)]
                        + [("trumpet", m, 0.3 + 0.22 * i, 0.26 if i < 3 else 2.2, 0.72) for i, m in enumerate([62, 69, 74, 78])]
                        + [("tubular", 74, 0.96, 3.0, 0.5)] + [("glock", m, 0.96 + 0.07 * i, 1.4, 0.4) for i, m in enumerate([86, 90, 93, 98])],
                        "notes_db": 7},
    "cue_dungeon_clear": {"layers": [L("book-cover-shut", 0.5, 0)],
                          "notes": [("timpani", 38, 0.0 + 0.1 * i, 0.3, 0.45 + 0.05 * i) for i in range(4)]
                          + [("horn", m, 0.45 + 0.25 * i, 0.3 if i < 2 else 2.0, 0.7) for i, m in enumerate([57, 62, 66])]
                          + [("brass", m, 0.95, 2.0, 0.5) for m in (57, 62, 66)],
                          "notes_db": 6},
    "cue_dungeon_exit": {"layers": [L("autumn-meadow-edge-gust-peaks-over-camera", 0.6, 0)],
                         "notes": [("harp", m, 0.1 + 0.06 * i, 1.4, 0.42) for i, m in enumerate([81, 78, 74, 69, 66, 62])],
                         "notes_db": 3},
    "cue_task_done": {"layers": [L("chisel-tapping-soft-wood", 0.8, 0)],
                      "notes": [("dulcimer", 74, 0.0, 0.8, 0.55), ("dulcimer", 79, 0.08, 0.8, 0.5), ("dulcimer", 86, 0.16, 1.0, 0.5)],
                      "notes_db": 0},
    "cue_tour_step": {"layers": [L("a-page-corner-unfolded", 0.5, 0)],
                      "notes": [("whistle", 81, 0.05, 0.22, 0.55), ("whistle", 86, 0.3, 0.6, 0.55)],
                      "notes_db": 1},
    "cue_trial_go": {"layers": [L("leather-strap-flex", 0.5, 0)],
                     "notes": [("taiko", 41, 0.0, 0.8, 0.55), ("taiko", 41, 0.25, 0.8, 0.45)]
                     + [("horn", m, 0.3 + 0.3 * i, 0.32 if i < 2 else 1.6, 0.7) for i, m in enumerate([57, 64, 69])],
                     "notes_db": 5},
    "cue_rebirth": {"layers": [L("gust-under-a-balcony", 0.3, 0)],
                    "notes": [("oohs", m, 0.0, 4.2, 0.45) for m in (50, 57, 62, 66)]
                    + [("harp", m, 0.5 + 0.04 * i, 2.0, 0.42) for i, m in enumerate([62, 66, 69, 74, 78, 81, 86])]
                    + [("tubular", 62, 0.5, 4.0, 0.5), ("tubular", 74, 1.5, 3.5, 0.42), ("celesta", 86, 1.5, 2.2, 0.4)],
                    "notes_db": 7, "macros": {"space": "canyon_echo", "wetness": 0.5}},
})


# 12/23 巨神・空の声: 牛の声を遅くしただけだと正体が分かるので、心臓の動機 (F-C-Db-C) を低い弦と声で重ね、声は下に回す
def _song(ks, at, step, dur, vel=0.6):
    return [(role, m + d, at + i * step, dur, vel * g) for i, m in enumerate(ks) for role, d, g in (("cello", 0, 1.0), ("contrabass", -12, 0.9), ("oohs", 12, 0.55))]


for _k, _n, _db in (("titan_song", _song([41, 48, 49, 48], 0.3, 2.6, 3.0), 3), ("tide_song", _song([43, 50, 51, 50], 0.3, 2.6, 3.0), 3),
                    ("opening_song", _song([41, 48], 0.5, 4.2, 4.6) + _song([49, 48], 11.0, 4.2, 4.6) + _song([41], 22.5, 4.0, 5.0), 3),
                    ("sky_call", _song([38, 45], 0.4, 3.2, 3.8), 3), ("titan_call", _song([41], 0.1, 1.0, 2.4), 3),
                    ("tide_call", _song([43], 0.1, 1.0, 2.6), 3), ("domain_stone_sea", _song([36], 0.1, 1.0, 3.0), 0),
                    ("domain_rising_tide", _song([38], 0.1, 1.0, 3.0), 0)):
    SPECIAL[_k]["notes"], SPECIAL[_k]["notes_db"] = _n, _db
    for _x in SPECIAL[_k]["layers"]:
        if _x["id"] in ("cow-moo", "calf-calling-under-a-barn-roof"):
            _x["id"] = "wolf-replies-over-moving-water" if _x["id"] == "cow-moo" else "wolf-howl-behind-the-treeline"
            _x["gain"] = round(_x.get("gain", 1.0) * 0.6, 3)

# 12/23 残っていた代えの音を、そのものの音に
SPECIAL["domain_thunder_cage"]["layers"] = [L("close-lightning-thunder", 1.0, 0, 3.6), L("fx:arc_loop", 0.6, 0.2, 3.2), L("fx:arc_burst", 0.7, 0.0, 0.8)]
SPECIAL["raiju_roar"]["layers"][2] = L("fx:arc_burst", 0.45, 0.02, 0.7)
SPECIAL["titan_waymark"] = {"layers": [L("fx:rune", 1.0, 0, 1.4, -5), L("fx:bell_burst", 0.5, 0.05, 1.6, -5)]}
SPECIAL["resonance"] = {"layers": [L("fx:bell_burst", 1.0, 0, 2.0, -5), L("fx:heal", 0.35, 0.1, 1.6)]}
SPECIAL["skill_mark"] = {"layers": [L("knife-prop-sinks-into-a-melon", 0.4, 0, None, 4), L("fx:rune", 1.0, 0.02, 0.8)]}
SPECIAL["watcher_presence"]["layers"].append(L("fx:shadow_loop", 0.35, 0, 8.0, -3))
SPECIAL["watcher_fade"]["layers"] = [L("fx:shadow_fade", 1.0, 0, 3.0), L("crosswind-at-a-bridge-flagstaff-wind-dying-away", 0.7, 0, 4.6, -6)]

# 12/23 荷車: 蹄と車輪のがたつき。空鱏: 足音の代わりにひれの風
SPECIAL["mount_carriage_step"] = {"layers": [L("gravel-footstep", 0.8, 0, None, -3), L("gravel-footstep", 0.6, 0.13, None, -2), L("unloaded-trailer-rattle-on-stone", 0.5, 0, 0.5, -3)]}
SPECIAL["mount_sky_ray_step"] = {"layers": [L("mountain-wind-in-an-unlatched-tent-flap-gust-front-arriving", 0.8, 0, 0.6, -4)]}
