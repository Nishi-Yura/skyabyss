package jp.revati.skyabyss.client.facility;

import java.util.List;

import jp.revati.skyabyss.client.ui.FitText;
import jp.revati.skyabyss.client.ui.PlaceSkin;
import jp.revati.skyabyss.client.ui.UiFit;
import jp.revati.skyabyss.facility.FacilityNetwork;
import jp.revati.skyabyss.facility.FacilitySetup;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.network.PacketDistributor;

// 店の画面 (docs/design/35 の 3.1・3.3)。バニラの取引の画面は使わない。
// 組み方は O3「吹き出しと品の札」(docs/review/ui_o3/O3.md。どうぶつの森の店・Stardew): 世界を隠さず、店主は 3D で見えたまま。
//   右上の台に品の札 4 × 2 (品の絵を 2 倍、下に銭と値段。鍵の品は「？」と何章から)。8 品を超えたら台の下の ◀ ▶ で頁を送る。
//   台の上の縁につまみ (買う / 売る / 買い戻す)。台の右下に手持ちの札。
//   左下の吹き出しは、上の縁に店主の名前の札、選んだ品について話す (1 行目 = 品の名と店主の一言、2 行目 = 種類など と値段。足りない素材は紅)。
//   吹き出しの右に選択肢を字で (1 つ買う / 8 つ買う / やめておく。番号キーでも)。
// 皮 (色・面の材料・縁の飾り) は場所で替わる (client/ui/PlaceSkin。サーバーが facility/ShopPlace で決める)。
//   買う: 1 つ / 8 つ。章が届かない品は伏せ、日に限りのある品は「残り」。
//   売る: 一口 / 手持ちの全部。封切り師の買い取りでは、何段目の何番の枠か。
//   買い戻す: 売った品の控え (facility/SoldLog。最近の 10 品)。売った値で戻る。
// 札に指を置くと、品の詳しい札を台の左に出す (吹き出しと店主を隠さない)。決めるのはサーバー (ShopService)。押すたびに新しい並びが届く。
@net.neoforged.fml.common.EventBusSubscriber(modid = jp.revati.skyabyss.SkyAbyss.MODID, value = net.neoforged.api.distmarker.Dist.CLIENT)
public class ShopScreen extends Screen {
    // 店を開いているあいだは手を描かない (選択肢と店主を隠さない)
    @net.neoforged.bus.api.SubscribeEvent
    static void onHand(net.neoforged.neoforge.client.event.RenderHandEvent event) {
        if (o3Open()) {
            event.setCanceled(true);
        }
    }

    // 同じく、照準の先のブロックの縁取りも描かない
    @net.neoforged.bus.api.SubscribeEvent
    static void onHighlight(net.neoforged.neoforge.client.event.RenderHighlightEvent.Block event) {
        if (o3Open()) {
            event.setCanceled(true);
        }
    }

    // O3 の吹き出しの画面 (店・会話) を開いているか
    public static boolean o3Open() {
        net.minecraft.client.gui.screens.Screen s = Minecraft.getInstance().screen;
        return s instanceof ShopScreen || s instanceof jp.revati.skyabyss.client.npc.DialogueScreen || s instanceof jp.revati.skyabyss.client.ui.O3Stage.Marked;
    }

    // 舞台 (論理の大きさ。UiFit で画素ちょうどに広げる)
    static final int W = 400, H = 225;
    // 品の台
    static final int TABLE_X = 196, TABLE_Y = 14, TABLE_W = 196, TABLE_H = 128;
    static final int CARD_X = 206, CARD_Y = 26, CARD_W = 40, CARD_H = 50, CARD_DX = 46, CARD_DY = 56, PER_PAGE = 8;
    // 手持ち・頁送り
    static final int PURSE_Y = 146;
    // 吹き出し
    static final int BUBBLE_X = 22, BUBBLE_Y = 160, BUBBLE_W = 258, BUBBLE_H = 54;
    // 選択肢
    static final int CHOICE_X = 298, CHOICE_Y = 160, CHOICE_DY = 15;

    private final UiFit fit = new UiFit();
    private FacilityNetwork.ShopView view;
    private PlaceSkin skin;
    // 0 = 買う、1 = 売る、2 = 買い戻す
    private static final int BUY = 0, SELL = 1, BACK = 2;
    private int mode;
    // 選んだ品 (一覧の中の番号)。頁は選んだ品から決まる
    private int focus;
    private int page;
    private boolean closedByServer;

    public ShopScreen(FacilityNetwork.ShopView view) {
        super(Component.translatable(view.title()));
        this.view = view;
        this.skin = PlaceSkin.of(view.place());
        this.mode = sellOnly() ? SELL : BUY;
    }

    // 出すつまみ (左から)
    private List<Integer> tabs() {
        List<Integer> t = new java.util.ArrayList<>();
        if (sellOnly()) {
            t.add(SELL);
        } else {
            t.add(BUY);
            if (!view.sells().isEmpty()) {
                t.add(SELL);
            }
        }
        if (!view.sold().isEmpty()) {
            t.add(BACK);
        }
        return t;
    }

    // 封切り師の買い取り: 売るだけの店 (facility/Buyback)
    private boolean sellOnly() {
        return jp.revati.skyabyss.facility.Buyback.ID.equals(view.shop());
    }

    public String shop() {
        return view.shop();
    }

    public void update(FacilityNetwork.ShopView v) {
        this.view = v;
        this.skin = PlaceSkin.of(v.place());
        if (!tabs().contains(mode)) {
            mode = tabs().get(0);
        }
        clamp();
    }

    public void closeFromServer() {
        closedByServer = true;
        onClose();
    }

    @Override
    protected void init() {
        fit.fit(width, height, W, H, 3f);
        clamp();
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }

    @Override
    public void removed() {
        if (!closedByServer && Minecraft.getInstance().getConnection() != null) {
            PacketDistributor.sendToServer(new FacilityNetwork.ShopClosed());
        }
    }

    private int count() {
        return mode == SELL ? view.sells().size() : mode == BACK ? view.sold().size() : view.goods().size();
    }

    private int pages() {
        return Math.max(1, (count() + PER_PAGE - 1) / PER_PAGE);
    }

    private void clamp() {
        focus = Math.max(0, Math.min(focus, count() - 1));
        page = Math.max(0, Math.min(page, pages() - 1));
    }

    // 世界をそのまま見せる (ぼかしも暗くもしない)
    @Override
    public void renderBackground(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
    }

    private static ItemStack coin() {
        return new ItemStack(FacilitySetup.BELL_COIN.get());
    }

    // ---------------------------------------------------------------- 当たり
    private static boolean in(double mx, double my, int x, int y, int w, int h) {
        return mx >= x && mx < x + w && my >= y && my < y + h;
    }

    // 札の番号 (頁の中。-1 = なし)
    private int cardAt(double mx, double my) {
        for (int k = 0; k < PER_PAGE; k++) {
            int i = page * PER_PAGE + k;
            if (i < count() && in(mx, my, cardX(k), cardY(k), CARD_W, CARD_H)) {
                return i;
            }
        }
        return -1;
    }

    private static int cardX(int k) {
        return CARD_X + (k % 4) * CARD_DX;
    }

    private static int cardY(int k) {
        return CARD_Y + (k / 4) * CARD_DY;
    }

    private int tabAt(double mx, double my, Font font) {
        List<Integer> tabs = tabs();
        int x = TABLE_X + 8;
        for (int t = 0; t < tabs.size(); t++) {
            int w = PlaceSkin.tabWidth(font, tabLabel(tabs.get(t)));
            if (in(mx, my, x, TABLE_Y - 13, w, 14)) {
                return t;
            }
            x += w + 2;
        }
        return -1;
    }

    private int choiceAt(double mx, double my, Font font) {
        List<Component> cs = choices();
        for (int i = 0; i < cs.size(); i++) {
            if (in(mx, my, CHOICE_X - 10, CHOICE_Y + i * CHOICE_DY - 2, font.width(cs.get(i)) + 14, CHOICE_DY)) {
                return i;
            }
        }
        return -1;
    }

    // 頁送りの ◀ ▶ (台の下、手持ちの左)
    private static final int PAGER_X = TABLE_X + 6;

    private int pagerAt(double mx, double my) {
        if (pages() <= 1) {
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

    // ---------------------------------------------------------------- 文
    private Component tabLabel(int m) {
        return Component.translatable(m == BUY ? "gui.skyabyss.shop.buy" : m == BACK ? "gui.skyabyss.shop.back" : sellOnly() ? "gui.skyabyss.buyback.tab" : "gui.skyabyss.shop.sell");
    }

    private List<Component> choices() {
        Component leave = Component.translatable("gui.skyabyss.shop.leave");
        if (count() == 0) {
            return List.of(leave);
        }
        if (mode == BUY) {
            return List.of(Component.translatable("gui.skyabyss.shop.buy_one"), Component.translatable("gui.skyabyss.shop.buy_eight"), leave);
        }
        if (mode == SELL) {
            return List.of(Component.translatable("gui.skyabyss.shop.sell_one"), Component.translatable("gui.skyabyss.shop.sell_all"), leave);
        }
        return List.of(Component.translatable("gui.skyabyss.shop.back"), leave);
    }

    // 選択肢 i が今 押せるか (やめておくはいつでも)
    private boolean choiceOk(int i) {
        if (i == choices().size() - 1) {
            return true;
        }
        if (focus < 0 || focus >= count()) {
            return false;
        }
        if (mode == BACK) {
            return view.coins() >= view.sold().get(focus).coins();
        }
        if (mode == SELL) {
            return true;
        }
        FacilityNetwork.GoodView v = view.goods().get(focus);
        return !v.locked() && v.left() != 0;
    }

    // 店主の名前 (実体が見えていればその名、なければ店の名)
    private Component keeperName() {
        Minecraft mc = Minecraft.getInstance();
        if (view.npc() >= 0 && mc.level != null) {
            Entity e = mc.level.getEntity(view.npc());
            if (e != null) {
                return Component.literal(e.getDisplayName().getString());
            }
        }
        return title;
    }

    // ---------------------------------------------------------------- 描く
    @Override
    public void render(GuiGraphics g, int screenX, int screenY, float partialTick) {
        fit.fit(width, height, W, H, 3f);
        int mouseX = (int) Math.floor(fit.x(screenX));
        int mouseY = (int) Math.floor(fit.y(screenY));
        Font font = Minecraft.getInstance().font;
        if (focus >= count()) {
            clamp();
        }
        fit.begin(g);
        // 台とつまみ
        skin.box(g, TABLE_X, TABLE_Y, TABLE_W, TABLE_H, 21);
        List<Integer> tabs = tabs();
        int tx = TABLE_X + 8;
        int hoverTab = tabAt(mouseX, mouseY, font);
        for (int t = 0; t < tabs.size(); t++) {
            tx += skin.tab(g, font, tx, TABLE_Y, tabLabel(tabs.get(t)), tabs.get(t) == mode, t == hoverTab) + 2;
        }
        // 品の札
        int hoverCard = cardAt(mouseX, mouseY);
        int n = count();
        if (n == 0) {
            Component e = Component.translatable(mode == BACK ? "gui.skyabyss.shop.back_empty" : sellOnly() ? "gui.skyabyss.buyback.empty"
                    : mode == SELL ? "gui.skyabyss.shop.nothing_bought" : "gui.skyabyss.shop.empty");
            FitText.draw(g, font, e, TABLE_X + 14, TABLE_Y + TABLE_H / 2 - 4, TABLE_W - 28, 0xFF000000 | skin.soft, false);
        }
        for (int k = 0; k < PER_PAGE; k++) {
            int i = page * PER_PAGE + k;
            if (i >= n) {
                break;
            }
            drawCard(g, font, i, cardX(k), cardY(k), i == focus, i == hoverCard);
        }
        // 手持ちと頁送り
        String coins = String.format("%,d", view.coins());
        int pw = font.width(coins) + 26;
        skin.purse(g, TABLE_X + TABLE_W, PURSE_Y, pw);
        small(g, coin(), TABLE_X + TABLE_W - pw + 5, PURSE_Y + 3);
        g.drawString(font, coins, TABLE_X + TABLE_W - 5 - font.width(coins), PURSE_Y + 4, 0xFF000000 | skin.ink, false);
        if (pages() > 1) {
            int pg = pagerAt(mouseX, mouseY);
            PlaceSkin.outlined(g, font, Component.literal("◀"), PAGER_X, PURSE_Y + 4, page > 0 ? (pg < 0 ? skin.choiceAcc : 0xF4F0E6) : 0x707070);
            String ps = (page + 1) + " / " + pages();
            PlaceSkin.outlined(g, font, Component.literal(ps), PAGER_X + 28 - font.width(ps) / 2, PURSE_Y + 4, 0xF4F0E6);
            PlaceSkin.outlined(g, font, Component.literal("▶"), PAGER_X + 46, PURSE_Y + 4, page < pages() - 1 ? (pg > 0 ? skin.choiceAcc : 0xF4F0E6) : 0x707070);
        }
        // 吹き出し (名前の札と尾)
        skin.bubble(g, font, BUBBLE_X, BUBBLE_Y, BUBBLE_W, BUBBLE_H, 10, keeperName());
        drawTalk(g, font);
        // 選択肢
        List<Component> cs = choices();
        int hoverChoice = choiceAt(mouseX, mouseY, font);
        for (int i = 0; i < cs.size(); i++) {
            int y = CHOICE_Y + i * CHOICE_DY;
            boolean ok = choiceOk(i);
            boolean hot = i == hoverChoice && ok;
            if (hot || (hoverChoice < 0 && i == 0 && ok)) {
                skin.choiceMark(g, CHOICE_X - 8, y + 2);
            }
            int c = !ok ? 0x8A8A8A : hot || (hoverChoice < 0 && i == 0) ? skin.choiceAcc : 0xF4F0E6;
            PlaceSkin.outlined(g, font, cs.get(i), CHOICE_X, y, c);
        }
        fit.end(g);
        // 札に指を置いたときだけ、品の詳しい札を台の左に
        if (hoverCard >= 0) {
            ItemStack s = stackOf(hoverCard);
            if (!s.isEmpty()) {
                List<Component> lines = Screen.getTooltipFromItem(Minecraft.getInstance(), s);
                int tw = 0;
                for (Component l : lines) {
                    tw = Math.max(tw, font.width(l));
                }
                int[] r = fit.screenRect(TABLE_X, TABLE_Y, TABLE_W, TABLE_H);
                int x = Math.max(4, r[0] - tw - 20);
                g.renderTooltip(font, lines, s.getTooltipImage(), s, x, r[1] + 12);
            }
        }
    }

    private ItemStack stackOf(int i) {
        if (mode == SELL) {
            return view.sells().get(i).item();
        }
        if (mode == BACK) {
            return view.sold().get(i).item();
        }
        FacilityNetwork.GoodView v = view.goods().get(i);
        return v.locked() ? ItemStack.EMPTY : v.stack();
    }

    // 札: 品の絵 2 倍、下に銭と値段 (鍵の品は「？」と何章から)
    private void drawCard(GuiGraphics g, Font font, int i, int x, int y, boolean on, boolean hover) {
        skin.card(g, x, y, CARD_W, CARD_H, on, hover, 30 + i);
        int price;
        boolean enough = true;
        ItemStack s;
        if (mode == BUY) {
            FacilityNetwork.GoodView v = view.goods().get(i);
            if (v.locked()) {
                center(g, font, "？", x + CARD_W / 2, y + 15, skin.soft);
                center(g, font, Component.translatable("gui.skyabyss.shop.chapter", v.chapter()).getString(), x + CARD_W / 2, y + 36, skin.soft);
                return;
            }
            s = v.stack();
            price = v.coins();
            enough = view.coins() >= v.coins();
            if (v.left() >= 0) {
                String left = Integer.toString(v.left());
                g.drawString(font, left, x + CARD_W - 5 - font.width(left), y + 4, 0xFF000000 | (v.left() == 0 ? 0xF0607A : skin.soft), false);
            }
            if (v.rotating()) {
                PlaceSkin.rounded(g, x + 4, y + 4, 3, 3, 0, skin.acc);
            }
        } else if (mode == SELL) {
            FacilityNetwork.SellView v = view.sells().get(i);
            s = v.item();
            price = v.coins();
        } else {
            FacilityNetwork.SellView v = view.sold().get(i);
            s = v.item();
            price = v.coins();
            enough = view.coins() >= v.coins();
        }
        g.pose().pushPose();
        g.pose().translate(x + 4, y + 3, 0);
        g.pose().scale(2f, 2f, 1f);
        g.renderItem(s, 0, 0);
        g.pose().popPose();
        if (s.getCount() > 1) {
            String c = "×" + s.getCount();
            g.drawString(font, c, x + CARD_W - 4 - font.width(c), y + 26, 0xFF000000 | skin.ink, false);
        }
        small(g, coin(), x + 5, y + 37);
        String p = Integer.toString(price);
        g.drawString(font, p, x + CARD_W - 5 - font.width(p), y + 38, 0xFF000000 | (enough ? skin.ink : 0xD03A4A), false);
    }

    // 10 画素の小さな品の絵 (銭など)
    private static void small(GuiGraphics g, ItemStack s, int x, int y) {
        g.pose().pushPose();
        g.pose().translate(x, y, 0);
        g.pose().scale(10f / 16f, 10f / 16f, 1f);
        g.renderItem(s, 0, 0);
        g.pose().popPose();
    }

    private static void center(GuiGraphics g, Font font, String s, int cx, int y, int color) {
        g.drawString(font, s, cx - font.width(s) / 2, y, 0xFF000000 | color, false);
    }

    // 吹き出しの中: 1 行目 = 品の名と店主の一言、2 行目 = 種類など (左) と値段 (右)
    private void drawTalk(GuiGraphics g, Font font) {
        int x = BUBBLE_X + 14, right = BUBBLE_X + BUBBLE_W - 10;
        int y1 = BUBBLE_Y + 12, y2 = BUBBLE_Y + 28;
        if (count() == 0) {
            FitText.draw(g, font, Component.translatable("gui.skyabyss.shop.say." + skin.key), x, y1, right - x, 0xFF000000 | skin.ink, false);
            return;
        }
        String sayKey = mode == BUY ? "gui.skyabyss.shop.say." + skin.key : mode == SELL ? "gui.skyabyss.shop.say_sell" : "gui.skyabyss.shop.say_back";
        if (mode == BUY && view.goods().get(focus).locked()) {
            FitText.draw(g, font, Component.translatable("gui.skyabyss.shop.locked", view.goods().get(focus).chapter()), x, y1, right - x, 0xFF000000 | skin.ink, false);
            return;
        }
        ItemStack s = stackOf(focus);
        Component line1 = Component.literal(s.getHoverName().getString() + " ── ").append(Component.translatable(sayKey));
        FitText.draw(g, font, line1, x, y1, right - x, 0xFF000000 | skin.ink, false);
        // 値段 (右寄せ): 銭 → 素材。足りない数は紅
        int px = right;
        if (mode == BUY) {
            FacilityNetwork.GoodView v = view.goods().get(focus);
            for (int k = v.materials().size() - 1; k >= 0; k--) {
                ItemStack m = v.materials().get(k);
                String c = Integer.toString(m.getCount());
                px -= font.width(c);
                g.drawString(font, c, px, y2, 0xFF000000 | (v.have().get(k) >= m.getCount() ? skin.ink : 0xD03A4A), false);
                px -= 12;
                small(g, new ItemStack(m.getItem()), px, y2 - 1);
                px -= 6;
            }
            if (v.coins() > 0) {
                px = coinsAt(g, font, v.coins(), px, y2, view.coins() >= v.coins());
            }
        } else {
            FacilityNetwork.SellView v = mode == SELL ? view.sells().get(focus) : view.sold().get(focus);
            px = coinsAt(g, font, v.coins(), px, y2, mode == SELL || view.coins() >= v.coins());
        }
        // 2 行目の左: 種類など (詳しい札の 2 行目)・残り・何段目
        Component sub;
        if (mode == SELL) {
            sub = sellOnly() ? slotName(view.sells().get(focus).index()) : Component.translatable("gui.skyabyss.shop.have", view.sells().get(focus).have());
        } else if (mode == BACK) {
            sub = Component.translatable("gui.skyabyss.shop.sold_line", s.getCount());
        } else {
            List<Component> lines = Screen.getTooltipFromItem(Minecraft.getInstance(), s);
            FacilityNetwork.GoodView v = view.goods().get(focus);
            String kind = lines.size() > 1 ? lines.get(1).getString() : "";
            if (v.left() >= 0) {
                kind = (kind.isEmpty() ? "" : kind + " ・ ") + Component.translatable("gui.skyabyss.shop.left", v.left()).getString();
            }
            sub = Component.literal(kind);
        }
        // 長い説明は縮めずに 2 行へ
        int ly = y2;
        for (net.minecraft.util.FormattedCharSequence l : jp.revati.skyabyss.client.ui.Marquee.joinRest(jp.revati.skyabyss.client.ui.JpWrap.split(font, sub, px - 8 - x), 2)) {
            jp.revati.skyabyss.client.ui.Marquee.draw(g, font, l, x, ly, px - 8 - x, 0xFF000000 | skin.soft, false);
            ly += 10;
        }
    }

    // 銭と数を右寄せで (右の端 px)。左の端を返す
    private int coinsAt(GuiGraphics g, Font font, int coins, int px, int y, boolean enough) {
        String c = Integer.toString(coins);
        px -= font.width(c);
        g.drawString(font, c, px, y, 0xFF000000 | (enough ? skin.ink : 0xD03A4A), false);
        px -= 12;
        small(g, coin(), px, y - 1);
        return px;
    }

    // 持ち物の枠の名前 (0〜8 = ホットバー、9〜35 = 持ち物の段と列)
    static Component slotName(int slot) {
        if (slot < 9) {
            return Component.translatable("gui.skyabyss.shop.slot_hotbar", slot + 1);
        }
        return Component.translatable("gui.skyabyss.shop.slot_bag", (slot - 9) / 9 + 1, (slot - 9) % 9 + 1);
    }

    // ---------------------------------------------------------------- 押す
    @Override
    public boolean mouseClicked(double sx, double sy, int button) {
        double mx = fit.x(sx);
        double my = fit.y(sy);
        if (button != 0) {
            return super.mouseClicked(sx, sy, button);
        }
        Font font = Minecraft.getInstance().font;
        int t = tabAt(mx, my, font);
        if (t >= 0) {
            setTab(tabs().get(t));
            return true;
        }
        int c = cardAt(mx, my);
        if (c >= 0) {
            if (focus != c) {
                focus = c;
                click(1.8f, 0.2f);
            }
            return true;
        }
        int p = pagerAt(mx, my);
        if (p != 0) {
            turn(p);
            return true;
        }
        int ch = choiceAt(mx, my, font);
        if (ch >= 0) {
            choose(ch);
            return true;
        }
        return super.mouseClicked(sx, sy, button);
    }

    private void turn(int d) {
        int np = Math.max(0, Math.min(pages() - 1, page + d));
        if (np != page) {
            page = np;
            focus = Math.min(count() - 1, page * PER_PAGE);
            Minecraft.getInstance().getSoundManager().play(SimpleSoundInstance.forUI(jp.revati.skyabyss.registry.SeSounds.BOOK_PAGE_TURN.get(), 1.0f, 0.5f));
        }
    }

    // 選択肢を決める (最後の一つは「やめておく」)
    private void choose(int i) {
        List<Component> cs = choices();
        if (i < 0 || i >= cs.size() || !choiceOk(i)) {
            return;
        }
        if (i == cs.size() - 1) {
            click(1.0f, 0.4f);
            onClose();
            return;
        }
        boolean many = i == 1;
        if (mode == BACK) {
            PacketDistributor.sendToServer(new FacilityNetwork.ShopBuyBack(view.shop(), view.sold().get(focus).index()));
        } else if (mode == SELL) {
            PacketDistributor.sendToServer(new FacilityNetwork.ShopSell(view.shop(), view.sells().get(focus).index(), many ? 999 : 1));
        } else {
            FacilityNetwork.GoodView v = view.goods().get(focus);
            PacketDistributor.sendToServer(new FacilityNetwork.ShopBuy(view.shop(), v.id(), many ? 8 : 1));
        }
        click(1.2f, 0.4f);
    }

    private static void click(float pitch, float vol) {
        Minecraft.getInstance().getSoundManager().play(SimpleSoundInstance.forUI(jp.revati.skyabyss.registry.SeSounds.UI_BUTTON_CLICK.value(), pitch, vol));
    }

    @Override
    public boolean keyPressed(int key, int scan, int mods) {
        // 1〜3 = 選択肢 (上から)、← → = 札を選ぶ
        if (key >= org.lwjgl.glfw.GLFW.GLFW_KEY_1 && key <= org.lwjgl.glfw.GLFW.GLFW_KEY_3) {
            choose(key - org.lwjgl.glfw.GLFW.GLFW_KEY_1);
            return true;
        }
        if (key == org.lwjgl.glfw.GLFW.GLFW_KEY_LEFT || key == org.lwjgl.glfw.GLFW.GLFW_KEY_RIGHT) {
            int d = key == org.lwjgl.glfw.GLFW.GLFW_KEY_LEFT ? -1 : 1;
            int nf = Math.max(0, Math.min(count() - 1, focus + d));
            if (nf != focus) {
                focus = nf;
                page = focus / PER_PAGE;
                click(1.8f, 0.2f);
            }
            return true;
        }
        return super.keyPressed(key, scan, mods);
    }

    private void setTab(int m) {
        if (mode != m) {
            mode = m;
            page = 0;
            focus = 0;
            Minecraft.getInstance().getSoundManager().play(SimpleSoundInstance.forUI(jp.revati.skyabyss.registry.SeSounds.BOOK_PAGE_TURN.get(), 1.0f, 0.5f));
        }
    }

    @Override
    public boolean mouseScrolled(double mx, double my, double dx, double dy) {
        turn(dy > 0 ? -1 : 1);
        return true;
    }

    // 自己テスト・撮影用
    public List<FacilityNetwork.GoodView> goods() {
        return view.goods();
    }

    public void showSell(boolean sell) {
        mode = sell && !view.sells().isEmpty() ? SELL : sellOnly() ? SELL : BUY;
        focus = 0;
        page = 0;
    }

    // 撮影用: 買い戻すつまみを開く
    public void showBack() {
        if (!view.sold().isEmpty()) {
            mode = BACK;
            page = 0;
            focus = 0;
        }
    }

    // 撮影用: 皮を替えて見る
    public void showSkin(String key) {
        skin = PlaceSkin.of(key);
    }
}
