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
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.player.AttackEntityEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;

// 構えと弾き (docs/design/47 の 1.1)。
//   近接の武器 (MoveSet の strike がある、杖・鈴杖・弓でないもの) を持って右クリックを押している間、構える (クライアント client/combat/MoveKeysClient が Hold を送る)。
//   構えの間: 歩く速さ ×SLOW、振れない。前 FRONT_COS より前から来る、持ち主のいる敵の傷を減らす (ふつうの敵 CUT・主 CUT_BOSS)。
//   弾き: 構えた瞬間から PARRY_TICKS 以内に受けた傷は 0。火花と金属の音、勢い +Momentum.PARRY。主なら崩しゲージに大きさの PARRY_FILL、ふつうの敵は STAGGER tick よろける。
//   構えを解いてから REGUARD tick は構え直せない (連打で弾きの間を開け続けない)。
//   構えの崩れ: 一度に ShieldRules.BREAK_DAMAGE 以上を構えで受けると、構えが解けて ShieldRules.BREAK_TICKS のあいだ構えられない (盾と同じ)。
//   構えで受けた傷も勢いは半分に落ちる (Momentum)。主の技は構えではなく、回避か弾きで受けるもの
//   盾は今までどおり (ShieldRules)。弾きの決まりだけ足す (盾を構えた瞬間からも PARRY_TICKS)。
//   床から湧く予告で跳び越える技 (Telegraph の jumpClear) と、持ち主のいない傷は構えで受けられない
@EventBusSubscriber(modid = SkyAbyss.MODID)
public final class Guard {
    public static final double SLOW = 0.5;
    public static final double FRONT_COS = 0.5;
    public static final float CUT = 0.7f;
    public static final float CUT_BOSS = 0.4f;
    public static final int PARRY_TICKS = 5;
    public static final double PARRY_FILL = 0.20;
    public static final int STAGGER = 20;
    public static final int REGUARD = 8;
    static final ResourceLocation SLOW_ID = ResourceLocation.fromNamespaceAndPath(SkyAbyss.MODID, "guard_slow");

    // クライアント -> サーバー: 構えた (true) / 解いた (false)。fresh = 今押した (false = 押したままの送り直し。弾きの間は開けない)
    public record Hold(boolean on, boolean fresh) implements CustomPacketPayload {
        public static final Type<Hold> TYPE = new Type<>(ResourceLocation.fromNamespaceAndPath(SkyAbyss.MODID, "guard"));
        public static final StreamCodec<RegistryFriendlyByteBuf, Hold> STREAM_CODEC = StreamCodec.composite(ByteBufCodecs.BOOL, Hold::on, ByteBufCodecs.BOOL, Hold::fresh, Hold::new);

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    // サーバー -> クライアント: この人が構えた / 解いた (姿は client/combat/GuardPose。自分にも送る: 構えの崩れ・構え直しの待ちで解けたことを知らせる)
    public record Shown(int entityId, boolean on) implements CustomPacketPayload {
        public static final Type<Shown> TYPE = new Type<>(ResourceLocation.fromNamespaceAndPath(SkyAbyss.MODID, "guard_shown"));
        public static final StreamCodec<RegistryFriendlyByteBuf, Shown> STREAM_CODEC = StreamCodec.composite(
                ByteBufCodecs.VAR_INT, Shown::entityId, ByteBufCodecs.BOOL, Shown::on, Shown::new);

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    static void show(ServerPlayer p, boolean on) {
        if (p.connection != null && !(p instanceof net.neoforged.neoforge.common.util.FakePlayer)) {
            net.neoforged.neoforge.network.PacketDistributor.sendToPlayersTrackingEntityAndSelf(p, new Shown(p.getId(), on));
        }
    }

    // あとから見えるようになった人にも、今の構えを送る (見えない間に解いた人が、構えたまま残らないように。一度も構えていない人は送らない)
    @SubscribeEvent
    static void onStartTracking(net.neoforged.neoforge.event.entity.player.PlayerEvent.StartTracking event) {
        if (event.getTarget() instanceof Player target && STATES.containsKey(target.getUUID()) && event.getEntity() instanceof ServerPlayer watcher
                && watcher.connection != null && !(watcher instanceof net.neoforged.neoforge.common.util.FakePlayer)) {
            net.neoforged.neoforge.network.PacketDistributor.sendToPlayer(watcher, new Shown(target.getId(), guarding(target)));
        }
    }

    static final class State {
        boolean on;
        long since;
        long releasedAt = Long.MIN_VALUE / 2;
        // 今の弾きの間 (始まりの tick) に弾いた相手。同じ相手から勢い・崩しをもらうのは一度だけ
        long parrySince = Long.MIN_VALUE / 2;
        final java.util.Set<Integer> parried = new java.util.HashSet<>();
    }

    private static final Map<UUID, State> STATES = PlayerMaps.track(new HashMap<>());

    private Guard() {
    }

    @SubscribeEvent
    static void register(RegisterPayloadHandlersEvent event) {
        event.registrar("combat-1")
                .playToServer(Hold.TYPE, Hold.STREAM_CODEC, (payload, context) -> context.enqueueWork(() -> {
                    if (context.player() instanceof ServerPlayer p) {
                        set(p, payload.on(), payload.fresh());
                    }
                }))
                .playToServer(Dodge.Request.TYPE, Dodge.Request.STREAM_CODEC, (payload, context) -> context.enqueueWork(() -> {
                    if (context.player() instanceof ServerPlayer p) {
                        Dodge.request(p);
                    }
                }));
    }

    // 構えられる武器か (クライアントも同じに見る)
    public static boolean canGuardWith(ItemStack stack) {
        jp.revati.skyabyss.weapon.MoveSet ms = jp.revati.skyabyss.weapon.WeaponStrikes.setOfAny(stack);
        if (ms == null || ms.strike <= 0f) {
            return false;
        }
        jp.revati.skyabyss.rpg.skill.Job j = jp.revati.skyabyss.rpg.skill.Job.of(stack);
        return j != jp.revati.skyabyss.rpg.skill.Job.MAGE && j != jp.revati.skyabyss.rpg.skill.Job.ARCHER && j != jp.revati.skyabyss.rpg.skill.Job.SHAMAN;
    }

    public static void set(ServerPlayer p, boolean on) {
        set(p, on, true);
    }

    // fresh でない構え (押したまま、構え直しの待ち・構えの崩れが明けた) は、弾きの間を過ぎたところから始める
    public static void set(ServerPlayer p, boolean on, boolean fresh) {
        State s = STATES.computeIfAbsent(p.getUUID(), k -> new State());
        long now = p.level().getGameTime();
        if (on) {
            if (s.on || now - s.releasedAt < REGUARD || !canGuardWith(p.getMainHandItem()) || jp.revati.skyabyss.party.Downed.isDowned(p)) {
                return;
            }
            s.on = true;
            s.since = fresh ? now : now - PARRY_TICKS - 1;
            slow(p, true);
            show(p, true);
        } else if (s.on) {
            s.on = false;
            s.releasedAt = now;
            slow(p, false);
            show(p, false);
        }
    }

    // 回避したら構えを解く
    public static void release(ServerPlayer p) {
        set(p, false);
    }

    public static boolean guarding(Player p) {
        State s = STATES.get(p.getUUID());
        return s != null && s.on;
    }

    static void slow(ServerPlayer p, boolean on) {
        var speed = p.getAttribute(Attributes.MOVEMENT_SPEED);
        if (speed == null) {
            return;
        }
        speed.removeModifier(SLOW_ID);
        if (on) {
            speed.addTransientModifier(new AttributeModifier(SLOW_ID, SLOW - 1.0, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL));
        }
    }

    // 盾を構えた瞬間 (バニラの使い始め) からも弾きの間を数える
    static long shieldSince(Player p) {
        if (p.isBlocking() && p.getUseItem().getItem() instanceof net.minecraft.world.item.ShieldItem) {
            return p.level().getGameTime() - (p.getTicksUsingItem() - 5);
        }
        return Long.MIN_VALUE;
    }

    static boolean inFront(Player p, Entity from) {
        Vec3 to = new Vec3(from.getX() - p.getX(), 0, from.getZ() - p.getZ());
        if (to.lengthSqr() < 1.0E-4) {
            return true;
        }
        Vec3 look = Vec3.directionFromRotation(0, p.getYRot());
        return look.dot(to.normalize()) > FRONT_COS;
    }

    // 弾き・構えで受ける (盾の ShieldRules より先に見る。弾いたら傷そのものを消す)
    @SubscribeEvent(priority = EventPriority.HIGH)
    static void onIncoming(LivingIncomingDamageEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer p) || event.isCanceled()) {
            return;
        }
        float after = absorb(p, event.getSource(), event.getAmount());
        if (after <= 0f) {
            event.setCanceled(true);
        } else if (after != event.getAmount()) {
            event.setAmount(after);
        }
    }

    // 構え・弾きで受けたあとの傷 (0 = 弾いた)。受けないなら amount のまま
    static float absorb(ServerPlayer p, net.minecraft.world.damagesource.DamageSource source, float amount) {
        Entity from = source.getEntity();
        if (!(from instanceof LivingEntity attacker) || from instanceof Player || Telegraph.jumpClearing()) {
            return amount;
        }
        State s = STATES.get(p.getUUID());
        boolean weaponGuard = s != null && s.on;
        long shield = shieldSince(p);
        if (!weaponGuard && shield == Long.MIN_VALUE) {
            return amount;
        }
        Entity owner = jp.revati.skyabyss.entity.LongBody.owner(attacker);
        if (!inFront(p, source.getDirectEntity() != null ? source.getDirectEntity() : attacker)) {
            return amount;
        }
        long now = p.level().getGameTime();
        long since = weaponGuard ? s.since : shield;
        if (now - since <= PARRY_TICKS) {
            // 続けて当たる技の傷は全部弾くが、ほうびは一つの構えで相手ごとに一度 (Dodge の見切りと同じ)
            State st = STATES.computeIfAbsent(p.getUUID(), k -> new State());
            if (Math.abs(since - st.parrySince) > 1) { // 盾の使い始めは tick の中の順で 1 ぶれる
                st.parrySince = since;
                st.parried.clear();
            }
            if (st.parried.add(owner.getId())) {
                parry(p, owner);
            }
            return 0f;
        }
        if (weaponGuard) {
            boolean boss = owner instanceof LivingEntity le && BossOpenings.planted(le);
            float raw = amount;
            amount = raw * (1f - (boss ? CUT_BOSS : CUT));
            if (p.level() instanceof ServerLevel level) {
                level.playSound(null, p.getX(), p.getY(), p.getZ(), jp.revati.skyabyss.registry.SeSounds.SHIELD_BLOCK.get(), SoundSource.PLAYERS, 0.7f, 0.9f);
            }
            if (raw >= ShieldRules.BREAK_DAMAGE) {
                set(p, false);
                s.releasedAt = now + ShieldRules.BREAK_TICKS - REGUARD;
                if (p.level() instanceof ServerLevel level) {
                    level.playSound(null, p.getX(), p.getY(), p.getZ(), jp.revati.skyabyss.registry.SeSounds.SHIELD_BREAK.get(), SoundSource.PLAYERS, 0.9f, 0.8f);
                }
            }
        }
        return amount;
    }

    static void parry(ServerPlayer p, Entity owner) {
        Momentum.add(p, Momentum.PARRY);
        if (owner instanceof LivingEntity le) {
            if (BossOpenings.planted(le)) {
                BreakGauge.addShare(le, PARRY_FILL);
            } else {
                le.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, STAGGER, 6, false, false));
                le.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, STAGGER, 4, false, false));
                if (le instanceof net.minecraft.world.entity.Mob m) {
                    m.getNavigation().stop();
                }
            }
        }
        CombatFx.send(p, CombatFx.PARRY, owner.getId(), true);
        if (p.level() instanceof ServerLevel level) {
            level.playSound(null, p.getX(), p.getY(), p.getZ(), jp.revati.skyabyss.registry.SeSounds.ANVIL_PLACE.get(), SoundSource.PLAYERS, 0.9f, 1.7f);
            Vec3 at = p.getEyePosition().add(p.getLookAngle().scale(0.8));
            level.sendParticles(jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.EMBER, jp.revati.skyabyss.fx.FxParticles.Kind.SHARD),
                    at.x, at.y - 0.3, at.z, 12, 0.15, 0.15, 0.15, 0.25);
        }
    }

    // 構えの間は振れない
    @SubscribeEvent(priority = EventPriority.HIGHEST)
    static void onAttack(AttackEntityEvent event) {
        if (event.getEntity() instanceof ServerPlayer p && guarding(p)) {
            event.setCanceled(true);
        }
    }

    // 持ち替え・倒れたら構えを解く
    @SubscribeEvent
    static void onTick(ServerTickEvent.Post event) {
        if (STATES.isEmpty() || event.getServer().getTickCount() % 4 != 0) {
            return;
        }
        for (ServerPlayer p : event.getServer().getPlayerList().getPlayers()) {
            State s = STATES.get(p.getUUID());
            if (s != null && s.on && (!canGuardWith(p.getMainHandItem()) || !p.isAlive() || jp.revati.skyabyss.party.Downed.isDowned(p))) {
                set(p, false);
            }
        }
    }

    // 自己テスト用
    static void forget(Player p) {
        STATES.remove(p.getUUID());
        if (p instanceof ServerPlayer sp) {
            slow(sp, false);
        }
    }

    // ago tick 前に構えたことにする (武器を見ない)
    static void forceForTest(Player p, int ago) {
        State s = STATES.computeIfAbsent(p.getUUID(), k -> new State());
        s.on = true;
        s.since = p.level().getGameTime() - ago;
    }
}
