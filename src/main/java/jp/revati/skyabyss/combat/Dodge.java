package jp.revati.skyabyss.combat;

import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

import jp.revati.skyabyss.SkyAbyss;
import jp.revati.skyabyss.util.PlayerMaps;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;

// 回避と見切り (docs/design/47 の 1.1)。
//   回避のキー (client/combat/MoveKeysClient) で、クライアントが動かしている向きへ跳び (動きはクライアントが持つ)、サーバーへ Request を送る。
//   サーバーは条件 (地に足・まわり NEAR に敵・回数・乗り物/泳ぎ/倒れていない) を見て、通れば IFRAMES tick のあいだ敵の傷を受けない。
//   回数は CHARGES まで溜まり、一つ RECHARGE tick で戻る (クライアントも同じに数えて帯の横に点で出す)。
//   見切り: 無敵の間に敵の傷を一つ受け流した。勢い +Momentum.PERFECT_DODGE、主なら崩しゲージに大きさの FILL (弓・杖・鈴杖の職は FILL_RANGED)。
//   同じ回避で同じ相手からは一度だけ。環境の傷 (落下・溶岩・奈落・窒息など、相手の体のない傷) は受ける
@EventBusSubscriber(modid = SkyAbyss.MODID)
public final class Dodge {
    public static final int IFRAMES = 6;
    public static final int CHARGES = 2;
    public static final int RECHARGE = 24;
    public static final double NEAR = 16;
    public static final double FILL = 0.12;
    public static final double FILL_RANGED = 0.20;
    // クライアントが跳ぶ速さと長さ (MoveKeysClient が使う。約 3.5 ブロック)
    public static final double SPEED = 0.7;
    public static final int PUSH_TICKS = 5;

    // クライアント -> サーバー: 回避した (中身なし)
    public record Request() implements CustomPacketPayload {
        public static final Type<Request> TYPE = new Type<>(ResourceLocation.fromNamespaceAndPath(SkyAbyss.MODID, "dodge"));
        public static final StreamCodec<RegistryFriendlyByteBuf, Request> STREAM_CODEC = StreamCodec.unit(new Request());

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    static final class State {
        // 次の回数が戻る tick (CHARGES 個)
        final long[] ready = new long[CHARGES];
        long until;
        final Set<Integer> seen = new HashSet<>();
    }

    private static final Map<UUID, State> STATES = PlayerMaps.track(new HashMap<>());

    private Dodge() {
    }

    // 回避できる場所か (クライアントも同じ見方をする)
    public static boolean allowedHere(Player p) {
        if (!p.onGround() || p.isPassenger() || p.isInWater() || p.isFallFlying() || p.isSpectator() || p.isSleeping()) {
            return false;
        }
        return !p.level().getEntitiesOfClass(LivingEntity.class, p.getBoundingBox().inflate(NEAR), e -> e != p && e.isAlive() && Momentum.foe(e)).isEmpty();
    }

    public static void request(ServerPlayer p) {
        if (!allowedHere(p) || jp.revati.skyabyss.party.Downed.isDowned(p)) {
            return;
        }
        State s = STATES.computeIfAbsent(p.getUUID(), k -> new State());
        long now = p.level().getGameTime();
        int slot = -1;
        for (int i = 0; i < CHARGES; i++) {
            if (s.ready[i] <= now) {
                slot = i;
                break;
            }
        }
        if (slot < 0) {
            return;
        }
        // 使った回数は、ほかの回数が戻るのを待ってから数え始める (一つずつ戻る)
        long latest = now;
        for (long r : s.ready) {
            latest = Math.max(latest, r);
        }
        s.ready[slot] = latest + RECHARGE;
        s.until = now + IFRAMES;
        s.seen.clear();
        Guard.release(p);
        if (p.level() instanceof ServerLevel level) {
            level.playSound(null, p.getX(), p.getY(), p.getZ(), jp.revati.skyabyss.registry.SeSounds.PLAYER_ATTACK_SWEEP.get(), SoundSource.PLAYERS, 0.45f, 1.5f);
        }
    }

    public static boolean active(Player p) {
        State s = STATES.get(p.getUUID());
        return s != null && p.level().getGameTime() < s.until;
    }

    // 傷を受ける前に: 回避の無敵の間なら受け流す (見切り)
    @SubscribeEvent(priority = EventPriority.HIGHEST)
    static void onIncoming(LivingIncomingDamageEvent event) {
        if (event.getEntity() instanceof ServerPlayer p && absorbs(p, event.getSource())) {
            event.setCanceled(true);
        }
    }

    // この傷を回避で受け流すか (受け流したら見切りも数える)
    static boolean absorbs(ServerPlayer p, net.minecraft.world.damagesource.DamageSource source) {
        if (!active(p)) {
            return false;
        }
        Entity from = source.getEntity();
        if (!(from instanceof LivingEntity attacker) || from instanceof Player) {
            return false;
        }
        State s = STATES.get(p.getUUID());
        if (s.seen.add(attacker.getId())) {
            perfect(p, jp.revati.skyabyss.entity.LongBody.owner(attacker));
        }
        return true;
    }

    static void perfect(ServerPlayer p, Entity attacker) {
        Momentum.add(p, Momentum.PERFECT_DODGE);
        if (attacker instanceof LivingEntity boss && BossOpenings.planted(boss)) {
            BreakGauge.addShare(boss, ranged(p) ? FILL_RANGED : FILL);
        }
        CombatFx.send(p, CombatFx.PERFECT_DODGE, attacker.getId(), true);
        if (p.level() instanceof ServerLevel level) {
            level.playSound(null, p.getX(), p.getY(), p.getZ(), jp.revati.skyabyss.registry.SeSounds.AMETHYST_BLOCK_CHIME.get(), SoundSource.PLAYERS, 1.0f, 1.4f);
            level.sendParticles(jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.MOON, jp.revati.skyabyss.fx.FxParticles.Kind.GLOW),
                    p.getX(), p.getY() + 1.0, p.getZ(), 10, 0.4, 0.5, 0.4, 0.05);
        }
    }

    // 弾きのない職 (弓・杖・鈴杖を持っている)
    static boolean ranged(Player p) {
        jp.revati.skyabyss.rpg.skill.Job j = jp.revati.skyabyss.rpg.skill.Job.held(p);
        return j == jp.revati.skyabyss.rpg.skill.Job.ARCHER || j == jp.revati.skyabyss.rpg.skill.Job.MAGE || j == jp.revati.skyabyss.rpg.skill.Job.SHAMAN;
    }

    // 自己テスト用
    static void forget(Player p) {
        STATES.remove(p.getUUID());
    }

    static void grantForTest(Player p) {
        State s = STATES.computeIfAbsent(p.getUUID(), k -> new State());
        s.until = p.level().getGameTime() + IFRAMES;
        s.seen.clear();
    }
}
