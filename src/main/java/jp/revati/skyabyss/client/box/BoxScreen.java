package jp.revati.skyabyss.client.box;

import java.util.ArrayList;
import java.util.List;
import jp.revati.skyabyss.item.GearTier;
import jp.revati.skyabyss.item.ModGear;
import jp.revati.skyabyss.loot.box.BoxKind;
import jp.revati.skyabyss.loot.box.BoxNetwork;
import jp.revati.skyabyss.loot.box.LootBoxSetup;
import jp.revati.skyabyss.loot.box.LootBoxes;
import net.minecraft.Util;
import jp.revati.skyabyss.client.ui.FitText;
import jp.revati.skyabyss.client.ui.Golden;
import jp.revati.skyabyss.client.ui.PickStage;
import jp.revati.skyabyss.client.ui.UiFit;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.util.Mth;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.network.PacketDistributor;
import org.lwjgl.glfw.GLFW;
import jp.revati.skyabyss.client.ui.Paper;

// 封切り師の画面 (docs/design/52 の 6 章)。
//   一覧: 持っている箱 (種類・帯・数) から選び「開ける」「まとめて開ける」
//   ルーレット: 横に流れる品の帯が 3〜4 秒でゆっくり止まり、真ん中の枠に当たり (帯と当たりはサーバーが決めて送る。画面は見せるだけ)。
//               止まる前後の品は表のいちばん上の階級 (惜しい品)。品が枠を通るたびに刻み、止まると階級ごとの音
//   当たり: 大きな札 (名前・階級・特性・必要 Lv)。「もう一つ開ける」「一覧へ」
//   まとめて: 一つ 1 秒で回し、最後に当たりの一覧。Esc で終わりまで飛ばす
// 組み方は選ぶ画面の PA「人物と札の列」(client/ui/PickStage。docs/review/ui_pick/PICK.md): 世界の上に縁取りの字と皮の札。
// 一覧は左上に題と選んだ箱の名・数・中身、右に選んだ箱を大きく、下に箱の札の列 (選んだ札は持ち上がる)、右下に決めの釦。
// ルーレット・当たり・まとめも同じ舞台: 品は皮の札で、影は階級の色。札は傾けない。
// 品の絵は整数倍だけ (帯は 2 倍、札は 4 倍)
public class BoxScreen extends Screen implements jp.revati.skyabyss.client.ui.TextBounded {
    static final int W = Paper.STAGE_W, H = Paper.STAGE_H;
    // ルーレットの帯 (舞台の横いっぱい) と品の札
    static final int BAND_X0 = 14, BAND_X1 = 394, BAND_Y = 72;
    static final int RC = Golden.S34;
    static final int ROW = Golden.ROW;
    // まとめの札
    static final int SUM_COLS = 12, SUM_CELL = 30, SUM_TILE = 26, SUM_Y = 38;
    // 当たりの札 (左に大きな札)
    static final int CARD_CX = 84, CARD_CY = 118;
    // 一覧の札の列 (下) と、右に大きく置く選んだ箱。決めの釦の幅
    static final int LIST_X0 = 22, LIST_W = 40, LIST_H = 48, LIST_STEP = 44, LIST_Y = 150, LIST_RIGHT = 286;
    static final int BIG_X = 312, BIG_Y = 52, BTN_W = 96;
    static final int TEXT = 0xFFECE4D6, DIM = 0xFFA9ABB8;
    static final float SINGLE_MS = 3800f, BATCH_MS = 1100f;

    enum Mode {
        LIST, WAIT, SPIN, CARD, SUMMARY
    }

    private final UiFit fit = new UiFit();
    private List<String> kinds = new ArrayList<>();
    private List<Integer> counts = new ArrayList<>();
    private int selected;
    private int scroll;
    private Mode mode = Mode.LIST;
    private BoxNetwork.Result result;
    private int spinIndex;
    private long spinStart;
    private float spinMs;
    private float jitter;
    private int lastTick;
    private boolean landed;
    private long landedAt;

    BoxScreen(BoxNetwork.View view) {
        super(Component.translatable("skyabyss_box.screen.title"));
        update(view);
    }

    void update(BoxNetwork.View view) {
        String keep = selectedKind();
        kinds = new ArrayList<>(view.kinds());
        counts = new ArrayList<>(view.counts());
        int i = keep == null ? -1 : kinds.indexOf(keep);
        selected = i >= 0 ? i : Mth.clamp(selected, 0, Math.max(0, kinds.size() - 1));
        if (mode == Mode.LIST || mode == Mode.CARD) {
            rebuild();
        }
    }

    private String selectedKind() {
        return selected >= 0 && selected < kinds.size() ? kinds.get(selected) : null;
    }

    private int countOf(String kind) {
        int i = kinds.indexOf(kind);
        return i < 0 ? 0 : counts.get(i);
    }

    @Override
    protected void init() {
        fit.fit(width, height, W, H, 3f);
        rebuild();
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }

    // ---------------------------------------------------------------- ボタン
    // 決めの釦は右下 (PA)。一覧は「開ける」、二つ以上あればその上に「まとめて開ける」。当たりは「もう一つ開ける」とその左に「一覧へ」
    private void rebuild() {
        clearWidgets();
        int bx = PickStage.RIGHT_X + PickStage.RIGHT_W - BTN_W;
        int by = PickStage.FOOT_Y - 2;
        switch (mode) {
            case LIST -> {
                String k = selectedKind();
                if (k != null) {
                    int n = countOf(k);
                    addRenderableWidget(new PickStage.Btn(bx, by, BTN_W, 18, Component.translatable("skyabyss_box.screen.open"), b -> request(k, 1)));
                    if (n > 1) {
                        int all = Math.min(n, LootBoxes.MAX_BATCH);
                        addRenderableWidget(new PickStage.Btn(bx, by - 22, BTN_W, 18, Component.translatable("skyabyss_box.screen.open_all", all), b -> request(k, all)));
                    }
                }
            }
            case CARD -> {
                String k = result.kind();
                if (countOf(k) > 0) {
                    addRenderableWidget(new PickStage.Btn(bx, by, BTN_W, 18, Component.translatable("skyabyss_box.screen.again"), b -> request(k, 1)));
                }
                addRenderableWidget(new PickStage.Btn(bx - BTN_W - 6, by, BTN_W, 18, Component.translatable("skyabyss_box.screen.back"), b -> toList()));
            }
            case SUMMARY -> addRenderableWidget(new PickStage.Btn(bx, by, BTN_W, 18, Component.translatable("skyabyss_box.screen.back"), b -> toList()));
            default -> {
            }
        }
    }

    private void request(String kind, int n) {
        mode = Mode.WAIT;
        rebuild();
        PacketDistributor.sendToServer(new BoxNetwork.Open(kind, n));
    }

    private void toList() {
        mode = Mode.LIST;
        result = null;
        rebuild();
    }

    // ---------------------------------------------------------------- ルーレット
    void spin(BoxNetwork.Result r) {
        result = r;
        spinIndex = 0;
        mode = Mode.SPIN;
        startSpin();
        rebuild();
    }

    private void startSpin() {
        spinStart = Util.getMillis();
        spinMs = result.gear().size() > 1 ? BATCH_MS : SINGLE_MS;
        // 止まる所を枠の中で少しずらす (いつも真ん中ぴったりでは作り物に見える)
        jitter = (float) (Math.random() - 0.5) * 0.56f;
        lastTick = -1;
        landed = false;
    }

    private float offset() {
        float t = Mth.clamp((Util.getMillis() - spinStart) / spinMs, 0f, 1f);
        float e = 1f - (float) Math.pow(1f - t, 4);
        return (LootBoxes.WIN + jitter * (1f - landedPull())) * RC * e;
    }

    // 止まってから、ずれを真ん中へゆっくり寄せる
    private float landedPull() {
        return landed ? Mth.clamp((Util.getMillis() - landedAt) / 400f, 0f, 1f) : 0f;
    }

    @Override
    public void tick() {
        if (mode != Mode.SPIN || result == null) {
            return;
        }
        long now = Util.getMillis();
        if (!landed && now - spinStart >= spinMs) {
            land(result.gear().get(spinIndex));
        }
        boolean batch = result.gear().size() > 1;
        if (landed && now - landedAt > (batch ? 380 : 900)) {
            if (spinIndex + 1 < result.gear().size()) {
                spinIndex++;
                startSpin();
            } else {
                mode = batch ? Mode.SUMMARY : Mode.CARD;
                rebuild();
            }
        }
    }

    private void land(ItemStack gear) {
        landed = true;
        landedAt = Util.getMillis();
        GearTier t = tier(gear);
        if (t.atLeast(GearTier.HEROIC)) {
            play(jp.revati.skyabyss.registry.SeSounds.BELL_BLOCK.get(), 0.8f, 1.0f);
            play(jp.revati.skyabyss.registry.CueSounds.LOOT_HEROIC.get(), 0.9f, 1.0f);
        } else if (t.atLeast(GearTier.EPIC)) {
            play(jp.revati.skyabyss.registry.CueSounds.LOOT_EPIC.get(), 0.8f, 1.0f);
        } else {
            play(jp.revati.skyabyss.registry.SeSounds.EXPERIENCE_ORB_PICKUP.get(), 0.6f, 1.1f);
        }
    }

    private void skip() {
        GearTier best = GearTier.COMMON;
        ItemStack top = ItemStack.EMPTY;
        for (int i = spinIndex; i < result.gear().size(); i++) {
            GearTier t = tier(result.gear().get(i));
            if (top.isEmpty() || t.atLeast(best)) {
                best = t;
                top = result.gear().get(i);
            }
        }
        if (!landed && !top.isEmpty()) {
            land(top);
        }
        mode = result.gear().size() > 1 ? Mode.SUMMARY : Mode.CARD;
        rebuild();
    }

    private void play(SoundEvent sound, float volume, float pitch) {
        if (minecraft != null && minecraft.player != null) {
            minecraft.player.playSound(sound, volume, pitch);
        }
    }

    static GearTier tier(ItemStack s) {
        return s.getItem() instanceof ModGear g ? g.tier() : GearTier.COMMON;
    }

    // 撮影用: 見本の箱で開く (which = list / spin / card / summary)
    public static Screen demo(String which) {
        List<String> kinds = new ArrayList<>();
        List<Integer> counts = new ArrayList<>();
        for (int i = 0; i < Math.min(9, BoxKind.ALL.size()); i++) {
            kinds.add(BoxKind.ALL.get(i).id());
            counts.add(1 + i * 2);
        }
        BoxScreen s = new BoxScreen(new BoxNetwork.View(kinds, counts));
        if (which.equals("list")) {
            return s;
        }
        BoxKind k = BoxKind.ALL.get(0);
        List<Item> pool = LootBoxes.pool(k);
        List<ItemStack> gear = new ArrayList<>();
        int n = which.equals("summary") ? 20 : 1;
        for (int i = 0; i < n && !pool.isEmpty(); i++) {
            gear.add(new ItemStack(pool.get(i % pool.size())));
        }
        List<List<ItemStack>> reels = new ArrayList<>();
        for (int r = 0; r < n; r++) {
            List<ItemStack> reel = new ArrayList<>();
            for (int i = 0; i < LootBoxes.REEL && !pool.isEmpty(); i++) {
                reel.add(new ItemStack(pool.get((i * 7 + r) % pool.size())));
            }
            reels.add(reel);
        }
        return s.demo(new BoxNetwork.Result(k.id(), gear, reels), which.equals("spin") ? Mode.SPIN : which.equals("card") ? Mode.CARD : Mode.SUMMARY);
    }

    // 撮影用: 見本の結果で当たりの札・まとめ・ルーレットを開く
    BoxScreen demo(BoxNetwork.Result r, Mode m) {
        result = r;
        spinIndex = 0;
        mode = m;
        if (m == Mode.SPIN) {
            startSpin();
        }
        return this;
    }

    // ---------------------------------------------------------------- 描く
    @Override
    public void renderBackground(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        PickStage.dim(g, width, height);
    }

    @Override
    public void render(GuiGraphics g, int screenX, int screenY, float partialTick) {
        fit.fit(width, height, W, H, 3f);
        renderBackground(g, screenX, screenY, partialTick);
        int mx = (int) Math.floor(fit.x(screenX));
        int my = (int) Math.floor(fit.y(screenY));
        fit.begin(g);
        ItemStack hover = ItemStack.EMPTY;
        switch (mode) {
            case LIST, WAIT -> hover = drawList(g, mx, my);
            case SPIN -> drawSpin(g);
            case CARD -> hover = drawCard(g, mx, my);
            case SUMMARY -> hover = drawSummary(g, mx, my);
        }
        for (var r : renderables) {
            r.render(g, mx, my, partialTick);
        }
        fit.end(g);
        if (!hover.isEmpty()) {
            g.renderTooltip(font, hover, screenX, screenY);
        }
    }

    // 品の絵を整数倍で (k = 1, 2, 3, 4)
    private void item(GuiGraphics g, ItemStack s, int x, int y, int k) {
        g.pose().pushPose();
        g.pose().translate(x, y, 0);
        g.pose().scale(k, k, 1f);
        g.renderItem(s, 0, 0);
        g.pose().popPose();
    }

    private static ItemStack boxStack(String kind) {
        BoxKind k = BoxKind.byId(kind);
        Item item = k == null ? null : LootBoxSetup.item(k);
        return item == null ? ItemStack.EMPTY : new ItemStack(item);
    }

    // 文の行 (行 11、縁取りの字で世界の上に)。maxY を越える行は描かない。描いた下端を返す
    private int lines(GuiGraphics g, List<Component> lines, int x, int y, int w, int maxY, int color) {
        // 字のまとまりの後ろに薄い暗い幕 (空や家の上でも読める)
        int rows = 0;
        int wide = 0;
        for (Component c : lines) {
            for (FormattedCharSequence s : jp.revati.skyabyss.client.ui.JpWrap.split(font, c, w)) {
                if (y + rows * 11 + 9 <= maxY) {
                    rows++;
                    wide = Math.max(wide, font.width(s));
                }
            }
        }
        if (rows > 0) {
            PickStage.skin().veil(g, x - 6, y - 5, wide + 12, rows * 11 + 8);
        }
        for (Component c : lines) {
            for (FormattedCharSequence s : jp.revati.skyabyss.client.ui.JpWrap.split(font, c, w)) {
                if (y + 9 > maxY) {
                    return y;
                }
                int rgb = c.getStyle().getColor() != null ? c.getStyle().getColor().getValue() : color;
                // 暗い灰の添え書きも読める明るさまで上げる
                if (Math.max(rgb >> 16 & 0xFF, Math.max(rgb >> 8 & 0xFF, rgb & 0xFF)) < 0x90) {
                    rgb = 0x9A9AA6;
                }
                PickStage.say(g, font, s, x, y, rgb);
                y += 11;
            }
        }
        return y;
    }

    // 一覧の札の列 (下。選んだ札は持ち上がる)
    private int listVisible() {
        return (LIST_RIGHT - LIST_X0) / LIST_STEP;
    }

    private int listX(int i) {
        return LIST_X0 + i * LIST_STEP;
    }

    private int listAt(double mx, double my) {
        for (int i = 0; i < listVisible() && i + scroll < kinds.size(); i++) {
            int x = listX(i);
            if (mx >= x && mx < x + LIST_W && my >= LIST_Y - PickStage.LIFT && my < LIST_Y + LIST_H) {
                return i + scroll;
            }
        }
        return -1;
    }

    // 一覧 (PA: 左上に題と選んだ箱の名・数・中身、右に選んだ箱を大きく、下に箱の札の列、右下に決めの釦)。大きな箱に指があればその品を返す
    private ItemStack drawList(GuiGraphics g, int mx, int my) {
        PickStage.backdrop(g, fit, width, height);
        jp.revati.skyabyss.client.ui.PlaceSkin skin = PickStage.skin();
        PickStage.title(g, font, title, Component.translatable("skyabyss_box.screen.kinds", kinds.size()));
        scroll = Mth.clamp(scroll, 0, Math.max(0, kinds.size() - listVisible()));
        if (kinds.isEmpty()) {
            lines(g, List.of(Component.translatable("skyabyss_box.screen.none")), 14, 48, 240, 140, PickStage.GREY);
        }
        int hot = listAt(mx, my);
        for (int i = 0; i < listVisible() && i + scroll < kinds.size(); i++) {
            int k = i + scroll;
            boolean on = k == selected;
            int x = listX(i);
            int y = LIST_Y - (on ? PickStage.LIFT : 0);
            skin.card(g, x, y, LIST_W, LIST_H, on, k == hot && !on, 60 + k);
            item(g, boxStack(kinds.get(k)), x + (LIST_W - 32) / 2, y + 4, 2);
            String n = "×" + counts.get(k);
            g.drawString(font, n, x + (LIST_W - font.width(n)) / 2, y + LIST_H - 12, 0xFF000000 | (on ? skin.acc : skin.ink), false);
        }
        // 札が入りきらないときの送り (左右の端の三角)
        if (scroll > 0) {
            PickStage.say(g, font, Component.literal("◀"), LIST_X0 - 10, LIST_Y + LIST_H / 2 - 4, PickStage.WHITE);
        }
        if (scroll + listVisible() < kinds.size()) {
            PickStage.say(g, font, Component.literal("▶"), LIST_RIGHT + 2, LIST_Y + LIST_H / 2 - 4, PickStage.WHITE);
        }
        if (mode == Mode.WAIT) {
            PickStage.hint(g, font, Component.translatable("skyabyss_box.screen.cutting"));
        }
        String k = selectedKind();
        if (k == null) {
            return ItemStack.EMPTY;
        }
        // 左上: 選んだ箱の名・数・中身
        ItemStack s = boxStack(k);
        PickStage.say(g, font, Component.literal(PickStage.cut(font, s.getHoverName().getString(), 250)), 14, 46, skin.acc);
        PickStage.say(g, font, Component.translatable("skyabyss_box.screen.count", countOf(k)), 14, 58, PickStage.WHITE);
        List<Component> tip = new ArrayList<>(Screen.getTooltipFromItem(minecraft, s));
        tip.remove(0);
        tip.removeIf(c -> c.getString().isBlank());
        lines(g, tip, 14, 74, 240, LIST_Y - 12, PickStage.GREY);
        // 右: 選んだ箱を大きく (4 倍)
        item(g, s, BIG_X, BIG_Y, 4);
        boolean over = mx >= BIG_X && mx < BIG_X + 64 && my >= BIG_Y && my < BIG_Y + 64;
        return over ? s : ItemStack.EMPTY;
    }

    private void drawSpin(GuiGraphics g) {
        PickStage.backdrop(g, fit, width, height);
        jp.revati.skyabyss.client.ui.PlaceSkin skin = PickStage.skin();
        ItemStack box = boxStack(result.kind());
        PickStage.title(g, font, box.getHoverName(), result.gear().size() > 1 ? Component.literal((spinIndex + 1) + " / " + result.gear().size()) : null);
        List<ItemStack> reel = result.reels().get(spinIndex);
        int bandH = RC + Golden.S8;
        int bandY = BAND_Y;
        int cx = W / 2;
        // 帯の地 (皮の外の線の色)
        jp.revati.skyabyss.client.ui.PlaceSkin.rounded(g, BAND_X0, bandY, BAND_X1 - BAND_X0, bandH, 3, skin.edge);
        float off = offset();
        jp.revati.skyabyss.client.ui.TextClip.clipPosed(g, BAND_X0 + 1, bandY + 1, BAND_X1 - BAND_X0 - 2, bandH - 2);
        for (int i = 0; i < reel.size(); i++) {
            float ix = cx + i * RC - off - RC / 2f;
            if (ix < BAND_X0 - RC || ix > BAND_X1) {
                continue;
            }
            int ixi = Math.round(ix);
            ItemStack s = reel.get(i);
            int col = 0xFF000000 | tier(s).rgb();
            // 品の札 (皮の札。下の端に階級の色)
            skin.card(g, ixi + 1, bandY + 3, RC - 2, bandH - 6, false, false, i);
            g.fill(ixi + 4, bandY + bandH - 8, ixi + RC - 4, bandY + bandH - 6, col);
            item(g, s, ixi + 1, bandY + 4, 2);
        }
        g.disableScissor();
        // 刻み: 品が真ん中の枠を通るたび
        int idx = (int) Math.floor((off + RC / 2f) / RC);
        if (idx != lastTick && !landed) {
            if (lastTick >= 0) {
                float t = Mth.clamp((Util.getMillis() - spinStart) / spinMs, 0f, 1f);
                play(jp.revati.skyabyss.registry.SeSounds.NOTE_BLOCK_HAT.value(), 0.35f, 1.4f + 0.4f * t);
            }
            lastTick = idx;
        }
        // 真ん中の枠 (止まると階級の色) と上下の差し色の菱
        int fx = cx - RC / 2 - 2;
        int frame = landed ? (0xFF000000 | tier(result.gear().get(spinIndex)).rgb()) : (0xFF000000 | skin.acc);
        g.renderOutline(fx, bandY + 1, RC + 4, bandH - 2, frame);
        g.renderOutline(fx - 1, bandY, RC + 6, bandH, frame);
        PickStage.diamond(g, cx, bandY - 5, 3, frame);
        PickStage.diamond(g, cx, bandY + bandH + 5, 3, frame);
        if (landed) {
            ItemStack win = result.gear().get(spinIndex);
            int ny = bandY + bandH + 14;
            String name = PickStage.cut(font, win.getHoverName().getString(), W - 40);
            PickStage.say(g, font, Component.literal(name), cx - font.width(name) / 2, ny, tier(win).rgb());
            String tn = Component.translatable(tier(win).translationKey()).getString();
            PickStage.say(g, font, Component.literal(tn), cx - font.width(tn) / 2, ny + 12, PickStage.GREY);
        }
        PickStage.hint(g, font, Component.translatable("skyabyss_box.screen.skip"));
    }

    // 当たりの札。品に指があればその品を返す
    private ItemStack drawCard(GuiGraphics g, int mx, int my) {
        PickStage.backdrop(g, fit, width, height);
        jp.revati.skyabyss.client.ui.PlaceSkin skin = PickStage.skin();
        ItemStack win = result.gear().get(0);
        int col = tier(win).rgb();
        // 題は当たりの名前 (階級の色) と階級
        PickStage.say(g, font, Component.literal(PickStage.cut(font, win.getHoverName().getString(), 360)), 14, 12, col);
        PickStage.say(g, font, Component.translatable(tier(win).translationKey()), 14, 26, PickStage.GREY);
        // 左に大きな札 (傾けない。影は階級の色) に、品を 4 倍で
        int x0 = CARD_CX - PickStage.CARD_W / 2, y0 = CARD_CY - PickStage.cardH() / 2;
        jp.revati.skyabyss.client.ui.PlaceSkin.rounded(g, x0 + 3, y0 + 3, PickStage.CARD_W, PickStage.cardH(), 3, col);
        skin.card(g, x0, y0, PickStage.CARD_W, PickStage.cardH(), true, false, 7);
        item(g, win, CARD_CX - 32, CARD_CY - 52, 4);
        FitText.drawCentered(g, font, Component.literal(win.getHoverName().getString()), CARD_CX, CARD_CY + 26, PickStage.CARD_W - 16, 0xFF000000 | skin.ink, false);
        FitText.drawCentered(g, font, Component.literal(Component.translatable(tier(win).translationKey()).getString()), CARD_CX, CARD_CY + 40,
                PickStage.CARD_W - 16, 0xFF000000 | skin.soft, false);
        // 右: 品の説明 (縁取りの字)
        List<Component> tip = new ArrayList<>(Screen.getTooltipFromItem(minecraft, win));
        tip.remove(0);
        lines(g, tip, 156, 40, 236, 196, PickStage.WHITE);
        boolean over = mx >= CARD_CX - 34 && mx < CARD_CX + 34 && my >= CARD_CY - 54 && my < CARD_CY + 14;
        return over ? win : ItemStack.EMPTY;
    }

    private int maxSummary() {
        return SUM_COLS * ((196 - SUM_Y) / SUM_CELL);
    }

    private int sumX(int i) {
        return (W - SUM_COLS * SUM_CELL) / 2 + (i % SUM_COLS) * SUM_CELL + (SUM_CELL - SUM_TILE) / 2;
    }

    private int sumY(int i) {
        return SUM_Y + (i / SUM_COLS) * SUM_CELL;
    }

    // まとめ: 開けた品の札 (皮の札、影は階級の色。指した札は持ち上がる)。指の下の品を返す
    private ItemStack drawSummary(GuiGraphics g, int mx, int my) {
        PickStage.backdrop(g, fit, width, height);
        jp.revati.skyabyss.client.ui.PlaceSkin skin = PickStage.skin();
        PickStage.title(g, font, Component.translatable("skyabyss_box.screen.summary", result.gear().size()), null);
        ItemStack hover = ItemStack.EMPTY;
        for (int i = 0; i < result.gear().size() && i < maxSummary(); i++) {
            int x = sumX(i);
            int y = sumY(i);
            ItemStack s = result.gear().get(i);
            boolean on = mx >= x && mx < x + SUM_TILE && my >= y && my < y + SUM_TILE;
            int lift = on ? 2 : 0;
            jp.revati.skyabyss.client.ui.PlaceSkin.rounded(g, x + 2, y + 2, SUM_TILE, SUM_TILE, 3, tier(s).rgb());
            skin.card(g, x, y - lift, SUM_TILE, SUM_TILE, on, false, i);
            item(g, s, x + 5, y + 5 - lift, 1);
            if (on) {
                hover = s;
            }
        }
        return hover;
    }

    // ---------------------------------------------------------------- 押す
    @Override
    public boolean mouseClicked(double screenX, double screenY, int button) {
        double mx = fit.x(screenX);
        double my = fit.y(screenY);
        if (mode == Mode.LIST && button == 0) {
            int r = listAt(mx, my);
            if (r >= 0) {
                if (selected != r) {
                    selected = r;
                    play(jp.revati.skyabyss.registry.SeSounds.UI_BUTTON_CLICK.value(), 0.4f, 1.3f);
                    rebuild();
                }
                return true;
            }
        }
        if (mode == Mode.SPIN && button == 0) {
            return true;
        }
        return super.mouseClicked(mx, my, button);
    }

    @Override
    public boolean mouseReleased(double screenX, double screenY, int button) {
        return super.mouseReleased(fit.x(screenX), fit.y(screenY), button);
    }

    @Override
    public boolean mouseScrolled(double screenX, double screenY, double dx, double dy) {
        if (mode == Mode.LIST && dy != 0) {
            scroll -= (int) Math.signum(dy);
            return true;
        }
        return super.mouseScrolled(screenX, screenY, dx, dy);
    }

    @Override
    public boolean keyPressed(int keyCode, int scanCode, int modifiers) {
        boolean enter = keyCode == GLFW.GLFW_KEY_ENTER || keyCode == GLFW.GLFW_KEY_KP_ENTER;
        if ((keyCode == GLFW.GLFW_KEY_ESCAPE || enter) && mode == Mode.SPIN) {
            skip();
            return true;
        }
        if (keyCode == GLFW.GLFW_KEY_ESCAPE && mode == Mode.WAIT) {
            return true;
        }
        return super.keyPressed(keyCode, scanCode, modifiers);
    }

    @Override
    public void removed() {
        PacketDistributor.sendToServer(new BoxNetwork.Closed());
    }

    @Override
    public int[] textBounds() {
        fit.fit(width, height, W, H, 3f);
        return fit.screenRect(0, 0, W, H);
    }
}
