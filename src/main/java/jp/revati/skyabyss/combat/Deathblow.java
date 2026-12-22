package jp.revati.skyabyss.combat;

import jp.revati.skyabyss.util.Players;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;

// 致命の一撃 (docs/design/47 の 2.1)。主が崩れている間に、その崩れで最初に当たった重い一撃 (連撃の締め・強攻撃・満ちた矢・技) が致命になる。
//   主の最大体力の SHARE を一度に削る (倍率・勢いは掛けない)。人数が何人でも、崩れ一回に一度 (最初の人だけ)
//   心臓は体力の次の段階の境で止める (段階の変わり目を飛ばさない)。主が傷を受けない間 (領域など) は入らない (その一撃が通ったときだけ呼ばれる)
//   壊すのが目的の的 (skyabyss_no_guard。BossOpenings.planted が外す) と初代の空見 (53 の「強さは増やさない」) には致命はない
public final class Deathblow {
    public static final double SHARE = 0.20;
    public static final int HITSTOP = 6;

    private Deathblow() {
    }

    // この一撃は重い一撃か (致命になれる)
    public static boolean heavy(Player attacker, Entity direct) {
        if (MeleeHits.fullHit(attacker) && direct == attacker) {
            return true;
        }
        if (direct instanceof net.minecraft.world.entity.projectile.AbstractArrow arrow && arrow.isCritArrow()) {
            return true;
        }
        return jp.revati.skyabyss.rpg.skill.SkillActions.dealing() != null && !jp.revati.skyabyss.rpg.skill.SkillActions.riderless();
    }

    public static boolean allowed(LivingEntity boss) {
        return !(boss instanceof jp.revati.skyabyss.story.finale.mob.FounderBoss);
    }

    // 削る量 (心臓は次の段階の境まで)。0 なら削らない
    static float chunk(LivingEntity boss) {
        float hp = boss.getHealth();
        float want = (float) (boss.getMaxHealth() * SHARE);
        if (!(boss instanceof jp.revati.skyabyss.entity.HeartBoss h) || want >= hp) {
            return want;
        }
        int cur = h.phaseForHealth();
        boss.setHealth(hp - want);
        boolean crosses = h.phaseForHealth() > cur;
        boss.setHealth(hp);
        if (!crosses) {
            return want;
        }
        // 境を探す: lo は段階が変わる体力、hi は変わらない体力
        float lo = hp - want;
        float hi = hp;
        for (int i = 0; i < 16; i++) {
            float mid = (lo + hi) / 2f;
            boss.setHealth(mid);
            if (h.phaseForHealth() > cur) {
                lo = mid;
            } else {
                hi = mid;
            }
        }
        boss.setHealth(hp);
        return hp - lo;
    }

    // 致命を入れる。入れたら true
    public static boolean deliver(LivingEntity boss, ServerPlayer by) {
        if (!allowed(boss) || !boss.isAlive()) {
            return false;
        }
        float cut = chunk(boss);
        if (cut <= 0) {
            return false;
        }
        float left = boss.getHealth() - cut;
        if (left <= 0) {
            boss.invulnerableTime = 0;
            boss.setHealth(1f);
            boss.hurt(by.damageSources().playerAttack(by), 1.0E6f);
        } else {
            boss.setHealth(left);
        }
        Momentum.add(by, Momentum.DEATHBLOW);
        show(boss, by);
        return true;
    }

    static void show(LivingEntity boss, ServerPlayer by) {
        if (!(boss.level() instanceof ServerLevel level)) {
            return;
        }
        level.playSound(null, boss.getX(), boss.getY(), boss.getZ(), jp.revati.skyabyss.registry.SeSounds.BELL_RESONATE.get(), SoundSource.PLAYERS, 2.0f, 0.5f);
        level.playSound(null, boss.getX(), boss.getY(), boss.getZ(), jp.revati.skyabyss.registry.SeSounds.ANVIL_LAND.get(), SoundSource.PLAYERS, 1.0f, 0.5f);
        double y = boss.getY() + boss.getBbHeight() * 0.6;
        for (ServerPlayer p : Players.snapshot(level.players())) {
            if (p.distanceToSqr(boss) < 96 * 96) {
                level.sendParticles(p, jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.MOON, jp.revati.skyabyss.fx.FxParticles.Kind.SHARD), true,
                        boss.getX(), y, boss.getZ(), 40, boss.getBbWidth() * 0.5, boss.getBbHeight() * 0.35, boss.getBbWidth() * 0.5, 0.6);
                CombatFx.send(p, CombatFx.DEATHBLOW, boss.getId(), p == by);
            }
        }
    }
}
