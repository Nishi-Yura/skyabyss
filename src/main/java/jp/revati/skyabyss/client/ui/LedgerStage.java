package jp.revati.skyabyss.client.ui;

import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;

// 帳の類の組み方「黒に書いて、目録は帯に」(UI の 3 周目で帳 C をユーザーが選んだ。docs/design/56 の 2.1):
// 読む中身は左の黒い紙にじかに生成りの字で (題は桃色の菱を添えて、その下に濃い桃色の線)。
// 一覧 (目録) は右に縦長の生成りの帯 (少し傾けて)、選んだ行は帯から左へはみ出す桃色の付箋。下の段 (報酬・釦・手引き) は左下の山の上。
// 舞台は論理の 408x228 (Paper.STAGE_W/H)
public final class LedgerStage {
    private LedgerStage() {
    }

    public static final int W = Paper.STAGE_W;
    public static final int H = Paper.STAGE_H;
    // 目録の帯と、その中の一覧の欄・見出し
    public static final float[] INDEX = {270, 4, 404, 8, 400, 222, 274, 218};
    public static final int INDEX_X = 282;
    public static final int INDEX_W = 112;
    public static final int INDEX_HEAD_Y = 14;
    public static final int LIST_Y = 30;
    public static final int LIST_H = 184;
    // 読む頁 (黒い紙の上)
    public static final int PAGE_X = 18;
    public static final int PAGE_Y = 10;
    public static final int PAGE_W = 236;
    // 題の線の下から中身
    public static final int BODY_Y = 42;
    public static final int BODY_H = 140;
    // 下の段 (山の上)
    public static final int FOOT_Y = 196;
    // 字の色 (桃色の付箋の上)
    public static final int ON_PINK = 0xFFF6EA;

    // K の頁 (Growth・Journey・Profile・Soul): 記録・スキル・旅のつまみはスキルの木と同じ所 (SkillScreen.HEAD)。頁の題はつまみの右、中身は K_BODY_Y から
    public static final Golden.Box K_HEAD = new Golden.Box(10, 5, 252, 21);
    public static final int K_BODY_Y = 32;

    // 板の側 (docs/design/56 の 2.1「帳の型」): 左の頁の見出しの段の下の線 (題と添えの頁・K の頁・題なし)、下の段の沈んだ欄
    public static final int HEAD_PAGE = PAGE_Y + 28;
    public static final int HEAD_K = 28;
    public static final int HEAD_NONE = 0;
    public static final int PLATE_FOOT_Y = 199;
    public static final int PLATE_FOOT_H = 22;
    private static final int PLATE_LEFT_X = 8;
    private static final int PLATE_LEFT_W = 260;
    // 目録の欄 (板の側)
    private static final int WELL_X = 272;
    private static final int WELL_W = 129;

    // 下の段の釦の y (板の側は沈んだ欄の真ん中)
    public static int footBtn(int paperY) {
        return PLATE_FOOT_Y + (PLATE_FOOT_H - Golden.BTN) / 2;
    }

    // 動き (docs/design/56 の 2.1「動き」): 画面が替わったら開いた時を覚える。題は左から入り、選んだ行の付箋は前の行から滑って移る
    private static Object owner;
    private static long openedAt;
    private static float flagY = Float.NaN;
    private static int flagTarget;
    private static float flagFrom;
    private static long flagAt;
    private static int lastHoverY = Integer.MIN_VALUE;
    private static long lastHoverFrame;

    private static void track() {
        Object s = net.minecraft.client.Minecraft.getInstance().screen;
        if (s != owner) {
            owner = s;
            openedAt = net.minecraft.Util.getMillis();
            flagY = Float.NaN;
            lastHoverY = Integer.MIN_VALUE;
        }
    }

    // 開くときの入り (題が滑って入る) はやめた。いつも入りきった姿 (docs/design/56 の 2.1「動き」)
    private static float open(long delay) {
        return 1f;
    }

    // 場所の皮 (画面ごとに PlaceSkin.here() を一度。docs/design/56 の 2.2)
    public static PlaceSkin skin() {
        return PlaceSkin.forScreen();
    }

    // K の頁の題 (つまみの右。x = つまみの右の端)。字は等倍
    public static void kTitle(GuiGraphics g, Font font, Component title, int x) {
        track();
        PlaceSkin sk = skin();
        sk.gem(g, x + 4, 15, 2, sk.acc);
        FitText.draw(g, font, title, x + 12, 11, 262 - x - 12, 0xFF000000 | sk.acc, false);
    }

    // 皮の箱を二つ (左の頁・右の目録) (fit.begin のあと)
    public static void backdrop(GuiGraphics g, UiFit fit, int width, int height) {
        backdrop(g, fit, width, height, HEAD_PAGE, false);
    }

    // 左の頁と右の目録の箱 (箱のあいだと外は世界が見える)
    public static final int BOX_L_X = 2;
    public static final int BOX_L_W = 266;
    public static final int BOX_R_X = 270;
    public static final int BOX_R_W = 136;
    public static final int BOX_Y = 2;
    public static final int BOX_H = 224;

    // head = 左の頁の見出しの段 (HEAD_PAGE・HEAD_K・HEAD_NONE)、foot = 下の段を溝で区切るか
    public static void backdrop(GuiGraphics g, UiFit fit, int width, int height, int head, boolean foot) {
        // 場所の皮: 左の頁と右の目録は皮の箱。見出しの段と下の段は面に彫った溝で区切る
        PlaceSkin sk = skin();
        sk.box(g, BOX_L_X, BOX_Y, BOX_L_W, BOX_H, 11);
        sk.box(g, BOX_R_X, BOX_Y, BOX_R_W, BOX_H, 13);
        if (head > 0) {
            sk.groove(g, BOX_L_X + 5, head, BOX_L_W - 10);
        }
        if (foot) {
            sk.groove(g, BOX_L_X + 5, PLATE_FOOT_Y - 2, BOX_L_W - 10);
        }
    }

    // 目録の見出し (箱の上の端)
    public static void indexHead(GuiGraphics g, Font font, Component title) {
        PlaceSkin sk = skin();
        FitText.draw(g, font, Component.literal(title.getString()), INDEX_X + 2, INDEX_HEAD_Y, INDEX_W - 2, 0xFF000000 | sk.acc, false);
        sk.groove(g, INDEX_X - 4, 25, INDEX_W + 8);
    }

    // 選んだ行の付箋 (帯から左へはみ出す)。y は行の上、h は行の高さ。行を替えると前の行から 160ms で滑って移る
    public static void flag(GuiGraphics g, int y, int h) {
        track();
        long now = net.minecraft.Util.getMillis();
        if (Float.isNaN(flagY)) {
            flagY = y;
            flagFrom = y;
            flagTarget = y;
            flagAt = now - 1000;
        } else if (y != flagTarget) {
            flagFrom = flagY;
            flagTarget = y;
            flagAt = now;
        }
        flagY = flagFrom + (flagTarget - flagFrom) * jp.revati.skyabyss.rpg.client.skill.SkillStage.clamp01((now - flagAt) / 60f);
        int dy = Math.round(flagY) - y;
        g.pose().pushPose();
        g.pose().translate(0, dy, 0);
        // 選んだ行: 地は塗らず、左の小さな差し色の三角 (字の色は画面の側で)
        skin().choiceMark(g, WELL_X + 2, y + h / 2 - 3);
        g.pose().popPose();
    }

    // 乗せた行の地 (帯の上)。乗せる行が替わったら小さな音
    public static void hover(GuiGraphics g, int y, int h) {
        track();
        long now = net.minecraft.Util.getMillis();
        lastHoverY = y;
        lastHoverFrame = now;
        // 乗せた行: 地をうすく灯し、左の小さな三角 (60ms で移る)
        PlaceSkin sk = skin();
        g.fill(INDEX_X - 4, y, INDEX_X + INDEX_W + 4, y + h, 0x24000000 | sk.acc);
        sk.choiceMark(g, WELL_X + 2, Plate.markY("ledger", y + h / 2 - 1) - 2);
    }

    // 見出しの行 (目録の中の区切り: 字と、右へ伸びる線)
    public static void section(GuiGraphics g, Font font, Component label, int x, int y, int h, int color) {
        Component c = Component.literal(label.getString());
        int tw = Math.min(font.width(c), INDEX_X + INDEX_W - x - 6);
        FitText.draw(g, font, c, x, y + (h - 7) / 2, tw, color, false);
        if (x + tw + 4 < INDEX_X + INDEX_W) {
            skin().groove(g, x + tw + 4, y + h / 2, INDEX_X + INDEX_W - x - tw - 4);
        }
    }

    // 読む頁の題 (差し色の菱・題・添え)。字は等倍
    public static void pageTitle(GuiGraphics g, Font font, Component title, Component sub) {
        track();
        PlaceSkin sk = skin();
        sk.gem(g, PAGE_X + 2, PAGE_Y + 5, 2, sk.acc);
        FitText.draw(g, font, title, PAGE_X + 10, PAGE_Y + 1, PAGE_W - 10, 0xFF000000 | sk.acc, false);
        if (sub != null) {
            FitText.draw(g, font, sub, PAGE_X + 10, PAGE_Y + 13, PAGE_W - 10, 0xFF000000 | sk.soft, false);
        }
    }

    // 下の段の手引き (左の頁の下の段)
    public static void footHint(GuiGraphics g, Font font, Component text, int x, int w) {
        // 下の段の中に、縮めずに 2 行まで折り返す
        int c = 0xFF000000 | skin().soft;
        java.util.List<net.minecraft.util.FormattedCharSequence> lines = Marquee.joinRest(font.split(text, w), 2);
        int y = lines.size() == 1 ? PLATE_FOOT_Y + (PLATE_FOOT_H - 8) / 2 : PLATE_FOOT_Y + 2;
        for (net.minecraft.util.FormattedCharSequence l : lines) {
            Marquee.draw(g, font, l, x, y, w, c, false);
            y += 10;
        }
    }

    // 目録の行の色 (行の色は、はじめから板の上の字の色で書いてある。目立つ生成りだけ骨色にそろえる)
    public static int ink(int rgb) {
        return (rgb & 0xFFFFFF) == 0xFFF6EA ? 0xECE6D6 : rgb & 0xFFFFFF;
    }

    public static boolean in(double mx, double my, int x, int y, int w, int h) {
        return mx >= x && mx < x + w && my >= y && my < y + h;
    }
}
