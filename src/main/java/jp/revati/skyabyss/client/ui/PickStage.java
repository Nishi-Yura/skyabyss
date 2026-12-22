package jp.revati.skyabyss.client.ui;

import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
import net.minecraft.util.FormattedCharSequence;

// 選ぶ画面の組み方 PA「人物と札の列」(docs/review/ui_pick/PICK.md の「決まり」、加護のラフは pa_boon.png。職選びは rpg/client/skill/JobChoiceScreen):
//   後ろは世界のまま (少しだけ沈める。紙も板も敷かない)。左上に題と添え、右の列に記録と手引き (どちらも縁取りの字で世界の上にじか)。
//   選ぶものは札を立てて並べ、選んだ (乗せた) 札は持ち上がって縁が差し色。決めの釦は右下に一つ。
//   札と字の色は場所の皮 (client/ui/PlaceSkin.here)。舞台は論理の 408x228
public final class PickStage {
    private PickStage() {
    }

    public static final int W = Paper.STAGE_W;
    public static final int H = Paper.STAGE_H;
    public static final int CARD_W = 108;
    // 右の列 (世界の上に縁取りの字)
    public static final int RIGHT_X = 280;
    public static final int RIGHT_W = 118;
    // 下の段 (手引きの一行と決めの釦)
    public static final int FOOT_Y = 205;
    // 世界の上の字の色 (白・添えの灰)
    public static final int WHITE = 0xF4F0E6;
    public static final int GREY = 0xB8B4AA;
    // 選んだ札が持ち上がる高さ
    public static final int LIFT = 8;

    // 開いている画面の皮 (画面が替わったら決め直す)
    private static Object owner;
    private static PlaceSkin skin = PlaceSkin.CAPITAL;

    public static PlaceSkin skin() {
        Object s = net.minecraft.client.Minecraft.getInstance().screen;
        if (s != owner) {
            owner = s;
            skin = PlaceSkin.here();
        }
        return skin;
    }

    // 札の上の字の色 (地の文・添え・差し色)
    public static int ink() {
        return 0xFF000000 | skin().ink;
    }

    public static int soft() {
        return 0xFF000000 | skin().soft;
    }

    public static int acc() {
        return 0xFF000000 | skin().acc;
    }

    // 世界は見せたまま、少しだけ沈める (職選びと同じ)。fit と大きさは前の呼び方のまま
    public static void backdrop(GuiGraphics g, UiFit fit, int width, int height) {
        skin();
    }

    // 画面の全体を沈める幕 (fit の外、画面の座標で)
    public static void dim(GuiGraphics g, int width, int height) {
        g.fill(0, 0, width, height, 0x50080A10);
    }

    // 世界の上にじかに書く字 (縁取り)
    public static void say(GuiGraphics g, Font font, Component text, int x, int y, int rgb) {
        PlaceSkin.outlined(g, font, text, x, y, rgb & 0xFFFFFF);
    }

    public static void say(GuiGraphics g, Font font, FormattedCharSequence line, int x, int y, int rgb) {
        StringBuilder sb = new StringBuilder();
        line.accept((i, style, cp) -> {
            sb.appendCodePoint(cp);
            return true;
        });
        say(g, font, Component.literal(sb.toString()), x, y, rgb);
    }

    // 幅で折り返して縁取りの字で書き、次の行の y を返す (入らない行は捨てずに maxLines まで。最後の行は「…」で切る)
    public static int para(GuiGraphics g, Font font, Component text, int x, int y, int w, int maxLines, int rgb) {
        java.util.List<FormattedCharSequence> lines = JpWrap.split(font, text, w);
        int n = Math.min(maxLines, lines.size());
        if (n > 0) {
            int wide = 0;
            for (int i = 0; i < n; i++) {
                wide = Math.max(wide, font.width(lines.get(i)));
            }
            skin().veil(g, x - 5, y - 3, Math.min(w, wide) + 10, n * 11 + 4);
        }
        for (int i = 0; i < n; i++) {
            if (i == n - 1 && n < lines.size()) {
                StringBuilder sb = new StringBuilder();
                lines.get(i).accept((k, style, cp) -> {
                    sb.appendCodePoint(cp);
                    return true;
                });
                say(g, font, Component.literal(cut(font, sb + "…", w)), x, y, rgb);
            } else {
                say(g, font, lines.get(i), x, y, rgb);
            }
            y += 11;
        }
        return y;
    }

    // 幅に入らない字を「…」で切る (縮めない)
    public static String cut(Font font, String s, int w) {
        if (font.width(s) <= w) {
            return s;
        }
        String t = s;
        while (!t.isEmpty() && font.width(t + "…") > w) {
            t = t.substring(0, t.length() - 1);
        }
        return t + "…";
    }

    // 題 (左上。等倍、差し色) と添えの一行 (白)
    public static void title(GuiGraphics g, Font font, Component title, Component sub) {
        skin();
        say(g, font, Component.literal(cut(font, title.getString(), 250)), 14, 12, skin.acc);
        if (sub != null) {
            say(g, font, Component.literal(cut(font, sub.getString(), 250)), 14, 26, WHITE);
        }
    }

    // 右の列の字の始まり
    public static int colY(int paperY) {
        return 47;
    }

    // 下の段の釦の y
    public static int footBtn(int paperY) {
        return FOOT_Y + (16 - Golden.BTN) / 2;
    }

    // 札の高さ (題と下の段のあいだ)
    public static int cardH() {
        return 140;
    }

    // 乗せる札が替わっても音は鳴らさない (音は押したときだけ。docs/design/56 の 2.1「動き」)
    public static void hover(int hot) {
    }

    // n 枚のうち i 枚目の札の真ん中 {x, y}。lift なら持ち上げる
    public static int[] center(int i, int n, boolean lift) {
        int step = n <= 2 ? 128 : 88;
        int x0 = n <= 2 ? 76 : 60;
        return new int[] {x0 + i * step, 120 - (lift ? LIFT : 0)};
    }

    // 札を一枚 (on = 乗せている・選んでいる。持ち上がって縁が差し色)
    public static void card(GuiGraphics g, int i, int n, boolean lift, boolean on) {
        int[] c = center(i, n, lift);
        skin().card(g, c[0] - CARD_W / 2, c[1] - cardH() / 2, CARD_W, cardH(), on, false, 90 + i);
    }

    // 指の下の札 (なければ -1)
    public static int at(double mx, double my, int n) {
        for (int i = n - 1; i >= 0; i--) {
            int[] c = center(i, n, false);
            if (Math.abs(mx - c[0]) <= CARD_W / 2f && my >= c[1] - cardH() / 2f - LIFT && my <= c[1] + cardH() / 2f) {
                return i;
            }
        }
        return -1;
    }

    // 札の中の字の左上 {x, y} と幅
    public static int[] inner(int i, int n, boolean lift) {
        int[] c = center(i, n, lift);
        return new int[] {c[0] - CARD_W / 2 + 9, c[1] - cardH() / 2 + 8, CARD_W - 18};
    }

    // 決めの釦 (右下に一つ。職選びの釦と同じ: 皮の札、乗せると縁と字が差し色、押すと 1 画素沈む)。座標は舞台の論理
    public static final class Btn extends net.minecraft.client.gui.components.AbstractButton {
        private final java.util.function.Consumer<Btn> press;
        private boolean down;

        public Btn(int x, int y, int w, int h, Component label, java.util.function.Consumer<Btn> press) {
            super(x, y, w, h, label);
            this.press = press;
        }

        @Override
        public void onPress() {
            press.accept(this);
        }

        @Override
        public void onClick(double mx, double my) {
            down = true;
            super.onClick(mx, my);
        }

        @Override
        public void onRelease(double mx, double my) {
            down = false;
        }

        @Override
        protected void renderWidget(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
            skin().button(g, net.minecraft.client.Minecraft.getInstance().font, getX(), getY(), getWidth(), getHeight(), getMessage(), active, isHovered(), down, 97);
        }

        @Override
        protected void updateWidgetNarration(net.minecraft.client.gui.narration.NarrationElementOutput out) {
            defaultButtonNarrationText(out);
        }
    }

    // 画素の菱 (真ん中 cx, cy、半径 r。暗い縁つき)
    public static void diamond(GuiGraphics g, int cx, int cy, int r, int argb) {
        for (int j = -r; j <= r; j++) {
            int half = r - Math.abs(j);
            g.fill(cx - half - 1, cy + j, cx + half + 2, cy + j + 1, 0xFF0C0A08);
        }
        for (int j = -r + 1; j <= r - 1; j++) {
            int half = r - 1 - Math.abs(j);
            g.fill(cx - half, cy + j, cx + half + 1, cy + j + 1, argb);
        }
    }

    // 下の段の手引き (左下。縁取りの字で 2 行まで)
    public static void hint(GuiGraphics g, Font font, Component text) {
        java.util.List<FormattedCharSequence> lines = JpWrap.split(font, text, RIGHT_X - 30);
        int y = lines.size() <= 1 ? FOOT_Y + 4 : FOOT_Y - 2;
        para(g, font, text, 14, y, RIGHT_X - 30, 2, GREY);
    }
}
