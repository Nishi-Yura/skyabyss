package jp.revati.skyabyss.client.ui;

import java.util.List;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.world.item.ItemStack;

// 店の類の組み方「鐘の譜面」(2026-11-30 に A を選んだ。docs/design/56 の 2.1):
// 板を敷かず、暗くした世界の上に上下の銅の飾り罫 (真ん中に鐘)。題は上の罫の上の真ん中。左に品の一覧 (行は点線で分け、選んだ行は左の印と字の色)、
// 縦の点線の右に選んだ品を大きく (箱なし)・名前・値段・説明。下の罫の下に手引き・手持ち・鐘の形の釦。
// 舞台は論理の 408x228 (Paper.STAGE_W/H)
public final class ShopStage {
    private ShopStage() {
    }

    public static final int W = Paper.STAGE_W;
    public static final int H = Paper.STAGE_H;
    // 上の罫・下の罫の y
    public static final int TOP_RULE = 18;
    public static final int BOTTOM_RULE = 199;
    // 品の一覧
    public static final int LIST_X = 16;
    public static final int LIST_Y = 38;
    public static final int LIST_W = 214;
    public static final int ROW_H = 22;
    public static final int ROWS = 7;
    // 縦の点線
    public static final int SPLIT_X = 244;
    // 下の段 (手引き・手持ち・釦)
    public static final int FOOT_Y = 204;
    public static final int FOOT_H = 20;
    public static final int HINT_Y = FOOT_Y;
    // つまみ (上の罫の下)
    public static final int TAB_X = 14;
    public static final int TAB_Y = 22;
    public static final int TAB_W = 44;
    public static final int TAB_STEP = 48;
    // 右の列
    public static final int RIGHT_X = 256;
    public static final int RIGHT_W = 144;
    // 釦 (下の段の右。高さ 15)
    public static final int BTN_H = 15;
    public static final int BTN_Y = FOOT_Y + 2;
    // 字の色: 選んだ・乗せた行は鐘の金
    public static final int ON_PINK = 0xF2C47C;
    public static final int LACK = 0xF0607A;
    public static final int LACK_ON_BLACK = 0xF0607A;

    // 地・罫・区切り (fit.begin のあと)
    public static void backdrop(GuiGraphics g, UiFit fit, int width, int height) {
        track();
        Plate.openFade(g);
        frame(g);
    }

    // 地と罫だけ (欄を画面の側で敷くとき)
    public static void panelOnly(GuiGraphics g, int head) {
        track();
        Plate.openFade(g);
        frame(g);
    }

    private static void frame(GuiGraphics g) {
        Plate.ornament(g, 4, W - 4, TOP_RULE, Plate.Motif.BELL);
        Plate.ornament(g, 4, W - 4, BOTTOM_RULE, Plate.Motif.BELL);
        Plate.dotsV(g, SPLIT_X, TOP_RULE + 6, BOTTOM_RULE - 6);
    }

    public static int tabX(int i) {
        return TAB_X + i * TAB_STEP;
    }

    public static void tab(GuiGraphics g, Font font, int i, Component label, boolean on, int mx, int my) {
        Plate.tab(g, font, tabX(i), TAB_Y, TAB_W, 13, label, on, in(mx, my, tabX(i), TAB_Y, TAB_W, 13));
    }

    public static int tabAt(double mx, double my, int n) {
        for (int i = 0; i < n; i++) {
            if (in(mx, my, tabX(i), TAB_Y, TAB_W, 13)) {
                return i;
            }
        }
        return -1;
    }

    public static int rowY(int i) {
        return LIST_Y + i * ROW_H;
    }

    // 行の番号 (見えている行の中で。外なら -1)
    public static int rowAt(double mx, double my) {
        if (mx < LIST_X - 8 || mx >= LIST_X + LIST_W || my < LIST_Y || my >= LIST_Y + ROWS * ROW_H) {
            return -1;
        }
        return (int) ((my - LIST_Y) / ROW_H);
    }

    // 動き (docs/design/56 の 2.1「動き」): 開くと 100ms で一度濃くなる。選んだ行の印は 60ms で移る。手持ちが変わると数の上に「-n」「+n」が一度だけ跳ねて消える
    private static Object owner;
    private static int lastCoins = -1;
    private static int coinDelta;
    private static long coinAt = -100000;

    private static void track() {
        Object s = Minecraft.getInstance().screen;
        if (s != owner) {
            owner = s;
            lastCoins = -1;
        }
    }

    // 選んだ行の印 (地は塗らない。字の色は画面の側で ON_PINK に)
    public static void hot(GuiGraphics g, int i) {
        int cy = Plate.markY("shop", rowY(i) + ROW_H / 2 - 1);
        Plate.mark(g, LIST_X - 9, cy);
    }

    // 行のあいだの点線 (i 番目の行の下)
    public static void rowRule(GuiGraphics g, int i) {
        Plate.dotsH(g, LIST_X + 20, LIST_X + LIST_W, rowY(i) + ROW_H - 1);
    }

    // 名前から値段までの点線 (A では引かない。行の区切りの点線だけ)
    public static void leader(GuiGraphics g, int x0, int x1, int y, boolean hot) {
    }

    // 送りの糸 (一覧の右の端)
    public static void scroll(GuiGraphics g, int scroll, int n) {
        if (n <= ROWS) {
            return;
        }
        int x = LIST_X + LIST_W + 4;
        int top = LIST_Y + 4;
        int len = ROWS * ROW_H - 8;
        int bar = Math.max(12, len * ROWS / n);
        int by = top + (len - bar) * scroll / Math.max(1, n - ROWS);
        g.fill(x + 1, top, x + 2, top + len, Plate.pal().fDeep);
        g.fill(x, by, x + 3, by + bar, Plate.pal().f);
        g.fill(x, by, x + 3, by + 1, Plate.pal().fHi);
    }

    public static void empty(GuiGraphics g, Font font, Component text) {
        FitText.drawCentered(g, font, text, LIST_X + LIST_W / 2, LIST_Y + ROWS * ROW_H / 2 - 4, LIST_W - 16, Plate.pal().soft, false);
    }

    public static void hint(GuiGraphics g, Font font, Component text) {
        hint(g, font, text, -1);
    }

    // 手引きの左の端 (左に手持ちの場所を空ける)
    public static final int HINT_X = 74;

    // 手引き (下の罫の下、手持ちの右。1 行、入らなければ 2 行)。color = -1 なら添えの色
    public static void hint(GuiGraphics g, Font font, Component text, int color) {
        int c = color == -1 ? 0xFF000000 | Plate.pal().soft : 0xFF000000 | color;
        int w = SPLIT_X - HINT_X - 4;
        // 等倍で 2 行まで (入らない分は書かない。縮めない)
        List<FormattedCharSequence> lines = font.split(text, w);
        int y = lines.size() == 1 ? FOOT_Y + 6 : FOOT_Y + 1;
        for (int i = 0; i < Math.min(2, lines.size()); i++) {
            g.drawString(font, lines.get(i), HINT_X, y, c, false);
            y += 10;
        }
    }

    // 店の名前 (上の罫の上の真ん中。等倍・動かない)
    public static void title(GuiGraphics g, Font font, Component title) {
        FitText.drawCentered(g, font, title, W / 2, 5, W - 80, 0xFF000000 | Plate.pal().head, false);
    }

    // 選んだ品 (大きく。箱なし)。品の上に指があるか を返す (詳しい札を出すため)
    public static boolean plinth(GuiGraphics g, ItemStack stack, int mx, int my) {
        if (stack.isEmpty()) {
            return false;
        }
        int cx = RIGHT_X + RIGHT_W / 2;
        g.pose().pushPose();
        g.pose().translate(cx, 52, 0);
        g.pose().scale(3f, 3f, 1f);
        g.pose().translate(-8, -8, 0);
        g.renderItem(stack, 0, 0);
        g.pose().popPose();
        return in(mx, my, cx - 26, 26, 52, 52);
    }

    // 名前 (台の下、真ん中) と説明の行 (from から bottom まで)。説明は品の札の 2 行目から
    public static void describe(GuiGraphics g, Font font, ItemStack stack, Component name, int from, int bottom) {
        FitText.drawCentered(g, font, Component.literal(name.getString()), RIGHT_X + RIGHT_W / 2, 82, RIGHT_W, 0xFF000000 | Plate.pal().head, false);
        if (stack.isEmpty()) {
            return;
        }
        List<Component> tip = net.minecraft.client.gui.screens.Screen.getTooltipFromItem(Minecraft.getInstance(), stack);
        int y = from;
        for (int i = 1; i < tip.size() && y + 9 <= bottom; i++) {
            if (tip.get(i).getString().isBlank()) {
                continue;
            }
            for (FormattedCharSequence l : font.split(tip.get(i), RIGHT_W)) {
                if (y + 9 > bottom) {
                    break;
                }
                g.drawString(font, l, RIGHT_X, y, Plate.pal().soft, false);
                y += 11;
            }
        }
    }

    // 値段の行の y (名前の下)
    public static final int PRICE_Y = 94;
    // 説明の始まりと終わり
    public static final int DESC_Y = 116;
    public static final int DESC_BOTTOM = BOTTOM_RULE - 6;

    // 手持ち (下の段の左。箱なし: 銭の絵と数)
    public static void purse(GuiGraphics g, Font font, ItemStack coin, int coins) {
        String s = Integer.toString(coins);
        int x = 8;
        int top = FOOT_Y + 2;
        g.renderItem(coin, x, top);
        g.drawString(font, s, x + 18, top + 5, 0xFF000000 | Plate.pal().text, false);
        // 手持ちが変わった: 数の上に「-n」「+n」が一度だけ跳ねて消える (600ms)
        track();
        long now = net.minecraft.Util.getMillis();
        if (lastCoins >= 0 && coins != lastCoins) {
            coinDelta = coins - lastCoins;
            coinAt = now;
        }
        lastCoins = coins;
        float t = (now - coinAt) / 600f;
        if (t < 1f) {
            String d = (coinDelta > 0 ? "+" : "") + coinDelta;
            int al = Math.max(6, Math.round(255 * (1f - t * t)));
            int hop = Math.round((float) Math.sin(Math.min(1f, t * 2f) * Math.PI) * 3f);
            g.drawString(font, d, x + 18, top - 6 - hop, (al << 24) | Plate.pal().head, false);
        }
    }

    // 下の段の右から i 番目 (0 = いちばん右) の釦の左の x。幅は w、あいだは 8
    public static int buttonX(int fromRight, int w) {
        return W - 8 - fromRight - w;
    }

    public static boolean in(double mx, double my, int x, int y, int w, int h) {
        return mx >= x && mx < x + w && my >= y && my < y + h;
    }
}
