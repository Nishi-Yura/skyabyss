package jp.revati.skyabyss.client.combat;

import java.util.HashMap;
import java.util.Map;

import jp.revati.skyabyss.SkyAbyss;
import jp.revati.skyabyss.combat.BreakGauge;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.util.Mth;
import net.minecraft.world.BossEvent;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.CustomizeGuiOverlayEvent;

// 崩しゲージの帯 (combat/BreakGauge。docs/design/47 の 2.1)。ボスバーの下、次のバーの名前の上に細い帯を一本。
//   溜まり: 琥珀色。PULSE を超えると金に脈打つ。崩れ: 白金の帯が残りの時間で縮む。崩れた瞬間は FLASH_MS のあいだ白く光る
//   どのバーの下か: バーの名前と同じ名の体 (client/BossOwners と同じ見分け)。名前が合わなければ、体の残りの体力とバーの長さが合うもの
//   ほかの描き換え (BossBarLooks・MidBossBar など) のあとに、最後の増分を見て描く (取り消されたバーにも描く)
@EventBusSubscriber(modid = SkyAbyss.MODID, value = Dist.CLIENT)
public final class BreakGaugeClient {
    static final int WIDTH = 182;
    // 太さ (2 では細すぎて読めなかった)
    static final int HEIGHT = 3;
    static final float PULSE = 0.85f;
    static final long FLASH_MS = 450;
    // これだけ知らせが来なければ帯を消す (サーバーは 5 tick ごと)
    static final long STALE_MS = 3000;

    private record Shown(float fill, float broken, long flashAt, long at) {
    }

    private static final Map<Integer, Shown> SHOWN = new HashMap<>();

    private BreakGaugeClient() {
    }

    // 崩れの残り (0 = 崩れていない、1 = 崩れた直後)
    public static float broken(int entityId) {
        Shown s = SHOWN.get(entityId);
        if (s == null || System.currentTimeMillis() - s.at() > STALE_MS) {
            return 0f;
        }
        return Mth.clamp(s.broken(), 0f, 1f);
    }

    // 満ちる具合 (0..1)
    public static float fill(int entityId) {
        Shown s = SHOWN.get(entityId);
        if (s == null || System.currentTimeMillis() - s.at() > STALE_MS) {
            return 0f;
        }
        return Mth.clamp(s.fill(), 0f, 1f);
    }

    public static void receive(BreakGauge.Payload p) {
        long now = System.currentTimeMillis();
        if (p.fill() < 0) {
            SHOWN.remove(p.entityId());
            return;
        }
        Shown was = SHOWN.get(p.entityId());
        long flashAt = p.flash() ? now : was == null ? 0 : was.flashAt();
        SHOWN.put(p.entityId(), new Shown(p.fill(), p.broken(), flashAt, now));
    }

    @SubscribeEvent(priority = EventPriority.LOWEST, receiveCanceled = true)
    static void onBossBar(CustomizeGuiOverlayEvent.BossEventProgress event) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null || SHOWN.isEmpty()) {
            return;
        }
        long now = System.currentTimeMillis();
        SHOWN.values().removeIf(s -> now - s.at() > STALE_MS);
        Shown s = match(mc, event.getBossEvent());
        if (s == null) {
            return;
        }
        // 描き換えたバー (PhasedBossBar.drawHp が下の端を残す) なら、その下の端のすぐ下。ほかは次のバーの名前 (増分 - 9) のすぐ上。
        // 帯の分だけ次のバーを下げて、重ならないようにする (2026-11-08 の声「スタンゲージがボスバーに重なってとても見にくい」)
        Integer bottom = jp.revati.skyabyss.client.titan.PhasedBossBar.BOTTOM.remove(event.getBossEvent().getId());
        int y = bottom != null ? bottom + 3 : event.getY() + event.getIncrement() - 9 - HEIGHT - 2;
        draw(event.getGuiGraphics(), event.getX(), y, s, now);
        if (bottom != null) {
            event.setIncrement(Math.max(event.getIncrement(), bottom + 3 + HEIGHT + 4 - event.getY()));
        }
    }

    // 同じ名前の主が何体もいる (潮の番人など) ときは、名前が合うもののうち、残りの体力がバーの長さにいちばん近い体の帯
    // (2026-11-07 の声「近くの敵全員に同じスタンダメージはいってた」: 名前だけで見て、どのバーにも最初の一体の帯を描いていた)
    static Shown match(Minecraft mc, BossEvent bar) {
        String name = bar.getName().getString();
        Shown byName = null;
        float byNameGap = Float.MAX_VALUE;
        int named = 0;
        Shown byLength = null;
        for (Map.Entry<Integer, Shown> e : SHOWN.entrySet()) {
            Entity en = mc.level.getEntity(e.getKey());
            if (!(en instanceof LivingEntity le) || le.getMaxHealth() <= 0) {
                continue;
            }
            float gap = Math.abs(le.getHealth() / le.getMaxHealth() - bar.getProgress());
            if (le.getDisplayName().getString().equals(name)) {
                named++;
                if (gap < byNameGap) {
                    byNameGap = gap;
                    byName = e.getValue();
                }
            } else if (byLength == null && gap < 0.015f) {
                byLength = e.getValue();
            }
        }
        if (byName != null) {
            // 同じ名前が何体もいて、どれも長さが合わなければ描かない (よそのバーの帯を描かない)
            return named == 1 || byNameGap < 0.02f ? byName : null;
        }
        return byLength;
    }

    static void draw(GuiGraphics g, int x, int y, Shown s, long now) {
        // 銅の細い縁の溝 (体力の帯の下にぶら下がる形)。四分の一ごとに目盛り
        jp.revati.skyabyss.client.ui.Plate.Pal pal = jp.revati.skyabyss.client.ui.Plate.pal();
        g.fill(x - 1, y - 1, x + WIDTH + 1, y + HEIGHT + 1, 0xFF07080C);
        g.fill(x - 2, y - 1, x - 1, y + HEIGHT + 1, pal.f);
        g.fill(x + WIDTH + 1, y - 1, x + WIDTH + 2, y + HEIGHT + 1, pal.fLo);
        g.fill(x - 1, y + HEIGHT + 1, x + WIDTH + 1, y + HEIGHT + 2, pal.fLo);
        g.fill(x, y, x + WIDTH, y + HEIGHT, pal.well);
        if (s.broken() > 0) {
            int w = Math.round(WIDTH * Mth.clamp(s.broken(), 0f, 1f));
            float t = 0.5f + 0.5f * Mth.sin(now / 110f);
            g.fill(x, y, x + w, y + HEIGHT, lerp(0xFFFFD870, 0xFFFFF6D8, t));
            g.fill(x, y + HEIGHT - 1, x + w, y + HEIGHT, 0xFFD9962E);
            label(g, x, y, pal);
        } else if (s.fill() > 0) {
            int w = Math.max(1, Math.round(WIDTH * Mth.clamp(s.fill(), 0f, 1f)));
            int color = 0xFFC9822A;
            if (s.fill() >= PULSE) {
                float t = 0.5f + 0.5f * Mth.sin(now / 90f);
                color = lerp(0xFFD9962E, 0xFFFFE070, t);
            }
            g.fill(x, y, x + w, y + HEIGHT, color);
            g.fill(x, y, x + w, y + 1, lerp(color, 0xFFFFFFFF, 0.35f));
            g.fill(x, y + HEIGHT - 1, x + w, y + HEIGHT, lerp(color, 0xFF000000, 0.35f));
            for (int i = 1; i < 4; i++) {
                g.fill(x + WIDTH * i / 4, y, x + WIDTH * i / 4 + 1, y + HEIGHT, 0x70000000);
            }
        }
        long since = now - s.flashAt();
        if (s.flashAt() > 0 && since < FLASH_MS) {
            int a = Math.round(255 * (1f - since / (float) FLASH_MS));
            g.fill(x - 1, y - 2, x + WIDTH + 1, y + HEIGHT + 2, (a << 24) | 0xFFFFFF);
        }
    }

    // 崩れの間だけ、帯の右の外に「崩れ」の札 (Lv の札と同じ作り)。体力の帯の高さにそろえる
    private static void label(GuiGraphics g, int x, int y, jp.revati.skyabyss.client.ui.Plate.Pal pal) {
        Minecraft mc = Minecraft.getInstance();
        net.minecraft.network.chat.Component t = net.minecraft.network.chat.Component.translatable("gui.skyabyss.boss.broken");
        int x0 = x + WIDTH + 5;
        int x1 = x0 + mc.font.width(t) + 8;
        int y1 = y + HEIGHT + 2;
        int y0 = y1 - 13;
        g.fill(x0, y0, x1, y1, 0xFF07080C);
        g.fill(x0 + 1, y0 + 1, x1 - 1, y0 + 2, pal.fHi);
        g.fill(x0 + 1, y0 + 2, x0 + 2, y1 - 1, pal.f);
        g.fill(x1 - 2, y0 + 2, x1 - 1, y1 - 1, pal.fLo);
        g.fill(x0 + 2, y1 - 2, x1 - 1, y1 - 1, pal.fLo);
        g.fill(x0 + 2, y0 + 2, x1 - 2, y1 - 2, pal.slab);
        g.drawString(mc.font, t, x0 + 4, y0 + 3, 0xFFFFE9A8, true);
    }

    static int lerp(int a, int b, float t) {
        int r = Math.round(((a >> 16) & 255) + (((b >> 16) & 255) - ((a >> 16) & 255)) * t);
        int gr = Math.round(((a >> 8) & 255) + (((b >> 8) & 255) - ((a >> 8) & 255)) * t);
        int bl = Math.round((a & 255) + ((b & 255) - (a & 255)) * t);
        return 0xFF000000 | (r << 16) | (gr << 8) | bl;
    }
}
