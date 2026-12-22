# -*- coding: utf-8 -*-
"""コードが鳴らしていたバニラの音 (SoundEvents.X) を、この mod の音 (skyabyss:se.<x>) に置きかえるための設計。

名前の語で型を当てる (上から順)。当たらないものは敵の型 (se_map の PROFILES と動きの型) で作る。
"""
import re

from se_map import L, MAT, ELEM, VOICE, BOOM, SWING, WHOOSH, LAUNCH, RISE, STEP, PROFILES, P, mob_layers, action_of, pick

SKIP = {"GOAT_HORN_SOUND_VARIANTS"}  # 一覧 (Holder の並び) なので置きかえない

CHIME = ["coin-pickup-chime", "crystal-pickup-tick", "rune-puzzle-solved", "quest-accepted-chime"]


def bell(v, ps=-12, sp=0.6):
    # 鐘の 1 打 (build.py が警報ベルの頭 0.25 秒を切り出し、残響を足す)。sp は使わない
    return [L("mechanical-warning-bell-sharp-trip", 1.0, 0, None, ps + v * 0.5), L("mechanical-warning-bell-sharp-trip", 0.45, 0, None, ps - 12)]


# (正規表現, 関数(v, T) → 層)
RULES = [
    # 12/21 音階で鳴らされる音は楽器の 1 音 (はっきりした基音) に録音を少し重ねる
    # 12/21 合図・音階の音は楽器で (F# は音符ブロックの基の高さ)
    (r"^AMETHYST_BLOCK_RESONATE$", lambda v, T: {"layers": [L("fingertip-on-display-glass", 0.25, 0)], "notes": [("celesta", 76, 0.0, 2.2, 0.6), ("glock", 88, 0.0, 1.0, 0.25)], "notes_db": 9}),
    (r"^BELL_RESONATE$", lambda v, T: {"layers": [L("wrought-iron-hook-against-stone", 0.12, 0, None, 5)], "notes": [("tubular", 66, 0.0, 3.2, 0.62), ("tubular", 78, 0.0, 2.4, 0.3)], "notes_db": 9}),
    (r"^(BELL_BLOCK|NOTE_BLOCK_BELL)$", lambda v, T: {"layers": [L("wrought-iron-hook-against-stone", 0.12, 0, None, 5)], "notes": [("tubular", 78, 0.0, 2.6, 0.65)], "notes_db": 9}),
    (r"^NOTE_BLOCK_CHIME$", lambda v, T: {"layers": [L("fingertip-on-display-glass", 0.25, 0)], "notes": [("glock", 90, 0.0, 1.4, 0.55), ("celesta", 90, 0.0, 1.4, 0.4)], "notes_db": 10}),
    (r"^NOTE_BLOCK_HARP$", lambda v, T: {"layers": [L("fingertip-on-display-glass", 0.25, 0)], "notes": [("harp", 66, 0.0, 1.2, 0.6)], "notes_db": 10}),
    (r"^NOTE_BLOCK_(PLING|BIT)$", lambda v, T: {"layers": [L("fingertip-on-display-glass", 0.25, 0)], "notes": [("musicbox", 66, 0.0, 1.0, 0.6)], "notes_db": 10}),
    (r"^NOTE_BLOCK_XYLOPHONE$", lambda v, T: {"layers": [L("fingertip-on-display-glass", 0.25, 0)], "notes": [("dulcimer", 78, 0.0, 0.8, 0.6)], "notes_db": 10}),
    (r"^NOTE_BLOCK_FLUTE$", lambda v, T: {"layers": [L("fingertip-on-display-glass", 0.25, 0)], "notes": [("flute", 78, 0.0, 0.6, 0.6)], "notes_db": 10}),
    (r"^NOTE_BLOCK_BASS$", lambda v, T: {"layers": [L("chisel-tapping-soft-wood", 0.3, 0, None, -8)], "notes": [("contrabass", 42, 0.0, 0.8, 0.7)], "notes_db": 8}),
    (r"^NOTE_BLOCK_BASEDRUM$", lambda v, T: {"layers": [L("drive-fence-stake", 0.5, 0, None, -6)], "notes": [("taiko", 36, 0.0, 0.6, 0.7)], "notes_db": 6}),
    (r"^NOTE_BLOCK_HAT$", lambda v, T: {"layers": [L("chisel-tapping-soft-wood", 0.6, 0, None, 6)], "notes": [("kit", 42, 0.0, 0.15, 0.6)], "notes_db": 2}),
    (r"^UI_TOAST_CHALLENGE_COMPLETE$", lambda v, T: {"layers": [L("leather-strap-flex", 0.3, 0)], "notes": [("horn", 62, 0.0, 0.34, 0.7), ("horn", 69, 0.3, 0.34, 0.72), ("trumpet", 74, 0.6, 1.3, 0.7), ("horn", 65, 0.6, 1.3, 0.55), ("tubular", 74, 0.6, 2.2, 0.4)], "notes_db": 7}),
    (r"^PLAYER_LEVELUP$", lambda v, T: {"layers": [L("leather-strap-flex", 0.3, 0)], "notes": [("harp", m, 0.07 * i, 1.4, 0.5) for i, m in enumerate([57, 62, 64, 69])] + [("celesta", 76, 0.3, 1.2, 0.42), ("tubular", 69, 0.3, 1.8, 0.3)], "notes_db": 7}),
    (r"^TOTEM_USE$", lambda v, T: {"layers": [L("gust-under-a-balcony", 0.5, 0), L("fx:heart", 0.8, 0.0)], "notes": [("cello", 38, 0.1, 1.8, 0.7), ("cello", 45, 0.35, 1.6, 0.65), ("horn", 53, 0.7, 1.4, 0.6), ("horn", 60, 0.95, 1.3, 0.62), ("tubular", 62, 0.95, 2.2, 0.4)], "notes_db": 6}),
    (r"^BEACON_(ACTIVATE|POWER_SELECT)$", lambda v, T: {"layers": [L(pick(["alpine-treeline-gust-peaks-over-camera", "cold-reed-shore-gust-peaks-over-camera", "autumn-meadow-edge-gust-peaks-over-camera"], v), 0.5, 0)], "notes": [("oohs", 62, 0.0, 1.8, 0.5), ("oohs", 69, 0.08, 1.7, 0.48), ("oohs", 76, 0.16, 1.6, 0.45), ("tubular", 74, 0.3, 2.0, 0.4)], "notes_db": 6}),
    (r"^BEACON_DEACTIVATE$", lambda v, T: {"layers": [L("wind-pushing-through-a-narrow-rock-slot-wind-dying-away", 0.5, 0)], "notes": [("oohs", 69, 0.0, 0.9, 0.5), ("oohs", 62, 0.5, 1.4, 0.45)], "notes_db": 5}),
    (r"^(CONDUIT_ACTIVATE|RESPAWN_ANCHOR_CHARGE|RESPAWN_ANCHOR_SET_SPAWN|COPPER_BULB_TURN_ON)$", lambda v, T: {"layers": [L("bubbles-rising-beside-a-submerged-wall-water-surging-in", 0.4, 0, 1.5)], "notes": [("oohs", 64, 0.0, 1.5, 0.45), ("celesta", 83, 0.2, 1.2, 0.45), ("celesta", 88, 0.35, 1.2, 0.4)], "notes_db": 5}),
    (r"^(CONDUIT_DEACTIVATE|RESPAWN_ANCHOR_DEPLETE)$", lambda v, T: {"layers": [L("wind-pushing-through-a-narrow-rock-slot-wind-dying-away", 0.4, 0)], "notes": [("oohs", 64, 0.0, 0.8, 0.45), ("oohs", 59, 0.45, 1.2, 0.4)], "notes_db": 4}),
    (r"^AMETHYST_BLOCK_CHIME$", lambda v, T: {"layers": [L("fingertip-on-display-glass", 0.6, 0)], "notes": [("celesta", 88, 0.0, 1.4, 0.6), ("glock", 88, 0.0, 0.9, 0.35)], "notes_db": 8}),
    (r"^EXPERIENCE_ORB_PICKUP$", lambda v, T: {"layers": [L("coin-counter-coin-index", 0.8, 0)], "notes": [("glock", 93 - 2 * v, 0.0, 0.4, 0.5)], "notes_db": 2}),
    (r"^AMETHYST_(BLOCK_)?(CHIME|RESONATE)$", lambda v, T: [L("crystal-pickup-tick", 0.9, 0, None, -2 + v), L("healing-spell-bloom", 0.5, 0.02, max(0.6, T), 4)]),
    (r"^AMETHYST_(BLOCK|CLUSTER)_(BREAK|HIT|STEP|PLACE)$", lambda v, T: [L("arcade-glass-cluster-scattering", 0.9, 0, None, 2), L("crystal-pickup-tick", 0.6, 0.01, None)]),
    (r"^BELL_(RESONATE)$", lambda v, T: bell(v, -14, 0.4)),
    (r"^(BELL_BLOCK|NOTE_BLOCK_BELL)$", lambda v, T: bell(v, -8, 0.8)),
    (r"^NOTE_BLOCK_(CHIME|PLING|XYLOPHONE|HARP|BIT|FLUTE)$", lambda v, T: [L(pick(CHIME, v), 1.0, 0, None, 0)]),
    (r"^NOTE_BLOCK_(BASS|BASEDRUM)$", lambda v, T: [L("cinematic-chapter-card-thump", 1.0, 0, None, -3)]),
    (r"^NOTE_BLOCK_HAT$", lambda v, T: [L("menu-focus-tap", 1.0, 0, None, 3)]),
    (r"^(FIRECHARGE_USE|BLAZE_SHOOT|BLAZE_BURN)$", lambda v, T: [L("cinematic-petrol-flare-and-falling-cinders", 1.0, 0, 1.2), L("arcade-pulse-launcher-world-space-charge-release", 0.4, 0, None, -6)]),
    (r"^ANVIL_(LAND|PLACE|DESTROY)$", lambda v, T: [L("blacksmith-anvil-strike", 1.0, 0, None, -4 + v), L("armor-plate-dropped-on-a-padded-mat", 0.6, 0.02, None, -4)]),
    (r"^(ANVIL_USE|SMITHING_TABLE_USE|GRINDSTONE_USE)$", lambda v, T: [L("sharpen-garden-blade", 1.0, 0, None, -3), L("blacksmith-anvil-strike", 0.5, 0.15, None)]),
    (r"^(LIGHTNING_BOLT_IMPACT|TRIDENT_THUNDER)$", lambda v, T: [L("close-lightning-thunder", 1.0, 0, max(1.0, T)), L("electrical-arc-snap", 0.8, 0, None, -3)]),
    (r"^LIGHTNING_BOLT_THUNDER$", lambda v, T: [L(pick(["double-thunder-roll", "distant-rolling-thunder"], v), 1.0, 0, max(2.0, T))]),
    (r"^(GENERIC_EXPLODE|FIREWORK_ROCKET_BLAST)$", lambda v, T: [L(pick(["compact-blast", "close-concussion-wave"], v), 1.0, 0, None, -2), L("dust-fallout", 0.5, 0.15, None)]),
    (r"^BOOK_PAGE_TURN$", lambda v, T: [L(pick(["book-page-turn", "field-journal-page-corner-turn"], v), 1.0)]),
    (r"^WARDEN_HEARTBEAT$", lambda v, T: [L("low-health-heartbeat-loop", 1.0, 0, max(0.8, T), -4)]),
    (r"^(UI_BUTTON_CLICK|STONE_BUTTON_CLICK_OFF)$", lambda v, T: [L("menu-confirm-pluck", 1.0)]),
    (r"^(VILLAGER_YES|ALLAY_ITEM_GIVEN)$", lambda v, T: [L("menu-confirm-spring-detent", 1.0), L("crystal-pickup-tick", 0.4, 0.03)]),
    (r"^VILLAGER_NO$", lambda v, T: [L("menu-cancel-felt-stop", 1.0)]),
    (r"^VILLAGER_WORK_CARTOGRAPHER$", lambda v, T: [L("map-table-route-plotted", 1.0)]),
    (r"^(UI_TOAST_CHALLENGE_COMPLETE|PLAYER_LEVELUP|TOTEM_USE)$", lambda v, T: [L("wide-product-reveal-swell", 0.8, 0, None, 0), L("quest-completed-chime", 1.0, 0.3, None, 0), L("healing-spell-bloom", 0.5, 0.25, None, 3)]),
    (r"^(EXPERIENCE_ORB_PICKUP|ITEM_PICKUP|BUNDLE_REMOVE_ONE)$", lambda v, T: [L(pick(["coin-pickup-chime", "field-satchel-item-stowed"], v), 1.0, 0, None, 2)]),
    (r"^BEACON_(ACTIVATE|POWER_SELECT)$", lambda v, T: [L("power-core-spool-up", 1.0, 0, None, -2), L("healing-spell-bloom", 0.5, 0.2, None, 0)]),
    (r"^BEACON_DEACTIVATE$", lambda v, T: [L("ceramic-shield-frame-loses-power", 1.0, 0, None, -3), L("thin-shield-dissolve", 0.5, 0.05)]),
    (r"^BEACON_AMBIENT$", lambda v, T: [L("fx:light_loop", 1.0, 0, max(1.5, T))]),
    (r"^CONDUIT_AMBIENT$", lambda v, T: [L("fx:moon_loop", 1.0, 0, max(1.5, T)), L("bubbles-rising-beside-a-submerged-wall-gentle-laps-loop", 0.4, 0, max(1.5, T))]),
    (r"^PORTAL_AMBIENT$", lambda v, T: [L("fx:shadow_loop", 1.0, 0, max(1.5, T)), L("howling-wind-loop", 0.3, 0, max(1.5, T), -8)]),
    # 空の手の技・道具の音で、コードに残っていたバニラの音 (12/23)
    (r"^BREEZE_(IDLE_GROUND|WHIRL)$", lambda v, T: [L("mountain-wind-in-an-unlatched-tent-flap-gust-front-arriving", 1.0, 0, max(1.0, T), 2)]),
    (r"^FISHING_BOBBER_RETRIEVE$", lambda v, T: [L("dry-rope-drawn-over-a-beam", 0.8, 0, 0.4, 5), L("mallard-slips-into-pond-water", 0.4, 0.05, None, 4)]),
    (r"^FLINTANDSTEEL_USE$", lambda v, T: [L("wrought-iron-hook-against-stone", 0.8, 0, None, 5), L("ember-bed-under-damp-kindling-flames-catching", 0.7, 0.08, 0.7)]),
    (r"^(CONDUIT_ACTIVATE|RESPAWN_ANCHOR_CHARGE|RESPAWN_ANCHOR_SET_SPAWN|COPPER_BULB_TURN_ON)$", lambda v, T: [L("power-core-spool-up", 1.0, 0, None, -4), L("bubbles-rising-beside-a-submerged-wall-water-surging-in", 0.3, 0, 1.0)]),
    (r"^(CONDUIT_DEACTIVATE|RESPAWN_ANCHOR_DEPLETE)$", lambda v, T: [L("survey-drone-bay-loses-power", 1.0, 0, None, -6), L("thin-shield-dissolve", 0.5)]),
    (r"^(RAVAGER_ROAR|WARDEN_ROAR|ENDER_DRAGON_GROWL|POLAR_BEAR_WARNING)$", lambda v, T: [L(pick(VOICE["beast"], v), 1.0, 0, max(1.2, T), -8, grit=0.6, size=0.9)]),
    (r"^(PLAYER_ATTACK_SWEEP)$", lambda v, T: [L("staff-sweep", 1.0, 0, None, -2), L("melee-swing", 0.6, 0.02, None, -4)]),
    (r"^PLAYER_ATTACK_STRONG$", lambda v, T: [L("dull-torso-hit-followed-by-cloth", 1.0, 0, None, -3), L("critical-hit-hard-ceramic-doublet", 0.35, 0.01)]),
    (r"^PLAYER_ATTACK_CRIT$", lambda v, T: [L("critical-hit-hard-ceramic-doublet", 1.0, 0, None, 1), L("bone-crunch", 0.6, 0.01, None, 2)]),
    (r"^IRON_GOLEM_ATTACK$", lambda v, T: [L("armor-plate-dropped-on-a-padded-mat", 1.0, 0, None, -4), L("dull-torso-hit-followed-by-cloth", 0.8, 0.01, None, -5)]),
    (r"^WARDEN_ATTACK_IMPACT$", lambda v, T: [L("drive-fence-stake", 1.0, 0, None, -8), L("dull-torso-hit-followed-by-cloth", 0.8, 0.01, None, -6)]),
    (r"^SLIME_ATTACK$", lambda v, T: [L("mallard-slips-into-pond-water", 1.0, 0, None, -4), L("flesh-impact", 0.8, 0.01, None, -2)]),
    (r"^CHAIN_(PLACE|BREAK|FALL)$", lambda v, T: [L(pick(["chain-rattle-short", "chain-pulled-slowly-through-a-ring"], v), 1.0, 0, max(0.4, T), -2)]),
    (r"^(STONE|DEEPSLATE|DEEPSLATE_BRICKS|POLISHED_DEEPSLATE|BASALT|TUFF|CALCITE|DRIPSTONE_BLOCK)_(BREAK|PLACE|HIT)$", lambda v, T: [L(pick(["rock-pile-impact", "stone-cairn-first-piece-gives-way"], v), 1.0, 0, None, -2)]),
    (r"^(GRAVEL|SAND|ROOTED_DIRT|SCULK_BLOCK|CORAL_BLOCK|HONEY_BLOCK|SLIME_BLOCK)_(BREAK|PLACE|HIT)$", lambda v, T: [L(pick(["handful-of-sand-on-stone", "shovel-dry-earth"], v), 1.0)]),
    (r"^(GRASS|WOOL)_(BREAK|HIT|PLACE)$", lambda v, T: [L("grass-footstep", 1.0, 0, None, -2)]),
    (r"^(WOOD)_(BREAK|HIT|PLACE)$", lambda v, T: [L(pick(["hardwood-panel-hit-by-arcade-projectile", "dry-branch-snap"], v), 1.0)]),
    (r"^(COPPER)_(HIT|PLACE)$", lambda v, T: [L("wrought-iron-hook-against-stone", 1.0)]),
    (r"^GLASS_(BREAK)$", lambda v, T: [L("window-glass-shatter", 1.0)]),
    (r"^GLASS_(HIT|PLACE)$", lambda v, T: [L("glass-jars-nudged-on-a-shelf", 1.0)]),
    (r"^(FIRE_EXTINGUISH|LAVA_EXTINGUISH|GENERIC_EXTINGUISH_FIRE|CANDLE_EXTINGUISH)$", lambda v, T: [L("water-hissing-on-stove-coals-fire-settling", 1.0, 0, max(0.6, T))]),
    (r"^(BONE_BLOCK)_(BREAK|PLACE|HIT)$", lambda v, T: [L(pick(["brittle-double-bone-snap", "bone-crunch"], v), 1.0, 0, None, -2)]),
    (r"^SHIELD_BLOCK$", lambda v, T: [L(pick(["parry-confirmed-by-a-sharp-stop", "steel-parry-and-release"], v), 1.0)]),
    (r"^SHIELD_BREAK$", lambda v, T: [L("armor-break-dry-crack-and-scrape", 1.0)]),
    (r"^(IRON_DOOR|IRON_TRAPDOOR|COPPER_DOOR)_OPEN$", lambda v, T: [L("habitat-airlock-bolt-retracting", 0.8, 0, None, -4), L("old-gate-hinge-oiled-turn", 0.8, 0.05)]),
    (r"^(IRON_DOOR|WOODEN_TRAPDOOR)_CLOSE$", lambda v, T: [L("heavy-metal-door-slam", 1.0, 0, None, -2)]),
    (r"^(CHEST|BARREL|SHULKER)_OPEN$", lambda v, T: [L("apartment-recycling-lid-open-and-hold", 0.8, 0, 0.6, -3), L("barn-timber-creak", 0.5, 0, 0.6)]),
    (r"^(CHEST|BARREL|SHULKER)_CLOSE$", lambda v, T: [L("heavy-cabinet-closes-on-a-latch", 1.0)]),
    (r"^CHEST_LOCKED$", lambda v, T: [L("door-handle-unlatch", 1.0), L("menu-blocked-double-tap", 0.4, 0.05)]),
    (r"^ZOMBIE_ATTACK_WOODEN_DOOR$", lambda v, T: [L("room-door-slam", 1.0, 0, None, -3)]),
    (r"^(EVOKER_CAST_SPELL|ILLUSIONER_CAST_SPELL|EVOKER_PREPARE_ATTACK|ELDER_GUARDIAN_CURSE)$", lambda v, T: [L("fx:shadow_charge", 1.0, 0, max(0.6, T), -2 + v)]),
    (r"^(EVOKER_FANGS_ATTACK)$", lambda v, T: [L("bone-crunch", 1.0, 0, None, -2), L("dirt-mound-eruption", 0.6, 0)]),
    (r"^(ENDERMAN_TELEPORT|CHORUS_FRUIT_TELEPORT|ILLUSIONER_MIRROR_MOVE)$", lambda v, T: [L("blink-teleport", 1.0)]),
    (r"^(PORTAL_TRIGGER|END_PORTAL_SPAWN)$", lambda v, T: [L("fx:swell", 1.0, 0, max(1.0, T)), L("fx:blink", 0.6, max(0.4, T * 0.7), 0.6), L("howling-wind-loop", 0.3, 0, max(1.0, T), -6)]),
    (r"^(SOUL_ESCAPE)$", lambda v, T: [L("fx:shadow_fade", 1.0, 0, max(0.8, T), 5), L("soft-air-panel-reveal", 0.25)]),
    (r"^(SCULK_SHRIEKER_SHRIEK)$", lambda v, T: [L("goose-hissing-in-warning", 1.0, 0, None, -7, grit=0.5), L("howling-wind-loop", 0.4, 0, 1.6, 5)]),
    (r"^(BUBBLE_COLUMN_\w+|AMBIENT_UNDERWATER_LOOP_ADDITIONS_RARE)$", lambda v, T: [L(pick(["bubbles-rising-beside-a-submerged-wall-water-surging-in", "potion-bottle-fizz"], v), 1.0, 0, max(0.6, T))]),
    (r"^AMBIENT_UNDERWATER_ENTER$", lambda v, T: [L("dive-breaks-the-surface", 1.0)]),
    (r"^AMBIENT_UNDERWATER_EXIT$", lambda v, T: [L("mallard-slips-into-pond-water", 1.0, 0, None, -4)]),
    (r"^(GENERIC_SPLASH|PLAYER_SPLASH|PLAYER_SPLASH_HIGH_SPEED|FISHING_BOBBER_SPLASH|BUCKET_EMPTY|SQUID_SQUIRT)$", lambda v, T: [L(pick(["heavy-puddle-stomp", "canvas-kayak-in-a-cove-arrival-splash"], v), 1.0)]),
    (r"^(BUCKET_FILL|BOTTLE_FILL|BOAT_PADDLE_WATER)$", lambda v, T: [L(pick(["well-bucket-lower", "rowboat-at-reed-bank-paddle-stroke"], v), 1.0)]),
    (r"^ARMOR_EQUIP_(LEATHER|ELYTRA|TURTLE)$", lambda v, T: [L("leather-strap-flex", 1.0), L("raincoat-sleeve-takes-a-body-blow", 0.4, 0.05)]),
    (r"^ARMOR_EQUIP_(CHAIN)$", lambda v, T: [L("chain-rattle-short", 1.0, 0, None, 2)]),
    (r"^ARMOR_EQUIP_(IRON|DIAMOND|NETHERITE)$", lambda v, T: [L("armor-plate-dropped-on-a-padded-mat", 1.0), L("chain-rattle-short", 0.3, 0.05, None, 3)]),
    (r"^(WARDEN_SONIC_CHARGE)$", lambda v, T: [L("fx:shadow_charge", 1.0, 0, max(0.8, T), -5), L("drive-fence-stake", 0.2, 0, None, -10)]),
    (r"^(WARDEN_SONIC_BOOM|MACE_SMASH_GROUND_HEAVY)$", lambda v, T: [L("close-concussion-wave", 1.0, 0, None, -4, size=0.9), L("deep-quarry-explosion-rock-slap", 0.5, 0)]),
    (r"^(WARDEN_EMERGE|WARDEN_DIG)$", lambda v, T: [L("dirt-mound-eruption", 1.0, 0, None, -6), L("stone-rubble-slide-after-collapse", 0.7, 0.1, max(1.0, T), -6)]),
    (r"^(ENDER_DRAGON_FLAP|PHANTOM_FLAP|PHANTOM_SWOOP)$", lambda v, T: [L("duck-flapping-after-a-bath", 1.0, 0, 0.8, -12, speed=0.6), L("gust-under-a-balcony", 0.6, 0, None, -4)]),
    (r"^(ELYTRA_FLYING|BREEZE_JUMP|BREEZE_DEFLECT)$", lambda v, T: [L("alpine-treeline-gust-peaks-over-camera", 1.0, 0, max(1.0, T))]),
    (r"^(BREEZE_WIND_CHARGE_BURST)$", lambda v, T: [L("gust-under-a-balcony", 1.0, 0, None, -3), L("compact-blast", 0.4, 0, None, 3)]),
    # 角笛 (前は牛の声を下げたもの): ホルンの独奏とトロンボーンの低い 5 度
    (r"^(GOAT_HORN)$", lambda v, T: {"layers": [L("horse-exhales-over-a-stable-door", 0.25, 0, 0.8, -4)], "notes": [("horn_solo", 53, 0.0, 0.35, 0.7), ("horn_solo", 60, 0.32, 1.7, 0.8), ("trombone", 48, 0.34, 1.6, 0.45)],
                                     "notes_db": 9, "macros": {"space": "canyon_echo", "wetness": 0.5}}),
    (r"^(RAID_HORN)$", lambda v, T: {"layers": [L("horse-exhales-over-a-stable-door", 0.25, 0, 0.9, -8)], "notes": [("horn_solo", 46, 0.0, 2.2, 0.85), ("trombone", 41, 0.02, 2.2, 0.8), ("trombone", 34, 0.04, 2.1, 0.7)],
                                     "notes_db": 9, "macros": {"space": "canyon_echo", "wetness": 0.6}}),
    (r"^(LAVA_POP)$", lambda v, T: [L("jar-cooling-seal-pop", 0.8, 0, None, -4), L("ember-bed-under-damp-kindling-flames-catching", 0.6, 0, 0.6)]),
    (r"^(LAVA_AMBIENT|FIRE_AMBIENT|BLASTFURNACE_FIRE_CRACKLE|CAMPFIRE_CRACKLE)$", lambda v, T: [L("campfire-crackle-loop", 1.0, 0, max(1.0, T))]),
    (r"^(ARROW_SHOOT|CROSSBOW_SHOOT|SKELETON_SHOOT)$", lambda v, T: [L("padded-sling-strap-and-swivel-creak", 0.5, 0, 0.3, 4), L("bullet-whiz", 1.0, 0.02, None, -5)]),
    (r"^(ARROW_HIT|ARROW_HIT_PLAYER|TRIDENT_HIT)$", lambda v, T: [L("knife-prop-sinks-into-a-melon", 1.0, 0, None, -2)]),
    (r"^(TRIDENT_THROW|TRIDENT_RIPTIDE_1)$", lambda v, T: [L("duel-air-whistle", 1.0, 0, None, -3), L("hose-nozzle-short-spray", 0.4, 0.05)]),
    (r"^(GENERIC_SMALL_FALL)$", lambda v, T: [L("concrete-short-hop-landing", 1.0)]),
    (r"^(PLAYER_HURT|PLAYER_HURT_FREEZE|PLAYER_HURT_ON_FIRE)$", lambda v, T: [L("dull-torso-hit-followed-by-cloth", 1.0), L("flesh-impact", 0.4, 0.01)]),
    (r"^(GENERIC_EAT)$", lambda v, T: [L("cracking-dry-bread-crust", 1.0)]),
    (r"^(HONEY_DRINK)$", lambda v, T: [L("pouring-milk-into-a-crock", 1.0, 0, max(0.6, T))]),
    (r"^(TURTLE_EGG_CRACK)$", lambda v, T: [L("harvest-egg-crack", 1.0)]),
    (r"^(LEASH_KNOT_BREAK)$", lambda v, T: [L("dry-rope-drawn-over-a-beam", 1.0, 0, 0.5)]),
    (r"^(MINECART_RIDING)$", lambda v, T: [L("unloaded-trailer-rattle-on-stone", 1.0, 0, max(1.0, T))]),
    (r"^(HORSE_GALLOP)$", lambda v, T: [L("horse-passes-a-muddy-gate", 1.0)]),
    (r"^AMBIENT_BASALT_DELTAS_LOOP$", lambda v, T: [L("ember-bed-under-damp-kindling-low-simmer-loop", 1.0, 0, max(4.0, T), -5), L("howling-wind-loop", 0.3, 0, max(4.0, T), -14)]),
    (r"^AMBIENT_BASALT_DELTAS_ADDITIONS$", lambda v, T: [L("ember-bed-under-damp-kindling-fire-settling", 1.0, 0, None, -4), L("distant-blast-roll", 0.4, 0.05, None, -10)]),
    (r"^AMBIENT_BASALT_DELTAS_MOOD$", lambda v, T: [L("howling-wind-loop", 1.0, 0, max(3.0, T), -16), L("distant-blast-roll", 0.5, 0.3, None, -14)]),
    (r"^AMBIENT_SOUL_SAND_VALLEY_LOOP$", lambda v, T: [L("howling-wind-loop", 1.0, 0, max(4.0, T), -7), L("ember-bed-under-damp-kindling-low-simmer-loop", 0.2, 0, max(4.0, T), -12)]),
    # ブロックの音 (ModSoundTypes)
    (r"^(COPPER|METAL|LANTERN)_(BREAK|PLACE|HIT)$", lambda v, T: [L(pick(["armor-plate-dropped-on-a-padded-mat", "chain-rattle-short"], v), 1.0, 0, None, 3), L("blacksmith-anvil-strike", 0.25, 0, None, 8)]),
    (r"^MOSS_(BREAK|PLACE|HIT)$", lambda v, T: [L("heavy-fall-into-wet-leaves", 1.0, 0, None, 2), L("grass-footstep", 0.6, 0, None, 0)]),
    (r"^(STONE|DEEPSLATE|DEEPSLATE_BRICKS|POLISHED_DEEPSLATE|TUFF|CALCITE|BONE_BLOCK|AMETHYST_BLOCK|AMETHYST_CLUSTER)_FALL$", lambda v, T: [L("brick-rubble-careful-toe-placement", 1.0, 0, None, -6), L("rock-pile-impact", 0.3, 0, None, -4)]),
    (r"^(COPPER|METAL|LANTERN)_FALL$", lambda v, T: [L("metal-deck-footstep", 1.0, 0, None, -5)]),
    (r"^(WOOD)_FALL$", lambda v, T: [L("hardwood-footstep", 1.0, 0, None, -5)]),
    (r"^(WOOL|MOSS)_FALL$", lambda v, T: [L("heavy-fall-into-wet-leaves", 1.0, 0, None, -2)]),
    (r"^(AMBIENT_CAVE)$", lambda v, T: [L("howling-wind-loop", 1.0, 0, max(3.0, T), -10), L("drips-over-an-apartment-fire-escape-individual-drops-loop", 0.4, 0, max(3.0, T))]),
    (r"^(\w+_STEP)$", None),  # 足音は下で
]

# 敵の音 (バニラの敵の名前 → この mod での声の性格)
MOB = {
    "SKELETON": P("hiss", -3, "bone", None, 0.4, "gravel"), "SKELETON_HORSE": P("horse", -4, "bone", None, 0.6, "gravel"),
    "SILVERFISH": P("insect", -2, "stone", None, 0.1, "stone"), "RAVAGER": P("beast", -8, "flesh", None, 0.9, "stone"),
    "IRON_GOLEM": P("bear", -12, "metal", None, 0.9, "metal"), "DROWNED": P("frog", -8, "water", "water", 0.45, "water"),
    "SQUID": P("frog", -4, "water", "water", 0.3, "water"), "ELDER_GUARDIAN": P("whale", -10, "water", "water", 0.9, "water"),
    "GUARDIAN": P("frog", -6, "water", "water", 0.5, "water"), "TURTLE": P("frog", -6, "shell", "water", 0.4, "sand"),
    "FROG": P("frog", 0, "water", None, 0.15, "mud"), "SLIME": P("frog", -4, "water", None, 0.3, "mud"),
    "MAGMA_CUBE": P("frog", -6, "ash", "fire", 0.3, "ash"), "BLAZE": P("hum", -4, "ash", "fire", 0.5, "ash"),
    "POLAR_BEAR": P("bear", -4, "flesh", None, 0.7, "snow"), "PIGLIN": P("boar", -2, "flesh", None, 0.45, "stone"),
    "HOGLIN": P("boar", -6, "flesh", None, 0.7, "stone"), "VINDICATOR": P("gear", 0, "cloth", None, 0.45, "stone"),
    "SPIDER": P("insect", -10, "flesh", None, 0.45, "stone"), "SHULKER": P("hum", -6, "shell", None, 0.4, "stone"),
    "PARROT": P("bird", 6, "feather", None, 0.1, "wood"), "GOAT": P("goat", 0, "flesh", None, 0.4, "stone"),
    "WITHER": P("beast", -12, "bone", "shadow", 1.0, "stone"), "WARDEN": P("bear", -12, "flesh", "shadow", 1.0, "stone"),
    "RABBIT": P("rat", 0, "flesh", None, 0.1, "grass"), "IRON": P("bear", -12, "metal", None, 0.9, "metal"),
}

STEP_OF = {"STONE": "stone", "SAND": "sand", "DEEPSLATE": "stone", "POWDER_SNOW": "snow", "AMETHYST_BLOCK": "tile", "AMETHYST_CLUSTER": "tile",
           "COPPER": "metal", "METAL": "metal", "LANTERN": "metal", "MOSS": "grass", "WOOL": "grass", "WOOD": "wood", "BONE_BLOCK": "gravel"}


def mob_of(c):
    best = None
    for k in MOB:
        if c.startswith(k + "_") and (best is None or len(k) > len(best)):
            best = k
    return best


def layers_for(c, v, T):
    for rx, fn in RULES:
        if re.match(rx, c) and fn is not None:
            return fn(v, T)
    m = mob_of(c)
    if c.endswith("_STEP"):
        surf = STEP_OF.get(c[:-5], MOB[m]["surf"] if m else "stone")
        return mob_layers(P("hiss", 0, MOB[m]["mat"] if m else "stone", None, MOB[m]["big"] if m else 0.3, surf), "step", v, T, c.lower())
    if m:
        return mob_layers(MOB[m], action_of(c.lower()), v, T, c.lower(), m)
    return None
