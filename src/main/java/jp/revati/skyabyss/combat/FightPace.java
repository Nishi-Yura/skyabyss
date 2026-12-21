package jp.revati.skyabyss.combat;

import net.minecraft.world.entity.LivingEntity;

// 主の戦いの長さの目安の掛け目 (docs/design/47 の 1)。2026-12-21 の作り直し (崩し主役・致命・勢い・回避・弾き・連撃) の前の長さに掛ける。
// 想定の人 (BreakModel の MOMENTUM_MEAN・EVADE_FILL・致命) で、作り直し前の長さ × LENGTH になるよう、主の最大体力に pace を掛ける。
// 見切り・弾き・勢いを使わない人は、作り直し前とほぼ同じ長さになる (うまいほど早い)。
// HP_* は scratch の見積もり (作り直し前の BreakModel と今の BreakModel を同じ削りで比べ、LENGTH 倍になる体力の倍率) で出した値
public final class FightPace {
    public static final double LENGTH = 0.6;
    // hearts only: 0.8. Their moves are long (55-80 tick), so shorter gaps alone cannot keep the miss weight at 0.6 (12/21: 0.8 with TEMPO is the closest that passes)
    public static final double LENGTH_HEART = 0.8;
    public static final double HP_HEART = 2.67;
    // 長い戦い (心臓・月・雲海・塔・心臓の番人。作り直し前に一人 150 秒以上)
    public static final double HP_LONG = 2.1;
    // 中ボス (作り直し前に一人 60〜90 秒)
    public static final double HP_MID = 1.84;
    // 名のある敵とそのほかの主 (作り直し前に一人 30〜45 秒)
    public static final double HP_SHORT = 1.68;
    public static final String FACTOR = "pace";
    // 心臓の技と技のあいだの間 (tick) の掛け目。戦いが短くなっても、避けそこねの重さ (HeartBalance の「8 割避ける人は補給だけでは生き残れない」) を保つ。
    // 2026-12-21 のユーザーの選び「心臓の攻撃の間を詰める」
    // phase 1, 2, 3, fury. The last two stay close so fury is still clearly faster than phase 3
    public static final double[] TEMPO = {0.5, 0.45, 0.75, 1.0};

    private FightPace() {
    }

    // 作り直し前の目安の秒を、今の目安の秒へ
    public static double seconds(double before) {
        return before * LENGTH;
    }

    // 心臓の技のあいだの間 (tick)
    public static int gap(int ticks, int phase) {
        return Math.max(4, (int) Math.round(ticks * TEMPO[Math.max(0, Math.min(TEMPO.length - 1, phase))]));
    }

    public static double[] heartBand(double lo, double hi) {
        return new double[] {lo * LENGTH_HEART, hi * LENGTH_HEART};
    }

    public static double[] band(double lo, double hi) {
        return new double[] {lo * LENGTH, hi * LENGTH};
    }

    // 主の種類ごとに、作るところで一度掛ける (心臓・番人 = 長い、PartyScale.resist の主 = 長い、中ボス = 中、名のある敵 = 短い)。
    // 初代の空見と壊すのが目的の的には掛けない
    public static void apply(LivingEntity boss, double k) {
        if (boss instanceof jp.revati.skyabyss.story.finale.mob.FounderBoss || boss.getTags().contains(BossOpenings.NO_GUARD_TAG)) {
            return;
        }
        Hardness.set(boss, FACTOR, k);
    }
}
