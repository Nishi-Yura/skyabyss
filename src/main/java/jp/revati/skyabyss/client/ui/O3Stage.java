package jp.revati.skyabyss.client.ui;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.world.item.ItemStack;

// O3「吹き出しと品の札」の部品 (docs/design/56 の 2.1。数は店 facility/ShopScreen と同じ)。掲示板・厩舎・取引所が使う。
// 世界は隠さない (幕を描かない)。右上の台に札 4 × 2 と上の縁のつまみ、台の下に頁送りと手持ち、左下の吹き出し、吹き出しの右に選択肢。
// 皮は PlaceSkin.forScreen()
public final class O3Stage {
    private O3Stage() {
    }

    // この印のある画面を開いているあいだは、手と照準の先の縁取りを描かない (facility/ShopScreen.o3Open)
    public interface Marked {
    }

    public static final int W = 400, H = 225;
    public static final int TABLE_X = 196, TABLE_Y = 14, TABLE_W = 196, TABLE_H = 128;
    public static final int CARD_X = 206, CARD_Y = 26, CARD_W = 40, CARD_H = 50, CARD_DX = 46, CARD_DY = 56, PER_PAGE = 8;
    public static final int PURSE_Y = 146;
    public static final int BUBBLE_X = 22, BUBBLE_Y = 160, BUBBLE_W = 258, BUBBLE_H = 54;
    // 吹き出しの中の字 (3 行まで。行の間 12)
    public static final int TALK_X = BUBBLE_X + 14, TALK_R = BUBBLE_X + BUBBLE_W - 12, TALK_Y = BUBBLE_Y + 10, TALK_DY = 12, TALK_LINES = 3;
    public static final int CHOICE_X = 298, CHOICE_Y = 160, CHOICE_DY = 15;
    public static final int PAGER_X = TABLE_X + 6;
    // 意味の紅
    public static final int RED = 0xD03A4A;
    // 選択肢の字 (縁取り。押せないときは灰)
    public static final int CHOICE_INK = 0xF4F0E6, CHOICE_OFF = 0x8A8A8A;

    public static PlaceSkin skin() {
        return PlaceSkin.forScreen();
    }

    public static boolean in(double mx, double my, int x, int y, int w, int h) {
        return mx >= x && mx < x + w && my >= y && my < y + h;
    }

    // ---------------------------------------------------------------- 台・つまみ・札
    public static void table(GuiGraphics g) {
        skin().box(g, TABLE_X, TABLE_Y, TABLE_W, TABLE_H, 21);
    }

    // つまみ (台の上の縁)。on = 選んだつまみ、hover = 乗せたつまみ (-1 = なし)
    public static void tabs(GuiGraphics g, Font font, List<Component> labels, int on, int hover) {
        PlaceSkin sk = skin();
        int x = TABLE_X + 8;
        for (int t = 0; t < labels.size(); t++) {
            x += sk.tab(g, font, x, TABLE_Y, labels.get(t), t == on, t == hover) + 2;
        }
    }

    public static int tabAt(double mx, double my, Font font, List<Component> labels) {
        int x = TABLE_X + 8;
        for (int t = 0; t < labels.size(); t++) {
            int w = PlaceSkin.tabWidth(font, labels.get(t));
            if (in(mx, my, x, TABLE_Y - 13, w, 14)) {
                return t;
            }
            x += w + 2;
        }
        return -1;
    }

    public static int cardX(int k) {
        return CARD_X + (k % 4) * CARD_DX;
    }

    public static int cardY(int k) {
        return CARD_Y + (k / 4) * CARD_DY;
    }

    // 札の番号 (並びの中。-1 = なし)
    public static int cardAt(double mx, double my, int page, int count) {
        for (int k = 0; k < PER_PAGE; k++) {
            int i = page * PER_PAGE + k;
            if (i < count && in(mx, my, cardX(k), cardY(k), CARD_W, CARD_H)) {
                return i;
            }
        }
        return -1;
    }

    public static int pages(int count) {
        return Math.max(1, (count + PER_PAGE - 1) / PER_PAGE);
    }

    // 札の地 (選んだ札は縁が差し色)
    public static void card(GuiGraphics g, int x, int y, boolean on, boolean hover, int seed) {
        skin().card(g, x, y, CARD_W, CARD_H, on, hover, seed);
    }

    // 台に何もないときの一言
    public static void empty(GuiGraphics g, Font font, Component text) {
        FitText.draw(g, font, text, TABLE_X + 14, TABLE_Y + TABLE_H / 2 - 4, TABLE_W - 28, 0xFF000000 | skin().soft, false);
    }

    // ---------------------------------------------------------------- 頁送り・手持ち
    public static void pager(GuiGraphics g, Font font, int page, int pages, int hover) {
        if (pages <= 1) {
            return;
        }
        int acc = skin().choiceAcc;
        PlaceSkin.outlined(g, font, Component.literal("◀"), PAGER_X, PURSE_Y + 4, page > 0 ? (hover < 0 ? acc : CHOICE_INK) : 0x707070);
        String ps = (page + 1) + " / " + pages;
        PlaceSkin.outlined(g, font, Component.literal(ps), PAGER_X + 28 - font.width(ps) / 2, PURSE_Y + 4, CHOICE_INK);
        PlaceSkin.outlined(g, font, Component.literal("▶"), PAGER_X + 46, PURSE_Y + 4, page < pages - 1 ? (hover > 0 ? acc : CHOICE_INK) : 0x707070);
    }

    // -1 = ◀、1 = ▶、0 = なし
    public static int pagerAt(double mx, double my, int pages) {
        if (pages <= 1) {
            return 0;
        }
        if (in(mx, my, PAGER_X - 2, PURSE_Y, 12, 16)) {
            return -1;
        }
        if (in(mx, my, PAGER_X + 44, PURSE_Y, 12, 16)) {
            return 1;
        }
        return 0;
    }

    // 手持ちの札 (台の右下。icon = 左の小さな絵、空なら字だけ)。左の端を返す
    public static int purse(GuiGraphics g, Font font, ItemStack icon, String text) {
        PlaceSkin sk = skin();
        int pw = font.width(text) + (icon.isEmpty() ? 12 : 26);
        sk.purse(g, TABLE_X + TABLE_W, PURSE_Y, pw);
        if (!icon.isEmpty()) {
            small(g, icon, TABLE_X + TABLE_W - pw + 5, PURSE_Y + 3);
        }
        g.drawString(font, text, TABLE_X + TABLE_W - 6 - font.width(text), PURSE_Y + 4, 0xFF000000 | sk.ink, false);
        return TABLE_X + TABLE_W - pw;
    }

    // ---------------------------------------------------------------- 吹き出し
    public record Line(FormattedCharSequence text, int color) {
    }

    // 吹き出しの幅で折り返した行 (color は RGB)
    public static List<Line> wrap(Font font, Component text, int color) {
        List<Line> out = new ArrayList<>();
        for (FormattedCharSequence l : JpWrap.split(font, text, TALK_R - TALK_X)) {
            out.add(new Line(l, color));
        }
        return out;
    }

    public static int talkPages(List<Line> lines) {
        return Math.max(1, (lines.size() + TALK_LINES - 1) / TALK_LINES);
    }

    // 吹き出し (上の縁に名前の札、上へ向く尾) と、その中の行の頁 talkPage。続きがあれば右下に ▼ (吹き出しを押すと送る)
    public static void bubble(GuiGraphics g, Font font, Component name, List<Line> lines, int talkPage) {
        PlaceSkin sk = skin();
        sk.bubble(g, font, BUBBLE_X, BUBBLE_Y, BUBBLE_W, BUBBLE_H, 10, name);
        int from = Math.max(0, Math.min(talkPage, talkPages(lines) - 1)) * TALK_LINES;
        for (int i = 0; i < TALK_LINES && from + i < lines.size(); i++) {
            Line l = lines.get(from + i);
            Marquee.draw(g, font, l.text(), TALK_X, TALK_Y + i * TALK_DY, TALK_R - TALK_X, 0xFF000000 | l.color(), false);
        }
        if (talkPages(lines) > 1) {
            boolean blink = (net.minecraft.Util.getMillis() / 500) % 2 == 0;
            g.drawString(font, "▼", BUBBLE_X + BUBBLE_W - 13, BUBBLE_Y + BUBBLE_H - 12 + (blink ? 1 : 0), 0xFF000000 | sk.acc, false);
        }
    }

    public static boolean inBubble(double mx, double my) {
        return in(mx, my, BUBBLE_X, BUBBLE_Y, BUBBLE_W, BUBBLE_H);
    }

    // ---------------------------------------------------------------- 選択肢
    // 吹き出しの右に縁取りの字。乗せた行 (乗せていなければ一つ目) に左の印と差し色。押せない行は灰
    public static void choices(GuiGraphics g, Font font, List<Component> cs, boolean[] ok, int hover) {
        PlaceSkin sk = skin();
        for (int i = 0; i < cs.size(); i++) {
            int y = CHOICE_Y + i * CHOICE_DY;
            boolean can = ok[i];
            boolean hot = i == hover && can;
            boolean lead = hot || (hover < 0 && i == 0 && can);
            if (lead) {
                sk.choiceMark(g, CHOICE_X - 8, y + 2);
            }
            int c = !can ? CHOICE_OFF : lead ? sk.choiceAcc : CHOICE_INK;
            PlaceSkin.outlined(g, font, cs.get(i), CHOICE_X, y, c);
        }
    }

    public static int choiceAt(double mx, double my, Font font, List<Component> cs) {
        for (int i = 0; i < cs.size(); i++) {
            if (in(mx, my, CHOICE_X - 10, CHOICE_Y + i * CHOICE_DY - 2, font.width(cs.get(i)) + 14, CHOICE_DY)) {
                return i;
            }
        }
        return -1;
    }

    // ---------------------------------------------------------------- 字と絵
    // 世界の上の縁取りの字。入らなければ「…」で切る
    public static void say(GuiGraphics g, Font font, Component text, int x, int y, int maxW, int rgb) {
        PlaceSkin.outlined(g, font, clip(font, text, maxW), x, y, rgb);
    }

    public static Component clip(Font font, Component text, int maxW) {
        String s = text.getString();
        if (font.width(s) <= maxW) {
            return text;
        }
        int dots = font.width("…");
        return Component.literal(font.plainSubstrByWidth(s, Math.max(0, maxW - dots)) + "…");
    }

    // 10 画素の小さな品の絵 (銭など)
    public static void small(GuiGraphics g, ItemStack s, int x, int y) {
        g.pose().pushPose();
        g.pose().translate(x, y, 0);
        g.pose().scale(10f / 16f, 10f / 16f, 1f);
        g.renderItem(s, 0, 0);
        g.pose().popPose();
    }

    // 品の絵を 2 倍で (札の上)
    public static void big(GuiGraphics g, ItemStack s, int x, int y) {
        g.pose().pushPose();
        g.pose().translate(x, y, 0);
        g.pose().scale(2f, 2f, 1f);
        g.renderItem(s, 0, 0);
        g.pose().popPose();
    }

    public static void center(GuiGraphics g, Font font, String s, int cx, int y, int rgb) {
        g.drawString(font, s, cx - font.width(s) / 2, y, 0xFF000000 | rgb, false);
    }

    public static void click(float pitch, float vol) {
        Minecraft.getInstance().getSoundManager().play(SimpleSoundInstance.forUI(jp.revati.skyabyss.registry.SeSounds.UI_BUTTON_CLICK.value(), pitch, vol));
    }

    public static void pageSound() {
        Minecraft.getInstance().getSoundManager().play(SimpleSoundInstance.forUI(jp.revati.skyabyss.registry.SeSounds.BOOK_PAGE_TURN.get(), 1.0f, 0.5f));
    }
}
