package jp.revati.skyabyss.combat;

// 崩しゲージを入れた戦いの長さの見積もり (docs/design/47 の 1・2.1。ゲームの状態に触れない計算だけ)。
// 主の体力 maxHp を、倍率 1 のときの 1 秒あたりの削り hps (殴っていられる割合 uptime をもう掛けた値) で削るとき、
//   ふだん: 削り ×BreakGauge.NORMAL × 勢いの平均 MOMENTUM_MEAN。与えた傷 × FILL_MEAN だけゲージが溜まり、見切り・弾きで大きさの EVADE_FILL が溜まる
//   崩れ: 満ちたとき致命 (Deathblow.SHARE × maxHp) を一度。BreakGauge.BREAK_TICKS のあいだ削り ×BreakGauge.BROKEN。主が止まるので殴っていられる割合は BREAK_UPTIME
//   ゲージの大きさ: maxHp × BreakGauge.SIZE × BreakGauge.GROW[崩れた回数]
// 仕掛け (心臓の領域) で溜まる半分は入れない (その分、実際の戦いは少し短い)。
// 呼ぶ側は maxHp に FightPace の体力の倍率を掛けておく (想定の人で、作り直し前の長さ × FightPace.LENGTH)
public final class BreakModel {
    private BreakModel() {
    }

    // 溜まりの平均の掛け目: 重い一撃は ×1、技のあとの隙 (×3) に入る傷を 3 割とみる (0.3 × 3 + 0.7 × 1)
    public static final double FILL_MEAN = 1.6;
    // 崩れて止まった主を殴っていられる割合
    public static final double BREAK_UPTIME = 0.85;
    // 想定の人の勢いの平均の掛け目 (Momentum。段 1〜2 あたり)
    public static final double MOMENTUM_MEAN = 1.3;
    // 想定の人が見切り・弾きで溜める、ゲージの大きさの割合 (一回の崩れまでに)
    public static final double EVADE_FILL = 0.25;

    public record Fight(double seconds, int breaks) {
    }

    // 想定の人
    public static Fight fight(double maxHp, double hps, double uptime) {
        return fight(maxHp, hps, uptime, MOMENTUM_MEAN, EVADE_FILL, Deathblow.SHARE);
    }

    public static Fight fight(double maxHp, double hps, double uptime, double momentum, double evade, double blow) {
        double hp = maxHp;
        double t = 0;
        int breaks = 0;
        double normal = BreakGauge.NORMAL * hps * momentum;
        double broken = BreakGauge.BROKEN * hps * momentum * BREAK_UPTIME / Math.max(0.05, uptime);
        double breakSeconds = BreakGauge.BREAK_TICKS / 20.0;
        for (int guard = 0; guard < 100 && hp > 1.0E-9; guard++) {
            double size = maxHp * BreakGauge.SIZE * BreakGauge.GROW[Math.min(breaks, BreakGauge.GROW.length - 1)];
            double toFill = size * (1 - evade) / FILL_MEAN;
            if (hp <= toFill) {
                t += hp / normal;
                break;
            }
            hp -= toFill;
            t += toFill / normal;
            breaks++;
            hp -= maxHp * blow;
            if (hp <= 0) {
                break;
            }
            double during = broken * breakSeconds;
            if (hp <= during) {
                t += hp / broken;
                break;
            }
            hp -= during;
            t += breakSeconds;
        }
        return new Fight(t, breaks);
    }
}
