package jp.revati.skyabyss.rpg.skill;

import java.util.Comparator;
import java.util.List;

import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LightningBolt;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

// 形 (2026-11-12): どの書き換えも、巨神の系統の模型 (lg_<岩鯨 whale|潮殻 tide|雷翼 storm|余燼 ember|月 moon|神器 light>_<rise|wave|fall>) を出す。
// 雷はどれも bolt() が雷の形を落とす。神器の手・羽根・巻き戻しは大きな能力の形 (my_*) を使う。
// 巨神ごとの 6 職の伝説 (abyss/LegendGear の 20 本) の「技の書き換え」(Rune の 4 番目。2026-10-27)。
// 技の中身はそのまま動き、そのあとに巨神の色の上乗せが続く (岩鯨 = 岩と打ち上げ、潮殻 = 水と押し引き・癒し、雷翼 = 雷と連なり、余燼 = 火と燃え残り)。
// 効くのは、その技を極めて書き換えを選び、その伝説を主の手に持っているときだけ (SkillManager.legendRune)。
// 傷は武器の攻撃力 (魔法使い・呪術師は spell) に倍率を掛け、技の力の倍率 (SkillActions.hit) を通す
public final class LegendRewrites {
    private LegendRewrites() {
    }

    // SkillActions.perform が、技が成った直後に呼ぶ。from = 技を使う前に立っていた所 (跳ぶ技の元の場所)
    static void after(ServerPlayer player, Skill skill, int rank, Vec3 from) {
        apply(player, SkillManager.legendRune(player, skill), skill, rank, from);
    }

    // 技の木 v3 で発動から外した技 (霧隠れ・巡りの唄など) の書き換え: その技の変化を使ったとき、書き換えの武器を持っていれば効く (TreeVariants)
    static void afterHeld(ServerPlayer player, Skill skill, int rank, Vec3 from) {
        apply(player, Rune.heldLegend(skill, player), skill, rank, from);
    }

    private static void apply(ServerPlayer player, Rune r, Skill skill, int rank, Vec3 from) {
        if (r == null) {
            return;
        }
        ServerLevel level = player.serverLevel();
        Vec3 f = flatLook(player);
        switch (r) {
            // ---- 戦士
            case TIDE_WALL -> SkillEffects.later(level, 8, () -> {
                Vec3 c = player.position();
                for (LivingEntity e : cone(player, c, f, 4.0, 60)) {
                    SkillActions.hit(player, e, (float) (JobActions.weaponDamage(player) * 0.5), skill);
                    push(e, c, 1.2);
                    e.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 60, 1), player);
                }
                wall(level, c.add(f.scale(2.0)), f, jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.WATER, jp.revati.skyabyss.fx.FxParticles.Kind.SMOKE));
                propLine(level, player, "lg_tide_rise", c.add(f.scale(2.0)), f, 5, 1.2, 0.5f, 14);
                level.playSound(null, c.x, c.y, c.z, jp.revati.skyabyss.registry.SeSounds.GENERIC_SPLASH.get(), SoundSource.PLAYERS, 1f, 0.8f);
            });
            case STORM_CLEAVE -> {
                List<LivingEntity> near = cone(player, player.position(), f, 5.0, 70);
                near.sort(Comparator.comparingDouble(e -> e.distanceToSqr(player)));
                for (LivingEntity e : near.subList(0, Math.min(3, near.size()))) {
                    bolt(level, e.position());
                    SkillActions.hit(player, e, (float) (JobActions.weaponDamage(player) * 0.6), skill);
                }
            }
            case EMBER_SWEEP -> {
                Vec3 c = player.position();
                for (int k = 0; k < 3; k++) {
                    SkillEffects.later(level, 20 * k + 10, () -> {
                        ring(level, c, 3.5, jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.EMBER, jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), 24);
                        prop(level, player, "lg_ember_wave", c, 2.6f, 14);
                        for (LivingEntity e : around(player, c, 3.5)) {
                            SkillActions.hit(player, e, (float) (JobActions.weaponDamage(player) * 0.2), skill);
                            e.igniteForSeconds(3);
                        }
                    });
                }
            }
            // ---- 鍛冶師
            case WHALE_STOMP -> {
                Vec3 c = player.position();
                SkillEffects.later(level, 16, () -> {
                    level.sendParticles(jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.STONE, jp.revati.skyabyss.fx.FxParticles.Kind.SHARD), c.x, c.y + 0.2, c.z, 24, 2.5, 0.3, 2.5, 0.2);
                    level.playSound(null, c.x, c.y, c.z, jp.revati.skyabyss.registry.SeSounds.DRIPSTONE_BLOCK_BREAK.get(), SoundSource.PLAYERS, 1.2f, 0.6f);
                    prop(level, player, "lg_whale_wave", c, 2.6f, 16);
                    prop(level, player, "lg_whale_rise", c, 0.9f, 16);
                    for (LivingEntity e : around(player, c, 5.0)) {
                        SkillActions.hit(player, e, (float) (JobActions.weaponDamage(player) * 0.7), skill);
                        e.setDeltaMovement(e.getDeltaMovement().add(0, 0.55, 0));
                        e.hurtMarked = true;
                    }
                });
            }
            case TIDE_HAMMER -> {
                Vec3 c = aimPoint(player, 5.0);
                level.sendParticles(jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.WATER, jp.revati.skyabyss.fx.FxParticles.Kind.SMOKE), c.x, c.y + 0.3, c.z, 24, 1.5, 0.3, 1.5, 0.1);
                level.sendParticles(jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.MOON, jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), c.x, c.y + 1.0, c.z, 4, 1.2, 0.3, 1.2, 0.0);
                prop(level, player, "lg_tide_wave", c, 2.2f, 16);
                for (ServerPlayer ally : level.getEntitiesOfClass(ServerPlayer.class, new AABB(c, c).inflate(5.0), ServerPlayer::isAlive)) {
                    ally.heal((float) (JobActions.weaponDamage(player) * 0.5));
                }
            }
            case STORM_ASH -> {
                Vec3 c = player.position().add(f.scale(3.0));
                for (int k = 1; k <= 3; k++) {
                    SkillEffects.later(level, 40 * k, () -> {
                        List<LivingEntity> in = around(player, c, 4.0);
                        if (!in.isEmpty()) {
                            LivingEntity e = in.get(player.getRandom().nextInt(in.size()));
                            bolt(level, e.position());
                            SkillActions.hit(player, e, (float) (JobActions.weaponDamage(player) * 0.5), skill);
                        }
                    });
                }
            }
            // ---- 魔法使い
            case STORM_BOLT -> {
                LivingEntity first = aimFoe(player, SkillRules.BOLT_RANGE);
                if (first != null) {
                    List<LivingEntity> next = around(player, first.position(), 6.0);
                    next.remove(first);
                    next.sort(Comparator.comparingDouble(e -> e.distanceToSqr(first)));
                    Vec3 a = first.position().add(0, first.getBbHeight() * 0.6, 0);
                    for (LivingEntity e : next.subList(0, Math.min(2, next.size()))) {
                        Vec3 b = e.position().add(0, e.getBbHeight() * 0.6, 0);
                        line(level, a, b, jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.STORM, jp.revati.skyabyss.fx.FxParticles.Kind.GLOW));
                        prop(level, player, "lg_storm_rise", e.position(), 0.7f, 10);
                        SkillActions.hit(player, e, JobActions.spell(player, 0.5), skill);
                    }
                }
            }
            case SPLIT_EMBER -> {
                Vec3 c = aimPoint(player, 20.0);
                SkillEffects.later(level, 10, () -> {
                    for (int k = 0; k < 3; k++) {
                        double a = k * Math.PI * 2 / 3 + player.getYRot() * Math.PI / 180;
                        Vec3 p = c.add(Math.cos(a) * 2.5, 0, Math.sin(a) * 2.5);
                        level.sendParticles(jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.EMBER, jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), p.x, p.y + 0.5, p.z, 16, 0.6, 0.4, 0.6, 0.03);
                        level.sendParticles(jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.EMBER, jp.revati.skyabyss.fx.FxParticles.Kind.SHARD), p.x, p.y + 0.5, p.z, 3, 0.3, 0.2, 0.3, 0.0);
                        prop(level, player, "lg_ember_rise", p, 0.7f, 14);
                        for (LivingEntity e : around(player, p, 1.8)) {
                            SkillActions.hit(player, e, JobActions.spell(player, 0.4), skill);
                            e.igniteForSeconds(3);
                        }
                    }
                    level.playSound(null, c.x, c.y, c.z, jp.revati.skyabyss.registry.SeSounds.FIRECHARGE_USE.get(), SoundSource.PLAYERS, 1f, 1.2f);
                });
            }
            case HIGH_TIDE -> SkillEffects.later(level, 20, () -> {
                Vec3 c = player.position();
                Vec3 look = flatLook(player);
                wall(level, c.add(look.scale(3.0)), look, jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.WATER, jp.revati.skyabyss.fx.FxParticles.Kind.SMOKE));
                propLine(level, player, "lg_tide_rise", c.add(look.scale(3.0)), look, 7, 1.2, 0.6f, 16);
                for (LivingEntity e : cone(player, c, look, 7.0, 50)) {
                    SkillActions.hit(player, e, JobActions.spell(player, 0.6), skill);
                    push(e, c, 0.9);
                }
                level.playSound(null, c.x, c.y, c.z, jp.revati.skyabyss.registry.SeSounds.GENERIC_SPLASH.get(), SoundSource.PLAYERS, 1.2f, 0.6f);
            });
            case STONE_DOUBLE -> {
                level.sendParticles(jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.STONE, jp.revati.skyabyss.fx.FxParticles.Kind.SHARD), from.x, from.y + 1, from.z, 24, 0.3, 0.6, 0.3, 0.05);
                SkillEffects.later(level, 20, () -> {
                    level.sendParticles(jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.STONE, jp.revati.skyabyss.fx.FxParticles.Kind.SHARD), from.x, from.y + 1, from.z, 24, 1.5, 0.8, 1.5, 0.2);
                    level.playSound(null, from.x, from.y, from.z, jp.revati.skyabyss.registry.SeSounds.STONE_BREAK.get(), SoundSource.PLAYERS, 1.4f, 0.6f);
                    prop(level, player, "lg_whale_rise", from, 1.0f, 16);
                    prop(level, player, "lg_whale_wave", from, 2.2f, 14);
                    for (LivingEntity e : around(player, from, 3.0)) {
                        SkillActions.hit(player, e, JobActions.spell(player, 0.8), skill);
                    }
                });
            }
            // ---- 弓使い
            case WHALE_CAGE -> {
                Vec3 c = aimPoint(player, 12.0);
                ring(level, c, 3.0, jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.STONE, jp.revati.skyabyss.fx.FxParticles.Kind.SHARD), 20);
                prop(level, player, "lg_whale_wave", c, 2.4f, 40);
                for (LivingEntity e : around(player, c, 4.0)) {
                    e.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 40, 6), player);
                    SkillActions.hit(player, e, (float) (JobActions.weaponDamage(player) * 0.3), skill);
                }
            }
            case TIDE_RAIN -> {
                Vec3 c = aimPoint(player, 24.0);
                level.sendParticles(jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.WATER, jp.revati.skyabyss.fx.FxParticles.Kind.SMOKE), c.x, c.y + 0.5, c.z, 24, 3.0, 0.4, 3.0, 0.1);
                prop(level, player, "lg_tide_wave", c, 2.6f, 20);
                for (LivingEntity e : around(player, c, 5.0)) {
                    Vec3 d = c.subtract(e.position()).multiply(1, 0, 1);
                    if (d.lengthSqr() > 0.01) {
                        e.setDeltaMovement(e.getDeltaMovement().add(d.normalize().scale(0.6)));
                        e.hurtMarked = true;
                    }
                    e.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 60, 2), player);
                }
            }
            case FIRE_LEAP -> {
                level.sendParticles(jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.EMBER, jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), from.x, from.y + 0.3, from.z, 24, 1.5, 0.3, 1.5, 0.05);
                prop(level, player, "lg_ember_wave", from, 2.2f, 16);
                level.playSound(null, from.x, from.y, from.z, jp.revati.skyabyss.registry.SeSounds.FIRECHARGE_USE.get(), SoundSource.PLAYERS, 1f, 0.8f);
                for (LivingEntity e : around(player, from, 3.0)) {
                    SkillActions.hit(player, e, (float) (JobActions.weaponDamage(player) * 0.7), skill);
                    e.igniteForSeconds(3);
                }
            }
            // ---- 暗殺者
            case TIDE_VEIL -> {
                Vec3 c = player.position();
                prop(level, player, "lg_tide_wave", c, 2.6f, 80);
                for (int k = 1; k <= 4; k++) {
                    SkillEffects.later(level, 20 * k, () -> {
                        level.sendParticles(jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.WATER, jp.revati.skyabyss.fx.FxParticles.Kind.SHARD), c.x, c.y + 1.5, c.z, 20, 2.0, 0.4, 2.0, 0.0);
                        for (ServerPlayer ally : level.getEntitiesOfClass(ServerPlayer.class, new AABB(c, c).inflate(4.0), ServerPlayer::isAlive)) {
                            ally.heal((float) (JobActions.weaponDamage(player) * 0.15));
                        }
                    });
                }
            }
            case WHALE_FANG -> SkillEffects.later(level, 8, () -> {
                Vec3 c = player.position();
                level.sendParticles(jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.STONE, jp.revati.skyabyss.fx.FxParticles.Kind.SHARD), c.x, c.y + 0.2, c.z, 24, 1.5, 0.2, 1.5, 0.2);
                prop(level, player, "lg_whale_wave", c, 1.8f, 12);
                for (LivingEntity e : around(player, c, 2.5)) {
                    SkillActions.hit(player, e, (float) (JobActions.weaponDamage(player) * 0.6), skill);
                    e.setDeltaMovement(e.getDeltaMovement().add(0, 0.5, 0));
                    e.hurtMarked = true;
                }
            });
            case STORM_MARK -> {
                level.sendParticles(jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.STORM, jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), from.x, from.y + 0.2, from.z, 20, 0.6, 0.1, 0.6, 0.1);
                SkillEffects.later(level, 20, () -> {
                    bolt(level, from);
                    for (LivingEntity e : around(player, from, 2.5)) {
                        SkillActions.hit(player, e, (float) (JobActions.weaponDamage(player) * 0.9), skill);
                    }
                });
            }
            case EMBER_REND -> {
                List<LivingEntity> cut = cone(player, player.position(), f, 3.5, 70);
                for (LivingEntity e : cut) {
                    e.igniteForSeconds(4);
                }
                SkillEffects.later(level, 20, () -> {
                    for (LivingEntity e : cut) {
                        if (e.isAlive()) {
                            level.sendParticles(jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.EMBER, jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), e.getX(), e.getY() + 1, e.getZ(), 10, 0.3, 0.4, 0.3, 0.02);
                            prop(level, player, "lg_ember_rise", e.position(), 0.6f, 12);
                            SkillActions.hit(player, e, (float) (JobActions.weaponDamage(player) * 0.4), skill);
                        }
                    }
                });
            }
            // ---- 呪術師
            case ROCK_SONG -> {
                Vec3 c = player.position();
                ring(level, c, 6.0, jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.STONE, jp.revati.skyabyss.fx.FxParticles.Kind.SHARD), 30);
                prop(level, player, "lg_whale_wave", c, 2.6f, 30);
                for (ServerPlayer ally : level.getEntitiesOfClass(ServerPlayer.class, new AABB(c, c).inflate(6.0), ServerPlayer::isAlive)) {
                    ally.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, 100, 0), player);
                }
            }
            case STORM_CURSE -> {
                LivingEntity mark = aimFoe(player, 16.0);
                if (mark != null) {
                    SkillEffects.later(level, 60, () -> {
                        if (!mark.isAlive()) {
                            return;
                        }
                        bolt(level, mark.position());
                        SkillActions.hit(player, mark, JobActions.spell(player, 0.8), skill);
                        List<LivingEntity> near = around(player, mark.position(), 4.0);
                        near.remove(mark);
                        for (LivingEntity e : near.subList(0, Math.min(2, near.size()))) {
                            line(level, mark.position().add(0, 1, 0), e.position().add(0, 1, 0), jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.STORM, jp.revati.skyabyss.fx.FxParticles.Kind.GLOW));
                            SkillActions.hit(player, e, JobActions.spell(player, 0.4), skill);
                        }
                    });
                }
            }
            case EMBER_LAMP -> {
                Vec3 c = player.position();
                prop(level, player, "lg_ember_wave", c, 2.6f, 100);
                for (int k = 1; k <= 5; k++) {
                    SkillEffects.later(level, 20 * k, () -> {
                        ring(level, c, 4.0, jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.EMBER, jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), 20);
                        for (LivingEntity e : around(player, c, 4.0)) {
                            SkillActions.hit(player, e, JobActions.spell(player, 0.2), skill);
                            e.igniteForSeconds(2);
                        }
                    });
                }
            }
            // ---- 巨神のヒロイック武器 (2026-10-28)
            case WHALE_TEMPER -> {
                Vec3 c = player.position();
                ring(level, c, 6.0, jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.STONE, jp.revati.skyabyss.fx.FxParticles.Kind.SHARD), 24);
                prop(level, player, "lg_whale_wave", c, 2.6f, 20);
                level.playSound(null, c.x, c.y, c.z, jp.revati.skyabyss.registry.SeSounds.AMETHYST_BLOCK_RESONATE.get(), SoundSource.PLAYERS, 1.2f, 0.6f);
                for (ServerPlayer ally : level.getEntitiesOfClass(ServerPlayer.class, new AABB(c, c).inflate(6.0), ServerPlayer::isAlive)) {
                    ally.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, 100, 0), player);
                }
            }
            case WHALE_STARFALL -> {
                LivingEntity first = aimFoe(player, SkillRules.BOLT_RANGE);
                Vec3 c = first != null ? first.position() : aimPoint(player, SkillRules.BOLT_RANGE);
                propFall(level, player, "lg_whale_fall", c, 20, 1.4f);
                SkillEffects.later(level, 20, () -> {
                    level.sendParticles(jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.STONE, jp.revati.skyabyss.fx.FxParticles.Kind.SHARD), c.x, c.y + 0.3, c.z, 24, 1.2, 0.3, 1.2, 0.2);
                    level.playSound(null, c.x, c.y, c.z, jp.revati.skyabyss.registry.SeSounds.DRIPSTONE_BLOCK_BREAK.get(), SoundSource.PLAYERS, 1.2f, 0.7f);
                    for (LivingEntity e : around(player, c, 2.5)) {
                        SkillActions.hit(player, e, JobActions.spell(player, 0.6), skill);
                        e.setDeltaMovement(e.getDeltaMovement().add(0, 0.5, 0));
                        e.hurtMarked = true;
                    }
                });
            }
            case WHALE_RIB_PIERCE -> {
                for (LivingEntity e : cone(player, player.position(), f, 14.0, 10)) {
                    level.sendParticles(jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.STONE, jp.revati.skyabyss.fx.FxParticles.Kind.SHARD), e.getX(), e.getY() + 0.2, e.getZ(), 14, 0.4, 0.2, 0.4, 0.1);
                    prop(level, player, "lg_whale_rise", e.position(), 0.6f, 12);
                    SkillActions.hit(player, e, (float) (JobActions.weaponDamage(player) * 0.4), skill);
                    e.setDeltaMovement(e.getDeltaMovement().add(0, 0.45, 0));
                    e.hurtMarked = true;
                }
            }
            case WHALE_DEEP_WARD -> {
                Vec3 c = player.position();
                ring(level, c, 5.0, jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.STONE, jp.revati.skyabyss.fx.FxParticles.Kind.SHARD), 24);
                prop(level, player, "lg_whale_wave", c, 2.6f, 40);
                level.playSound(null, c.x, c.y, c.z, jp.revati.skyabyss.registry.SeSounds.BELL_BLOCK.get(), SoundSource.PLAYERS, 1.2f, 0.5f);
                for (LivingEntity e : around(player, c, 5.0)) {
                    e.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 40, 6), player);
                }
            }
            case TIDE_STOMP -> SkillEffects.later(level, 8, () -> {
                Vec3 c = player.position();
                level.sendParticles(jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.WATER, jp.revati.skyabyss.fx.FxParticles.Kind.SMOKE), c.x, c.y + 0.3, c.z, 24, 2.5, 0.3, 2.5, 0.1);
                prop(level, player, "lg_tide_wave", c, 2.6f, 16);
                for (ServerPlayer ally : level.getEntitiesOfClass(ServerPlayer.class, new AABB(c, c).inflate(5.0), ServerPlayer::isAlive)) {
                    ally.heal((float) (JobActions.weaponDamage(player) * 0.4));
                }
            });
            case TIDE_BUBBLE -> {
                Vec3 c = aimPoint(player, 20.0);
                prop(level, player, "lg_tide_rise", c, 0.8f, 60);
                for (int k = 1; k <= 3; k++) {
                    SkillEffects.later(level, 20 * k, () -> {
                        level.sendParticles(jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.WATER, jp.revati.skyabyss.fx.FxParticles.Kind.SMOKE), c.x, c.y + 1.0, c.z, 24, 1.5, 0.6, 1.5, 0.02);
                        for (ServerPlayer ally : level.getEntitiesOfClass(ServerPlayer.class, new AABB(c, c).inflate(4.0), ServerPlayer::isAlive)) {
                            ally.heal(JobActions.spell(player, 0.15));
                        }
                    });
                }
            }
            case TIDE_CORAL_TRAP -> {
                Vec3 c = aimPoint(player, 12.0);
                level.sendParticles(jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.WATER, jp.revati.skyabyss.fx.FxParticles.Kind.SMOKE), c.x, c.y + 0.3, c.z, 24, 2.0, 0.3, 2.0, 0.1);
                prop(level, player, "lg_tide_wave", c, 2.6f, 40);
                for (LivingEntity e : around(player, c, 4.0)) {
                    Vec3 d = c.subtract(e.position()).multiply(1, 0, 1);
                    if (d.lengthSqr() > 0.01) {
                        e.setDeltaMovement(e.getDeltaMovement().add(d.normalize().scale(0.6)));
                        e.hurtMarked = true;
                    }
                    e.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 60, 2), player);
                }
            }
            case TIDE_SURF_LAMP -> {
                Vec3 c = player.position();
                prop(level, player, "lg_tide_wave", c, 2.6f, 100);
                for (int k = 1; k <= 5; k++) {
                    SkillEffects.later(level, 20 * k, () -> {
                        ring(level, c, 4.0, jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.WATER, jp.revati.skyabyss.fx.FxParticles.Kind.SHARD), 20);
                        for (ServerPlayer ally : level.getEntitiesOfClass(ServerPlayer.class, new AABB(c, c).inflate(4.0), ServerPlayer::isAlive)) {
                            ally.heal(JobActions.spell(player, 0.12));
                        }
                    });
                }
            }
            case STORM_ANVIL -> {
                Vec3 c = aimPoint(player, 5.0);
                List<LivingEntity> near = around(player, c, 5.0);
                near.sort(Comparator.comparingDouble(e -> e.distanceToSqr(c.x, c.y, c.z)));
                for (LivingEntity e : near.subList(0, Math.min(3, near.size()))) {
                    bolt(level, e.position());
                    SkillActions.hit(player, e, (float) (JobActions.weaponDamage(player) * 0.5), skill);
                }
            }
            case STORM_SURGE -> SkillEffects.later(level, 10, () -> {
                List<LivingEntity> ahead = cone(player, player.position(), flatLook(player), 7.0, 50);
                ahead.sort(Comparator.comparingDouble(e -> e.distanceToSqr(player)));
                for (LivingEntity e : ahead.subList(0, Math.min(3, ahead.size()))) {
                    line(level, player.position().add(0, 1, 0), e.position().add(0, 1, 0), jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.STORM, jp.revati.skyabyss.fx.FxParticles.Kind.GLOW));
                    prop(level, player, "lg_storm_rise", e.position(), 0.6f, 10);
                    SkillActions.hit(player, e, JobActions.spell(player, 0.4), skill);
                }
            });
            case STORM_GALE_RAIN -> {
                Vec3 c = aimPoint(player, 24.0);
                level.sendParticles(jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.STONE, jp.revati.skyabyss.fx.FxParticles.Kind.SMOKE), c.x, c.y + 0.5, c.z, 24, 3.0, 0.4, 3.0, 0.2);
                prop(level, player, "lg_storm_wave", c, 2.6f, 16);
                for (LivingEntity e : around(player, c, 5.0)) {
                    push(e, c, 1.1);
                }
                player.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED, 60, 1), player);
            }
            case STORM_BELL_PULL -> SkillEffects.later(level, 20, () -> {
                Vec3 c = player.position();
                for (LivingEntity e : around(player, c, 4.0)) {
                    bolt(level, e.position());
                    SkillActions.hit(player, e, JobActions.spell(player, 0.5), skill);
                }
            });
            case EMBER_RUSH -> {
                Vec3 to = player.position();
                for (int k = 0; k <= 4; k++) {
                    Vec3 p = from.lerp(to, k / 4.0);
                    level.sendParticles(jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.EMBER, jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), p.x, p.y + 0.2, p.z, 8, 0.6, 0.1, 0.6, 0.01);
                    prop(level, player, "lg_ember_rise", p, 0.5f, 12);
                    for (LivingEntity e : around(player, p, 2.0)) {
                        if (e.getRemainingFireTicks() <= 0) {
                            SkillActions.hit(player, e, (float) (JobActions.weaponDamage(player) * 0.3), skill);
                        }
                        e.igniteForSeconds(3);
                    }
                }
            }
            case EMBER_ASH_VEIL -> {
                Vec3 c = player.position();
                level.sendParticles(jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.MOON, jp.revati.skyabyss.fx.FxParticles.Kind.SMOKE), c.x, c.y + 1, c.z, 24, 2.5, 0.8, 2.5, 0.02);
                prop(level, player, "lg_ember_wave", c, 2.6f, 20);
                for (LivingEntity e : around(player, c, 4.0)) {
                    e.igniteForSeconds(4);
                }
            }
            case EMBER_KILN_BLINK -> {
                level.sendParticles(jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.EMBER, jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), from.x, from.y + 0.6, from.z, 24, 1.2, 0.5, 1.2, 0.05);
                level.sendParticles(jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.EMBER, jp.revati.skyabyss.fx.FxParticles.Kind.SHARD), from.x, from.y + 0.6, from.z, 6, 0.6, 0.3, 0.6, 0.0);
                prop(level, player, "lg_ember_rise", from, 1.0f, 16);
                level.playSound(null, from.x, from.y, from.z, jp.revati.skyabyss.registry.SeSounds.FIRECHARGE_USE.get(), SoundSource.PLAYERS, 1f, 0.7f);
                for (LivingEntity e : around(player, from, 3.0)) {
                    SkillActions.hit(player, e, JobActions.spell(player, 0.6), skill);
                    e.igniteForSeconds(3);
                }
            }
            case EMBER_FLARE -> {
                LivingEntity first = aimFoe(player, 24.0);
                if (first != null) {
                    Vec3 c = first.position();
                    level.sendParticles(jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.EMBER, jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), c.x, c.y + 1, c.z, 24, 1.2, 0.6, 1.2, 0.03);
                    prop(level, player, "lg_ember_rise", c, 0.9f, 14);
                    for (LivingEntity e : around(player, c, 2.5)) {
                        SkillActions.hit(player, e, (float) (JobActions.weaponDamage(player) * 0.3), skill);
                        e.igniteForSeconds(4);
                    }
                }
            }
            case EMBER_CENSER_SONG -> {
                Vec3 c = player.position();
                level.sendParticles(jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.EMBER, jp.revati.skyabyss.fx.FxParticles.Kind.SMOKE), c.x, c.y + 1, c.z, 20, 3.0, 0.5, 3.0, 0.01);
                prop(level, player, "lg_ember_wave", c, 2.6f, 40);
                for (ServerPlayer ally : level.getEntitiesOfClass(ServerPlayer.class, new AABB(c, c).inflate(6.0), ServerPlayer::isAlive)) {
                    ally.addEffect(new MobEffectInstance(MobEffects.FIRE_RESISTANCE, 160, 0), player);
                    ally.heal(JobActions.spell(player, 0.2));
                }
            }
            // ---- 六章「月」のヒロイック武器 (2026-10-31)。月の決まり (残像・満月・新月・星・影・月暈) の上乗せ
            case MOON_WANING_SPIN -> {
                Vec3 c = player.position();
                SkillEffects.later(level, 30, () -> {
                    ring(level, c, 3.5, jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.MOON, jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), 24);
                    prop(level, player, "lg_moon_wave", c, 2.6f, 14);
                    level.playSound(null, c.x, c.y, c.z, jp.revati.skyabyss.registry.SeSounds.AMETHYST_BLOCK_HIT.get(), SoundSource.PLAYERS, 1f, 0.8f);
                    for (LivingEntity e : around(player, c, 3.5)) {
                        SkillActions.hit(player, e, (float) (JobActions.weaponDamage(player) * 0.5), skill);
                    }
                });
            }
            // ---- 終章の神器 (story/finale/gear)
            case DIVINE_SKY_HAND -> {
                // 巡礼者の手: 斬った先へ、0.6 秒後に光の手が叩きつける (まわり 3)
                Vec3 c = player.position().add(f.scale(3.0));
                level.sendParticles(jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.MOON, jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), c.x, c.y + 6, c.z, 20, 0.6, 1.0, 0.6, 0.02);
                propFall(level, player, "my_sky_hand", c, 12, 1.6f);
                SkillEffects.later(level, 12, () -> {
                    level.sendParticles(jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.MOON, jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), c.x, c.y + 0.5, c.z, 1, 0, 0, 0, 0);
                    level.sendParticles(jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.STONE, jp.revati.skyabyss.fx.FxParticles.Kind.SMOKE), c.x, c.y + 0.2, c.z, 24, 1.6, 0.1, 1.6, 0.05);
                    level.playSound(null, c.x, c.y, c.z, jp.revati.skyabyss.registry.SeSounds.WARDEN_ATTACK_IMPACT.get(), SoundSource.PLAYERS, 1.0f, 1.2f);
                    for (LivingEntity e : around(player, c, 3.0)) {
                        SkillActions.hit(player, e, (float) (JobActions.weaponDamage(player) * 0.8), skill);
                        e.setDeltaMovement(e.getDeltaMovement().add(0, 0.35, 0));
                    }
                });
            }
            case DIVINE_BELL_WAVE -> {
                // 鐘: 打ったところから鐘の波が広がる (半径 6 まで。一度ずつ、鈍り 2 秒)
                Vec3 c = player.position();
                level.playSound(null, c.x, c.y, c.z, jp.revati.skyabyss.registry.SeSounds.BELL_RESONATE.get(), SoundSource.PLAYERS, 1.4f, 0.9f);
                java.util.Set<Integer> hit = new java.util.HashSet<>();
                for (int k = 1; k <= 3; k++) {
                    double rad = 2.0 * k;
                    SkillEffects.later(level, 4 * k, () -> {
                        ring(level, c, rad, jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.EMBER, jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), (int) (rad * 8));
                        prop(level, player, "lg_light_wave", c, (float) Math.min(2.6, rad * 0.6), 10);
                        for (LivingEntity e : around(player, c, rad)) {
                            if (hit.add(e.getId())) {
                                SkillActions.hit(player, e, (float) (JobActions.weaponDamage(player) * 0.5), skill);
                                e.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 40, 1), player);
                            }
                        }
                    });
                }
            }
            case DIVINE_DAWN_GAZE -> {
                // 灯の目: 落ちた所に光の筋が 2 秒回り、筋の中の敵を焼く
                Vec3 c = aimPoint(player, 24.0);
                prop(level, player, "lg_light_rise", c, 1.0f, 44);
                for (int k = 0; k < 8; k++) {
                    int step = k;
                    SkillEffects.later(level, 5 * k + 4, () -> {
                        double a = step * Math.PI / 4;
                        Vec3 d = new Vec3(Math.cos(a), 0, Math.sin(a));
                        for (double t = 0.5; t <= 6.0; t += 0.7) {
                            level.sendParticles(jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.MOON, jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), c.x + d.x * t, c.y + 0.8, c.z + d.z * t, 1, 0, 0, 0, 0);
                        }
                        for (LivingEntity e : cone(player, c, d, 6.0, 22)) {
                            SkillActions.hit(player, e, JobActions.spell(player, 0.18), skill);
                        }
                    });
                }
            }
            case DIVINE_PLUME_RAIN -> {
                // 落ち羽: 射った筋に沿って、0.5 秒後に羽根が降る (8 か所、まわり 1.5)
                Vec3 c0 = player.position();
                for (int k = 1; k <= 8; k++) {
                    Vec3 p = c0.add(f.scale(2.0 * k));
                    level.sendParticles(jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.MOON, jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), p.x, p.y + 5, p.z, 2, 0.2, 0.3, 0.2, 0.01);
                    jp.revati.skyabyss.combat.prop.AttackProps.fall(level, "my_feather", player, p, 10 + k, 6, 5f, 1.0f, 8);
                    SkillEffects.later(level, 10 + k, () -> {
                        level.sendParticles(jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.STONE, jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), p.x, p.y + 0.4, p.z, 6, 0.3, 0.2, 0.3, 0.05);
                        for (LivingEntity e : around(player, p, 1.5)) {
                            SkillActions.hit(player, e, (float) (JobActions.weaponDamage(player) * 0.3), skill);
                        }
                    });
                }
            }
            case DIVINE_REWIND_LUNGE -> {
                // 巻き戻り: 1 秒後に、同じ道筋をもう一度踏み込みの残像が走る (道のまわり 1.6 の敵に)
                Vec3 a0 = from;
                Vec3 a1 = player.position();
                SkillEffects.later(level, 20, () -> {
                    Vec3 d = a1.subtract(a0);
                    double len = Math.max(1.0, d.length());
                    level.playSound(null, a0.x, a0.y, a0.z, jp.revati.skyabyss.registry.SeSounds.RESPAWN_ANCHOR_DEPLETE.value(), SoundSource.PLAYERS, 0.6f, 1.6f);
                    prop(level, player, "my_rewind", a0, 1.0f, 16);
                    java.util.Set<Integer> hit = new java.util.HashSet<>();
                    for (double t = 0; t <= len; t += 0.8) {
                        Vec3 p = a0.add(d.normalize().scale(t));
                        level.sendParticles(jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.EMBER, jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), p.x, p.y + 1, p.z, 2, 0.1, 0.3, 0.1, 0.01);
                        for (LivingEntity e : around(player, p, 1.6)) {
                            if (hit.add(e.getId())) {
                                SkillActions.hit(player, e, (float) (JobActions.weaponDamage(player) * 0.6), skill);
                            }
                        }
                    }
                });
            }
            case DIVINE_PROMISE_CIRCLE -> {
                // 盾の円: 唄った所に 6 秒、半径 4 の円。円の内の仲間は受ける傷 ×0.6 (story/finale/gear/DivineGearEvents)
                Vec3 c = player.position();
                jp.revati.skyabyss.story.finale.gear.DivineGearEvents.addCircle(level, c, 4.0, 120);
                prop(level, player, "lg_light_wave", c, 2.6f, 120);
                for (int k = 0; k < 6; k++) {
                    SkillEffects.later(level, 20 * k, () -> ring(level, c, 4.0, jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.MOON, jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), 28));
                }
                level.playSound(null, c.x, c.y, c.z, jp.revati.skyabyss.registry.SeSounds.BEACON_POWER_SELECT.get(), SoundSource.PLAYERS, 1.0f, 1.4f);
            }
            case MOON_FULL_BURST -> SkillEffects.later(level, 6, () -> {
                Vec3 c = player.position();
                ring(level, c, 5.0, jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.MOON, jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), 32);
                prop(level, player, "lg_moon_wave", c, 2.6f, 14);
                prop(level, player, "lg_moon_rise", c, 1.0f, 14);
                level.sendParticles(jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.MOON, jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), c.x, c.y + 1, c.z, 1, 0, 0, 0, 0);
                level.playSound(null, c.x, c.y, c.z, jp.revati.skyabyss.registry.SeSounds.AMETHYST_BLOCK_RESONATE.get(), SoundSource.PLAYERS, 1.2f, 0.6f);
                for (LivingEntity e : around(player, c, 5.0)) {
                    SkillActions.hit(player, e, (float) (JobActions.weaponDamage(player) * 0.4), skill);
                    push(e, c, 1.0);
                }
            });
            case MOON_NEW_DUST -> {
                Vec3 c = aimPoint(player, 20.0);
                level.sendParticles(jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.ABYSS, jp.revati.skyabyss.fx.FxParticles.Kind.SHARD), c.x, c.y + 0.2, c.z, 24, 2.0, 0.1, 2.0, 0.01);
                prop(level, player, "lg_moon_wave", c, 2.6f, 30);
                for (LivingEntity e : around(player, c, 4.0)) {
                    SkillActions.hit(player, e, JobActions.spell(player, 0.3), skill);
                    e.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 60, 3), player);
                }
            }
            case MOON_STARFALL_SNARE -> {
                LivingEntity first = aimFoe(player, 24.0);
                Vec3 c = first != null ? first.position() : aimPoint(player, 24.0);
                level.sendParticles(jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.MOON, jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), c.x, c.y + 6, c.z, 8, 0.2, 0.5, 0.2, 0.01);
                propFall(level, player, "lg_moon_fall", c, 16, 1.2f);
                SkillEffects.later(level, 16, () -> {
                    level.sendParticles(jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.MOON, jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), c.x, c.y + 0.3, c.z, 24, 1.0, 0.2, 1.0, 0.06);
                    level.playSound(null, c.x, c.y, c.z, jp.revati.skyabyss.registry.SeSounds.AMETHYST_CLUSTER_BREAK.get(), SoundSource.PLAYERS, 1f, 1.2f);
                    for (LivingEntity e : around(player, c, 2.5)) {
                        SkillActions.hit(player, e, (float) (JobActions.weaponDamage(player) * 0.5), skill);
                    }
                });
            }
            case MOON_UMBRA_TWIN -> SkillEffects.later(level, 10, () -> {
                List<LivingEntity> ahead = cone(player, player.position(), flatLook(player), 4.0, 60);
                ahead.sort(Comparator.comparingDouble(e -> e.distanceToSqr(player)));
                if (!ahead.isEmpty()) {
                    LivingEntity e = ahead.get(0);
                    level.sendParticles(jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.EMBER, jp.revati.skyabyss.fx.FxParticles.Kind.SMOKE), e.getX(), e.getY(0.5), e.getZ(), 16, 0.3, 0.4, 0.3, 0.02);
                    prop(level, player, "lg_moon_rise", e.position(), 0.8f, 12);
                    SkillActions.hit(player, e, (float) (JobActions.weaponDamage(player) * 0.6), skill);
                }
            });
            case MOON_HALO_CURSE -> {
                Vec3 c = player.position();
                prop(level, player, "lg_moon_wave", c, 2.6f, 90);
                for (int k = 1; k <= 4; k++) {
                    SkillEffects.later(level, 20 * k, () -> {
                        ring(level, c, 6.0, jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.MOON, jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), 20);
                        for (ServerPlayer ally : level.getEntitiesOfClass(ServerPlayer.class, new AABB(c, c).inflate(6.0), ServerPlayer::isAlive)) {
                            ally.heal(JobActions.spell(player, 0.15));
                        }
                    });
                }
            }
            default -> {
            }
        }
    }

    // ---------------------------------------------------------------- 形 (2026-11-12。巨神の系統ごとの模型 lg_<系統>_<rise|wave|fall>)
    static void prop(ServerLevel level, ServerPlayer p, String kind, Vec3 at, float size, int linger) {
        jp.revati.skyabyss.combat.prop.AttackProps.here(level, kind, p, at, size, linger);
    }

    static void propFall(ServerLevel level, ServerPlayer p, String kind, Vec3 at, int warn, float size) {
        jp.revati.skyabyss.combat.prop.AttackProps.fall(level, kind, p, at, warn, 8, 7f, size, 10);
    }

    // 向き dir に直交する横一列に n 本 (水の壁など)
    static void propLine(ServerLevel level, ServerPlayer p, String kind, Vec3 c, Vec3 dir, int n, double gap, float size, int linger) {
        Vec3 side = new Vec3(-dir.z, 0, dir.x);
        for (int k = 0; k < n; k++) {
            prop(level, p, kind, c.add(side.scale((k - (n - 1) / 2.0) * gap)), size, linger);
        }
    }

    // ---------------------------------------------------------------- 道具
    static Vec3 flatLook(ServerPlayer player) {
        Vec3 l = player.getLookAngle().multiply(1, 0, 1);
        return l.lengthSqr() < 1.0E-4 ? new Vec3(0, 0, 1) : l.normalize();
    }

    static List<LivingEntity> around(ServerPlayer player, Vec3 c, double r) {
        return new java.util.ArrayList<>(player.serverLevel().getEntitiesOfClass(LivingEntity.class, new AABB(c, c).inflate(r, 2.5, r),
                e -> e.isAlive() && e != player && SkillActions.isFoe(player, e) && e.position().distanceToSqr(c) <= r * r + 4));
    }

    static List<LivingEntity> cone(ServerPlayer player, Vec3 c, Vec3 dir, double r, double halfDeg) {
        double cos = Math.cos(Math.toRadians(halfDeg));
        List<LivingEntity> out = around(player, c, r);
        out.removeIf(e -> {
            Vec3 d = e.position().subtract(c).multiply(1, 0, 1);
            return d.lengthSqr() > 0.25 && d.normalize().dot(dir) < cos;
        });
        return out;
    }

    // 見ている先の地面 (届かなければ届く所)
    static Vec3 aimPoint(ServerPlayer player, double range) {
        Vec3 eye = player.getEyePosition();
        Vec3 end = eye.add(player.getLookAngle().scale(range));
        var hit = player.level().clip(new ClipContext(eye, end, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player));
        return hit.getType() == HitResult.Type.MISS ? end : hit.getLocation();
    }

    // 見ている先の最初の敵 (壁で止まる)
    static LivingEntity aimFoe(ServerPlayer player, double range) {
        Vec3 eye = player.getEyePosition();
        Vec3 stop = aimPoint(player, range);
        var hit = net.minecraft.world.entity.projectile.ProjectileUtil.getEntityHitResult(player, eye, stop, new AABB(eye, stop).inflate(1.0),
                e -> e instanceof LivingEntity le && le.isAlive() && e != player && SkillActions.isFoe(player, e), eye.distanceToSqr(stop));
        return hit != null && hit.getEntity() instanceof LivingEntity le ? le : null;
    }

    static void push(LivingEntity e, Vec3 from, double strength) {
        Vec3 d = e.position().subtract(from).multiply(1, 0, 1);
        if (d.lengthSqr() > 1.0E-4) {
            e.setDeltaMovement(e.getDeltaMovement().add(d.normalize().scale(strength).add(0, 0.2, 0)));
            e.hurtMarked = true;
        }
    }

    static void bolt(ServerLevel level, Vec3 at) {
        jp.revati.skyabyss.combat.prop.AttackProps.here(level, "lg_storm_rise", null, at, 0.8f, 10);
        LightningBolt b = EntityType.LIGHTNING_BOLT.create(level);
        if (b != null) {
            b.moveTo(at.x, at.y, at.z);
            b.setVisualOnly(true);
            level.addFreshEntity(b);
        }
    }

    static void ring(ServerLevel level, Vec3 c, double r, ParticleOptions p, int n) {
        for (int i = 0; i < n; i++) {
            double a = i * Math.PI * 2 / n;
            level.sendParticles(jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.STONE, jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), c.x + Math.cos(a) * r, c.y + 0.2, c.z + Math.sin(a) * r, 1, 0.05, 0.05, 0.05, 0.01);
        }
    }

    static void line(ServerLevel level, Vec3 a, Vec3 b, ParticleOptions p) {
        Vec3 d = b.subtract(a);
        int n = Math.max(1, (int) (d.length() / 0.4));
        for (int i = 0; i <= n; i++) {
            Vec3 q = a.add(d.scale(i / (double) n));
            level.sendParticles(jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.STONE, jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), q.x, q.y, q.z, 1, 0.02, 0.02, 0.02, 0.0);
        }
    }

    // 前に立つ水の壁 (向き dir に直交する横一列)
    static void wall(ServerLevel level, Vec3 c, Vec3 dir, ParticleOptions p) {
        Vec3 side = new Vec3(-dir.z, 0, dir.x);
        for (int i = -6; i <= 6; i++) {
            Vec3 q = c.add(side.scale(i * 0.4));
            level.sendParticles(jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.STONE, jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), q.x, q.y + 0.5, q.z, 4, 0.1, 0.6, 0.1, 0.05);
        }
    }
}
