package jp.revati.skyabyss.combat;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

import jp.revati.skyabyss.SkyAbyss;
import jp.revati.skyabyss.util.PlayerMaps;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

// 勢い (docs/design/47 の 1.2)。うまく戦うほど与える傷が増え、殴られると落ちる。
//   人ごとに 0〜MAX。STEP ごとに一段 (0〜5 段)。与える傷 × (1 + PER_STAGE × 段)
//   上がる: 見切り・弾き・致命が大きく (Dodge・Guard・Deathblow が呼ぶ)。重い一撃 (連撃の締め・強攻撃)・満ちた矢・技 (一回の技で一度) は少し (保つ分)
//   下がる: いつも 1 秒に DECAY ずつ。敵から傷を受けると半分。倒れる・まわり OUT_RANGE に敵がいない状態が OUT_TICKS で 0。
//   殴るだけでは減りに追いつかない (見切り・弾きを続けた人だけが高い段にいる。BreakModel.MOMENTUM_MEAN の想定)
//   PvP には効かない (人から人への傷は増やさない)
@EventBusSubscriber(modid = SkyAbyss.MODID)
public final class Momentum {
    public static final int MAX = 100;
    public static final int STEP = 20;
    public static final double PER_STAGE = 0.2;
    public static final int PERFECT_DODGE = 25;
    public static final int PARRY = 30;
    public static final int DEATHBLOW = 20;
    public static final int HEAVY = 2;
    public static final int ARROW = 2;
    public static final int SKILL = 2;
    public static final int BACK = 2;
    public static final int DECAY = 3;
    public static final double OUT_RANGE = 32;
    public static final int OUT_TICKS = 200;

    // サーバー -> クライアント: 今の勢い (0〜MAX)。dropped = 殴られて落ちた
    public record Payload(int value, boolean dropped) implements CustomPacketPayload {
        public static final Type<Payload> TYPE = new Type<>(ResourceLocation.fromNamespaceAndPath(SkyAbyss.MODID, "momentum"));
        public static final StreamCodec<RegistryFriendlyByteBuf, Payload> STREAM_CODEC = StreamCodec.composite(
                ByteBufCodecs.VAR_INT, Payload::value, ByteBufCodecs.BOOL, Payload::dropped, Payload::new);

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    static final class State {
        double value;
        long lastGain;
        long lastFoe;
        long lastSkillTick = -1;
        int sent = -1;
        boolean dropped;
    }

    private static final Map<UUID, State> STATES = PlayerMaps.track(new HashMap<>());

    private Momentum() {
    }

    public static int value(Player p) {
        State s = STATES.get(p.getUUID());
        return s == null ? 0 : (int) s.value;
    }

    public static int stage(Player p) {
        return Math.min(MAX / STEP, value(p) / STEP);
    }

    // 与える傷の掛け目
    public static double multiplier(Player p) {
        return 1 + PER_STAGE * stage(p);
    }

    public static void add(Player p, int amount) {
        if (!(p instanceof ServerPlayer sp) || amount <= 0) {
            return;
        }
        State s = STATES.computeIfAbsent(sp.getUUID(), k -> new State());
        long now = sp.level().getGameTime();
        int before = (int) s.value / STEP;
        s.value = Math.min(MAX, s.value + amount);
        s.lastGain = now;
        s.lastFoe = now;
        if ((int) s.value / STEP > before && sp.level() instanceof net.minecraft.server.level.ServerLevel level) {
            float pitch = 0.8f + 0.12f * ((int) s.value / STEP);
            level.playSound(null, sp.getX(), sp.getY(), sp.getZ(), jp.revati.skyabyss.registry.SeSounds.AMETHYST_CLUSTER_BREAK.get(), SoundSource.PLAYERS, 0.5f, pitch);
        }
        sync(sp, s);
    }

    public static void reset(Player p) {
        State s = STATES.get(p.getUUID());
        if (s != null && p instanceof ServerPlayer sp) {
            s.value = 0;
            sync(sp, s);
        }
    }

    // 技が敵に当たった (一回の技で一度。rpg/skill/SkillActions.hit)
    public static void onSkillHit(ServerPlayer p) {
        State s = STATES.computeIfAbsent(p.getUUID(), k -> new State());
        long now = p.level().getGameTime();
        if (s.lastSkillTick == now) {
            return;
        }
        s.lastSkillTick = now;
        add(p, SKILL);
    }

    static boolean foe(Entity e) {
        return e instanceof Enemy || e instanceof net.minecraft.world.entity.Mob m && m.getTarget() instanceof Player;
    }

    // 人の傷を増やす (人から人へは増やさない)
    @SubscribeEvent(priority = EventPriority.LOW)
    static void onIncoming(LivingIncomingDamageEvent event) {
        if (event.getEntity() instanceof Player || event.getEntity().level().isClientSide() || !(event.getSource().getEntity() instanceof ServerPlayer p)
                || p instanceof net.neoforged.neoforge.common.util.FakePlayer) {
            return;
        }
        int st = stage(p);
        if (st > 0) {
            event.setAmount((float) (event.getAmount() * (1 + PER_STAGE * st)));
        }
    }

    // 当てて上がる (重い一撃・満ちた矢・背中)・殴られて落ちる
    @SubscribeEvent
    static void onDamaged(LivingDamageEvent.Post event) {
        LivingEntity hurt = event.getEntity();
        if (hurt.level().isClientSide() || event.getNewDamage() <= 0) {
            return;
        }
        if (hurt instanceof ServerPlayer victim) {
            Entity from = event.getSource().getEntity();
            if (from instanceof LivingEntity && !(from instanceof Player)) {
                onHurt(victim);
            }
            return;
        }
        if (!(event.getSource().getEntity() instanceof ServerPlayer p) || !foe(hurt)) {
            return;
        }
        Entity direct = event.getSource().getDirectEntity();
        boolean heavyMelee = MeleeHits.fullHit(p) && direct == p;
        if (heavyMelee) {
            add(p, HEAVY + (BossOpenings.planted(hurt) && BreakGauge.behind(hurt, p) ? BACK : 0));
        } else if (direct instanceof net.minecraft.world.entity.projectile.AbstractArrow a && a.isCritArrow()) {
            add(p, ARROW);
        } else {
            State s = STATES.get(p.getUUID());
            if (s != null) {
                s.lastFoe = p.level().getGameTime();
            }
        }
    }

    // 敵から傷を受けた: 半分に落ちる
    static void onHurt(ServerPlayer victim) {
        State s = STATES.get(victim.getUUID());
        if (s != null && s.value > 0) {
            s.value = Math.floor(s.value / 2);
            s.dropped = true;
            sync(victim, s);
        }
    }

    @SubscribeEvent
    static void onDeath(LivingDeathEvent event) {
        if (event.getEntity() instanceof ServerPlayer p) {
            reset(p);
        }
    }

    @SubscribeEvent
    static void onTick(ServerTickEvent.Post event) {
        if (STATES.isEmpty() || event.getServer().getTickCount() % 10 != 0) {
            return;
        }
        for (ServerPlayer p : event.getServer().getPlayerList().getPlayers()) {
            State s = STATES.get(p.getUUID());
            if (s == null || s.value <= 0) {
                continue;
            }
            long now = p.level().getGameTime();
            if (event.getServer().getTickCount() % 40 == 0 && !p.level().getEntitiesOfClass(LivingEntity.class, p.getBoundingBox().inflate(OUT_RANGE), e -> e != p && e.isAlive() && foe(e)).isEmpty()) {
                s.lastFoe = now;
            }
            if (now - s.lastFoe > OUT_TICKS) {
                s.value = 0;
            } else {
                s.value = Math.max(0, s.value - DECAY / 2.0);
            }
            sync(p, s);
        }
    }

    static void sync(ServerPlayer p, State s) {
        int v = (int) s.value;
        if (v == s.sent && !s.dropped) {
            return;
        }
        s.sent = v;
        boolean dropped = s.dropped;
        s.dropped = false;
        if (p.connection != null && !(p instanceof net.neoforged.neoforge.common.util.FakePlayer)) {
            net.neoforged.neoforge.network.PacketDistributor.sendToPlayer(p, new Payload(v, dropped));
        }
    }

    // 自己テスト用
    static void forget(Player p) {
        STATES.remove(p.getUUID());
    }
}
