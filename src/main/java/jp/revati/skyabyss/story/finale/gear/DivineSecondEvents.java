package jp.revati.skyabyss.story.finale.gear;

import java.util.ArrayList;
import java.util.List;

import jp.revati.skyabyss.SkyAbyss;
import jp.revati.skyabyss.item.GearLevel;
import jp.revati.skyabyss.item.accessory.Accessories;
import jp.revati.skyabyss.story.ch6.gear.MoonGearEvents;
import jp.revati.skyabyss.tower.gear.TowerArmorItem;
import net.minecraft.core.Holder;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.AbstractArrow;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.tick.LevelTickEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
import org.joml.Vector3f;

// 神器の防具・装飾の効き方 (docs/design/50 の 4.5.1。必要 Lv に届いているときだけ。数値は DivineGear)。
// 二本目の武器の大きな能力は item/mythic/MythicAbilities (2026-11-02 に作り替えた):
//   鐘守の重鎧 4    受ける傷 ×0.92。傷を受けると鐘が鳴り、まわり 4 の敵を押し返す (8 秒に一度)
//   霞渡りの装束 4  速さ +10%。傷を受けると 1 秒霞に隠れる (姿が消え、狙っていた敵が見失う。10 秒に一度)
//   灯守の法衣 4    マナの戻り +35% (WildGearEvents.manaRegenBonus から)。技を使うと 4 秒、まわり 6 の仲間の受ける傷 ×0.92
//   巡礼の羽飾り    落ちる傷が無くなる。空中で打つ傷 +8%
//   約束の小鈴      倒れた仲間を起こす速さ ×1.5 (Downed から)。起こした仲間に守り 3 秒 (受ける傷 ×0.7)
@EventBusSubscriber(modid = SkyAbyss.MODID)
public final class DivineSecondEvents {
    static final String BELL_CD = SkyAbyss.MODID + ":divine_bellkeeper_cd";
    static final String MIST_CD = SkyAbyss.MODID + ":divine_mistwalker_cd";
    static final String LAMP_WARD = SkyAbyss.MODID + ":divine_lamp_ward";
    static final String CHIME_WARD = SkyAbyss.MODID + ":divine_chime_ward";
    static final ResourceLocation MIST_SPEED = ResourceLocation.fromNamespaceAndPath(SkyAbyss.MODID, "divine_mistwalker_speed");
    static final DustParticleOptions DAWN = new DustParticleOptions(new Vector3f(1.0f, 0.9f, 0.65f), 1.0f);
    static final DustParticleOptions SKY = new DustParticleOptions(new Vector3f(0.75f, 0.85f, 1.0f), 1.2f);

    // 効き方が足した傷を入れているあいだ (その傷からまた効き方を起こさない)
    private static boolean inner;

    private DivineSecondEvents() {
    }

    static boolean full(LivingEntity e, String set) {
        return TowerArmorItem.piecesWorn(e, set) >= 4;
    }

    static boolean wears(Player p, Item item) {
        return Accessories.worn(p, item) && GearLevel.meets(p, new ItemStack(item));
    }

    // ---------------------------------------------------------------- よそから呼ぶ
    public static double manaRegenBonus(Player p) {
        return full(p, DivineGear.LAMPKEEPER) ? DivineGear.LAMPKEEPER_REGEN : 0;
    }

    // 約束の小鈴: 一 tick おきに 1 進みを足す (平均 ×1.5)
    public static int reviveExtra(Player holder) {
        return wears(holder, DivineGearSetup.CHIME.get()) && holder.tickCount % 2 == 0 ? 1 : 0;
    }

    public static void onRevived(ServerPlayer victim, ServerPlayer reviver) {
        if (reviver != null && wears(reviver, DivineGearSetup.CHIME.get())) {
            victim.getPersistentData().putLong(CHIME_WARD, victim.level().getGameTime() + DivineGear.CHIME_WARD_TICKS);
            ((ServerLevel) victim.level()).sendParticles(DAWN, victim.getX(), victim.getY() + 1, victim.getZ(), 20, 0.4, 0.6, 0.4, 0);
        }
    }

    public static void onSkillCast(ServerPlayer p) {
        if (!full(p, DivineGear.LAMPKEEPER)) {
            return;
        }
        long until = p.level().getGameTime() + DivineGear.LAMPKEEPER_WARD_TICKS;
        for (Player ally : p.level().getEntitiesOfClass(Player.class, p.getBoundingBox().inflate(DivineGear.LAMPKEEPER_RADIUS), q -> q.isAlive() && !q.isSpectator())) {
            ally.getPersistentData().putLong(LAMP_WARD, until);
            ((ServerLevel) p.level()).sendParticles(DAWN, ally.getX(), ally.getY() + 2.1, ally.getZ(), 6, 0.3, 0.05, 0.3, 0);
        }
    }

    // ---------------------------------------------------------------- 受ける傷と与える傷
    @SubscribeEvent(priority = EventPriority.LOW)
    static void onIncoming(LivingIncomingDamageEvent event) {
        LivingEntity target = event.getEntity();
        if (inner || !(target.level() instanceof ServerLevel level) || event.getAmount() <= 0) {
            return;
        }
        long now = level.getGameTime();
        var source = event.getSource();
        double m = 1;
        var td = target.getPersistentData();
        if (target instanceof Player p && !source.is(DamageTypeTags.BYPASSES_INVULNERABILITY)) {
            if (source.is(DamageTypeTags.IS_FALL) && wears(p, DivineGearSetup.CHARM.get())) {
                event.setCanceled(true);
                return;
            }
            if (full(p, DivineGear.BELLKEEPER)) {
                m *= DivineGear.BELLKEEPER_TAKEN;
            }
            if (td.getLong(LAMP_WARD) > now) {
                m *= DivineGear.LAMPKEEPER_WARD;
            }
            if (td.getLong(CHIME_WARD) > now) {
                m *= DivineGear.CHIME_WARD;
            }
        }
        if (source.getEntity() instanceof Player player && player != target) {
            if (!player.onGround() && wears(player, DivineGearSetup.CHARM.get())) {
                m *= 1 + DivineGear.CHARM_AIR;
            }
        }
        if (m != 1) {
            event.setAmount((float) (event.getAmount() * m));
        }
    }

    // 傷を受けたあと: 鐘守の鐘・霞に隠れる
    @SubscribeEvent
    static void onDamaged(LivingDamageEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer p) || event.getNewDamage() <= 0 || !(p.level() instanceof ServerLevel level)) {
            return;
        }
        long now = level.getGameTime();
        var pd = p.getPersistentData();
        if (full(p, DivineGear.BELLKEEPER) && pd.getLong(BELL_CD) <= now) {
            pd.putLong(BELL_CD, now + DivineGear.BELLKEEPER_COOLDOWN);
            for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, p.getBoundingBox().inflate(DivineGear.BELLKEEPER_PUSH_RADIUS),
                    q -> q.isAlive() && !(q instanceof Player))) {
                Vec3 d = e.position().subtract(p.position()).multiply(1, 0, 1);
                d = d.lengthSqr() < 1e-4 ? new Vec3(1, 0, 0) : d.normalize();
                e.push(d.x * 1.0, 0.3, d.z * 1.0);
                e.hurtMarked = true;
            }
            level.playSound(null, p.getX(), p.getY(), p.getZ(), jp.revati.skyabyss.registry.SeSounds.BELL_BLOCK.get(), SoundSource.PLAYERS, 1.2f, 0.8f);
            level.sendParticles(fx(jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), p.getX(), p.getY() + 1, p.getZ(), 24, 1.5, 0.6, 1.5, 0);
        }
        if (full(p, DivineGear.MISTWALKER) && pd.getLong(MIST_CD) <= now) {
            pd.putLong(MIST_CD, now + DivineGear.MISTWALKER_COOLDOWN);
            p.addEffect(new MobEffectInstance(MobEffects.INVISIBILITY, DivineGear.MISTWALKER_HIDE, 0, true, false));
            for (Mob m : level.getEntitiesOfClass(Mob.class, p.getBoundingBox().inflate(16), q -> q.getTarget() == p)) {
                m.setTarget(null);
            }
            level.sendParticles(fx(jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), p.getX(), p.getY() + 1, p.getZ(), 24, 0.8, 0.9, 0.8, 0);
        }
    }

    // 霞渡りの装束の速さ (1 秒ごとに付け外し)
    @SubscribeEvent
    static void onPlayerTick(PlayerTickEvent.Post event) {
        Player p = event.getEntity();
        if (p.level().isClientSide() || p.tickCount % 20 != 7) {
            return;
        }
        toggle(p, Attributes.MOVEMENT_SPEED, MIST_SPEED, full(p, DivineGear.MISTWALKER), DivineGear.MISTWALKER_SPEED);
    }

    static void toggle(Player p, Holder<Attribute> attr, ResourceLocation id, boolean on, double amount) {
        AttributeInstance inst = p.getAttribute(attr);
        if (inst == null) {
            return;
        }
        boolean has = inst.getModifier(id) != null;
        if (on && !has) {
            inst.addTransientModifier(new AttributeModifier(id, amount, AttributeModifier.Operation.ADD_MULTIPLIED_BASE));
        } else if (!on && has) {
            inst.removeModifier(id);
        }
    }

    // 攻撃の粒は mod の paper の粒だけ (docs/design/59 の 2 章)
    private static net.minecraft.core.particles.SimpleParticleType fx(jp.revati.skyabyss.fx.FxParticles.Kind kind) {
        return jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.PAPER, kind);
    }
}
