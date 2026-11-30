package jp.revati.skyabyss.client.ui;

import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;

// 本の形の画面 (伝承の書・控え帳) の部品。場所の皮 (PlaceSkin.forScreen()、docs/design/56 の 2.1) で描く。
// 表紙 = 皮の箱、頁の区切り・のど = 面に彫った溝、しおり = 箱の上の縁から出る耳。字は皮の色 (ink・soft・acc) + 意味の紅
public final class BookPlate {
    // 意味の紅 (失った・足りない)
    public static final int RED = 0xFFD03A4A;

    // 印の種類
    public static final int MARK_KNOWN = 0, MARK_NEW = 1, MARK_LOCKED = 2, MARK_LOST = 3, MARK_CHANGED = 4;

    private BookPlate() {
    }

    public static PlaceSkin skin() {
        return PlaceSkin.forScreen();
    }

    // 字の色 (地の文・添え・差し色)。不透明の ARGB
    public static int ink() {
        return 0xFF000000 | skin().ink;
    }

    public static int soft() {
        return 0xFF000000 | skin().soft;
    }

    public static int acc() {
        return 0xFF000000 | skin().acc;
    }

    // 面に彫った線の暗い色 (区切りの細い線・帯の地)
    public static int line() {
        PlaceSkin sk = skin();
        return 0xFF000000 | PlaceSkin.mix(sk.face, sk.edge, 0.55f);
    }

    // 表紙 (皮の箱)
    public static void cover(GuiGraphics g, int x, int y, int w, int h) {
        skin().box(g, x, y, w, h, 23);
    }

    // 頁は表紙の箱の面そのまま (見開きの区切りは spine・divider の溝)
    public static void page(GuiGraphics g, int x, int y, int w, int h, int fold) {
    }

    // 見開きの のど (縦の溝。暗い線と、その右の明るい線)
    public static void spine(GuiGraphics g, int x, int y, int w, int h) {
        vGroove(g, x + w / 2 - 1, y + 2, h - 4);
    }

    // 見出しの下の線: 溝と、左寄り (0.31) の差し色の菱
    public static void rule(GuiGraphics g, int x, int y, int w) {
        PlaceSkin sk = skin();
        sk.groove(g, x, y, w);
        sk.gem(g, x + Math.round(w * 0.31f), y, 2, sk.acc);
    }

    // 一枚の頁を縦に分ける線 (縦の溝。上の端に差し色の菱、下の端に添えの菱)
    public static void divider(GuiGraphics g, int x, int y0, int y1) {
        PlaceSkin sk = skin();
        vGroove(g, x, y0, y1 - y0);
        sk.gem(g, x, y0, 2, sk.acc);
        sk.gem(g, x, y1 - 1, 1, sk.soft);
    }

    private static void vGroove(GuiGraphics g, int x, int y, int h) {
        PlaceSkin sk = skin();
        PlaceSkin.vl(g, x, y, h, PlaceSkin.mix(sk.face, sk.edge, 0.55f));
        PlaceSkin.vl(g, x + 1, y, h, PlaceSkin.mix(sk.face, 0xFFFFFF, 0.1f));
    }

    // しおり (表紙の箱の上の縁から出る耳。幅は決まった w)。選んだ耳は箱の面とつながり、ほかは一段暗い。
    // locked = まだ何もない (字を添えの色に)。字は等倍、入らなければ「…」で切る
    public static void tab(GuiGraphics g, Font font, int x, int y, int w, int h, Component label, boolean on, boolean hover, boolean locked) {
        PlaceSkin sk = skin();
        int bottom = y + h;
        int top = on ? y - 1 : y + 1;
        int f = on ? sk.face : PlaceSkin.mix(sk.face, 0, hover ? 0.1f : 0.22f);
        PlaceSkin.rounded(g, x, top, w, bottom - top + 3, 3, sk.edge);
        PlaceSkin.rounded(g, x + 1, top + 1, w - 2, bottom - top + 2, 2, sk.rim);
        PlaceSkin.rect(g, x + 2, top + 2, w - 4, bottom - top + 1, f);
        PlaceSkin.hl(g, x + 3, top + 2, w - 6, PlaceSkin.mix(f, 0xFFFFFF, 0.25f));
        if (on) {
            PlaceSkin.rect(g, x + 2, bottom, w - 4, 4, sk.face);
        }
        int rgb = on ? sk.acc : locked ? sk.soft : hover ? sk.ink : PlaceSkin.mix(sk.ink, f, 0.25f);
        int tw = Math.min(font.width(label), w - 6);
        FitText.draw(g, font, label, x + (w - tw) / 2, top + (bottom - top - 8) / 2 + 1, w - 6, 0xFF000000 | rgb, false);
    }

    // 選んだ行・乗せた行: 差し色のうすい地と、左の小さな三角 (選んだ行だけ)
    public static void row(GuiGraphics g, int x, int y, int w, int h, boolean selected) {
        PlaceSkin sk = skin();
        g.fill(x, y, x + w, y + h, (selected ? 0x30000000 : 0x18000000) | sk.acc);
        if (selected) {
            sk.choiceMark(g, x - 4, y + (h - 5) / 2);
        }
    }

    // 菱の印 (8 角の枠の中、芯は x + 3, y + 4)
    public static void mark(GuiGraphics g, int x, int y, int kind) {
        PlaceSkin sk = skin();
        int cx = x + 3;
        int cy = y + 4;
        switch (kind) {
            case MARK_LOCKED -> {
                // 中の抜けた菱 (まだ読めない)
                int c = PlaceSkin.mix(sk.soft, sk.face, 0.35f);
                for (int dy = -2; dy <= 2; dy++) {
                    int half = 2 - Math.abs(dy);
                    PlaceSkin.rect(g, cx - half, cy + dy, 1, 1, c);
                    PlaceSkin.rect(g, cx + half, cy + dy, 1, 1, c);
                }
            }
            case MARK_NEW -> sk.gem(g, cx, cy, 2, sk.acc);
            case MARK_LOST -> sk.gem(g, cx, cy, 2, RED & 0xFFFFFF);
            case MARK_CHANGED -> sk.gem(g, cx, cy, 1, sk.acc);
            default -> sk.gem(g, cx, cy, 1, sk.soft);
        }
    }

    // 送りの矢印 (8 角の枠の中、幅 5 の三角)
    public static void arrow(GuiGraphics g, int x, int y, boolean up, int color) {
        for (int i = 0; i < 3; i++) {
            int row = up ? y + 2 + i : y + 4 - i;
            g.fill(x + 2 - i + 2, row, x + 3 + i + 2, row + 1, color);
        }
    }

    // 伏せ字の帯 (面に彫った暗い帯)
    public static void inkBar(GuiGraphics g, int x, int y, int w) {
        PlaceSkin sk = skin();
        PlaceSkin.rect(g, x, y, w, 5, PlaceSkin.mix(sk.face, sk.edge, 0.55f));
        PlaceSkin.hl(g, x, y + 4, w, PlaceSkin.mix(sk.face, 0xFFFFFF, 0.1f));
    }

    // 頁の上の帯 (札の面に縁。字は地の文の色)
    public static void band(GuiGraphics g, int x, int y, int w, int h) {
        PlaceSkin sk = skin();
        PlaceSkin.rounded(g, x, y, w, h, 2, sk.cardEdge);
        PlaceSkin.rounded(g, x + 1, y + 1, w - 2, h - 2, 1, sk.card);
    }

    // 頁の上の細い帯 (高さ 5。彫った溝に差し色の塗り、塗りの上の一行が光)
    public static void bar(GuiGraphics g, int x, int y, int w, float frac) {
        PlaceSkin sk = skin();
        PlaceSkin.rect(g, x, y, w, 5, sk.edge);
        PlaceSkin.rect(g, x + 1, y + 1, w - 2, 3, PlaceSkin.mix(sk.face, sk.edge, 0.55f));
        int fill = Math.round((w - 2) * frac);
        if (fill > 0) {
            PlaceSkin.rect(g, x + 1, y + 1, fill, 3, sk.acc);
            PlaceSkin.hl(g, x + 1, y + 1, fill, PlaceSkin.mix(sk.acc, 0xFFFFFF, 0.35f));
        }
    }

    // しおり紐 (表紙の下から垂れる差し色の紐。下の端は燕尾)
    public static void ribbon(GuiGraphics g, int x, int y0, int y1) {
        PlaceSkin sk = skin();
        int hi = PlaceSkin.mix(sk.acc, 0xFFFFFF, 0.3f);
        int lo = PlaceSkin.mix(sk.acc, sk.edge, 0.4f);
        PlaceSkin.rect(g, x, y0, 5, y1 - 2 - y0, sk.acc);
        PlaceSkin.vl(g, x, y0, y1 - 2 - y0, hi);
        PlaceSkin.vl(g, x + 4, y0, y1 - 2 - y0, lo);
        PlaceSkin.rect(g, x, y1 - 2, 2, 2, sk.acc);
        PlaceSkin.rect(g, x + 3, y1 - 2, 2, 2, lo);
        PlaceSkin.vl(g, x, y1 - 2, 2, hi);
    }
}
