package jp.revati.skyabyss.client.combat;

import jp.revati.skyabyss.SkyAbyss;
import jp.revati.skyabyss.combat.CombatFx;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RegisterGuiLayersEvent;

// 戦いの手ごたえの見せ方 (combat/CombatFx。docs/design/47 の 1.1・2.1)。
//   致命: 画面が白く閃き、起こした人は長いヒットストップと強い揺れ。見ている人は弱い閃きだけ
//   見切り: 淡い青の閃き。弾き: 金の閃きと短いヒットストップ (起こした人だけ)
@EventBusSubscriber(modid = SkyAbyss.MODID, value = Dist.CLIENT)
public final class CombatFxClient {
    private static int ticks = -1;
    private static int length = 1;
    private static float peak;
    private static int rgb = 0xFFFFFF;

    private CombatFxClient() {
    }

    public static void receive(CombatFx.Payload p) {
        Minecraft mc = Minecraft.getInstance();
        mc.execute(() -> {
            if (mc.player == null) {
                return;
            }
            switch (p.kind()) {
                case CombatFx.DEATHBLOW -> {
                    flash(0xFFFFFF, p.mine() ? 0.55f : 0.18f, 8);
                    if (p.mine()) {
                        jp.revati.skyabyss.client.weapon.WeaponFeel.receiveStrike(new jp.revati.skyabyss.weapon.StrikePayload(mc.player.getId(), 0, jp.revati.skyabyss.combat.Deathblow.HITSTOP, 95));
                    }
                }
                case CombatFx.PERFECT_DODGE -> flash(0xBFE4FF, 0.22f, 6);
                case CombatFx.PARRY -> {
                    flash(0xFFE08A, 0.26f, 5);
                    jp.revati.skyabyss.client.weapon.WeaponFeel.receiveStrike(new jp.revati.skyabyss.weapon.StrikePayload(mc.player.getId(), 0, 3, 45));
                }
                default -> {
                }
            }
        });
    }

    // ---------------------------------------------------------------- 勢い (combat/Momentum)

    private static int momentum;
    private static long momentumSeenMs;
    private static long droppedMs;

    public static void receiveMomentum(jp.revati.skyabyss.combat.Momentum.Payload p) {
        Minecraft.getInstance().execute(() -> {
            long now = System.currentTimeMillis();
            if (p.dropped()) {
                droppedMs = now;
                Minecraft mc = Minecraft.getInstance();
                if (mc.player != null) {
                    mc.player.playSound(jp.revati.skyabyss.registry.SeSounds.GLASS_BREAK.get(), 0.35f, 1.6f);
                }
            }
            momentum = p.value();
            if (momentum > 0) {
                momentumSeenMs = now;
            }
        });
    }

    // 菱形 5 つ (型の溜まるものの帯の上、右寄せ)。勢いのある間と、落ちて 2 秒の間だけ。5 段で金に脈打つ。殴られて落ちたら赤く光る
    public static void drawMomentum(GuiGraphics g, net.minecraft.world.entity.player.Player p, int[] box) {
        long now = System.currentTimeMillis();
        int charges = MoveKeysClient.charges();
        if (charges < jp.revati.skyabyss.combat.Dodge.CHARGES || momentum > 0) {
            momentumSeenMs = Math.max(momentumSeenMs, now);
        }
        if (momentum <= 0 && now - momentumSeenMs > 2000) {
            return;
        }
        int stages = jp.revati.skyabyss.combat.Momentum.MAX / jp.revati.skyabyss.combat.Momentum.STEP;
        int lit = Math.min(stages, momentum / jp.revati.skyabyss.combat.Momentum.STEP);
        float part = (momentum % jp.revati.skyabyss.combat.Momentum.STEP) / (float) jp.revati.skyabyss.combat.Momentum.STEP;
        boolean red = now - droppedMs < 400;
        int pitch = 7;
        int x0 = box[0] + box[2] - stages * pitch + 2;
        int y0 = box[1] - 8;
        int on = lit >= stages ? Mth.hsvToRgb(0.13f, 0.6f, 0.85f + 0.15f * (float) Math.sin(p.tickCount * 0.5f)) | 0xFF000000 : 0xFFA6DBFF;
        if (red) {
            on = 0xFFFF6A5A;
        }
        // 回避の回数: 菱形の左に小さな升
        for (int i = 0; i < jp.revati.skyabyss.combat.Dodge.CHARGES; i++) {
            int cx = x0 - 6 - (jp.revati.skyabyss.combat.Dodge.CHARGES - 1 - i) * 4;
            g.fill(cx, y0 + 1, cx + 3, y0 + 4, i < charges ? 0xFFE8F4FF : 0xA0202630);
        }
        for (int i = 0; i < stages; i++) {
            int cx = x0 + i * pitch;
            int color = i < lit ? on : 0xA0202630;
            diamond(g, cx, y0, color);
            if (i == lit && part > 0.05f) {
                // 次の段への溜まり: 菱形の芯を淡く
                g.fill(cx + 1, y0 + 2, cx + 4, y0 + 3, (int) (part * 200f) << 24 | 0xA6DBFF);
            }
        }
    }

    static void diamond(GuiGraphics g, int x, int y, int color) {
        g.fill(x + 2, y, x + 3, y + 1, color);
        g.fill(x + 1, y + 1, x + 4, y + 2, color);
        g.fill(x, y + 2, x + 5, y + 3, color);
        g.fill(x + 1, y + 3, x + 4, y + 4, color);
        g.fill(x + 2, y + 4, x + 3, y + 5, color);
    }

    static void flash(int color, float alpha, int ticksLong) {
        rgb = color & 0xFFFFFF;
        peak = alpha;
        length = Math.max(1, ticksLong);
        ticks = 0;
    }

    static float alpha(float partial) {
        if (ticks < 0) {
            return 0f;
        }
        float t = Mth.clamp((ticks + partial) / length, 0f, 1f);
        return peak * (1f - t) * (1f - t);
    }

    @SubscribeEvent
    static void onClientTick(ClientTickEvent.Post event) {
        if (ticks >= 0 && !Minecraft.getInstance().isPaused()) {
            ticks++;
            if (ticks > length) {
                ticks = -1;
            }
        }
    }

    @SubscribeEvent
    static void onLogout(ClientPlayerNetworkEvent.LoggingOut event) {
        ticks = -1;
        momentum = 0;
    }

    @SubscribeEvent
    static void onLayers(RegisterGuiLayersEvent event) {
        event.registerAboveAll(ResourceLocation.fromNamespaceAndPath(SkyAbyss.MODID, "combat_flash"), CombatFxClient::render);
    }

    private static void render(GuiGraphics g, net.minecraft.client.DeltaTracker delta) {
        float a = alpha(delta.getGameTimeDeltaPartialTick(false));
        if (a > 0.004f) {
            g.fill(0, 0, g.guiWidth(), g.guiHeight(), ((int) (a * 255f) << 24) | rgb);
        }
    }
}
