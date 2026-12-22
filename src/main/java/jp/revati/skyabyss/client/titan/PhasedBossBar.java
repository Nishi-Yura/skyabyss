package jp.revati.skyabyss.client.titan;

import jp.revati.skyabyss.SkyAbyss;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.BossEvent;

// 段階ごとの枠と色で描くボスバー (08 の 10.2節の PhasedBossBar)。岩鯨の心臓のバー (StoneWhaleHeartBar) と同じ寸法と描き方を、
// テクスチャの名前の頭と段階の色で使い回せる形にした。
//  一段目: 顔の印 (16x16)、名前、段階の名前 (咆哮中は咆哮)、右に割合
//  二段目: 枠 (182x16。溝は x 3〜177、y 3〜8)、そのなかの帯
// テクスチャ: textures/gui/boss/<prefix>_icon_pN.png と <frame>_frame_pN.png (N は 1 から。枠は同じ族のボスで共有できる)
// 段のないボス (phaseKey が null) は段の名を出さない (名前と割合だけ)。
public final class PhasedBossBar {
    public static final int WIDTH = 182;
    public static final int FRAME_HEIGHT = 16;
    public static final int ICON = 16;
    private static final int TRACK_X = 3;
    private static final int TRACK_W = 175;
    private static final int TRACK_Y = 3;
    private static final int TRACK_H = 6;
    // バニラの横棒より高い段の分
    public static final int EXTRA_HEIGHT = 12;

    // 見た目: 印の頭 (icon)、枠の頭 (frame。普通は印と同じ)、段階ごとの帯の色・帯の上の線・段階の名前の色、段階の名前の翻訳キーの頭 (段なしは null)
    public record Style(String prefix, String frame, int[] fill, int[] fillTop, int[] label, String phaseKey, String roaringKey, int roaringColor) {
        public Style(String prefix, int[] fill, int[] fillTop, int[] label, String phaseKey, String roaringKey, int roaringColor) {
            this(prefix, prefix, fill, fillTop, label, phaseKey, roaringKey, roaringColor);
        }

        public int phases() {
            return fill.length;
        }
    }

    private PhasedBossBar() {
    }

    public static void draw(GuiGraphics g, Minecraft mc, Style style, Component name, int phase, boolean roaring, BossEvent boss, int x, int y) {
        int p = Math.min(style.phases() - 1, Math.max(0, phase));
        int n = p + 1;
        g.blit(ResourceLocation.fromNamespaceAndPath(SkyAbyss.MODID, "textures/gui/boss/" + style.prefix() + "_icon_p" + n + ".png"),
                x, y, 0, 0, ICON, ICON, ICON, ICON);
        g.drawString(mc.font, name, x + ICON + 4, y + 4, 0xFFFFFF, true);
        if (style.phaseKey() != null) {
            int labelX = x + ICON + 4 + mc.font.width(name) + 6;
            Component label = roaring ? Component.translatable(style.roaringKey()) : Component.translatable(style.phaseKey() + n);
            g.drawString(mc.font, label, labelX, y + 4, roaring ? style.roaringColor() : style.label()[p], true);
        }
        int barY = y + ICON + 2;
        g.blit(ResourceLocation.fromNamespaceAndPath(SkyAbyss.MODID, "textures/gui/boss/" + style.frame() + "_frame_p" + n + ".png"),
                x, barY, 0, 0, WIDTH, FRAME_HEIGHT, WIDTH, FRAME_HEIGHT);
        track(g, boss, x + TRACK_X, barY + TRACK_Y, TRACK_W, TRACK_H, style.fill()[p], style.fillTop()[p]);
        drawHp(g, mc, boss, x, barY + TRACK_Y + TRACK_H / 2);
    }

    // 帯の中身 (主の全部で共通。docs/design/56 の 5): 塗りは上の一行が光・下の一行が影・先の 1 画素が明るい。減った分は明るい影で残り、
    // HOLD_MS 待ってから縮む。減った瞬間は、減った分が白く光る
    public static void track(GuiGraphics g, BossEvent boss, int x, int y, int w, int h, int color, int light) {
        float p = Math.max(0f, Math.min(1f, boss.getProgress()));
        long now = net.minecraft.Util.getMillis();
        if (GHOSTS.size() > 32) {
            GHOSTS.values().removeIf(old -> now - old.at > 10000);
        }
        Ghost gh = GHOSTS.computeIfAbsent(boss.getId(), id -> new Ghost(p, now));
        // 長く描いていなかった帯・満ち直した帯は、いまの長さから
        if (now - gh.at > 2000 || p > gh.shown) {
            gh.shown = p;
            gh.last = p;
        }
        if (p < gh.last - 1e-4f) {
            gh.hitAt = now;
        }
        gh.last = p;
        if (now - gh.hitAt > HOLD_MS && gh.shown > p) {
            float dt = Math.min(0.1f, (now - gh.at) / 1000f);
            gh.shown = Math.max(p, gh.shown - Math.max(0.12f, (gh.shown - p) * 3f) * dt);
        }
        gh.at = now;
        int fill = p <= 0 ? 0 : Math.max(1, Math.round(w * p));
        int back = Math.round(w * gh.shown);
        int c = 0xFF000000 | color;
        int hi = 0xFF000000 | light;
        if (back > fill) {
            float flash = Math.max(0f, 1f - (now - gh.hitAt) / (float) FLASH_MS);
            int body = jp.revati.skyabyss.client.ui.Plate.mix(jp.revati.skyabyss.client.ui.Plate.mix(c, 0xFFFFFFFF, 0.55f), 0xFFFFFFFF, flash);
            g.fill(x + fill, y, x + back, y + h, body);
            g.fill(x + fill, y + h - 1, x + back, y + h, jp.revati.skyabyss.client.ui.Plate.mix(body, 0xFF000000, 0.30f));
        }
        if (fill > 0) {
            g.fill(x, y, x + fill, y + h, c);
            g.fill(x, y, x + fill, y + 1, hi);
            g.fill(x, y + 1, x + fill, y + 2, jp.revati.skyabyss.client.ui.Plate.mix(c, hi, 0.45f));
            g.fill(x, y + h - 2, x + fill, y + h - 1, jp.revati.skyabyss.client.ui.Plate.mix(c, 0xFF000000, 0.18f));
            g.fill(x, y + h - 1, x + fill, y + h, jp.revati.skyabyss.client.ui.Plate.mix(c, 0xFF000000, 0.40f));
            if (fill < w) {
                g.fill(x + fill - 1, y, x + fill, y + h, jp.revati.skyabyss.client.ui.Plate.mix(hi, 0xFFFFFFFF, 0.5f));
            }
        }
    }

    static final long HOLD_MS = 350;
    static final long FLASH_MS = 160;

    private static final class Ghost {
        float shown;
        float last;
        long hitAt;
        long at;

        Ghost(float p, long now) {
            shown = p;
            last = p;
            at = now;
        }
    }

    private static final java.util.Map<java.util.UUID, Ghost> GHOSTS = new java.util.HashMap<>();

    // 体力の数を、帯の真ん中に小さく重ねる (一段目の名前・段の名と重ならないように。2026-11-08 の画面で「第一段階」と数が重なっていた)
    // 描いたバーの下の端 (崩しゲージ client/combat/BreakGaugeClient がこのすぐ下に帯を描く。バーごと、描くたびに入れ直す)
    public static final java.util.Map<java.util.UUID, Integer> BOTTOM = new java.util.HashMap<>();

    public static void drawHp(GuiGraphics g, Minecraft mc, BossEvent boss, int x, int midY) {
        BOTTOM.put(boss.getId(), midY + 10);
        String text = hpText(mc, boss);
        // 字は等倍 (docs/design/56 の 1)。帯の真ん中に、画素にそろえて置く
        g.pose().pushPose();
        g.pose().translate(0, 0, 200);
        g.drawString(mc.font, text, x + (WIDTH - mc.font.width(text)) / 2, midY - 4, 0xFFFFFF, true);
        g.pose().popPose();
        drawLevel(g, mc, boss, x, midY);
    }

    // 帯の左の外に Lv の札 (combat/FoeLevel。docs/design/56 の 5 章): 銅の縁の石の札に、自分との差の色の字 (頭の上の帯と同じ色分け)。
    // 入る人のレベルで固くなる主は、そのとき見込める Lv。持ち主が見つからないときは前に見た Lv
    public static void drawLevel(GuiGraphics g, Minecraft mc, BossEvent boss, int x, int midY) {
        net.minecraft.world.entity.LivingEntity owner = jp.revati.skyabyss.client.BossOwners.find(mc, boss, net.minecraft.world.entity.LivingEntity.class, 160);
        if (owner == null) {
            owner = byRatio(mc, boss);
        }
        int lv = owner == null ? 0 : jp.revati.skyabyss.client.hud.FoeLevelClient.level(owner);
        if (lv > 0) {
            LAST_LV.put(boss.getId(), lv);
        } else {
            lv = LAST_LV.getOrDefault(boss.getId(), 0);
        }
        if (lv <= 0) {
            return;
        }
        String t = "Lv " + lv;
        int w = mc.font.width(t) + 8;
        int x1 = x - 3;
        int x0 = x1 - w;
        int y0 = midY - 7;
        int y1 = midY + 6;
        jp.revati.skyabyss.client.ui.Plate.Pal pal = jp.revati.skyabyss.client.ui.Plate.pal();
        g.fill(x0, y0, x1, y1, 0xFF07080C);
        g.fill(x0 + 1, y0 + 1, x1 - 1, y0 + 2, pal.fHi);
        g.fill(x0 + 1, y0 + 2, x0 + 2, y1 - 1, pal.f);
        g.fill(x1 - 2, y0 + 2, x1 - 1, y1 - 1, pal.fLo);
        g.fill(x0 + 2, y1 - 2, x1 - 1, y1 - 1, pal.fLo);
        g.fill(x0 + 2, y0 + 2, x1 - 2, y1 - 2, pal.slab);
        g.fill(x0 + 2, y0 + 2, x1 - 2, y0 + 3, pal.slabHi);
        g.fill(x0 + 1, y1, x1 + 1, y1 + 1, 0x70000000);
        g.pose().pushPose();
        g.pose().translate(0, 0, 200);
        jp.revati.skyabyss.client.hud.BandHud.outlined(g, mc.font, t, x0 + 4, midY - 3, 0xFF000000 | jp.revati.skyabyss.client.hud.FoeLevelClient.color(lv));
        g.pose().popPose();
    }

    private static final java.util.Map<java.util.UUID, Integer> LAST_LV = new java.util.HashMap<>();

    // 帯の右の数: 持ち主の体力「1,240 / 3,000」(画面の数。Hp.SHOWN 倍)。持ち主が見つからなければ割合
    // (2026-11-08 の声「敵のhp表記、今%だけど、数値にして」)
    public static String hpText(net.minecraft.client.Minecraft mc, net.minecraft.world.BossEvent boss) {
        net.minecraft.world.entity.LivingEntity owner = jp.revati.skyabyss.client.BossOwners.find(mc, boss, net.minecraft.world.entity.LivingEntity.class, 160);
        if (owner == null) {
            owner = byRatio(mc, boss);
        }
        Integer max = owner != null && owner.getMaxHealth() > 0 && !owner.isRemoved() ? Integer.valueOf(jp.revati.skyabyss.Hp.whole(owner.getMaxHealth())) : LAST_MAX.get(boss.getId());
        if (max == null) {
            return Math.round(boss.getProgress() * 100) + "%";
        }
        LAST_MAX.put(boss.getId(), max);
        // 倒れた主 (体が消えた・死にかけ) は 0。前は体が見つからなくなると割合 (「2%」など) に変わっていた (2026-11-08 の声)
        boolean dead = owner == null || owner.isRemoved() || owner.isDeadOrDying();
        int now = dead && boss.getProgress() < 0.05f ? 0 : Math.min(max, Math.round(boss.getProgress() * max));
        return String.format("%,d/%,d", now, max);
    }

    // 名前で見つからない持ち主 (帯の名が体の名と違う: 巨神の心臓・段の名の帯など。2026-11-09 の声「ボスのhp表記がまだ%のやついる」):
    // 近く (160) の、人でない生き物のうち、体力の割合が帯と同じもの。いくつもあれば最大の体力が一番大きいもの (満タンの雑魚より主)
    public static net.minecraft.world.entity.LivingEntity byRatio(Minecraft mc, BossEvent boss) {
        if (mc.level == null || mc.player == null) {
            return null;
        }
        float want = boss.getProgress();
        net.minecraft.world.entity.LivingEntity best = null;
        for (net.minecraft.world.entity.LivingEntity e : mc.level.getEntitiesOfClass(net.minecraft.world.entity.LivingEntity.class, mc.player.getBoundingBox().inflate(160),
                e -> !(e instanceof net.minecraft.world.entity.player.Player) && e.isAlive() && e.getMaxHealth() >= 40)) {
            if (Math.abs(e.getHealth() / e.getMaxHealth() - want) < 0.004f && (best == null || e.getMaxHealth() > best.getMaxHealth())) {
                best = e;
            }
        }
        return best;
    }

    // バーごとの最後に見えた最大の体力 (体が見えなくなっても数で出す)
    private static final java.util.Map<java.util.UUID, Integer> LAST_MAX = new java.util.HashMap<>();
}
