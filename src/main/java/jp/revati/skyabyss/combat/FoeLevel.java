package jp.revati.skyabyss.combat;

import jp.revati.skyabyss.SkyAbyss;
import jp.revati.skyabyss.world.continent.ContinentMap;
import jp.revati.skyabyss.world.continent.FrontierBand;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import net.neoforged.neoforge.network.PacketDistributor;

// 敵のレベル (docs/design/44 の 8 章)。どの敵にも Lv を一つ付け、頭の上の帯とボスバーに出す。
//   基準の Lv: 地上の土地は目安の Lv の真ん中 (外れの帯は土地の上限 +3)、深淵は深さ (32〜48)、ほかは種の表の推奨 Lv (GrowthRewards.MOD_ENEMIES)。
//   個体差: ふつうの mod の敵 (大物・ボスの帯の持ち主でない) は湧いたとき基準から -2〜+2 (重み 1:2:4:2:1) ずらす。
//   1 レベルの差は、人の見込みの傷の比 (LevelScale.expectedDps) で測る: 体力はその比、攻撃はその 0.6 乗 (外れの帯・入る人のレベルと同じ物差し)。
//   経験値は 1 レベルにつき ±10% (平均は 1 倍なので、章ごとの経験値の配りは変わらない)。
//   主: 個体差なし。入る人のレベルで固くなる主 (LevelScale) は、そのとき見込める Lv を出す。
//   数は湧いた所で決まり、作りの数 (種・土地の強さ・外れ・深さ) はそのまま。Lv の差の分だけを上に掛ける
@EventBusSubscriber(modid = SkyAbyss.MODID)
public final class FoeLevel {
    public static final String KEY = "skyabyss_foe_level";
    // 基準からのずれ (個体差。主は 0)
    static final String OFFSET = "skyabyss_foe_level_offset";
    // 個体差を決め終えたか (主の Lv を書いたもの・湧いて 1 tick 待って決めたもの)
    static final String DONE = "skyabyss_foe_level_done";
    static final String ATTACK = "skyabyss_foe_level_attack";
    public static final ResourceLocation HEALTH_ID = ResourceLocation.fromNamespaceAndPath(SkyAbyss.MODID, "foe_level_health");
    public static final int SPREAD = 2;
    static final int[] WEIGHTS = {1, 2, 4, 2, 1};
    public static final double XP_PER_LEVEL = 0.10;
    // 群れの頭 (RegionSpawner.lead。体力 ×1.5) は基準 +3 で見せる (個体差なし)
    public static final int LEAD_PLUS = 3;
    static final double ATTACK_POW = 0.6;
    // 自己テストの中は個体差を付けない (数を確かめる試しが揺れないように)。個体差の試しだけが立てる
    public static boolean spreadInTests;

    private FoeLevel() {
    }

    // 敵の Lv (付いていなければ 0)
    public static int level(LivingEntity e) {
        return e.getPersistentData().getInt(KEY);
    }

    public static int offset(LivingEntity e) {
        return e.getPersistentData().getInt(OFFSET);
    }

    // 地上の土地の基準の Lv (目安の Lv の真ん中。docs/design/44 の 1 章)。外れの帯は FrontierBand.landLevel (上限) + LEVEL_PLUS
    public static int landLevel(int region) {
        return switch (region) {
            case ContinentMap.OUTSKIRTS -> 2;
            case ContinentMap.MEADOW -> 3;
            case ContinentMap.WHALE -> 8;
            case ContinentMap.TIDE -> 15;
            case ContinentMap.STORM -> 21;
            case ContinentMap.EMBER -> 27;
            default -> 3;
        };
    }

    // 深淵の基準の Lv: 縦穴の上端 32 から心臓の間の底 40 まで深さで直線に、その下 (果てない深み) は 150 ごとに +1 (上限 48)
    public static int abyssLevel(double y) {
        int lv = 32 + (int) Math.round(8 * jp.revati.skyabyss.abyss.mobs.AbyssScaling.depth(y));
        double below = jp.revati.skyabyss.abyss.mobs.AbyssScaling.HEART_Y - y;
        if (below > 0) {
            lv += Math.min(jp.revati.skyabyss.abyss.mobs.AbyssScaling.DEEP_CAP, (int) (below / jp.revati.skyabyss.abyss.mobs.AbyssScaling.DEEP_STEP));
        }
        return lv;
    }

    // 群れの頭にする (RegionSpawner.lead から。Lv を決め終えた体でも頭の Lv に書き直す)
    public static void lead(LivingEntity e) {
        if (e.getPersistentData().getBoolean(DONE)) {
            int base = baseLevel(e);
            if (base > 0) {
                setFixed(e, base + LEAD_PLUS);
            }
        }
    }

    // 湧いた所と種から決まる基準の Lv (分からなければ 0)
    public static int baseLevel(LivingEntity e) {
        Level lvl = e.level();
        if (lvl.dimension() == Level.OVERWORLD && e.getY() >= 0 && e.getY() <= 250) {
            ContinentMap map = ContinentMap.get();
            int x = e.getBlockX();
            int z = e.getBlockZ();
            if (map.inside(x, z)) {
                int region = map.region(x, z);
                if (FrontierBand.titanLand(region) && e.getTags().contains(FrontierBand.TAG)) {
                    return FrontierBand.landLevel(region) + FrontierBand.LEVEL_PLUS;
                }
                return landLevel(region);
            }
        }
        if (lvl.dimension() == jp.revati.skyabyss.story.ch5.AbyssWorld.LEVEL) {
            return abyssLevel(e.getY());
        }
        String id = BuiltInRegistries.ENTITY_TYPE.getKey(e.getType()).toString();
        jp.revati.skyabyss.rpg.GrowthRewards.Source s = jp.revati.skyabyss.rpg.GrowthRewards.MOD_ENEMIES.get(id);
        if (s != null) {
            return Math.max(1, s.contentLevel());
        }
        return lvl.dimension() == Level.OVERWORLD ? 3 : 0;
    }

    // Lv の差 d の体力の倍率 (基準 base の人と base + d の人の見込みの傷の比)
    public static double healthFactor(int base, int d) {
        if (d == 0) {
            return 1;
        }
        return LevelScale.expectedDps(Math.max(1, base + d)) / LevelScale.expectedDps(Math.max(1, base));
    }

    // 攻撃の倍率 (MobTuning.attackFactor が掛ける)
    public static double attack(LivingEntity e) {
        double k = e.getPersistentData().getDouble(ATTACK);
        return k > 0 ? k : 1;
    }

    // 経験値の倍率 (GrowthRewards が掛ける。主は 1)
    public static double xp(LivingEntity e) {
        return Math.max(0.5, 1 + XP_PER_LEVEL * offset(e));
    }

    // 決まった Lv を書く (主。個体差なし)。変わったら見ている人へ送り直す
    public static void setFixed(LivingEntity e, int level) {
        var data = e.getPersistentData();
        boolean changed = data.getInt(KEY) != level;
        // 個体差を先に外してから書く (外すと Lv からずれの分を引くので)
        clearSpread(e);
        data.putInt(KEY, level);
        data.putBoolean(DONE, true);
        if (changed) {
            sync(e);
        }
    }

    // 個体差を外す (自己テストで作りの数を確かめるとき: MobTuning.untune)
    public static void clearSpread(LivingEntity e) {
        var data = e.getPersistentData();
        int d = data.getInt(OFFSET);
        data.remove(OFFSET);
        data.remove(ATTACK);
        AttributeInstance hp = e.getAttribute(Attributes.MAX_HEALTH);
        if (hp != null && hp.hasModifier(HEALTH_ID)) {
            boolean full = e.getHealth() >= e.getMaxHealth() - 0.01f;
            hp.removeModifier(HEALTH_ID);
            if (full || e.getHealth() > e.getMaxHealth()) {
                e.setHealth(e.getMaxHealth());
            }
        }
        if (d != 0 && data.contains(KEY)) {
            data.putInt(KEY, data.getInt(KEY) - d);
            sync(e);
        }
    }

    // 個体差を付ける (d = 基準からのずれ)。自己テストからも呼ぶ
    public static void spread(LivingEntity e, int d) {
        var data = e.getPersistentData();
        int base = data.contains(KEY) ? data.getInt(KEY) - data.getInt(OFFSET) : baseLevel(e);
        if (base <= 0) {
            return;
        }
        d = Math.max(-SPREAD, Math.min(SPREAD, d));
        if (base + d < 1) {
            d = 1 - base;
        }
        double k = healthFactor(base, d);
        data.putInt(KEY, base + d);
        data.putInt(OFFSET, d);
        data.putBoolean(DONE, true);
        if (d == 0) {
            data.remove(ATTACK);
        } else {
            data.putDouble(ATTACK, Math.pow(k, ATTACK_POW));
        }
        AttributeInstance hp = e.getAttribute(Attributes.MAX_HEALTH);
        if (hp != null) {
            boolean full = e.getHealth() >= e.getMaxHealth() - 0.01f;
            if (Math.abs(k - 1) < 1e-6) {
                hp.removeModifier(HEALTH_ID);
            } else {
                // 保存する倍率 (読み直したとき体力が上限で削られないように)
                hp.removeModifier(HEALTH_ID);
                hp.addPermanentModifier(new AttributeModifier(HEALTH_ID, k - 1, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL));
            }
            if (full || e.getHealth() > e.getMaxHealth()) {
                e.setHealth(e.getMaxHealth());
            }
        }
        sync(e);
    }

    // 重み 1:2:4:2:1 で -2〜+2
    static int roll(net.minecraft.util.RandomSource r) {
        int sum = 0;
        for (int w : WEIGHTS) {
            sum += w;
        }
        int t = r.nextInt(sum);
        for (int i = 0; i < WEIGHTS.length; i++) {
            t -= WEIGHTS[i];
            if (t < 0) {
                return i - SPREAD;
            }
        }
        return 0;
    }

    // 個体差を付ける敵か: mod の敵で、大物・ボスの帯の持ち主でなく、作りの数で試すもの (untune) でない
    static boolean spreads(LivingEntity e) {
        return MobTuning.applies(e) && !e.getTags().contains(MobTuning.UNTUNED)
                && (spreadInTests || !jp.revati.skyabyss.SelfTestRunner.enabled());
    }

    // ---------------------------------------------------------------- 送る
    public record Payload(int entityId, int level) implements CustomPacketPayload {
        public static final Type<Payload> TYPE = new Type<>(ResourceLocation.fromNamespaceAndPath(SkyAbyss.MODID, "foe_level"));
        public static final StreamCodec<RegistryFriendlyByteBuf, Payload> STREAM_CODEC = StreamCodec.composite(
                ByteBufCodecs.VAR_INT, Payload::entityId, ByteBufCodecs.VAR_INT, Payload::level, Payload::new);

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    static void sync(LivingEntity e) {
        if (e.level() instanceof ServerLevel) {
            PacketDistributor.sendToPlayersTrackingEntity(e, new Payload(e.getId(), level(e)));
        }
    }

    // ---------------------------------------------------------------- 決める時機
    // 湧いた tick にはまだ体力を決めていない主がある (MobTuning と同じ) ので、個体差は 1 tick 待ってから決める。基準の Lv はすぐ書く
    private static final java.util.List<LivingEntity> PENDING = new java.util.ArrayList<>();

    @SubscribeEvent(priority = EventPriority.LOW)
    static void onJoin(EntityJoinLevelEvent event) {
        if (event.getLevel().isClientSide() || !(event.getEntity() instanceof LivingEntity e) || !(e instanceof Enemy) || e instanceof Player) {
            return;
        }
        var data = e.getPersistentData();
        if (data.getBoolean(DONE)) {
            // 読み直した体 (体力の倍率は属性といっしょに保存されている)
            return;
        }
        if (data.contains(KEY)) {
            // Lv を書いて出した体 (summon の NeoForgeData。撮影・試し): その Lv のまま、個体差なし
            data.putBoolean(DONE, true);
            return;
        }
        int base = baseLevel(e);
        if (base > 0) {
            data.putInt(KEY, base);
            PENDING.add(e);
        }
    }

    @SubscribeEvent
    static void onTick(ServerTickEvent.Post event) {
        if (PENDING.isEmpty()) {
            return;
        }
        for (LivingEntity e : java.util.List.copyOf(PENDING)) {
            var data = e.getPersistentData();
            if (!e.isAlive() || data.getBoolean(DONE)) {
                continue;
            }
            // 外れの帯の札は同じ tick に付くので、基準はここで読み直す
            int base = baseLevel(e);
            if (base > 0 && base != data.getInt(KEY)) {
                data.putInt(KEY, base);
            }
            if (e.getTags().contains(jp.revati.skyabyss.world.continent.RegionSpawner.PACK_LEAD_TAG)) {
                setFixed(e, base + LEAD_PLUS);
            } else if (spreads(e)) {
                spread(e, roll(e.getRandom()));
            } else {
                data.putBoolean(DONE, true);
                sync(e);
            }
        }
        PENDING.clear();
    }

    @SubscribeEvent
    static void onStartTracking(PlayerEvent.StartTracking event) {
        if (event.getTarget() instanceof LivingEntity e && event.getEntity() instanceof ServerPlayer p) {
            int lv = level(e);
            if (lv > 0) {
                PacketDistributor.sendToPlayer(p, new Payload(e.getId(), lv));
            }
        }
    }
}
