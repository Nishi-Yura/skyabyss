package jp.revati.skyabyss.combat;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

import com.mojang.authlib.GameProfile;

import jp.revati.skyabyss.SelfTestRunner.Step;
import jp.revati.skyabyss.SkyAbyss;
import net.minecraft.core.BlockPos;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Zombie;
import net.neoforged.neoforge.common.util.FakePlayer;
import net.neoforged.neoforge.common.util.FakePlayerFactory;

// 人の動きと崩しの作り直し (docs/design/47 の 1.1・1.2・2.1) の自己テスト。段の名前は "combat moves"。
//  - 致命: 崩れた主に重い一撃を当てると、最大体力の Deathblow.SHARE が一度に減る。崩れ一回に一度。軽い一撃は致命にならない
//  - 見切り: 回避の無敵の間の敵の傷は消え、主の崩しゲージに Dodge.FILL 溜まり、勢いが上がる。環境の傷は消えない
//  - 弾き: 構えた瞬間の傷は消え、崩しゲージに Guard.PARRY_FILL。弾きの間を過ぎた構えは傷を減らすだけ
//  - 勢い: 殴られると半分。段の掛け目は 1 + 0.2 × 段
//  - 見積もり: 想定の人 (BreakModel) は見切り・勢いを使わない人より短い
public final class CombatMovesSelfTest {
    private CombatMovesSelfTest() {
    }

    public static List<Step> steps() {
        return List.of(Step.once("combat moves", CombatMovesSelfTest::run));
    }

    private static void run(MinecraftServer server) {
        List<String> f = new ArrayList<>();
        ServerLevel over = server.overworld();
        FakePlayer a = FakePlayerFactory.get(over, new GameProfile(UUID.fromString("7a0b1d00-0000-4000-8000-0000000c0c01"), "moves_a"));
        BlockPos at = over.getSharedSpawnPos().above(46);
        Zombie z = EntityType.ZOMBIE.create(over);
        MeleeHits.testAllowFake = true;
        try {
            if (z == null) {
                f.add("could not make a zombie");
                return;
            }
            BossOpenings.plantedForTest = e -> e == z;
            z.setPos(at.getX() + 0.5, at.getY(), at.getZ() + 0.5);
            z.setNoAi(true);
            z.getAttribute(Attributes.MAX_HEALTH).setBaseValue(1000);
            z.setHealth(1000);
            over.addFreshEntity(z);
            a.setPos(at.getX() + 0.5, at.getY(), at.getZ() - 1.5);
            a.setHealth(a.getMaxHealth());
            BreakGauge.forget(z);
            Momentum.forget(a);
            Dodge.forget(a);
            Guard.forget(a);

            // 致命
            BreakGauge.add(z, BreakGauge.size(z, 0) + 1);
            if (!BreakGauge.broken(z)) {
                f.add("the gauge did not break when filled");
            }
            float h0 = z.getHealth();
            MeleeHits.during(a, 0.5f, () -> z.hurt(a.damageSources().playerAttack(a), 1f));
            float lightCut = h0 - z.getHealth();
            if (lightCut > 10f) {
                f.add("a light hit dealt a deathblow (" + lightCut + ")");
            }
            float h1 = z.getHealth();
            z.invulnerableTime = 0;
            MeleeHits.during(a, 1f, () -> z.hurt(a.damageSources().playerAttack(a), 1f));
            float cut = h1 - z.getHealth();
            double want = z.getMaxHealth() * Deathblow.SHARE;
            if (cut < want * 0.95 || cut > want * 1.2) {
                f.add(String.format("a heavy hit on a broken boss took %.1f (want about %.1f)", cut, want));
            }
            float h2 = z.getHealth();
            z.invulnerableTime = 0;
            MeleeHits.during(a, 1f, () -> z.hurt(a.damageSources().playerAttack(a), 1f));
            if (h2 - z.getHealth() > want * 0.5) {
                f.add("a second deathblow landed in the same break");
            }

            // 見切り
            BreakGauge.forget(z);
            Momentum.forget(a);
            Dodge.grantForTest(a);
            double fill0 = BreakGauge.fill(z);
            if (!Dodge.absorbs(a, z.damageSources().mobAttack(z))) {
                f.add("a foe's hit landed inside the dodge i-frames");
            }
            if (BreakGauge.fill(z) - fill0 < Dodge.FILL * 0.95) {
                f.add("a perfect dodge did not fill the boss gauge (" + BreakGauge.fill(z) + ")");
            }
            if (Momentum.value(a) < Momentum.PERFECT_DODGE) {
                f.add("a perfect dodge did not raise momentum (" + Momentum.value(a) + ")");
            }
            if (Dodge.absorbs(a, a.damageSources().fall())) {
                f.add("fall damage was dodged");
            }

            // 勢いは殴られると半分
            Dodge.forget(a);
            int m0 = Momentum.value(a);
            Momentum.onHurt(a);
            if (Momentum.value(a) > m0 / 2) {
                f.add("momentum did not halve on a hit (" + m0 + " -> " + Momentum.value(a) + ")");
            }
            a.setHealth(a.getMaxHealth());

            // 弾き
            BreakGauge.forget(z);
            Guard.forceForTest(a, 0);
            a.setYRot(0f);
            a.setPos(z.getX(), z.getY(), z.getZ() - 1.5);
            if (Guard.absorb(a, z.damageSources().mobAttack(z), 6f) > 0f) {
                f.add("a parry did not cancel the hit");
            }
            if (BreakGauge.fill(z) < Guard.PARRY_FILL * 0.95) {
                f.add("a parry did not fill the boss gauge (" + BreakGauge.fill(z) + ")");
            }
            // 同じ弾きの間に続けて当たる技: 傷は消えるが、崩しは一度分だけ
            if (Guard.absorb(a, z.damageSources().mobAttack(z), 6f) > 0f || Guard.absorb(a, z.damageSources().mobAttack(z), 6f) > 0f) {
                f.add("a repeated hit inside the parry window was not cancelled");
            }
            if (BreakGauge.fill(z) > Guard.PARRY_FILL * 1.5) {
                f.add("one parry filled the boss gauge more than once (" + BreakGauge.fill(z) + ")");
            }
            Guard.forceForTest(a, Guard.PARRY_TICKS + 4);
            float taken = Guard.absorb(a, z.damageSources().mobAttack(z), 6f);
            if (taken <= 0 || taken >= 6f * 0.95f) {
                f.add("a late guard should cut but not cancel the hit (took " + taken + ")");
            }
            Guard.forget(a);
            a.setHealth(a.getMaxHealth());

            // 構え直しの待ち: 解いてすぐの構えは受けない。押したままの送り直し (fresh でない) は受けるが、弾きの間は開けない
            net.minecraft.world.item.ItemStack before = a.getMainHandItem().copy();
            a.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, new net.minecraft.world.item.ItemStack(jp.revati.skyabyss.registry.ModItems.WATERWAY_FANG.get()));
            Guard.set(a, true, true);
            if (!Guard.guarding(a)) {
                f.add("a fresh guard was not taken");
            }
            Guard.set(a, false, true);
            Guard.set(a, true, true);
            if (Guard.guarding(a)) {
                f.add("a guard inside REGUARD was taken");
            }
            Guard.forget(a);
            Guard.set(a, true, false);
            if (!Guard.guarding(a)) {
                f.add("a resent guard was not taken");
            } else if (Guard.absorb(a, z.damageSources().mobAttack(z), 6f) <= 0f) {
                f.add("a resent guard opened a parry window");
            }
            Guard.forget(a);
            a.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, before);
            a.setHealth(a.getMaxHealth());

            // 見積もり: 想定の人は、見切り・勢いを使わない人より短い
            // 連撃と強攻撃
            if (Math.abs(MeleeHits.stepWeight(0, 3) - 0.7f) > 1e-4 || Math.abs(MeleeHits.stepWeight(1, 3) - 0.85f) > 1e-4
                    || Math.abs(MeleeHits.stepWeight(2, 3) - 1.45f) > 1e-4 || Math.abs(MeleeHits.stepWeight(1, 2) - 1.3f) > 1e-4
                    || !MeleeHits.finisher(2, 3) || MeleeHits.finisher(0, 3)) {
                f.add("combo step weights are not 0.7/0.85/1.45 and 0.8/1.3");
            }
            BreakGauge.forget(z);
            z.setHealth(1000);
            float[] dealt = new float[3];
            double[] filled = new double[3];
            float[][] kinds = {{0.7f, 0, 0}, {1.45f, 1, 0}, {MeleeHits.STRONG, 1, 1}};
            for (int i = 0; i < 3; i++) {
                float[] k = kinds[i];
                BreakGauge.forget(z);
                z.invulnerableTime = 0;
                float hb = z.getHealth();
                MeleeHits.duringStep(a, k[0], k[1] > 0, k[2] > 0, () -> z.hurt(a.damageSources().playerAttack(a), 10f));
                dealt[i] = hb - z.getHealth();
                filled[i] = BreakGauge.fill(z);
                boolean[] seen = {false, false};
                MeleeHits.duringStep(a, k[0], k[1] > 0, k[2] > 0, () -> {
                    seen[0] = MeleeHits.weakHit(a);
                    seen[1] = MeleeHits.fullHit(a);
                });
                if (seen[0] || seen[1] != (k[1] > 0)) {
                    f.add("combo hit " + i + ": weak=" + seen[0] + " heavy=" + seen[1] + " (light steps must keep gear effects; only finishers/heavy count as heavy)");
                }
            }
            if (dealt[0] <= 0 || Math.abs(dealt[1] / dealt[0] - 1.45f / 0.7f) > 0.15 || Math.abs(dealt[2] / dealt[0] - MeleeHits.STRONG / 0.7f) > 0.2) {
                f.add("combo damage does not follow the step weights (" + dealt[0] + ", " + dealt[1] + ", " + dealt[2] + ")");
            }
            if (!(filled[0] > 0 && filled[1] > filled[0] * 1.4 && filled[2] > filled[1] * 1.3)) {
                f.add("break fill should rise light < finisher < heavy (" + filled[0] + ", " + filled[1] + ", " + filled[2] + ")");
            }
            BreakGauge.forget(z);
            z.setHealth(1000);

            // 回復は重い一撃だけ
            boolean[] heal = new boolean[2];
            MeleeHits.duringStep(a, 0.7f, false, false, () -> heal[0] = MeleeHits.healBlocked());
            MeleeHits.duringStep(a, 1.45f, true, false, () -> heal[1] = MeleeHits.healBlocked());
            if (!heal[0] || heal[1]) {
                f.add("light combo steps must not heal, finishers must (blocked: light " + heal[0] + ", finisher " + heal[1] + ")");
            }

            // 連撃の間と強攻撃の長押し (サーバーの受け口)
            a.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, new net.minecraft.world.item.ItemStack(jp.revati.skyabyss.registry.ModItems.WATERWAY_FANG.get()));
            if (!jp.revati.skyabyss.weapon.WeaponStrikes.combo(a.getMainHandItem())) {
                f.add("the waterway fang should be a combo weapon");
            } else {
                var ms = jp.revati.skyabyss.weapon.WeaponStrikes.setOfAny(a.getMainHandItem());
                int dur = ms.durationFor(a.getAttributeValue(Attributes.ATTACK_SPEED));
                int gap = jp.revati.skyabyss.weapon.WeaponStrikes.comboGap(a, dur);
                int slack = jp.revati.skyabyss.weapon.WeaponStrikes.SLACK;
                jp.revati.skyabyss.weapon.WeaponStrikes.forgetSwing(a);
                long t = 1000;
                boolean first = jp.revati.skyabyss.weapon.WeaponStrikes.acceptForTest(a, false, t);
                boolean early = jp.revati.skyabyss.weapon.WeaponStrikes.acceptForTest(a, false, t + gap - slack - 2);
                boolean onTime = jp.revati.skyabyss.weapon.WeaponStrikes.acceptForTest(a, false, t + gap);
                boolean heavyEarly = jp.revati.skyabyss.weapon.WeaponStrikes.acceptForTest(a, true, t + gap + gap);
                boolean heavyOk = jp.revati.skyabyss.weapon.WeaponStrikes.acceptForTest(a, true, t + gap + gap + jp.revati.skyabyss.weapon.WeaponStrikes.heavyTicks(gap));
                if (!first || early || !onTime || heavyEarly || !heavyOk) {
                    f.add("combo timing: first " + first + ", early " + early + ", on time " + onTime + ", heavy early " + heavyEarly + ", heavy ok " + heavyOk);
                }
                // 同じ敵を殴れる間が連撃の間より短い (でないと段が空振る)
                if (MeleeHits.cooldown(a) > gap - slack) {
                    f.add("per-foe hit cooldown " + MeleeHits.cooldown(a) + " is longer than the combo gap " + gap);
                }
                // 毎秒の傷: 連撃 (平均の重み / 間) は前の満ちた一撃の速さ (1 / 攻撃の間 0.9) と同じくらい
                float delay = a.getCurrentItemAttackStrengthDelay();
                double mean = 0;
                for (int i = 0; i < ms.steps.size(); i++) {
                    mean += MeleeHits.stepWeight(i, ms.steps.size());
                }
                mean /= ms.steps.size();
                double ratio = (mean / gap) / (1.0 / Math.max(dur, delay * 0.9));
                double heavyRatio = 0;
                // 攻撃の速さ 0.5〜4 の武器で、強攻撃だけを繰り返したときの毎秒の傷 (前の満ちた一撃の何倍か)
                for (double as = 0.5; as <= 4.01; as += 0.1) {
                    int d = Math.max(jp.revati.skyabyss.weapon.MoveSet.MIN_TICKS, Math.min(jp.revati.skyabyss.weapon.MoveSet.MAX_TICKS, Math.round((float) (jp.revati.skyabyss.weapon.MoveSet.TICKS_AT_SPEED_1 / as))));
                    double dl = 20.0 / as;
                    int g = Math.max(d, (int) Math.round(dl * jp.revati.skyabyss.weapon.WeaponStrikes.GAP_SHARE));
                    double old = 1.0 / Math.max(d, dl * 0.9);
                    heavyRatio = Math.max(heavyRatio, (MeleeHits.STRONG / (g + jp.revati.skyabyss.weapon.WeaponStrikes.heavyTicks(g))) / old);
                }
                jp.revati.skyabyss.SkyAbyss.LOGGER.info("[selftest] combat moves: gap {} dur {} delay {} combo dps x{} heavy-only dps x{}", gap, dur, delay,
                        String.format("%.2f", ratio), String.format("%.2f", heavyRatio));
                if (ratio < 0.9 || ratio > 1.15 || heavyRatio > 1.25) {
                    f.add("combo damage per second x" + ratio + " / heavy-only x" + heavyRatio + " vs the old full-charge loop");
                }
                jp.revati.skyabyss.weapon.WeaponStrikes.forgetSwing(a);
            }
            a.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, net.minecraft.world.item.ItemStack.EMPTY);

            BreakModel.Fight good = BreakModel.fight(2000, 10, 0.55);
            BreakModel.Fight plain = BreakModel.fight(2000, 10, 0.55, 1.0, 0.0, Deathblow.SHARE);
            if (good.seconds() >= plain.seconds() * 0.85) {
                f.add(String.format("the expected player is not clearly faster (%.0f s vs %.0f s)", good.seconds(), plain.seconds()));
            }
        } finally {
            MeleeHits.testAllowFake = false;
            BossOpenings.plantedForTest = null;
            if (z != null) {
                BreakGauge.forget(z);
                z.discard();
            }
            Momentum.forget(a);
            Dodge.forget(a);
            Guard.forget(a);
            if (f.isEmpty()) {
                SkyAbyss.LOGGER.info("SELFTEST combat moves PASSED (deathblow once per break on heavy hits, perfect dodge cancels foe hits and fills the gauge, parry, late guard cuts, momentum halves on hit, model rewards skill)");
            } else {
                f.forEach(m -> SkyAbyss.LOGGER.error("SELFTEST combat moves FAILED: {}", m));
            }
        }
    }
}
