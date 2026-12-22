package jp.revati.skyabyss.client.inventory;

import java.util.function.Consumer;
import java.util.function.IntSupplier;

import jp.revati.skyabyss.client.ui.Golden;
import jp.revati.skyabyss.rpg.Growth;
import jp.revati.skyabyss.rpg.GrowthData;
import jp.revati.skyabyss.rpg.GrowthRules;
import jp.revati.skyabyss.rpg.skill.Job;
import jp.revati.skyabyss.rpg.skill.Skill;
import jp.revati.skyabyss.rpg.skill.SkillData;
import jp.revati.skyabyss.rpg.skill.SkillManager;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.AbstractButton;
import net.minecraft.client.gui.narration.NarrationElementOutput;
import net.minecraft.client.gui.screens.inventory.InventoryScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import jp.revati.skyabyss.client.ui.Paper;

// 持ち物・旅袋・封印の箱の画面の共通の組み方 (docs/design/56 の 4 章。2026-11-11 に組み直し):
//   真ん中 = バニラと同じ幅 176 の板 (持ち物はバニラと同じ枠の位置)。左右 = 幅 118 の横の板 (MOD の要素)。
//   つまみ (持ち物・旅袋・封印の箱) は真ん中の板の上 (クリエイティブのつまみのように。選んだつまみは板とつながる)
// 三つの画面は同じ大きさ (W x H) で、高さはいちばん高い真ん中 (旅袋 200) に合わせる。だからつまみはどの画面でも同じ場所。
// 座標は画面の左上 (leftPos, topPos) から
public final class GearPanel {
    public static final int CORE_W = 176;
    public static final int WING = 118;
    public static final int GAP = 4;
    public static final int TAB_H = 16;
    public static final int CORE_X = WING + GAP;
    public static final int CORE_Y = TAB_H - 1;
    public static final int RIGHT_X = CORE_X + CORE_W + GAP;
    public static final int TALL = 200;
    public static final int W = RIGHT_X + WING;
    public static final int H = CORE_Y + TALL;
    // 横の板の中の余白
    public static final int PAD = 7;

    private GearPanel() {
    }

    public static Golden.Box core(int h) {
        return new Golden.Box(CORE_X, CORE_Y, CORE_W, h);
    }

    public static Golden.Box left(int h) {
        return new Golden.Box(0, CORE_Y, WING, h);
    }

    public static Golden.Box right(int h) {
        return new Golden.Box(RIGHT_X, CORE_Y, WING, h);
    }

    // 三枚の板 (真ん中と左右)。pose は画面の左上へ動かしてから呼ぶ
    public static void panels(GuiGraphics g, int coreH) {
        Golden.panel(g, left(coreH));
        Golden.panel(g, right(coreH));
        Golden.panel(g, core(coreH));
    }

    // 持ち物 ID の三つの箱 (場所の皮。旅袋・封印の箱も同じ)。pose は画面の左上へ動かしてから呼ぶ
    public static void panels(GuiGraphics g, int coreH, jp.revati.skyabyss.client.ui.PlaceSkin skin) {
        Golden.Box l = left(coreH), r = right(coreH);
        skin.box(g, l.x(), l.y(), l.w(), l.h(), 13);
        skin.box(g, r.x(), r.y(), r.w(), r.h(), 17);
        skin.box(g, CORE_X, CORE_Y, CORE_W, coreH, 19);
    }

    // 品の枠 (18 角。x, y は枠の左上) を皮の面に彫った窪みとして
    public static void slot(GuiGraphics g, jp.revati.skyabyss.client.ui.PlaceSkin skin, int x, int y) {
        // 縁は面より明るい線、中は面より暗い窪み (空の升も一つずつ見える)
        g.fill(x, y, x + 18, y + 18, 0xFF000000 | mixRgb(skin.face, skin.soft, 0.26f));
        g.fill(x + 1, y + 1, x + 17, y + 17, 0xFF000000 | mixRgb(skin.face, 0x000000, 0.38f));
        g.fill(x + 1, y + 1, x + 17, y + 2, 0xFF000000 | mixRgb(skin.face, 0x000000, 0.58f));
    }

    // 枠の縁 (x, y は枠の左上、18 角)
    public static void slotEdge(GuiGraphics g, int x, int y, int rgb) {
        int c = 0xFF000000 | rgb;
        g.fill(x, y, x + 18, y + 1, c);
        g.fill(x, y + 17, x + 18, y + 18, c);
        g.fill(x, y, x + 1, y + 18, c);
        g.fill(x + 17, y, x + 18, y + 18, c);
    }

    public static int mixRgb(int a, int b, float t) {
        int r = Math.round(((a >> 16) & 255) * (1 - t) + ((b >> 16) & 255) * t);
        int gg = Math.round(((a >> 8) & 255) * (1 - t) + ((b >> 8) & 255) * t);
        int bl = Math.round((a & 255) * (1 - t) + (b & 255) * t);
        return (r << 16) | (gg << 8) | bl;
    }

    // ---------------------------------------------------------------- 左の板: わたし (持ち物の画面)
    public static void drawSelf(GuiGraphics g, Font font, Player p, int coreH) {
        Golden.Box b = left(coreH);
        int x = b.x() + PAD;
        int w = b.w() - 2 * PAD;
        int y = b.y() + PAD + 1;
        GrowthData data = Growth.get(p);
        SkillData sd = SkillManager.get(p);
        g.drawString(font, p.getName(), x, y, Paper.ON_BLACK_PINK, false);
        y += Golden.ROW;
        Job job = sd.curJob == null || sd.curJob.isEmpty() ? null : Job.byId(sd.curJob);
        Component lv = job == null ? Component.translatable("gui.skyabyss.growth.hud_level", data.level)
                : Component.translatable("gui.skyabyss.growth.hud_level", data.level).append(" ").append(Component.translatable(job.nameKey()));
        g.drawString(font, lv, x, y, Paper.ON_BLACK_SOFT, false);
        y += Golden.ROW + 2;
        Golden.rule(g, x, x + w, y);
        y += 6;
        float max = Math.max(1f, p.getMaxHealth());
        float hp = Mth.clamp(p.getHealth(), 0f, max);
        bar(g, font, "gui.skyabyss.gear.hp", x, y, w, hp / max, 0xFFD45864,
                (int) Math.ceil(jp.revati.skyabyss.Hp.shown(hp) - 1e-4) + " / " + (int) Math.ceil(jp.revati.skyabyss.Hp.shown(max) - 1e-4));
        y += Golden.ROW + 2;
        double maxMana = SkillManager.maxMana(p);
        double mana = Mth.clamp(Math.max(0, sd.mana), 0, Math.max(0, maxMana));
        bar(g, font, "gui.skyabyss.gear.mana", x, y, w, maxMana <= 0 ? 0f : (float) (mana / maxMana), 0xFF3C82D2,
                (int) Math.floor(mana) + " / " + (int) Math.ceil(maxMana));
        y += Golden.ROW + 2;
        boolean top = data.level >= GrowthRules.MAX_LEVEL;
        g.drawString(font, Component.translatable("gui.skyabyss.gear.xp"), x, y + 1, Paper.ON_BLACK_SOFT, false);
        int bx = x + BAR_LABEL;
        int bw = w - BAR_LABEL;
        g.fill(bx, y + 3, bx + bw, y + 7, Golden.OUTLINE);
        float xf = top ? 1f : (float) data.xp / Math.max(1, data.xpNeed());
        g.fill(bx + 1, y + 4, bx + 1 + Math.round((bw - 2) * Mth.clamp(xf, 0f, 1f)), y + 6, 0xFF000000 | Paper.ON_BLACK_PINK);
        y += Golden.ROW + 2;
        Golden.rule(g, x, x + w, y);
        y += 6;
        stat(g, font, "gui.skyabyss.gear.attack", (int) Math.round(jp.revati.skyabyss.Hp.shown(p.getAttributeValue(Attributes.ATTACK_DAMAGE))), x, y, w);
        y += Golden.ROW;
        stat(g, font, "gui.skyabyss.gear.armor", p.getArmorValue(), x, y, w);
    }

    static final int BAR_LABEL = 26;

    private static void bar(GuiGraphics g, Font font, String key, int x, int y, int w, float frac, int color, String text) {
        g.drawString(font, Component.translatable(key), x, y + 1, Paper.ON_BLACK_SOFT, false);
        int bx = x + BAR_LABEL;
        int bw = w - BAR_LABEL;
        g.fill(bx, y, bx + bw, y + 10, Golden.OUTLINE);
        int fill = Math.round((bw - 2) * Mth.clamp(frac, 0f, 1f));
        if (fill > 0) {
            g.fill(bx + 1, y + 1, bx + 1 + fill, y + 9, color);
            g.fill(bx + 1, y + 1, bx + 1 + fill, y + 2, 0x40FFFFFF);
        }
        g.drawString(font, text, bx + bw - 3 - font.width(text), y + 1, 0xFAF6EE, true);
    }

    private static void stat(GuiGraphics g, Font font, String key, int value, int x, int y, int w) {
        g.drawString(font, Component.translatable(key), x, y, Paper.ON_BLACK_SOFT, false);
        String v = Integer.toString(value);
        g.drawString(font, v, x + w - font.width(v), y, Golden.TEXT, false);
    }

    // ---------------------------------------------------------------- 右の板: スキル (見るだけ) とキー
    public static final int SKILL_Y = 22;
    public static final int SKILL_PITCH_X = 52;
    public static final int SKILL_PITCH_Y = 24;

    public static void drawSkills(GuiGraphics g, Font font, Player p, int coreH) {
        Golden.Box b = right(coreH);
        int x = b.x() + PAD;
        g.drawString(font, Component.translatable("gui.skyabyss.gear.skills"), x, b.y() + PAD + 1, Paper.ON_BLACK_HI, false);
        SkillData sd = SkillManager.get(p);
        for (int i = 0; i < sd.slotCount(); i++) {
            int sx = x + 1 + (i % 2) * SKILL_PITCH_X;
            int sy = b.y() + SKILL_Y + (i / 2) * SKILL_PITCH_Y;
            Golden.slot(g, sx - 1, sy - 1, 18);
            Skill s = sd.slot(i);
            if (s != null) {
                jp.revati.skyabyss.rpg.client.skill.SkillHud.drawIcon(g, jp.revati.skyabyss.rpg.skill.SkillChanges.icon(p, s), sx, sy);
            }
            if (i < jp.revati.skyabyss.rpg.client.skill.SkillClientSetup.SLOT_KEYS.length) {
                String k = jp.revati.skyabyss.rpg.client.skill.SkillClientSetup.SLOT_KEYS[i].getTranslatedKeyMessage().getString();
                if (k.length() > 4) {
                    k = k.substring(0, 4);
                }
                g.drawString(font, "[" + k + "]", sx + 21, sy + 4, s == null ? Paper.ON_BLACK_DIM : Golden.TEXT, false);
            }
        }
    }

    // 人形 (バニラと同じ場所・大きさ。画面の座標で)
    public static void doll(GuiGraphics g, int px, int py, int mouseX, int mouseY, Player p) {
        int x = px + CORE_X;
        int y = py + CORE_Y;
        g.fill(x + 26, y + 8, x + 75, y + 78, 0x60000000);
        InventoryScreen.renderEntityInInventoryFollowsMouse(g, x + 26, y + 8, x + 75, y + 78, 30, 0.0625f, mouseX, mouseY, p);
    }

    // ---------------------------------------------------------------- つまみ (真ん中の板の上)
    public static final int TABS = 3;

    public static Component tabName(int which) {
        return Component.translatable(which == 0 ? "skyabyss_gear.screen.tab_inventory" : which == 1 ? "skyabyss_pouch.tab" : "skyabyss_box.tab");
    }

    // つまみを押した: その画面へ。持ち物はバニラの画面を開くと SkyInventoryScreen に替わる
    public static void go(int which) {
        Minecraft mc = Minecraft.getInstance();
        keepCursor();
        if (which == 1) {
            net.neoforged.neoforge.network.PacketDistributor.sendToServer(new jp.revati.skyabyss.pouch.PouchNet.Open());
        } else if (which == 2 && mc.player != null) {
            mc.player.closeContainer();
            mc.setScreen(new jp.revati.skyabyss.client.box.BoxPouchScreen());
        } else if (mc.player != null) {
            mc.player.closeContainer();
            mc.setScreen(new InventoryScreen(mc.player));
        }
    }

    public static void addTabs(Consumer<AbstractButton> add, IntSupplier left, IntSupplier top, int selected) {
        addTabs(add, left, top, selected, null);
    }

    // skin を渡すと、つまみを場所の皮の耳 (PlaceSkin.tab) で描く (持ち物 ID の箱の上の縁)
    public static void addTabs(Consumer<AbstractButton> add, IntSupplier left, IntSupplier top, int selected,
            @org.jetbrains.annotations.Nullable java.util.function.Supplier<jp.revati.skyabyss.client.ui.PlaceSkin> skin) {
        restoreCursor();
        Font font = Minecraft.getInstance().font;
        int x = CORE_X + 6;
        for (int i = 0; i < TABS; i++) {
            int w = font.width(tabName(i)) + 16;
            Tab tab = new Tab(left, top, x, w, i, i == selected);
            tab.skin = skin;
            tab.place();
            add.accept(tab);
            x += w + 2;
        }
    }

    static final class Tab extends AbstractButton {
        private final IntSupplier left;
        private final IntSupplier top;
        private final int dx;
        private final int which;
        private final boolean selected;
        java.util.function.Supplier<jp.revati.skyabyss.client.ui.PlaceSkin> skin;

        Tab(IntSupplier left, IntSupplier top, int dx, int w, int which, boolean selected) {
            super(0, 0, w, TAB_H, tabName(which));
            this.left = left;
            this.top = top;
            this.dx = dx;
            this.which = which;
            this.selected = selected;
        }

        private void place() {
            setX(left.getAsInt() + dx);
            setY(top.getAsInt() + (selected ? 0 : 2));
            setHeight(selected ? TAB_H + 3 : TAB_H - 2);
        }

        @Override
        public void onPress() {
            if (!selected) {
                go(which);
            }
        }

        @Override
        protected void renderWidget(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
            place();
            int x0 = getX();
            int y0 = getY();
            int x1 = x0 + getWidth();
            Font font = Minecraft.getInstance().font;
            if (skin != null) {
                skin.get().tab(g, font, x0, top.getAsInt() + CORE_Y, getMessage(), selected, isHoveredOrFocused());
                return;
            }
            // 切り絵のつまみ (Paper.tab)。選んでいれば桃色
            Paper.tab(g, font, x0, top.getAsInt() + 1, getWidth(), TAB_H - 2, getMessage(), selected, isHoveredOrFocused());
        }

        @Override
        public boolean isMouseOver(double mouseX, double mouseY) {
            place();
            return super.isMouseOver(mouseX, mouseY);
        }

        @Override
        protected void updateWidgetNarration(NarrationElementOutput output) {
            defaultButtonNarrationText(output);
        }
    }

    // つまみを切り替えると、画面の開き直しでマウスが画面の中央へ戻される (バニラの releaseMouse)。押した時の位置を覚え、次の画面の
    // つまみが並ぶとき (開き直しの後) に同じ位置へ戻す
    private static double[] keptCursor;
    private static long keptAt;

    static void keepCursor() {
        Minecraft mc = Minecraft.getInstance();
        keptCursor = new double[] {mc.mouseHandler.xpos(), mc.mouseHandler.ypos()};
        keptAt = net.minecraft.Util.getMillis();
    }

    public static void restoreCursor() {
        double[] c = keptCursor;
        keptCursor = null;
        if (c != null && net.minecraft.Util.getMillis() - keptAt < 4000) {
            Minecraft mc = Minecraft.getInstance();
            if (!mc.mouseHandler.isMouseGrabbed()) {
                org.lwjgl.glfw.GLFW.glfwSetCursorPos(mc.getWindow().getWindow(), c[0], c[1]);
            }
        }
    }
}
