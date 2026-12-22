package jp.revati.skyabyss.mount;

import jp.revati.skyabyss.SkyAbyss;
import jp.revati.skyabyss.rpg.skill.SkillActions;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.FluidTags;
import net.minecraft.tags.TagKey;
import net.minecraft.util.Mth;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.block.LiquidBlock;
import net.minecraft.world.level.material.Fluid;
import net.minecraft.world.level.material.FluidState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.CollisionContext;

// 乗り物の特性 (docs/design/38 の 2 章)。見た目ごとに 1 つ、動きと地形のことだけ (傷・体力は変えない)。
// 乗り手の手元 (クライアント) が動きを計算するので、どちらの側でも分かる look() で働きを決める
final class MountTraits {
    // 灰色の鹿: 跳びの強さ。高さは強さの 2 乗なので、およそ 1.4 倍の高さ
    static final double DEER_JUMP = 1.18;
    // 大トカゲ: 跳ばずに上がれる段差
    static final double LIZARD_STEP = 2.1;
    // 星読みの大猫: 夜の速さの増し
    static final double NIGHT_SPEED = 0.2;
    // 岩の子鯨: 泳ぎの速さ (速さの段の値 × これ ブロック/tick)
    static final double SWIM = 1.8;
    // 雷の雛: 滑空の前への速さ (速さの段の値 × これ) と、落ちる速さの上限
    static final double GLIDE = 1.7;
    static final double GLIDE_SINK = 0.2;
    // 灯り守の大守宮: 壁を登る速さ (これ + 速さの段の値 × 0.3)
    static final double CLIMB = 0.16;
    // 角の荷獣: 敵を押しのけるのに要る速さと、押しのける敵の幅の上限
    static final double SHOVE_FROM = 0.2;
    static final float SHOVE_WIDTH = 1.1f;

    private static final ResourceLocation NIGHT_ID = ResourceLocation.fromNamespaceAndPath(SkyAbyss.MODID, "mount_night");

    private MountTraits() {
    }

    // ---------------------------------------------------------------- 動き (乗り手の手元で働く)

    // 特性の動きをしたら true (ふつうの動きはしない)
    static boolean travel(MountEntity m, Player p, Vec3 input) {
        return switch (m.look()) {
            case WHALE_CALF -> swim(m, p, input);
            case STORM_CHICK -> glide(m, p, input);
            case ABYSS_GECKO -> climb(m, p, input);
            default -> false;
        };
    }

    // 水の中を泳いでいるか (浅い水は歩く)
    static boolean swimming(MountEntity m) {
        return m.look() == MountLook.WHALE_CALF && m.isVehicle() && m.isInWater() && (m.getFluidHeight(FluidTags.WATER) > 1.1 || !m.onGround());
    }

    private static boolean swim(MountEntity m, Player p, Vec3 input) {
        if (!swimming(m)) {
            return false;
        }
        double speed = m.getAttributeValue(Attributes.MOVEMENT_SPEED) * SWIM;
        // 見下ろす視点のままでも水平に進むよう、上下は 15 度を越えて向いた分だけ
        float pitch = p.getXRot();
        float dive = Math.abs(pitch) < 15 ? 0 : pitch - Math.signum(pitch) * 15;
        Vec3 want = Vec3.directionFromRotation(dive, p.getYRot()).scale(input.z).add(side(p).scale(input.x));
        if (want.lengthSqr() > 1) {
            want = want.normalize();
        }
        double depth = m.getFluidHeight(FluidTags.WATER);
        double afloat = m.getBbHeight() * 0.6;
        Vec3 v = m.getDeltaMovement().scale(0.86).add(want.scale(speed * 0.14));
        if (input.z == 0 && depth > afloat) {
            v = v.add(0, 0.008, 0); // 止まっていると、ゆっくり浮かぶ
        }
        if (depth <= afloat && v.y > 0) {
            v = new Vec3(v.x, m.horizontalCollision ? v.y : 0, v.z); // 水面から飛び出さない
        }
        if (m.horizontalCollision && depth <= m.getBbHeight() && input.z > 0) {
            v = new Vec3(v.x, 0.32, v.z); // 岸へ上がる
        }
        m.setDeltaMovement(v);
        m.move(MoverType.SELF, v);
        m.resetFallDistance();
        return true;
    }

    // 滑空。真下を見ると速く下りる
    private static boolean glide(MountEntity m, Player p, Vec3 input) {
        Vec3 v = m.getDeltaMovement();
        if (m.onGround() || m.isInWater() || m.isInLava() || v.y > -0.08) {
            return false;
        }
        double speed = m.getAttributeValue(Attributes.MOVEMENT_SPEED) * GLIDE * (input.z > 0 ? 1 : input.z < 0 ? 0.2 : 0.6);
        Vec3 fwd = ahead(p.getYRot());
        v = new Vec3(Mth.lerp(0.1, v.x, fwd.x * speed), Math.max(v.y - 0.04, Mth.lerp(0.3, v.y, -GLIDE_SINK * (p.getXRot() > 50 ? 3 : 1))), Mth.lerp(0.1, v.z, fwd.z * speed));
        m.setDeltaMovement(v);
        m.move(MoverType.SELF, v);
        m.resetFallDistance();
        return true;
    }

    // 向いている方に、段差では上がれない壁があるか
    static boolean wallAhead(MountEntity m) {
        Vec3 d = ahead(m.getYRot());
        AABB b = m.getBoundingBox().deflate(0.05, 0, 0.05).move(d.x * 0.35, 0, d.z * 0.35);
        double low = m.onGround() ? 1.05 : 0.02;
        return !m.level().noBlockCollision(m, new AABB(b.minX, b.minY + low, b.minZ, b.maxX, Math.max(b.maxY, b.minY + low + 0.1), b.maxZ));
    }

    // 壁にはり付いているか (見た目・席の傾きにも使う)
    static boolean onWall(MountEntity m) {
        return m.look() == MountLook.ABYSS_GECKO && m.isVehicle() && !m.onGround() && !m.isInWater() && wallAhead(m);
    }

    private static boolean climb(MountEntity m, Player p, Vec3 input) {
        if (m.letGo > 0) {
            m.letGo--;
            return false;
        }
        Vec3 d = ahead(p.getYRot());
        boolean wall = !m.isInWater() && wallAhead(m) && (input.z > 0 || !m.onGround());
        if (!wall) {
            if (m.climbing && input.z > 0 && !m.onGround()) {
                m.setDeltaMovement(d.x * 0.32, 0.3, d.z * 0.32); // 上の縁を越える
            }
            m.climbing = false;
            return false;
        }
        m.climbing = true;
        double up = (CLIMB + m.getAttributeValue(Attributes.MOVEMENT_SPEED) * 0.3) * (input.z > 0 ? 1 : input.z < 0 ? -1.2 : 0);
        Vec3 v = side(p).scale(input.x * 0.12).add(d.x * 0.08, up, d.z * 0.08);
        m.setDeltaMovement(v);
        m.move(MoverType.SELF, v);
        m.resetFallDistance();
        return true;
    }

    // 跳びのキー。特性で使ったら true
    static boolean jump(MountEntity m, int power) {
        if (swimming(m)) {
            Vec3 v = m.getDeltaMovement();
            m.setDeltaMovement(v.x, Math.max(v.y, 0) + 0.25 + 0.2 * Mth.clamp(power, 0, 100) / 100.0, v.z);
            return true;
        }
        if (m.look() == MountLook.ABYSS_GECKO && m.climbing && !m.onGround()) {
            Vec3 d = ahead(m.getYRot()); // 壁を蹴って離れる
            m.setDeltaMovement(-d.x * 0.45, 0.35, -d.z * 0.45);
            m.climbing = false;
            m.letGo = 8;
            return true;
        }
        return false;
    }

    // 上に立てる液体: 殻の亀は水、炉の狐は溶岩
    static boolean standsOn(MountLook look, FluidState fluid) {
        TagKey<Fluid> t = floor(look);
        return t != null && fluid.is(t);
    }

    private static TagKey<Fluid> floor(MountLook look) {
        return look == MountLook.SHELL_TORTOISE ? FluidTags.WATER : look == MountLook.EMBER_FOX ? FluidTags.LAVA : null;
    }

    // 液体に沈んでいたら、面まで浮かぶ (ストライダーと同じ)
    static void floatUp(MountEntity m) {
        TagKey<Fluid> t = floor(m.look());
        if (t == null || !(t == FluidTags.WATER ? m.isInWater() : m.isInLava())) {
            return;
        }
        if (CollisionContext.of(m).isAbove(LiquidBlock.STABLE_SHAPE, m.blockPosition(), true) && !m.level().getFluidState(m.blockPosition().above()).is(t)) {
            m.setOnGround(true);
        } else {
            m.setDeltaMovement(m.getDeltaMovement().scale(0.5).add(0, 0.09, 0));
        }
    }

    // ---------------------------------------------------------------- 属性・乗り手への働き (サーバー)

    static void apply(MountEntity m) {
        MountLook look = m.look();
        var jump = m.getAttribute(Attributes.JUMP_STRENGTH);
        if (look == MountLook.ASH_DEER) {
            jump.setBaseValue(jump.getBaseValue() * DEER_JUMP);
        }
        m.getAttribute(Attributes.STEP_HEIGHT).setBaseValue(look == MountLook.GREAT_LIZARD ? LIZARD_STEP : 1.0);
    }

    static void serverTick(MountEntity m) {
        MountLook look = m.look();
        if (look == MountLook.WHALE_CALF) {
            m.setAirSupply(m.getMaxAirSupply());
            for (Entity e : m.getPassengers()) {
                if (e instanceof LivingEntity l && l.getAirSupply() < l.getMaxAirSupply()) {
                    l.setAirSupply(l.getMaxAirSupply());
                }
            }
        } else if (look == MountLook.EMBER_FOX) {
            for (Entity e : m.getPassengers()) {
                if (e.isOnFire()) {
                    e.clearFire();
                }
            }
        } else if (look == MountLook.HORN_BEAST) {
            shove(m);
        } else if (look == MountLook.STORM_CHICK) {
            // 翼を開いた音 (動きは乗り手の手元なので、落ち方で見る)
            m.glideTicks = m.isVehicle() && !m.onGround() && !m.isInWater() && m.getY() < m.yo - 0.05 ? m.glideTicks + 1 : 0;
            if (m.glideTicks == 6) {
                m.playSound(jp.revati.skyabyss.registry.SeSounds.PHANTOM_FLAP.get(), 0.4f, 1.3f);
            }
        }
        if (m.tickCount % 10 == 0) {
            night(m, look == MountLook.STAR_LYNX && m.level().isNight());
        }
    }

    // 夜目: 夜だけ速く、乗り手は暗い所が見える (自分の薬の暗視があれば何もしない)
    static void night(MountEntity m, boolean on) {
        var speed = m.getAttribute(Attributes.MOVEMENT_SPEED);
        if (on != speed.hasModifier(NIGHT_ID)) {
            speed.removeModifier(NIGHT_ID);
            if (on) {
                speed.addTransientModifier(new AttributeModifier(NIGHT_ID, NIGHT_SPEED, AttributeModifier.Operation.ADD_MULTIPLIED_BASE));
            }
        }
        ServerPlayer rider = on && m.getFirstPassenger() instanceof ServerPlayer s ? s : null;
        if (m.nightEyes != null && m.nightEyes != rider) {
            endNight(m);
        }
        if (rider != null) {
            MobEffectInstance now = rider.getEffect(MobEffects.NIGHT_VISION);
            if (now == null || now.isAmbient() && !now.isVisible() && now.getDuration() <= 240) {
                rider.addEffect(new MobEffectInstance(MobEffects.NIGHT_VISION, 300, 0, true, false, false));
                m.nightEyes = rider;
            }
        }
    }

    // 降りた・朝になった・帰した: 特性の暗視だけを外す
    static void endNight(MountEntity m) {
        if (m.nightEyes != null) {
            MobEffectInstance now = m.nightEyes.getEffect(MobEffects.NIGHT_VISION);
            if (now != null && now.isAmbient() && !now.isVisible() && now.getDuration() <= 300) {
                m.nightEyes.removeEffect(MobEffects.NIGHT_VISION);
            }
            m.nightEyes = null;
        }
    }

    // 押し通り: 走る体に当たった小さな敵を、進む向きの横へ押しのける。傷は付けない
    private static void shove(MountEntity m) {
        Vec3 at = m.position();
        Vec3 from = m.shoveFrom == null ? at : m.shoveFrom;
        m.shoveFrom = at;
        Vec3 go = new Vec3(at.x - from.x, 0, at.z - from.z);
        if (!(m.getControllingPassenger() instanceof Player p) || go.lengthSqr() < SHOVE_FROM * SHOVE_FROM || go.lengthSqr() > 9) {
            return;
        }
        go = go.normalize();
        AABB box = m.getBoundingBox().inflate(0.35, 0, 0.35).move(go.scale(0.8));
        for (LivingEntity e : m.level().getEntitiesOfClass(LivingEntity.class, box, e -> shovable(m, p, e))) {
            Vec3 to = e.position().subtract(at);
            double s = to.x * -go.z + to.z * go.x >= 0 ? 1 : -1;
            e.push((-go.z * s * 0.6) + go.x * 0.25, 0.22, (go.x * s * 0.6) + go.z * 0.25);
            e.hurtMarked = true;
            m.shoved.put(e.getId(), m.tickCount);
        }
        if (m.shoved.size() > 32) {
            m.shoved.values().removeIf(t -> m.tickCount - t > 20);
        }
    }

    static boolean shovable(MountEntity m, Player p, LivingEntity e) {
        return SkillActions.isFoe(p, e) && e.getBbWidth() <= SHOVE_WIDTH && e.getAttributeValue(Attributes.KNOCKBACK_RESISTANCE) < 0.5
                && m.tickCount - m.shoved.getOrDefault(e.getId(), -20) >= 10;
    }

    private static Vec3 ahead(float yaw) {
        return new Vec3(-Mth.sin(yaw * Mth.DEG_TO_RAD), 0, Mth.cos(yaw * Mth.DEG_TO_RAD));
    }

    private static Vec3 side(Player p) {
        float yaw = p.getYRot() * Mth.DEG_TO_RAD;
        return new Vec3(Mth.cos(yaw), 0, Mth.sin(yaw));
    }
}
