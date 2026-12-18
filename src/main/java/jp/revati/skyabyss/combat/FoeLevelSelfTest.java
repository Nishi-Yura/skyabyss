package jp.revati.skyabyss.combat;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

import jp.revati.skyabyss.SelfTestRunner.Step;
import jp.revati.skyabyss.SkyAbyss;
import net.minecraft.core.BlockPos;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;

// 敵のレベル (combat/FoeLevel。docs/design/44 の 8 章) の自己テスト。SKYABYSS_SELFTEST_ONLY="foe level"。
//   ① 湧いた敵に Lv が付き、1 tick 後に個体差 (-2〜+2) が決まる。体力の倍率・攻撃の倍率・経験値の倍率が Lv の差どおり
//   ② 経験値の倍率の平均は 1 (章ごとの経験値の配りを変えない)
//   ③ 作りの数で試す (untune) と個体差が外れる。主の Lv (setFixed) は個体差なし
//   ④ 入る人のレベルで固くなる主の Lv (LevelScale.shownLevel): 下では想定の Lv、上では平均、倍率の上限で止まる
//   ⑤ 地上の土地の基準の Lv が、土地の目安の Lv の帯の中
//   ⑩ 本当の深淵の次元に湧かせた敵: 縦穴の上端は 32、心臓の間の底は 40 (±2 の個体差)
public final class FoeLevelSelfTest {
    private static final List<Mob> SPAWNED = new ArrayList<>();
    private static Mob leader;
    private static final List<Mob> ABYSS = new ArrayList<>();
    private static net.minecraft.server.level.ServerLevel abyss;
    private static final List<String> FAILS = new ArrayList<>();

    private FoeLevelSelfTest() {
    }

    public static List<Step> steps() {
        return List.of(Step.once("foe level", FoeLevelSelfTest::start), Step.once("foe level spread", 5, FoeLevelSelfTest::check));
    }

    private static void start(MinecraftServer server) {
        FAILS.clear();
        SPAWNED.clear();
        ServerLevel level = server.overworld();
        BlockPos at = level.getSharedSpawnPos().atY(300);
        FoeLevel.spreadInTests = true;
        EntityType<?> type = net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE.get(
                net.minecraft.resources.ResourceLocation.fromNamespaceAndPath(SkyAbyss.MODID, "drowned_sailor"));
        for (int i = 0; i < 40; i++) {
            if (type.create(level) instanceof Mob m) {
                m.moveTo(at.getX() + (i % 8) * 2, at.getY() + 2, at.getZ() + (i / 8) * 2, 0, 0);
                m.setNoAi(true);
                m.setNoGravity(true);
                level.addFreshEntity(m);
                SPAWNED.add(m);
                if (FoeLevel.level(m) <= 0) {
                    FAILS.add("a fresh drowned sailor has no level");
                }
            }
        }
        if (SPAWNED.isEmpty()) {
            FAILS.add("could not make drowned sailors");
        }
        // ⑧ 群れの頭: 基準 +3、個体差なし
        leader = null;
        if (type.create(level) instanceof Mob m) {
            m.moveTo(at.getX() - 4, at.getY() + 2, at.getZ() - 4, 0, 0);
            m.setNoAi(true);
            m.setNoGravity(true);
            level.addFreshEntity(m);
            jp.revati.skyabyss.world.continent.RegionSpawner.lead(m);
            leader = m;
        }
        // ⑩ 深淵の次元: 上端 (y 236) と心臓の間の底 (y -300) に一体ずつ。区画は止めておく
        ABYSS.clear();
        abyss = server.getLevel(net.minecraft.resources.ResourceKey.create(net.minecraft.core.registries.Registries.DIMENSION,
                net.minecraft.resources.ResourceLocation.fromNamespaceAndPath(SkyAbyss.MODID, "abyss")));
        if (abyss != null) {
            abyss.setChunkForced(0, 0, true);
            for (int y : new int[] {236, -300}) {
                if (type.create(abyss) instanceof Mob m) {
                    m.moveTo(8.5, y, 8.5, 0, 0);
                    m.setNoAi(true);
                    m.setNoGravity(true);
                    abyss.addFreshEntity(m);
                    ABYSS.add(m);
                }
            }
        }
        // ② 経験値の平均
        double sum = 0;
        double w = 0;
        for (int i = 0; i < FoeLevel.WEIGHTS.length; i++) {
            sum += FoeLevel.WEIGHTS[i] * (1 + FoeLevel.XP_PER_LEVEL * (i - FoeLevel.SPREAD));
            w += FoeLevel.WEIGHTS[i];
        }
        if (Math.abs(sum / w - 1) > 1e-9) {
            FAILS.add(String.format(Locale.ROOT, "xp multiplier averages %.4f, want 1", sum / w));
        }
        // ④ 主の Lv
        int design = 12;
        expect(LevelScale.shownLevel(design, 8) == design, "a boss met below its level shows its design level");
        expect(LevelScale.shownLevel(design, 18.2) == 18, "a boss met at Lv 18 shows Lv 18");
        int top = LevelScale.shownLevel(design, 60);
        expect(top > design && LevelScale.expectedDps(top) / LevelScale.expectedDps(design) <= LevelScale.MAX + 1e-9
                && (top == 60 || LevelScale.expectedDps(top + 1) / LevelScale.expectedDps(design) > LevelScale.MAX),
                "a boss met far above stops at the level where the factor reaches MAX (got " + top + ")");
        // ⑨ 主の戦いの始め (GroupBossRoom・DungeonFloor・層の主・月の試練・塔と同じ LevelScale.apply): Lv 24 の人なら Lv 24、Lv 8 なら想定の 12
        if (type.create(level) instanceof Mob boss) {
            boss.moveTo(at.getX() + 6, at.getY() + 2, at.getZ() - 6, 0, 0);
            boss.setNoAi(true);
            boss.setNoGravity(true);
            level.addFreshEntity(boss);
            net.neoforged.neoforge.common.util.FakePlayer fp = new net.neoforged.neoforge.common.util.FakePlayer(level,
                    new com.mojang.authlib.GameProfile(java.util.UUID.randomUUID(), "foe_level_a"));
            jp.revati.skyabyss.rpg.Growth.setLevel(fp, 24);
            LevelScale.apply(boss, 12, List.of(fp));
            int high = FoeLevel.level(boss);
            double hpHigh = boss.getMaxHealth();
            jp.revati.skyabyss.rpg.Growth.setLevel(fp, 8);
            LevelScale.apply(boss, 12, List.of(fp));
            int low = FoeLevel.level(boss);
            double hpLow = boss.getMaxHealth();
            expect(high == 24 && low == 12 && hpHigh > hpLow * 1.2 && FoeLevel.offset(boss) == 0,
                    "a boss fight started at Lv 24 shows Lv 24 and at Lv 8 shows Lv 12 (got " + high + " / " + low + ", hp " + hpHigh + " / " + hpLow + ")");
            boss.discard();
        }
        // ⑥ 深淵の基準 (上端 32・心臓の間の底 40・果てない深みの上限 48)
        expect(FoeLevel.abyssLevel(240) == 32 && FoeLevel.abyssLevel(-300) == 40 && FoeLevel.abyssLevel(-300 - 150 * 30) == 48,
                "abyss base levels 32 / 40 / 48 (got " + FoeLevel.abyssLevel(240) + " / " + FoeLevel.abyssLevel(-300) + " / " + FoeLevel.abyssLevel(-4800) + ")");
        // ⑦ 岩鯨の土地の上の体は 8、外れの札があれば 15
        jp.revati.skyabyss.world.continent.ContinentMap map = jp.revati.skyabyss.world.continent.ContinentMap.get();
        int[] whale = null;
        for (int x = -4000; x <= 4000 && whale == null; x += 50) {
            for (int z = -4000; z <= 4000; z += 50) {
                if (map.inside(x, z) && map.region(x, z) == jp.revati.skyabyss.world.continent.ContinentMap.WHALE) {
                    whale = new int[] {x, z};
                    break;
                }
            }
        }
        if (whale == null) {
            FAILS.add("found no whale land on the continent map");
        } else if (type.create(level) instanceof Mob wm) {
            wm.moveTo(whale[0] + 0.5, 100, whale[1] + 0.5, 0, 0);
            int near = FoeLevel.baseLevel(wm);
            wm.addTag(jp.revati.skyabyss.world.continent.FrontierBand.TAG);
            int far = FoeLevel.baseLevel(wm);
            expect(near == 8 && far == 15, "whale land base 8 and far base 15 (got " + near + " / " + far + ")");
            wm.discard();
        }
        // ⑤ 土地の基準
        int[][] bands = {{1, 4}, {1, 3}, {4, 12}, {12, 18}, {18, 24}, {24, 30}};
        for (int r = 0; r < bands.length; r++) {
            int lv = FoeLevel.landLevel(r);
            expect(lv >= bands[r][0] && lv <= bands[r][1], "land " + r + " base level " + lv + " is inside " + bands[r][0] + "-" + bands[r][1]);
        }
    }

    private static void check(MinecraftServer server) {
        try {
            int[] seen = new int[2 * FoeLevel.SPREAD + 1];
            for (Mob m : SPAWNED) {
                int d = FoeLevel.offset(m);
                if (d < -FoeLevel.SPREAD || d > FoeLevel.SPREAD) {
                    FAILS.add("offset " + d + " is out of range");
                    continue;
                }
                seen[d + FoeLevel.SPREAD]++;
                int base = FoeLevel.level(m) - d;
                double k = FoeLevel.healthFactor(base, d);
                double hp = m.getAttributeValue(net.minecraft.world.entity.ai.attributes.Attributes.MAX_HEALTH);
                double without = hp / k;
                var inst = m.getAttribute(net.minecraft.world.entity.ai.attributes.Attributes.MAX_HEALTH);
                boolean has = inst.hasModifier(FoeLevel.HEALTH_ID);
                if (d != 0 && !has) {
                    FAILS.add("Lv " + d + " foe has no health modifier");
                }
                if (m.getHealth() < m.getMaxHealth() - 0.01f) {
                    FAILS.add("a fresh foe with offset " + d + " is not at full health (" + m.getHealth() + "/" + m.getMaxHealth() + ")");
                }
                double atk = FoeLevel.attack(m);
                double want = d == 0 ? 1 : Math.pow(k, FoeLevel.ATTACK_POW);
                if (Math.abs(atk - want) > 1e-6) {
                    FAILS.add(String.format(Locale.ROOT, "offset %d attack %.4f, want %.4f", d, atk, want));
                }
                if (Math.abs(FoeLevel.xp(m) - (1 + FoeLevel.XP_PER_LEVEL * d)) > 1e-9) {
                    FAILS.add("offset " + d + " xp multiplier " + FoeLevel.xp(m));
                }
                if (d > 0 && !(k > 1) || d < 0 && !(k < 1)) {
                    FAILS.add("offset " + d + " health factor " + k + " goes the wrong way");
                }
                if (without <= 0) {
                    FAILS.add("bad health " + hp);
                }
            }
            int kinds = 0;
            for (int n : seen) {
                kinds += n > 0 ? 1 : 0;
            }
            if (kinds < 3) {
                FAILS.add("40 foes rolled only " + kinds + " different levels");
            }
            // ③ untune と主
            if (!SPAWNED.isEmpty()) {
                Mob m = null;
                for (Mob x : SPAWNED) {
                    if (FoeLevel.offset(x) != 0) {
                        m = x;
                        break;
                    }
                }
                if (m != null) {
                    int lv = FoeLevel.level(m);
                    int d = FoeLevel.offset(m);
                    MobTuning.untune(m);
                    expect(FoeLevel.offset(m) == 0 && FoeLevel.level(m) == lv - d && FoeLevel.attack(m) == 1
                            && !m.getAttribute(net.minecraft.world.entity.ai.attributes.Attributes.MAX_HEALTH).hasModifier(FoeLevel.HEALTH_ID),
                            "untune takes the level spread off");
                }
                // 個体差の付いた体に主の Lv を書いても、その Lv のまま (個体差は外れる)
                LivingEntity b = null;
                for (Mob x : SPAWNED) {
                    if (x != m && FoeLevel.offset(x) != 0) {
                        b = x;
                        break;
                    }
                }
                if (b == null) {
                    FAILS.add("no second foe with a level spread to fix");
                } else {
                    FoeLevel.setFixed(b, 31);
                    expect(FoeLevel.level(b) == 31 && FoeLevel.offset(b) == 0 && FoeLevel.attack(b) == 1
                            && !b.getAttribute(net.minecraft.world.entity.ai.attributes.Attributes.MAX_HEALTH).hasModifier(FoeLevel.HEALTH_ID),
                            "a fixed boss level on a spread foe is exactly that level with no spread (got Lv " + FoeLevel.level(b) + ")");
                }
            }
            if (ABYSS.size() != 2) {
                FAILS.add("could not make foes in the abyss dimension");
            } else {
                int[] want = {32, 40};
                for (int i = 0; i < 2; i++) {
                    Mob a = ABYSS.get(i);
                    int lv = FoeLevel.level(a);
                    expect(FoeLevel.baseLevel(a) == want[i] && Math.abs(lv - want[i]) <= 2 && lv - FoeLevel.offset(a) == want[i],
                            "a foe in the abyss at y " + (int) a.getY() + " has base " + want[i] + " (got base " + FoeLevel.baseLevel(a) + ", Lv " + lv + ")");
                }
                SkyAbyss.LOGGER.info("SELFTEST foe level abyss: top Lv {} (base {}), heart floor Lv {} (base {})", FoeLevel.level(ABYSS.get(0)),
                        FoeLevel.baseLevel(ABYSS.get(0)), FoeLevel.level(ABYSS.get(1)), FoeLevel.baseLevel(ABYSS.get(1)));
            }
            if (leader == null) {
                FAILS.add("could not make a pack leader");
            } else {
                int base = FoeLevel.baseLevel(leader);
                expect(FoeLevel.level(leader) == base + FoeLevel.LEAD_PLUS && FoeLevel.offset(leader) == 0,
                        "a pack leader shows base +" + FoeLevel.LEAD_PLUS + " with no spread (got Lv " + FoeLevel.level(leader) + ", base " + base + ")");
                leader.discard();
            }
            SkyAbyss.LOGGER.info(String.format(Locale.ROOT, "SELFTEST foe level spread -2..+2: %d %d %d %d %d (of %d); hp at base 15: %.3f %.3f 1 %.3f %.3f",
                    seen[0], seen[1], seen[2], seen[3], seen[4], SPAWNED.size(), FoeLevel.healthFactor(15, -2), FoeLevel.healthFactor(15, -1),
                    FoeLevel.healthFactor(15, 1), FoeLevel.healthFactor(15, 2)));
        } finally {
            FoeLevel.spreadInTests = false;
            SPAWNED.forEach(Mob::discard);
            SPAWNED.clear();
            ABYSS.forEach(Mob::discard);
            ABYSS.clear();
            if (abyss != null) {
                abyss.setChunkForced(0, 0, false);
            }
        }
        FAILS.forEach(m -> SkyAbyss.LOGGER.error("SELFTEST foe level FAILED: {}", m));
        if (FAILS.isEmpty()) {
            SkyAbyss.LOGGER.info("SELFTEST foe level PASSED (levels on spawn, pack leader base +3, abyss 32/40 in the real dimension, spread -2..+2 with health/attack/xp by the level gap, xp mean 1, untune and boss levels, land bases)");
        }
    }

    private static void expect(boolean ok, String what) {
        if (!ok) {
            FAILS.add(what);
        }
    }
}
