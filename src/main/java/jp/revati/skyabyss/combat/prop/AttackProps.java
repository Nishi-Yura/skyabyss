package jp.revati.skyabyss.combat.prop;

import java.util.LinkedHashMap;
import java.util.Map;

import javax.annotation.Nullable;

import jp.revati.skyabyss.SkyAbyss;
import net.minecraft.core.registries.Registries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

// 技の形 (AttackProp) を出す入り口。形の種類ごとに一つの実体の型 (skyabyss:prop_<種類>)、模型は lowpoly/prop_<種類>.json
// (tools/gen/mobs/attack_props/build_props.py が書く)。
//   rise(...)  予告の打つ瞬間 (onImpact) に呼ぶ: その場の床から突き出る
//   fall(...)  予告の始まりに呼ぶ: warn tick 後にちょうど落ちてくる (落ちる長さ fallTicks、それまでは見えない)
//   toss(...)  予告の始まりに呼ぶ: from から to へ弧を描いて warn tick で届く
public final class AttackProps {
    // 種類 (模型の名前 prop_<種類>)
    public static final String[] KINDS = {
            "bone_spike", "rock", "bone_shard", "tentacle", "ink_blob", "crystal_spike", "fireball", "lava_pillar",
            "ice_spike", "icicle", "water_spout", "coral_spear", "lightning", "ash_ball", "shell_spike", "pearl",
            // 2026-11-12: 野の敵の技 (矢・矢の雨・風の刃・胞子・鬼火)
            "arrow", "arrow_volley", "wind_blade", "spore", "wisp_orb", "net", "whirlwind",
            // 月と雲の主の技 (光の柱・羽根・秤の錘)
            "light_pillar", "feather", "weight",
            // 自分の技の形 (rpg/skill/SkillProps。技ごとに一つ、tools/gen/mobs/attack_props/build_skill_each.py)
            "ss_titan_cleave", "ss_whale_sweep", "ss_shield_bash", "ss_bone_swing", "ss_spin_cut", "ss_wind_rend_fly",
            "ss_twin_fang", "ss_ember_hammer", "ss_forge_stomp", "ss_spark_burst", "ss_cloud_pierce_fly", "ss_sky_rain",
            "ss_sky_rain_fall", "ss_thunder_bolt_fly", "ss_thunder_bolt", "ss_ember_orb_fly", "ss_ember_orb", "ss_frost_tide",
            "ss_stardust", "ss_stardust_fall", "ss_deep_pull", "ss_deep_maw", "ss_echo_strike", "ss_grave_bell_fall",
            "ss_final_light", "ss_ward_song", "ss_cycle_song", "ss_lamp_charm", "ss_mist_veil", "ss_temper",
            "ss_deep_echo", "ss_rock_call", "ss_ebb_tide", "ss_curse_mark", "ss_ash_scatter", "ss_bone_trap",
            "ss_snare_shot_fly", "ss_snare_shot", "ss_shield_rush", "ss_lunge", "ss_backstep", "bow_spirit", "bow_spirit_fly",
            "ss_blink",
            // 技の変異の形 (rpg/skill/SkillProps.placeMutation。元の見た目は元の技の形の写し)
            "ss_mu_cliff", "ss_mu_tail", "ss_mu_rend_fly", "ss_mu_comet_fall", "ss_mu_whirl", "ss_mu_surge", "ss_mu_meteor_fall", "ss_mu_meteor", "ss_mu_mine", "ss_mu_mine_burst", "ss_mu_cloud", "ss_mu_frozen",
            // 通常攻撃の形 (段ごと 0〜4): 魔法使いの魔弾 (combat/StaffBolts) と呪術師の呪印 (combat/HexMarks)。tools/gen/mobs/attack_props/build_basic_props.py
            "sk_bolt_0", "sk_bolt_1", "sk_bolt_2", "sk_bolt_3", "sk_bolt_4", "sk_hex_0", "sk_hex_1", "sk_hex_2", "sk_hex_3", "sk_hex_4",
            // 粉の属性・技の変化・熟練・神器の大きな能力 (tools/gen/mobs/attack_props/build_skill_kit.py。rpg/skill/SkillProps・item/mythic/MythicAbilities)
            "sk_el_stone", "sk_el_wind", "sk_el_tide", "sk_el_ash", "sk_el_bone", "sk_ch_rune",
            "sk_ch_rewrite", "sk_ch_mutation", "sk_ch_secret", "sk_mastery_3", "sk_mastery_5", "my_sky_hand", "my_warden", "my_balance",
            "my_big_bell", "my_melt", "my_pull", "my_life_lamp", "my_gaze", "my_new_moon", "my_feather", "my_mist", "my_eye_arrow", "my_rewind",
            "my_moth", "my_chase_mark", "my_promise", "my_silence", "my_clap",
            // 粉の技・伝説の書き換え・型の溜まるものの放ち (tools/gen/mobs/attack_props/build_skill_kit2.py。rpg/skill/BurstProps)
            "pa_quake", "pa_whirl", "pa_ebb", "pa_brand", "pa_brand_burst", "pa_curse", "lg_whale_rise", "lg_whale_wave", "lg_whale_fall",
            "lg_tide_rise", "lg_tide_wave", "lg_storm_rise", "lg_storm_wave", "lg_ember_rise", "lg_ember_wave", "lg_moon_rise", "lg_moon_wave",
            "lg_moon_fall", "lg_light_rise", "lg_light_wave", "gx_smash", "gx_cleaver", "gx_forge", "gx_temper", "gx_ash", "gx_thunder", "gx_fire",
            "gx_freeze", "gx_pierce", "gx_trap", "gx_shadow", "gx_lone", "gx_ward", "gx_tide", "gx_curse",
            // 心臓のボス専用の形 (12/09。共通の形を心臓が出すときに差し替える。heartKind。tools/models/skill_rough/d/heart_props.py → Blockbench)
            "whale_rib", "whale_shell", "tide_coral", "tide_pearl", "storm_feather", "storm_bolt", "ember_vent", "ember_shard",
            // 終章・月のボス専用の形 (12/09。tools/models/skill_rough/d/boss_props.py → Blockbench)
            "founder_spire", "founder_moon", "lamp_wick", "lamp_drop", "pilgrim_gaze", "pilgrim_tear", "moon_sickle", "moon_orb",
            "plume_quill", "bell_toll", "full_pillar", "mirror_shard", "core_moon",
            // ダンジョンの主専用の形 1 組目 (12/09。tools/models/skill_rough/d/dungeon_props.py → Blockbench)
            "forge_vent", "forge_slag", "ox_horn", "ox_anvil", "pit_pick", "pit_vertebra", "centi_leg", "centi_plate", "geode_cluster", "geode_chunk",
            // ダンジョンの主専用の形 2 組目 (12/09。同じ dungeon_props.py)
            "octo_column", "octo_ink", "lizard_crystal", "temple_coral", "ice_lord_spike", "ice_lord_icicle", "wyrm_pillar", "wyrm_fire",
            "jelly_orb", "owl_talon", "owl_feather", "toad_bubble", "hermit_shell", "hermit_orb"};
    private static final DeferredRegister<EntityType<?>> ENTITIES = DeferredRegister.create(Registries.ENTITY_TYPE, SkyAbyss.MODID);
    public static final Map<String, DeferredHolder<EntityType<?>, EntityType<AttackProp>>> TYPES = new LinkedHashMap<>();

    static {
        for (String k : KINDS) {
            TYPES.put(k, ENTITIES.register("prop_" + k, () -> EntityType.Builder.<AttackProp>of((t, l) -> new AttackProp(t, l, k), MobCategory.MISC)
                    .sized(0.5f, 0.5f).noSave().noSummon().fireImmune().clientTrackingRange(10).updateInterval(20).build(SkyAbyss.MODID + ":prop_" + k)));
        }
    }

    private AttackProps() {
    }

    public static void register(IEventBus bus) {
        ENTITIES.register(bus);
    }

    private static final boolean PROP_LOG = "1".equals(System.getenv("SKYABYSS_PROP_LOG"));

    @Nullable
    private static AttackProp make(ServerLevel level, String kind, @Nullable Entity owner) {
        kind = heartKind(owner, kind);
        var holder = TYPES.get(kind);
        if (holder == null) {
            return null;
        }
        AttackProp p = new AttackProp(holder.get(), level, kind);
        if (PROP_LOG) {
            // 撮影の確かめ用 (SKYABYSS_PROP_LOG=1)。どの形が誰から出たかをログに残す (tools/gen/shots/gen_enemy_fx_shots.py)
            jp.revati.skyabyss.SkyAbyss.LOGGER.info("[prop] {} by {}", kind,
                    owner == null ? "-" : net.minecraft.world.entity.EntityType.getKey(owner.getType()).getPath());
        }
        if (owner instanceof jp.revati.skyabyss.titan.group.GroupOwned g) {
            p.setGroupId(g.groupId());
        }
        return p;
    }

    // 心臓のボスが出す共通の形を、その心臓の専用の形に替える (岩鯨 = 肋骨と殻、潮 = 珊瑚と真珠、嵐 = 羽根と雷、余燼 = 噴き口と欠片)
    private static final Map<String, String> WHALE_KINDS = Map.of("bone_spike", "whale_rib", "crystal_spike", "whale_rib", "rock", "whale_shell", "bone_shard", "whale_shell");
    private static final Map<String, String> TIDE_KINDS = Map.of("shell_spike", "tide_coral", "bone_spike", "tide_coral", "water_spout", "tide_coral",
            "pearl", "tide_pearl", "coral_spear", "tide_pearl", "rock", "tide_pearl", "bone_shard", "tide_pearl");
    private static final Map<String, String> STORM_KINDS = Map.of("crystal_spike", "storm_feather", "bone_spike", "storm_feather", "lightning", "storm_bolt",
            "rock", "storm_feather", "bone_shard", "storm_feather");
    private static final Map<String, String> EMBER_KINDS = Map.of("lava_pillar", "ember_vent", "bone_spike", "ember_vent", "fireball", "ember_shard",
            "ash_ball", "ember_shard", "rock", "ember_shard", "bone_shard", "ember_shard");
    // 専用の形 → 動き・粒の色を借りる共通の形 (client/look/BurnDraw.style・AttackPropRenderer.foeElement)
    private static final Map<String, String> HEART_BASE = Map.of("whale_rib", "bone_spike", "whale_shell", "rock", "tide_coral", "shell_spike", "tide_pearl", "pearl",
            "storm_feather", "crystal_spike", "storm_bolt", "lightning", "ember_vent", "lava_pillar", "ember_shard", "fireball");

    // 終章・月のボスとダンジョンの主: 型の名前 (skyabyss:<id> の <id>) → (共通の形 → 専用の形)。戦いのログ tools/shots/dungeon_fight_props_1209.txt で出る形を確かめた組
    private static final Map<String, Map<String, String>> BOSS_KINDS = Map.ofEntries(
            Map.entry("founder", Map.of("light_pillar", "founder_spire", "tentacle", "founder_spire", "pearl", "founder_moon", "wind_blade", "founder_moon")),
            Map.entry("lamp_eye", Map.of("light_pillar", "lamp_wick", "pearl", "lamp_drop")),
            Map.entry("pilgrim_eye", Map.of("light_pillar", "pilgrim_gaze", "pearl", "pilgrim_tear")),
            Map.entry("pilgrim_moon", Map.of("wind_blade", "moon_sickle", "pearl", "moon_orb")),
            Map.entry("pilgrim_plume", Map.of("wind_blade", "plume_quill", "feather", "plume_quill")),
            Map.entry("last_bellkeeper", Map.of("light_pillar", "bell_toll")),
            Map.entry("full_keeper", Map.of("light_pillar", "full_pillar")),
            Map.entry("mirror_bearer", Map.of("pearl", "mirror_shard")),
            Map.entry("moon_core", Map.of("pearl", "core_moon")),
            Map.entry("forge_giant", Map.of("lava_pillar", "forge_vent", "fireball", "forge_slag")),
            Map.entry("ox_smith", Map.of("lava_pillar", "ox_horn", "fireball", "ox_anvil")),
            Map.entry("pit_foreman", Map.of("bone_spike", "pit_pick", "bone_shard", "pit_vertebra")),
            Map.entry("bone_centipede", Map.of("bone_spike", "centi_leg", "bone_shard", "centi_plate", "rock", "centi_plate")),
            Map.entry("geode_golem", Map.of("crystal_spike", "geode_cluster", "rock", "geode_chunk")),
            Map.entry("shell_octopus", Map.of("tentacle", "octo_column", "water_spout", "octo_column", "ink_blob", "octo_ink")),
            Map.entry("crystal_lizard", Map.of("crystal_spike", "lizard_crystal", "lightning", "lizard_crystal")),
            Map.entry("temple_keeper", Map.of("water_spout", "temple_coral")),
            Map.entry("ice_lord", Map.of("ice_spike", "ice_lord_spike", "icicle", "ice_lord_icicle")),
            Map.entry("lava_wyrm", Map.of("lava_pillar", "wyrm_pillar", "fireball", "wyrm_fire")),
            Map.entry("jelly_priestess", Map.of("pearl", "jelly_orb")),
            Map.entry("thunder_owl", Map.of("ice_spike", "owl_talon", "wind_blade", "owl_feather", "lightning", "owl_talon")),
            Map.entry("lava_toad", Map.of("lava_pillar", "toad_bubble")),
            Map.entry("bell_hermit", Map.of("shell_spike", "hermit_shell", "pearl", "hermit_orb")));
    private static final Map<String, String> BOSS_BASE = Map.ofEntries(
            Map.entry("founder_spire", "light_pillar"), Map.entry("founder_moon", "pearl"), Map.entry("lamp_wick", "light_pillar"),
            Map.entry("lamp_drop", "pearl"), Map.entry("pilgrim_gaze", "light_pillar"), Map.entry("pilgrim_tear", "pearl"),
            Map.entry("moon_sickle", "wind_blade"), Map.entry("moon_orb", "pearl"), Map.entry("plume_quill", "wind_blade"),
            Map.entry("bell_toll", "light_pillar"), Map.entry("full_pillar", "light_pillar"), Map.entry("mirror_shard", "pearl"),
            Map.entry("core_moon", "pearl"), Map.entry("forge_vent", "lava_pillar"), Map.entry("forge_slag", "fireball"),
            Map.entry("ox_horn", "lava_pillar"), Map.entry("ox_anvil", "fireball"), Map.entry("pit_pick", "bone_spike"),
            Map.entry("pit_vertebra", "bone_shard"), Map.entry("centi_leg", "bone_spike"), Map.entry("centi_plate", "bone_shard"),
            Map.entry("geode_cluster", "crystal_spike"), Map.entry("geode_chunk", "rock"),
            Map.entry("octo_column", "water_spout"), Map.entry("octo_ink", "ink_blob"), Map.entry("lizard_crystal", "crystal_spike"),
            Map.entry("temple_coral", "water_spout"), Map.entry("ice_lord_spike", "ice_spike"), Map.entry("ice_lord_icicle", "icicle"),
            Map.entry("wyrm_pillar", "lava_pillar"), Map.entry("wyrm_fire", "fireball"), Map.entry("jelly_orb", "pearl"),
            Map.entry("owl_talon", "crystal_spike"), Map.entry("owl_feather", "wind_blade"), Map.entry("toad_bubble", "lava_pillar"),
            Map.entry("hermit_shell", "shell_spike"), Map.entry("hermit_orb", "pearl"));

    static String heartKind(@Nullable Entity owner, String kind) {
        Map<String, String> m = owner instanceof jp.revati.skyabyss.entity.StoneWhaleHeart ? WHALE_KINDS
                : owner instanceof jp.revati.skyabyss.titan.tide.heart.TideHeart ? TIDE_KINDS
                : owner instanceof jp.revati.skyabyss.titan.storm.heart.StormHeart ? STORM_KINDS
                : owner instanceof jp.revati.skyabyss.titan.ember.heart.EmberHeart ? EMBER_KINDS
                : owner != null ? BOSS_KINDS.get(net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE.getKey(owner.getType()).getPath()) : null;
        return m == null ? kind : m.getOrDefault(kind, kind);
    }

    // 心臓・ボス専用の形なら、元にした共通の形の名前。そのほかはそのまま
    public static String baseKind(String kind) {
        String b = HEART_BASE.get(kind);
        return b != null ? b : BOSS_BASE.getOrDefault(kind, kind);
    }

    private static void spawn(ServerLevel level, AttackProp p) {
        level.addFreshEntity(p);
    }

    // 落ちてくる物の形を、主の属性の塊から選ぶ (骨・石 → 岩、潮 → 真珠、熔岩 → 火の玉、氷 → 氷柱、晶 → 岩)
    public static String fallKind(net.minecraft.world.level.block.state.BlockState b) {
        var blk = b.getBlock();
        if (blk == net.minecraft.world.level.block.Blocks.PRISMARINE || blk == net.minecraft.world.level.block.Blocks.DARK_PRISMARINE) {
            return "pearl";
        }
        if (blk == net.minecraft.world.level.block.Blocks.MAGMA_BLOCK || blk == net.minecraft.world.level.block.Blocks.BLACKSTONE) {
            return "fireball";
        }
        if (blk == net.minecraft.world.level.block.Blocks.PACKED_ICE || blk == net.minecraft.world.level.block.Blocks.BLUE_ICE || blk == net.minecraft.world.level.block.Blocks.ICE) {
            return "icicle";
        }
        return "rock";
    }

    // 床から突き出る物の形 (骨 → 骨の棘、潮 → 貝の棘、熔岩 → 熔岩の柱、氷 → 氷の棘、晶 → 晶の棘)
    public static String spikeKind(net.minecraft.world.level.block.state.BlockState b) {
        var blk = b.getBlock();
        if (blk == net.minecraft.world.level.block.Blocks.PRISMARINE || blk == net.minecraft.world.level.block.Blocks.DARK_PRISMARINE) {
            return "shell_spike";
        }
        if (blk == net.minecraft.world.level.block.Blocks.MAGMA_BLOCK || blk == net.minecraft.world.level.block.Blocks.BLACKSTONE) {
            return "lava_pillar";
        }
        if (blk == net.minecraft.world.level.block.Blocks.PACKED_ICE || blk == net.minecraft.world.level.block.Blocks.BLUE_ICE || blk == net.minecraft.world.level.block.Blocks.ICE) {
            return "ice_spike";
        }
        if (blk == net.minecraft.world.level.block.Blocks.AMETHYST_BLOCK) {
            return "crystal_spike";
        }
        return "bone_spike";
    }

    // 投げる物の形 (骨 → 骨の欠片、潮 → 墨、熔岩 → 火の玉、氷 → 氷柱、そのほか → 岩)
    public static String tossKind(net.minecraft.world.level.block.state.BlockState b) {
        var blk = b.getBlock();
        if (blk == net.minecraft.world.level.block.Blocks.BONE_BLOCK) {
            return "bone_shard";
        }
        if (blk == net.minecraft.world.level.block.Blocks.PRISMARINE || blk == net.minecraft.world.level.block.Blocks.DARK_PRISMARINE) {
            return "pearl";
        }
        return fallKind(b);
    }

    // ---- 予告の見た目 (combat/AttackLook) から自動で出す (心臓・番人・領域の技など、look を付けた円の技すべて)
    //   落ちてくる技 (Travel.FALL)   → 始まりに空から落ちる形 (雷は打つ瞬間に雷の柱)
    //   弧を描く技 (Travel.ARC)      → 始まりに主から弧を描いて飛ぶ形
    //   柱の技 (Impact.COLUMN)      → 打つ瞬間に床から突き出る形
    //   雷の技 (Travel.BOLT)        → 打つ瞬間に雷の柱
    private static float sizeOf(jp.revati.skyabyss.combat.TelegraphShape shape) {
        double[] b = shape.bounds();
        double r = Math.max(b[2] - b[0], b[3] - b[1]) / 2;
        return (float) Math.max(0.8, Math.min(2.4, r / 2.0));
    }

    public static void lookStart(ServerLevel level, jp.revati.skyabyss.combat.AttackLook look, jp.revati.skyabyss.combat.TelegraphShape shape, double floor, int warn,
                                 @Nullable Entity owner) {
        if (look == null || look == jp.revati.skyabyss.combat.AttackLook.NONE) {
            return;
        }
        if (shape instanceof jp.revati.skyabyss.combat.TelegraphShape.Line l) {
            // 撃ち出す帯の技 (Travel.SHOTS): 帯の根元から先へ、属性の弾が飛ぶ
            if (look.travel == jp.revati.skyabyss.combat.AttackLook.Travel.SHOTS) {
                String kind = switch (look.element) {
                    case WATER -> "coral_spear";
                    case EMBER -> "fireball";
                    case STORM -> "crystal_spike";
                    default -> "bone_shard";
                };
                double y0 = owner != null ? owner.getY() + owner.getBbHeight() * 0.5 : floor + 2;
                Vec3 from = new Vec3(l.x(), y0, l.z());
                Vec3 to = new Vec3(l.x() + Math.cos(l.angle()) * l.length(), floor + 0.8, l.z() + Math.sin(l.angle()) * l.length());
                toss(level, kind, owner, from, to, warn, Math.min(warn, 10), 1f, 1.6f, 6);
            }
            return;
        }
        if (!(shape instanceof jp.revati.skyabyss.combat.TelegraphShape.Circle)) {
            return;
        }
        // 主そのものが跳んで落ちる技・自前の弾がある技は除く
        if (look == jp.revati.skyabyss.combat.AttackLook.WHALE_LEAP || look == jp.revati.skyabyss.combat.AttackLook.EMBER_PELLET) {
            return;
        }
        Vec3 c = new Vec3(shape.centerX(), floor, shape.centerZ());
        var el = look.element;
        if (look.travel == jp.revati.skyabyss.combat.AttackLook.Travel.FALL && el != jp.revati.skyabyss.combat.AttackLook.Element.STORM) {
            String kind = switch (el) {
                case WATER -> "pearl";
                case EMBER -> "fireball";
                default -> "rock";
            };
            // 範囲の模型 (client/combat/AreaFx) が出る技は、落ちた物を残さない (着いたら範囲の模型に入れ替わる)
            fall(level, kind, owner, c, warn, 14, 16f, sizeOf(shape), look.area() ? 1 : 14);
        } else if (look.travel == jp.revati.skyabyss.combat.AttackLook.Travel.ARC && owner != null && el != jp.revati.skyabyss.combat.AttackLook.Element.STORM) {
            String kind = switch (el) {
                case EMBER -> "ash_ball";
                case WATER -> "pearl";
                default -> "rock";
            };
            Vec3 from = owner.position().add(0, owner.getBbHeight() * 0.7, 0);
            toss(level, kind, owner, from, c, warn, Math.min(warn, 20), 8f, Math.min(1.6f, sizeOf(shape)), look.area() ? 1 : 10);
        }
    }

    public static void lookImpact(ServerLevel level, jp.revati.skyabyss.combat.AttackLook look, jp.revati.skyabyss.combat.TelegraphShape shape, double floor,
                                  @Nullable Entity owner) {
        if (look == null || look == jp.revati.skyabyss.combat.AttackLook.NONE) {
            return;
        }
        if (shape instanceof jp.revati.skyabyss.combat.TelegraphShape.Line l) {
            // 裂け目の技 (Impact.FISSURE) は帯に沿って棘が突き出る。光線の技 (Travel.BEAM) は帯に沿って属性の跡が残る (小さく、間をあけて)
            // 範囲の模型 (client/combat/AreaFx) が帯を埋める技は、間をあけた棘を出さない
            if (look.area()) {
                return;
            }
            boolean fissure = look.impact == jp.revati.skyabyss.combat.AttackLook.Impact.FISSURE;
            boolean beam = look.travel == jp.revati.skyabyss.combat.AttackLook.Travel.BEAM;
            if (!fissure && !beam) {
                return;
            }
            String kind = switch (look.element) {
                case WATER -> beam ? "water_spout" : "shell_spike";
                case STORM -> beam ? "lightning" : "crystal_spike";
                case EMBER -> "lava_pillar";
                default -> "bone_spike";
            };
            double step = fissure ? 2.6 : 4.5;
            float size = fissure ? 0.75f : (kind.equals("lightning") ? 0.7f : 0.5f);
            int n = 0;
            for (double d = 2.5; d < l.length() && n < 12; d += step, n++) {
                Vec3 at = new Vec3(l.x() + Math.cos(l.angle()) * d, floor, l.z() + Math.sin(l.angle()) * d);
                rise(level, kind, owner, at, (float) Math.toDegrees(l.angle()) + n * 53f, size * (0.85f + 0.3f * level.random.nextFloat()),
                        kind.equals("lightning") ? 5 : 14);
            }
            return;
        }
        if (!(shape instanceof jp.revati.skyabyss.combat.TelegraphShape.Circle)) {
            return;
        }
        Vec3 c = new Vec3(shape.centerX(), floor, shape.centerZ());
        var el = look.element;
        boolean storm = el == jp.revati.skyabyss.combat.AttackLook.Element.STORM;
        if (look.travel == jp.revati.skyabyss.combat.AttackLook.Travel.BOLT || (storm && look.travel == jp.revati.skyabyss.combat.AttackLook.Travel.FALL)) {
            rise(level, "lightning", owner, c, level.random.nextFloat() * 360f, Math.min(1.6f, sizeOf(shape)), look.area() ? 3 : 6);
        } else if (look.impact == jp.revati.skyabyss.combat.AttackLook.Impact.COLUMN && !look.area()) {
            String kind = switch (el) {
                case WATER -> "shell_spike";
                case STORM -> "crystal_spike";
                case EMBER -> "lava_pillar";
                default -> "bone_spike";
            };
            rise(level, kind, owner, c, level.random.nextFloat() * 360f, sizeOf(shape), 18);
        }
    }

    // 床から突き出る形を、delay tick 後に出す (予告の始まりに呼んで、打つ瞬間に合わせる)
    // 試作 d (技の見た目) の燃え尽きの間 (tick)。形の命はこの分だけ長く、d 以外の見た目ではこの分を描かない
    private static final Map<String, Integer> AFTERBURN = Map.ofEntries(Map.entry("ss_ember_orb", 22), Map.entry("ss_mu_cliff", 10), Map.entry("ss_mu_tail", 12), Map.entry("ss_mu_rend_fly", 10), Map.entry("ss_mu_comet_fall", 10), Map.entry("ss_mu_whirl", 12), Map.entry("ss_mu_surge", 10), Map.entry("ss_mu_meteor_fall", 10), Map.entry("ss_mu_meteor", 12), Map.entry("ss_mu_mine", 10), Map.entry("ss_mu_mine_burst", 10), Map.entry("ss_mu_cloud", 10), Map.entry("ss_mu_frozen", 12), Map.entry("ss_frost_tide", 36),
            Map.entry("ss_thunder_bolt", 14), Map.entry("ss_blink", 16), Map.entry("ss_stardust", 20), Map.entry("ss_titan_cleave", 26),
            Map.entry("ss_rock_call", 28), Map.entry("ss_whale_sweep", 24),
            Map.entry("ss_shield_rush", 22),
            Map.entry("ss_shield_bash", 16),
            Map.entry("ss_bone_swing", 24),
            Map.entry("ss_spin_cut", 22),
            Map.entry("ss_lunge", 20),
            Map.entry("ss_backstep", 20),
            Map.entry("ss_mist_veil", 24),
            Map.entry("ss_twin_fang", 18),
            Map.entry("ss_wind_rend_fly", 16),
            Map.entry("ss_cloud_pierce_fly", 18),
            Map.entry("ss_bone_trap", 22),
            Map.entry("ss_sky_rain", 24),
            Map.entry("ss_sky_rain_fall", 14),
            Map.entry("ss_snare_shot", 24),
            Map.entry("ss_snare_shot_fly", 10),
            Map.entry("ss_ward_song", 20),
            Map.entry("ss_ebb_tide", 16),
            Map.entry("ss_cycle_song", 20),
            Map.entry("ss_curse_mark", 20),
            Map.entry("ss_lamp_charm", 24),
            Map.entry("ss_temper", 22),
            Map.entry("ss_ember_hammer", 20),
            Map.entry("ss_ash_scatter", 24),
            Map.entry("ss_forge_stomp", 14),
            Map.entry("ss_spark_burst", 12),
            Map.entry("ss_deep_pull", 18),
            Map.entry("ss_deep_echo", 20),
            Map.entry("ss_deep_maw", 16),
            Map.entry("ss_echo_strike", 14),
            Map.entry("ss_grave_bell_fall", 16),
            Map.entry("ss_final_light", 14),
            Map.entry("ss_stardust_fall", 10),
            Map.entry("sk_hex_0", 8), Map.entry("sk_hex_1", 8), Map.entry("sk_hex_2", 8), Map.entry("sk_hex_3", 8), Map.entry("sk_hex_4", 8),
            Map.entry("sk_el_stone", 8), Map.entry("sk_el_wind", 8), Map.entry("sk_el_tide", 8), Map.entry("sk_el_ash", 8), Map.entry("sk_el_bone", 8), Map.entry("sk_ch_rune", 8), Map.entry("sk_ch_rewrite", 8), Map.entry("sk_ch_mutation", 8), Map.entry("sk_ch_secret", 8), Map.entry("sk_mastery_3", 8), Map.entry("sk_mastery_5", 8),
            Map.entry("my_sky_hand", 12), Map.entry("my_warden", 12), Map.entry("my_balance", 10), Map.entry("my_big_bell", 14), Map.entry("my_melt", 6), Map.entry("my_pull", 12), Map.entry("my_life_lamp", 8), Map.entry("my_gaze", 6), Map.entry("my_new_moon", 12), Map.entry("my_rewind", 12), Map.entry("my_moth", 10), Map.entry("my_chase_mark", 10), Map.entry("my_promise", 6), Map.entry("my_silence", 12), Map.entry("my_clap", 12),
            Map.entry("pa_quake", 10), Map.entry("pa_whirl", 10), Map.entry("pa_ebb", 10), Map.entry("pa_brand", 10), Map.entry("pa_brand_burst", 10), Map.entry("pa_curse", 10), Map.entry("lg_whale_rise", 10), Map.entry("lg_whale_wave", 10), Map.entry("lg_whale_fall", 10), Map.entry("lg_tide_rise", 10), Map.entry("lg_tide_wave", 10), Map.entry("lg_storm_rise", 10), Map.entry("lg_storm_wave", 10), Map.entry("lg_ember_rise", 10), Map.entry("lg_ember_wave", 10), Map.entry("lg_moon_rise", 10), Map.entry("lg_moon_wave", 10), Map.entry("lg_moon_fall", 10), Map.entry("lg_light_rise", 10), Map.entry("lg_light_wave", 10), Map.entry("gx_smash", 10), Map.entry("gx_cleaver", 10), Map.entry("gx_forge", 10), Map.entry("gx_temper", 10), Map.entry("gx_ash", 10), Map.entry("gx_thunder", 10), Map.entry("gx_fire", 10), Map.entry("gx_freeze", 10), Map.entry("gx_pierce", 0), Map.entry("gx_trap", 10), Map.entry("gx_shadow", 10), Map.entry("gx_lone", 10), Map.entry("gx_ward", 10), Map.entry("gx_tide", 10), Map.entry("gx_curse", 10),
            Map.entry("bone_spike", 8), Map.entry("tentacle", 8), Map.entry("crystal_spike", 8), Map.entry("lava_pillar", 8), Map.entry("ice_spike", 8), Map.entry("water_spout", 8), Map.entry("lightning", 8), Map.entry("shell_spike", 8), Map.entry("spore", 8), Map.entry("whirlwind", 8), Map.entry("light_pillar", 8));

    // 神器・粉の技・伝説・型の放ち・通常攻撃と印 (sk_) は呼ぶ側が燃え尽きを足さないので、床から出す所 (rise・riseLater) で命に足す (技 ss_ は SkillProps が足す)
    // 敵の攻撃の形のうち、試作 d で燃え尽きる形 (床から出る形)
    private static final java.util.Set<String> ENEMY_D = java.util.Set.of("bone_spike", "tentacle", "crystal_spike", "lava_pillar", "ice_spike", "water_spout", "lightning", "shell_spike", "spore", "whirlwind", "light_pillar");

    static int extraBurn(String kind) {
        kind = baseKind(kind);
        return kind.startsWith("my_") || kind.startsWith("pa_") || kind.startsWith("lg_") || kind.startsWith("gx_") || kind.startsWith("sk_") || ENEMY_D.contains(kind) ? afterburn(kind) : 0;
    }

    public static int afterburn(String kind) {
        return AFTERBURN.getOrDefault(baseKind(kind), 0);
    }

    public static void riseLater(ServerLevel level, String kind, @Nullable Entity owner, Vec3 at, float yaw, float size, int linger, int delay) {
        AttackProp p = make(level, kind, owner);
        if (p == null) {
            return;
        }
        p.setup(AttackProp.RISE, at, at, Math.max(0, delay), AttackProp.RISE_IN, delay + linger + extraBurn(kind), size, 0f, yaw);
        spawn(level, p);
    }

    // 深淵の属性 (層の主・淵の王): 0 骨 / 1 塩 / 2 雷 / 3 灰 / 4 影 の、突き出る形と落ちる形
    public static String abyssSpike(int el) {
        return switch (el) {
            case 1 -> "shell_spike";
            case 2 -> "lightning";
            case 3 -> "lava_pillar";
            case 4 -> "tentacle";
            default -> "bone_spike";
        };
    }

    public static String abyssFall(int el) {
        return switch (el) {
            case 1 -> "pearl";
            case 3 -> "fireball";
            case 4 -> "ink_blob";
            default -> "rock";
        };
    }

    // 床から突き出る (打つ瞬間に呼ぶ)。linger tick 留まって沈む
    public static void rise(ServerLevel level, String kind, @Nullable Entity owner, Vec3 at, float yaw, float size, int linger) {
        AttackProp p = make(level, kind, owner);
        if (p == null) {
            return;
        }
        p.setup(AttackProp.RISE, at, at, 0, AttackProp.RISE_IN, linger + extraBurn(kind), size, 0f, yaw);
        spawn(level, p);
    }

    // 空から落ちてくる (予告の始まりに呼ぶ)。warn tick 後に着く。落ちる長さは fallTicks (それまでは見えない)
    public static void fall(ServerLevel level, String kind, @Nullable Entity owner, Vec3 at, int warn, int fallTicks, float height, float size, int linger) {
        AttackProp p = make(level, kind, owner);
        if (p == null) {
            return;
        }
        int ft = Math.max(2, Math.min(warn, fallTicks));
        p.setup(AttackProp.FALL, at, at, warn - ft, ft, linger + afterburn(kind), size, height, level.random.nextFloat() * 360f);
        spawn(level, p);
    }

    // from から to へ弧を描いて飛ぶ (予告の始まりに呼ぶ)。warn tick 後に着く。飛ぶ長さは flight (それまでは見えない)
    public static void toss(ServerLevel level, String kind, @Nullable Entity owner, Vec3 from, Vec3 to, int warn, int flight, float arc, float size, int linger) {
        AttackProp p = make(level, kind, owner);
        if (p == null) {
            return;
        }
        int ft = Math.max(2, Math.min(warn, flight));
        Vec3 d = to.subtract(from);
        float yaw = (float) Math.toDegrees(Math.atan2(-d.x, d.z));
        // 敵の床から出る形を投げるとき (帯の撃ち出しの晶の棘) も燃え尽きの分を足す。足さないと d 以外の見た目で最後の分が欠ける
        p.setup(AttackProp.TOSS, from, to, warn - ft, ft, linger + (ENEMY_D.contains(kind) ? afterburn(kind) : 0), size, arc, yaw);
        spawn(level, p);
    }

    // まっすぐ飛ぶ (弧なし)。すぐ見え、flight tick で to に着いて消える。途中で当たったら呼んだ側が discard する (魔弾)
    @Nullable
    public static AttackProp fly(ServerLevel level, String kind, @Nullable Entity owner, Vec3 from, Vec3 to, int flight, float size) {
        AttackProp p = make(level, kind, owner);
        if (p == null) {
            return null;
        }
        Vec3 d = to.subtract(from);
        float yaw = (float) Math.toDegrees(Math.atan2(-d.x, d.z));
        p.setup(AttackProp.TOSS, from, to, 0, Math.max(1, flight), afterburn(kind), size, 0f, yaw);
        spawn(level, p);
        return p;
    }

    // 持ち主についていく (番の弓霊)。slot 体目 / count 体。life tick で消える。消すのは呼んだ側でもよい
    @Nullable
    public static AttackProp follow(ServerLevel level, String kind, Entity owner, int slot, int count, int life, float size) {
        AttackProp p = make(level, kind, owner);
        if (p == null) {
            return null;
        }
        p.setup(AttackProp.FOLLOW, new Vec3(owner.getId(), slot, count), owner.position(), 0, 1, life, size, 0f, owner.getYRot());
        spawn(level, p);
        return p;
    }

    // その場に突き出す (向きはばらばら)。粉の技・伝説の書き換え・型の放ちが使う
    public static void here(ServerLevel level, String kind, @Nullable Entity owner, Vec3 at, float size, int linger) {
        riseLater(level, kind, owner, at, level.random.nextFloat() * 360f, size, linger, 0);
    }
}
