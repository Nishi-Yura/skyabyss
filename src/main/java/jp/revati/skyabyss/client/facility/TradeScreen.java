package jp.revati.skyabyss.client.facility;

import java.util.ArrayList;
import java.util.List;

import jp.revati.skyabyss.client.ui.O3Stage;
import jp.revati.skyabyss.client.ui.PlaceSkin;
import jp.revati.skyabyss.facility.FacilitySetup;
import jp.revati.skyabyss.facility.trade.TradeNetwork;
import jp.revati.skyabyss.facility.trade.Trades;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.EditBox;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.network.PacketDistributor;
import org.lwjgl.glfw.GLFW;

// 取引所の画面 (docs/design/35 の 6.11)。決めるのはサーバー (TradeService → Trades)。押すたびに新しい中身が届いて描き直す。
// 出す・申請は取引所の番の前でだけ (/trade からは見る・受ける・断るだけ)。
// 組み方は O3「吹き出しと品の札」(client/ui/O3Stage。docs/design/56 の 2.1)。世界は隠さない:
//   右上の台の上の縁につまみ 5 つ (市・出す・自分の・申請・受け取り)。台に札 4 × 2、8 を超えたら台の下の ◀ ▶ で頁を送る。
//   台の右下に手持ちの鐘銭、その左に出品の数 (n/上限)。札の品に指を乗せると品の説明。
//   市     : 札 = ほかの人の出品 (もらえる品、下に値。払えないと紅、申請したものは「申請中」)。
//            吹き出し = 出す人と残りの日、値 → もらえる品、そろっているか。選択肢 = 申請 (その値で)・値を出す (自分の額で) / やめておく
//   出す   : 札 = 持ち物 (押すと出す品に、右は一つずつ、Shift と右で一つ減らす。出せない品は紅で押せない。4 品まで)。
//            吹き出し = 出す品・値の欄 (EditBox)・手引き。選択肢 = 出す・品を戻す / やめておく。
//            市の「値を出す」から来たときは、札 = 相手の出品の品、吹き出し = 相手と値 → もらえる品・申し出る額の欄、選択肢 = 申し出る・戻る / やめておく
//   自分の : 札 = 自分の出品 (出す品、下に値、右上に申請の数)。吹き出しは申請を一人ずつ (押すと次の人、↑ ↓ でも)、最後の頁は出品のまとめと手引き。
//            選択肢 = (名前) を受ける・(名前) を断る・取り下げる (二度押し) / やめておく
//   申請   : 札 = 自分の出した申請 (もらえる品、下に申し出の額。払えないと紅)。吹き出し = 出す人と残り、額 → 品、そろっているか。選択肢 = 取り下げ / やめておく
//   受け取り: 札 = 戻った品・届いた品。吹き出し = 選んだ品と手引き。選択肢 = 受け取る (全部) / やめておく
public class TradeScreen extends Screen implements O3Stage.Marked {
    private static final int MARKET = 0, SELL = 1, MINE = 2, APPLIED = 3, MAIL = 4;

    private record Choice(Component label, boolean ok, Runnable run) {
    }

    private TradeNetwork.View view;
    private final jp.revati.skyabyss.client.ui.UiFit fit = new jp.revati.skyabyss.client.ui.UiFit();
    private int tab;
    private final int[] page = new int[5];
    // 選んだ札 (市・申請・受け取りは並びの番号、自分のは出品の id)
    private final int[] focus = new int[5];
    private int selected = -1;
    private int talkPage;
    private ItemStack hover = ItemStack.EMPTY;
    // 出す / 申し出の編集
    private final List<int[]> picked = new ArrayList<>();          // {枠, 数}
    private int offerFor = -1;
    private EditBox coinsBox;
    private String coinsText = "";
    // 取り下げの二度押し
    private String confirm = "";
    private long confirmUntil;

    public TradeScreen(TradeNetwork.View view) {
        super(Component.translatable("gui.skyabyss.trade.title"));
        this.view = view;
        if (view.tab() >= 0) {
            tab = Math.min(4, view.tab());
        }
    }

    public void update(TradeNetwork.View v) {
        boolean listed = v.mine().size() > view.mine().size();
        boolean offered = v.applied().size() > view.applied().size();
        view = v;
        if (v.tab() >= 0) {
            setTabQuiet(Math.min(4, v.tab()));
        }
        if (listed || offered) {
            // 出せた・申し出た: 編集を空にして、その一覧へ
            picked.clear();
            coinsText = "";
            if (tab == SELL) {
                setTabQuiet(offered && offerFor >= 0 ? APPLIED : MINE);
            }
            offerFor = -1;
        }
        rebuildWidgets();
    }

    public TradeNetwork.View view() {
        return view;
    }

    public int tab() {
        return tab;
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }

    @Override
    public void removed() {
        if (Minecraft.getInstance().getConnection() != null) {
            PacketDistributor.sendToServer(TradeNetwork.Action.simple("close", 0, ""));
        }
    }

    // 世界をそのまま見せる (ぼかしも暗くもしない)
    @Override
    public void renderBackground(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
    }

    // 値の欄は吹き出しの一行目 (ラベルの右)。出すのつまみの吹き出しの一頁目だけに出す
    @Override
    protected void init() {
        fit.fit(width, height, O3Stage.W, O3Stage.H, 3f);
        coinsBox = null;
        if (tab == SELL) {
            int x = O3Stage.TALK_X + font.width(valueLabel()) + 6;
            coinsBox = new EditBox(font, x, O3Stage.TALK_Y - 2, 62, 12, Component.translatable("gui.skyabyss.trade.coins"));
            coinsBox.setMaxLength(9);
            coinsBox.setFilter(s -> s.chars().allMatch(Character::isDigit));
            coinsBox.setValue(coinsText);
            coinsBox.setResponder(s -> coinsText = s);
            addRenderableWidget(coinsBox);
        }
    }

    private Component valueLabel() {
        return Component.translatable(offerFor >= 0 ? "gui.skyabyss.trade.coins_offer" : "gui.skyabyss.trade.want_head");
    }

    // ---------------------------------------------------------------- 中身
    private static List<ItemStack> inv() {
        return Minecraft.getInstance().player == null ? List.of() : Minecraft.getInstance().player.getInventory().items;
    }

    // 出すの札にする持ち物の枠 (上 3 段 = 9..35、ホットバー 0..8 の順。空の枠は札にしない)
    private List<Integer> sellSlots() {
        List<Integer> out = new ArrayList<>();
        List<ItemStack> inv = inv();
        for (int k = 0; k < 36; k++) {
            int slot = k < 27 ? k + 9 : k - 27;
            if (slot < inv.size() && !inv.get(slot).isEmpty()) {
                out.add(slot);
            }
        }
        return out;
    }

    private TradeNetwork.Row offerTarget() {
        if (offerFor < 0) {
            return null;
        }
        for (TradeNetwork.Row r : view.market()) {
            if (r.id() == offerFor) {
                return r;
            }
        }
        offerFor = -1;
        return null;
    }

    private int count() {
        return switch (tab) {
            case SELL -> offerTarget() != null ? offerTarget().give().size() : sellSlots().size();
            case MINE -> view.mine().size();
            case APPLIED -> view.applied().size();
            case MAIL -> view.mail().size();
            default -> view.market().size();
        };
    }

    private int mineIndex() {
        List<TradeNetwork.MineRow> rows = view.mine();
        for (int i = 0; i < rows.size(); i++) {
            if (rows.get(i).row().id() == selected) {
                return i;
            }
        }
        if (!rows.isEmpty()) {
            selected = rows.get(0).row().id();
            return 0;
        }
        return -1;
    }

    private TradeNetwork.MineRow mineSelected() {
        int i = mineIndex();
        return i < 0 ? null : view.mine().get(i);
    }

    // 選んだ札の番号 (なし = -1)
    private int focusIndex() {
        if (tab == MINE) {
            return mineIndex();
        }
        if (tab == SELL) {
            return -1;
        }
        int n = count();
        if (n == 0) {
            return -1;
        }
        focus[tab] = Math.max(0, Math.min(n - 1, focus[tab]));
        return focus[tab];
    }

    private TradeNetwork.Row marketFocus() {
        int i = tab == MARKET ? focusIndex() : -1;
        return i < 0 ? null : view.market().get(i);
    }

    private TradeNetwork.Row appliedFocus() {
        int i = tab == APPLIED ? focusIndex() : -1;
        return i < 0 ? null : view.applied().get(i);
    }

    private void send(TradeNetwork.Action a) {
        if (Minecraft.getInstance().getConnection() != null) {
            PacketDistributor.sendToServer(a);
        }
        O3Stage.click(1.2f, 0.4f);
    }

    private int coinsValue() {
        try {
            return coinsText.isEmpty() ? 0 : Math.min(Trades.MAX_COINS, Integer.parseInt(coinsText));
        } catch (NumberFormatException e) {
            return 0;
        }
    }

    private void submit() {
        List<Integer> slots = new ArrayList<>();
        List<Integer> counts = new ArrayList<>();
        for (int[] p : picked) {
            slots.add(p[0]);
            counts.add(p[1]);
        }
        // 品で払う申し出・品をほしいものにする出品は無い (2026-11-01「トレードで使えるのはお金のみ」)。申し出は鐘銭の額だけ
        if (offerFor >= 0) {
            send(new TradeNetwork.Action("offer", offerFor, "", coinsValue(), List.of(), List.of(), List.of(), List.of()));
        } else {
            send(new TradeNetwork.Action("list", 0, "", coinsValue(), slots, counts, List.of(), List.of()));
        }
    }

    // 二度押しの確かめ (4 秒)
    private boolean confirmed(String op, int id) {
        String key = op + ":" + id;
        long now = net.minecraft.Util.getMillis();
        if (key.equals(confirm) && now < confirmUntil) {
            confirm = "";
            return true;
        }
        confirm = key;
        confirmUntil = now + 4000;
        return false;
    }

    private boolean confirming(String op, int id) {
        return (op + ":" + id).equals(confirm) && net.minecraft.Util.getMillis() < confirmUntil;
    }

    private static boolean allowed(ItemStack s) {
        try {
            return Trades.allowed(s);
        } catch (RuntimeException e) {
            return true;
        }
    }

    private int usedFrom(int slot) {
        for (int[] p : picked) {
            if (p[0] == slot) {
                return p[1];
            }
        }
        return 0;
    }

    private void setPick(int slot, int count) {
        for (int i = 0; i < picked.size(); i++) {
            int[] p = picked.get(i);
            if (p[0] == slot) {
                if (count <= 0) {
                    picked.remove(i);
                } else {
                    p[1] = count;
                }
                return;
            }
        }
        if (picked.size() < Trades.MAX_GIVE && count > 0) {
            picked.add(new int[]{slot, count});
        }
    }

    // ---------------------------------------------------------------- 字
    // 鐘銭の額 (桁区切り)
    private static String coinText(int n) {
        return String.format(java.util.Locale.ROOT, "%,d", n);
    }

    private static int coinsIn(List<ItemStack> list) {
        int n = 0;
        for (ItemStack s : list) {
            if (Trades.isCoin(s)) {
                n += s.getCount();
            }
        }
        return n;
    }

    private static String stackText(ItemStack s) {
        if (Trades.isCoin(s)) {
            return Component.translatable("gui.skyabyss.trade.coins").getString() + " " + coinText(s.getCount());
        }
        return s.getHoverName().getString() + (s.getCount() > 1 ? " ×" + s.getCount() : "");
    }

    // 品の並びを一行の字に (鉄インゴット ×8・アメジストのかけら ×3)
    private static String itemsText(List<ItemStack> list) {
        if (list.isEmpty()) {
            return Component.translatable("gui.skyabyss.trade.none").getString();
        }
        StringBuilder b = new StringBuilder();
        for (ItemStack s : list) {
            if (b.length() > 0) {
                b.append("・");
            }
            b.append(stackText(s));
        }
        return b.toString();
    }

    // 値 → もらえる品
    private static String dealText(List<ItemStack> pay, List<ItemStack> get) {
        return Component.translatable("gui.skyabyss.trade.they_want").getString() + " " + itemsText(pay) + "  →  "
                + Component.translatable("gui.skyabyss.trade.they_give").getString() + " " + itemsText(get);
    }

    private String left(long ms) {
        long h = ms / 3_600_000L;
        if (h >= 24) {
            return Component.translatable("gui.skyabyss.trade.days_left", h / 24).getString();
        }
        return Component.translatable("gui.skyabyss.trade.hours_left", Math.max(1, h)).getString();
    }

    // 折り返さない一行 (入らなければ流れる)。自分のの申請は一人 3 行に揃えるので、これで組む
    private static O3Stage.Line one(String text, int color) {
        return new O3Stage.Line(Component.literal(text).getVisualOrderText(), color);
    }

    private List<Component> tabs() {
        return List.of(Component.translatable("gui.skyabyss.trade.tab.market"), Component.translatable("gui.skyabyss.trade.tab.sell"),
                Component.translatable("gui.skyabyss.trade.tab.mine_short"), Component.translatable("gui.skyabyss.trade.tab.applied"),
                view.mail().isEmpty() ? Component.translatable("gui.skyabyss.trade.tab.mail")
                        : Component.translatable("gui.skyabyss.trade.tab.mail_c", view.mail().size()));
    }

    // ---------------------------------------------------------------- 吹き出し
    private List<O3Stage.Line> talk(Font font) {
        PlaceSkin sk = O3Stage.skin();
        List<O3Stage.Line> out = new ArrayList<>();
        boolean away = !view.atKeeper();
        switch (tab) {
            case SELL -> {
                // 一行目は値の欄 (ラベルだけ書き、欄は EditBox)
                out.add(one(valueLabel().getString(), sk.ink));
                TradeNetwork.Row t = offerTarget();
                if (t != null) {
                    out.addAll(O3Stage.wrap(font, Component.literal(Component.translatable("gui.skyabyss.trade.for", t.seller()).getString() + "  " + dealText(t.want(), t.give())), sk.ink));
                } else {
                    List<ItemStack> inv = inv();
                    List<ItemStack> give = new ArrayList<>();
                    for (int[] p : picked) {
                        if (p[0] < inv.size()) {
                            give.add(inv.get(p[0]).copyWithCount(p[1]));
                        }
                    }
                    out.addAll(O3Stage.wrap(font, Component.literal(Component.translatable("gui.skyabyss.trade.give_head").getString() + "  " + itemsText(give)
                            + "  (" + picked.size() + "/" + Trades.MAX_GIVE + ")"), sk.ink));
                }
                if (away) {
                    out.addAll(O3Stage.wrap(font, Component.translatable("gui.skyabyss.trade.not_at_keeper"), O3Stage.RED));
                }
                out.addAll(O3Stage.wrap(font, Component.translatable("gui.skyabyss.trade.hint." + (t != null ? "sell_offer" : "sell")), sk.soft));
                out.addAll(O3Stage.wrap(font, Component.translatable(t != null ? "gui.skyabyss.trade.coins_only" : "gui.skyabyss.trade.coins_only_list"), sk.soft));
            }
            case MINE -> {
                String count = Component.translatable("gui.skyabyss.trade.mine_count", view.mine().size(), view.maxListings()).getString();
                TradeNetwork.MineRow m = mineSelected();
                if (m == null) {
                    out.add(one(count + "  " + Component.translatable("gui.skyabyss.trade.mine_empty").getString(), sk.ink));
                    out.addAll(O3Stage.wrap(font, Component.translatable("gui.skyabyss.trade.hint.mine"), sk.soft));
                    break;
                }
                List<TradeNetwork.AppRow> apps = m.apps();
                String lf = left(m.row().left());
                for (int i = 0; i < apps.size(); i++) {
                    TradeNetwork.AppRow a = apps.get(i);
                    out.add(one(count + "  " + Component.translatable("gui.skyabyss.trade.apps_head", (i + 1) + " / " + apps.size(), lf).getString(), sk.soft));
                    String state = Component.translatable(!a.online() ? "gui.skyabyss.trade.away" : a.ok() ? "gui.skyabyss.trade.ready" : "gui.skyabyss.trade.short").getString();
                    out.add(one("◆ " + a.name() + "  " + state, !a.online() ? sk.soft : a.ok() ? sk.ink : O3Stage.RED));
                    out.add(one(Component.translatable("gui.skyabyss.trade.offer_head").getString() + "  " + itemsText(a.offer()), sk.ink));
                }
                // 最後の頁 (申請の頁のあと。ここからは折り返す): 出品のまとめと手引き
                out.add(one(count + "  " + (apps.isEmpty() ? Component.translatable("gui.skyabyss.trade.no_apps").getString()
                        : Component.translatable("gui.skyabyss.trade.apps_head", apps.size(), lf).getString()) + (apps.isEmpty() ? "  " + lf : ""), sk.soft));
                out.addAll(O3Stage.wrap(font, Component.literal(Component.translatable("gui.skyabyss.trade.give_head").getString() + "  " + itemsText(m.row().give()) + "  →  "
                        + Component.translatable("gui.skyabyss.trade.they_want").getString() + " " + itemsText(m.row().want())), sk.ink));
                out.addAll(O3Stage.wrap(font, Component.translatable("gui.skyabyss.trade.hint.mine"), sk.soft));
            }
            case APPLIED -> {
                TradeNetwork.Row r = appliedFocus();
                if (r == null) {
                    out.addAll(O3Stage.wrap(font, Component.translatable("gui.skyabyss.trade.applied_empty"), sk.soft));
                } else {
                    out.add(one(r.seller() + "  ──  " + left(r.left()), sk.ink));
                    out.add(one(Component.translatable(r.canPay() ? "gui.skyabyss.trade.ready" : "gui.skyabyss.trade.short").getString(), r.canPay() ? sk.ink : O3Stage.RED));
                    out.addAll(O3Stage.wrap(font, Component.literal(Component.translatable("gui.skyabyss.trade.offer_head").getString() + " " + itemsText(r.want())
                            + "  →  " + Component.translatable("gui.skyabyss.trade.they_give").getString() + " " + itemsText(r.give())), sk.ink));
                }
                out.addAll(O3Stage.wrap(font, Component.translatable("gui.skyabyss.trade.hint.applied"), sk.soft));
            }
            case MAIL -> {
                int i = focusIndex();
                if (i < 0) {
                    out.addAll(O3Stage.wrap(font, Component.translatable("gui.skyabyss.trade.mail_empty"), sk.soft));
                } else {
                    out.add(one(stackText(view.mail().get(i)) + "  (" + (i + 1) + " / " + view.mail().size() + ")", sk.ink));
                }
                out.addAll(O3Stage.wrap(font, Component.translatable("gui.skyabyss.trade.hint.mail"), sk.soft));
            }
            default -> {
                TradeNetwork.Row r = marketFocus();
                if (r == null) {
                    out.addAll(O3Stage.wrap(font, Component.translatable("gui.skyabyss.trade.market_empty"), sk.soft));
                } else {
                    out.add(one(r.seller() + "  ──  " + left(r.left()), sk.ink));
                    if (r.applied()) {
                        out.add(one(Component.translatable("gui.skyabyss.trade.applied").getString(), sk.acc));
                    } else {
                        out.add(one(Component.translatable(r.canPay() ? "gui.skyabyss.trade.ready" : "gui.skyabyss.trade.short").getString(), r.canPay() ? sk.ink : O3Stage.RED));
                    }
                    out.addAll(O3Stage.wrap(font, Component.literal(dealText(r.want(), r.give())), sk.ink));
                }
                if (away) {
                    out.addAll(O3Stage.wrap(font, Component.translatable("gui.skyabyss.trade.not_at_keeper"), O3Stage.RED));
                }
                out.addAll(O3Stage.wrap(font, Component.translatable("gui.skyabyss.trade.hint.market"), sk.soft));
            }
        }
        return out;
    }

    // ---------------------------------------------------------------- 選択肢 (最後は「やめておく」)
    private List<Choice> choices() {
        List<Choice> cs = new ArrayList<>();
        boolean at = view.atKeeper();
        switch (tab) {
            case SELL -> {
                if (offerTarget() != null) {
                    cs.add(new Choice(Component.translatable("gui.skyabyss.trade.do_offer"), at, this::submit));
                    cs.add(new Choice(Component.translatable("gui.skyabyss.trade.back"), true, () -> {
                        offerFor = -1;
                        picked.clear();
                        setTab(MARKET);
                    }));
                } else {
                    cs.add(new Choice(Component.translatable("gui.skyabyss.trade.do_list"), at && !picked.isEmpty(), this::submit));
                    cs.add(new Choice(Component.translatable("gui.skyabyss.trade.unpick"), !picked.isEmpty(), () -> {
                        picked.clear();
                        O3Stage.click(1.0f, 0.3f);
                    }));
                }
            }
            case MINE -> {
                TradeNetwork.MineRow m = mineSelected();
                if (m != null) {
                    int id = m.row().id();
                    if (!m.apps().isEmpty()) {
                        TradeNetwork.AppRow a = talkPage < m.apps().size() ? m.apps().get(talkPage) : null;
                        cs.add(new Choice(a == null ? Component.translatable("gui.skyabyss.trade.accept") : Component.translatable("gui.skyabyss.trade.accept_who", a.name()),
                                a != null && a.online() && a.ok(), () -> send(TradeNetwork.Action.simple("accept", id, a.who().toString()))));
                        cs.add(new Choice(a == null ? Component.translatable("gui.skyabyss.trade.reject") : Component.translatable("gui.skyabyss.trade.reject_who", a.name()),
                                a != null, () -> send(TradeNetwork.Action.simple("reject", id, a.who().toString()))));
                    }
                    cs.add(new Choice(Component.translatable(confirming("cancel", id) ? "gui.skyabyss.trade.cancel_sure" : "gui.skyabyss.trade.cancel"), true, () -> {
                        if (confirmed("cancel", id)) {
                            send(TradeNetwork.Action.simple("cancel", id, ""));
                        } else {
                            O3Stage.click(0.8f, 0.3f);
                        }
                    }));
                }
            }
            case APPLIED -> {
                TradeNetwork.Row r = appliedFocus();
                if (r != null) {
                    cs.add(new Choice(Component.translatable("gui.skyabyss.trade.withdraw"), true, () -> send(TradeNetwork.Action.simple("withdraw", r.id(), ""))));
                }
            }
            case MAIL -> cs.add(new Choice(Component.translatable("gui.skyabyss.trade.claim"), !view.mail().isEmpty(),
                    () -> send(TradeNetwork.Action.simple("claim", 0, ""))));
            default -> {
                TradeNetwork.Row r = marketFocus();
                if (r != null && !r.applied()) {
                    cs.add(new Choice(Component.translatable("gui.skyabyss.trade.apply"), at && r.canPay(), () -> send(TradeNetwork.Action.simple("apply", r.id(), ""))));
                    cs.add(new Choice(Component.translatable("gui.skyabyss.trade.counter"), at, () -> {
                        offerFor = r.id();
                        picked.clear();
                        coinsText = "";
                        setTab(SELL);
                    }));
                }
            }
        }
        cs.add(new Choice(Component.translatable("gui.skyabyss.shop.leave"), true, () -> {
            O3Stage.click(1.0f, 0.4f);
            onClose();
        }));
        return cs;
    }

    private List<Component> choiceLabels(Font font, List<Choice> cs) {
        List<Component> out = new ArrayList<>();
        for (Choice c : cs) {
            out.add(O3Stage.clip(font, c.label(), O3Stage.W - O3Stage.CHOICE_X - 2));
        }
        return out;
    }

    // ---------------------------------------------------------------- 描く
    @Override
    public void render(GuiGraphics g, int screenX, int screenY, float partialTick) {
        fit.fit(width, height, O3Stage.W, O3Stage.H, 3f);
        int mx = (int) Math.floor(fit.x(screenX));
        int my = (int) Math.floor(fit.y(screenY));
        Font font = Minecraft.getInstance().font;
        PlaceSkin sk = O3Stage.skin();
        hover = ItemStack.EMPTY;
        int n = count();
        page[tab] = Math.max(0, Math.min(O3Stage.pages(n) - 1, page[tab]));
        List<O3Stage.Line> lines = talk(font);
        talkPage = Math.max(0, Math.min(O3Stage.talkPages(lines) - 1, talkPage));
        fit.begin(g);
        O3Stage.table(g);
        List<Component> tabs = tabs();
        int hoverTab = O3Stage.tabAt(mx, my, font, tabs);
        O3Stage.tabs(g, font, tabs, tab, hoverTab == tab ? -1 : hoverTab);
        int hoverCard = O3Stage.cardAt(mx, my, page[tab], n);
        int fi = focusIndex();
        List<Integer> slots = tab == SELL && offerTarget() == null ? sellSlots() : List.of();
        for (int k = 0; k < O3Stage.PER_PAGE; k++) {
            int i = page[tab] * O3Stage.PER_PAGE + k;
            if (i >= n) {
                break;
            }
            boolean on = tab == SELL ? !slots.isEmpty() && usedFrom(slots.get(i)) > 0 : i == fi;
            O3Stage.card(g, O3Stage.cardX(k), O3Stage.cardY(k), on, i == hoverCard, 50 + i);
        }
        if (n == 0) {
            O3Stage.empty(g, font, Component.translatable(switch (tab) {
                case SELL -> "gui.skyabyss.trade.none";
                case MINE -> "gui.skyabyss.trade.mine_empty";
                case APPLIED -> "gui.skyabyss.trade.applied_empty";
                case MAIL -> "gui.skyabyss.trade.mail_empty";
                default -> "gui.skyabyss.trade.market_empty";
            }));
        }
        for (int k = 0; k < O3Stage.PER_PAGE; k++) {
            int i = page[tab] * O3Stage.PER_PAGE + k;
            if (i >= n) {
                break;
            }
            drawCard(g, font, i, O3Stage.cardX(k), O3Stage.cardY(k), mx, my, slots);
        }
        // 頁送りと手持ち、その左に出品の数
        O3Stage.pager(g, font, page[tab], O3Stage.pages(n), O3Stage.pagerAt(mx, my, O3Stage.pages(n)));
        int purseX = O3Stage.purse(g, font, new ItemStack(FacilitySetup.BELL_COIN.get()), coinText(view.coins()));
        Component mc = Component.translatable("gui.skyabyss.trade.mine_count", view.mine().size(), view.maxListings());
        O3Stage.say(g, font, mc, purseX - 6 - font.width(mc), O3Stage.PURSE_Y + 4, 80, view.mine().size() >= view.maxListings() ? O3Stage.RED : sk.soft);
        // 吹き出しと選択肢
        g.pose().pushPose();
        g.pose().translate(0, 0, 200);
        O3Stage.bubble(g, font, title, lines, talkPage);
        if (coinsBox != null) {
            coinsBox.visible = talkPage == 0;
            coinsBox.render(g, mx, my, partialTick);
            if (coinsBox.visible) {
                O3Stage.small(g, new ItemStack(FacilitySetup.BELL_COIN.get()), coinsBox.getX() + coinsBox.getWidth() + 3, coinsBox.getY() + 1);
            }
        }
        List<Choice> cs = choices();
        List<Component> labels = choiceLabels(font, cs);
        boolean[] ok = new boolean[cs.size()];
        for (int i = 0; i < cs.size(); i++) {
            ok[i] = cs.get(i).ok();
        }
        O3Stage.choices(g, font, labels, ok, O3Stage.choiceAt(mx, my, font, labels));
        g.pose().popPose();
        fit.end(g);
        // 品の説明は変換の外で (画面の端で折り返させる)
        if (!hover.isEmpty()) {
            g.pose().pushPose();
            g.pose().translate(0, 0, 400);
            g.renderTooltip(font, hover, screenX, screenY);
            g.pose().popPose();
        }
    }

    // 札の中身 (品は指を乗せると説明)
    private void drawCard(GuiGraphics g, Font font, int i, int x, int y, int mx, int my, List<Integer> slots) {
        PlaceSkin sk = O3Stage.skin();
        switch (tab) {
            case SELL -> {
                TradeNetwork.Row t = offerTarget();
                if (t != null) {
                    one(g, font, t.give().get(i), x, y, mx, my);
                    return;
                }
                int slot = slots.get(i);
                ItemStack s = inv().get(slot);
                bigItem(g, s.copyWithCount(1), x, y, mx, my, s);
                int used = usedFrom(slot);
                String c = used > 0 ? used + "/" + s.getCount() : Integer.toString(s.getCount());
                top(g);
                O3Stage.center(g, font, c, x + O3Stage.CARD_W / 2, y + 38, used > 0 ? sk.acc : sk.soft);
                if (!allowed(s)) {
                    // 出せない品: 紅を掛けて押せない
                    g.fill(x + 2, y + 2, x + O3Stage.CARD_W - 2, y + O3Stage.CARD_H - 2, 0x70000000 | (O3Stage.RED & 0xFFFFFF));
                }
                g.pose().popPose();
            }
            case MINE -> {
                TradeNetwork.MineRow m = view.mine().get(i);
                items(g, m.row().give(), x, y, mx, my);
                price(g, font, coinsIn(m.row().want()), x, y, sk.ink);
                if (!m.apps().isEmpty()) {
                    // 右上に申請の数
                    top(g);
                    String a = Integer.toString(m.apps().size());
                    sk.gem(g, x + O3Stage.CARD_W - 2, y + 1, 6, sk.acc);
                    PlaceSkin.outlined(g, font, Component.literal(a), x + O3Stage.CARD_W - 2 - font.width(a) / 2, y - 3, O3Stage.CHOICE_INK);
                    g.pose().popPose();
                }
            }
            case APPLIED -> {
                TradeNetwork.Row r = view.applied().get(i);
                items(g, r.give(), x, y, mx, my);
                price(g, font, coinsIn(r.want()), x, y, r.canPay() ? sk.ink : O3Stage.RED);
            }
            case MAIL -> one(g, font, view.mail().get(i), x, y, mx, my);
            default -> {
                TradeNetwork.Row r = view.market().get(i);
                items(g, r.give(), x, y, mx, my);
                if (r.applied()) {
                    top(g);
                    jp.revati.skyabyss.client.ui.FitText.drawCentered(g, font, Component.translatable("gui.skyabyss.trade.applied"), x + O3Stage.CARD_W / 2, y + 38,
                            O3Stage.CARD_W - 6, 0xFF000000 | sk.acc, false);
                    g.pose().popPose();
                } else {
                    price(g, font, coinsIn(r.want()), x, y, r.canPay() ? sk.ink : O3Stage.RED);
                }
            }
        }
    }

    // 字を品の絵の上へ
    private static void top(GuiGraphics g) {
        g.pose().pushPose();
        g.pose().translate(0, 0, 300);
    }

    // 一品の札: 大きな絵と、下に数
    private void one(GuiGraphics g, Font font, ItemStack s, int x, int y, int mx, int my) {
        bigItem(g, s.copyWithCount(1), x, y, mx, my, s);
        top(g);
        String c = Trades.isCoin(s) ? coinText(s.getCount()) : s.getCount() > 1 ? "×" + s.getCount() : "";
        O3Stage.center(g, font, c, x + O3Stage.CARD_W / 2, y + 38, O3Stage.skin().ink);
        g.pose().popPose();
    }

    private void bigItem(GuiGraphics g, ItemStack shown, int x, int y, int mx, int my, ItemStack tip) {
        int ix = x + (O3Stage.CARD_W - 32) / 2;
        int iy = y + 3;
        O3Stage.big(g, shown, ix, iy);
        if (O3Stage.in(mx, my, ix, iy, 32, 32)) {
            hover = tip;
        }
    }

    // 品の並び: 一つなら大きく、二つ以上は 2 × 2 (数は絵の右下)
    private void items(GuiGraphics g, List<ItemStack> list, int x, int y, int mx, int my) {
        if (list.size() == 1) {
            ItemStack s = list.get(0);
            bigItem(g, s.copyWithCount(1), x, y, mx, my, s);
            if (s.getCount() > 1) {
                top(g);
                String c = Trades.isCoin(s) ? coinText(s.getCount()) : Integer.toString(s.getCount());
                PlaceSkin.outlined(g, font, Component.literal(c), x + O3Stage.CARD_W - 3 - font.width(c), y + 26, O3Stage.CHOICE_INK);
                g.pose().popPose();
            }
            return;
        }
        for (int k = 0; k < list.size() && k < 4; k++) {
            ItemStack s = list.get(k);
            int ix = x + 4 + (k % 2) * 16;
            int iy = y + 3 + (k / 2) * 16;
            g.renderItem(s, ix, iy);
            g.renderItemDecorations(font, s.copyWithCount(1), ix, iy, s.getCount() > 1 ? Integer.toString(s.getCount()) : null);
            if (O3Stage.in(mx, my, ix, iy, 16, 16)) {
                hover = s;
            }
        }
    }

    // 札の下の値 (小さな鐘銭と額)
    private void price(GuiGraphics g, Font font, int coins, int x, int y, int rgb) {
        top(g);
        // 額が長いときは桁区切りを外し、それでも入らなければ銭の絵を外す
        String p = coinText(coins);
        if (font.width(p) > O3Stage.CARD_W - 17) {
            p = Integer.toString(coins);
        }
        if (font.width(p) <= O3Stage.CARD_W - 17) {
            O3Stage.small(g, new ItemStack(FacilitySetup.BELL_COIN.get()), x + 4, y + 37);
        }
        g.drawString(font, p, x + O3Stage.CARD_W - 4 - font.width(p), y + 38, 0xFF000000 | rgb, false);
        g.pose().popPose();
    }

    // ---------------------------------------------------------------- 押す
    @Override
    public boolean mouseClicked(double sx, double sy, int button) {
        double mx = fit.x(sx);
        double my = fit.y(sy);
        Font font = Minecraft.getInstance().font;
        // 値の欄 (舞台の座標で)
        if (coinsBox != null && coinsBox.visible && O3Stage.in(mx, my, coinsBox.getX(), coinsBox.getY(), coinsBox.getWidth(), coinsBox.getHeight())) {
            setFocused(coinsBox);
            coinsBox.setFocused(true);
            return coinsBox.mouseClicked(mx, my, button) || true;
        }
        if (coinsBox != null) {
            coinsBox.setFocused(false);
            setFocused(null);
        }
        if (button != 0 && !(button == 1 && tab == SELL)) {
            return false;
        }
        if (button == 0) {
            int t = O3Stage.tabAt(mx, my, font, tabs());
            if (t >= 0) {
                setTab(t);
                return true;
            }
        }
        int c = O3Stage.cardAt(mx, my, page[tab], count());
        if (c >= 0) {
            select(c, button);
            return true;
        }
        if (button != 0) {
            return false;
        }
        int p = O3Stage.pagerAt(mx, my, O3Stage.pages(count()));
        if (p != 0) {
            turn(p);
            return true;
        }
        List<Choice> cs = choices();
        int ch = O3Stage.choiceAt(mx, my, font, choiceLabels(font, cs));
        if (ch >= 0) {
            choose(ch);
            return true;
        }
        if (O3Stage.inBubble(mx, my)) {
            nextTalk(1);
            return true;
        }
        return false;
    }

    private void nextTalk(int d) {
        int pages = O3Stage.talkPages(talk(Minecraft.getInstance().font));
        if (pages > 1) {
            talkPage = Math.floorMod(talkPage + d, pages);
            O3Stage.click(1.6f, 0.2f);
        }
    }

    private void setTabQuiet(int t) {
        if (tab != t) {
            tab = t;
            talkPage = 0;
            if (t != SELL) {
                offerFor = -1;
            }
        }
    }

    private void setTab(int t) {
        if (tab != t) {
            setTabQuiet(t);
            O3Stage.pageSound();
            rebuildWidgets();
        }
    }

    // 札を押す。出すは持ち物の札を出す品へ (左 = 全部 / もう一度で戻す、右 = 一つ足す、Shift と右 = 一つ減らす)
    private void select(int i, int button) {
        if (tab == SELL) {
            if (offerTarget() != null) {
                return;
            }
            List<Integer> slots = sellSlots();
            int slot = slots.get(i);
            ItemStack s = inv().get(slot);
            if (!allowed(s)) {
                return;
            }
            int used = usedFrom(slot);
            if (button == 1) {
                setPick(slot, hasShiftDown() ? used - 1 : Math.min(s.getCount(), used + 1));
            } else {
                setPick(slot, used > 0 ? 0 : s.getCount());
            }
            O3Stage.click(1.8f, 0.2f);
            return;
        }
        if (tab == MINE) {
            int id = view.mine().get(i).row().id();
            if (id != selected) {
                selected = id;
                talkPage = 0;
                O3Stage.click(1.8f, 0.2f);
            }
            return;
        }
        if (i != focus[tab]) {
            focus[tab] = i;
            talkPage = 0;
            O3Stage.click(1.8f, 0.2f);
        }
    }

    private void turn(int d) {
        int np = Math.max(0, Math.min(O3Stage.pages(count()) - 1, page[tab] + d));
        if (np != page[tab]) {
            page[tab] = np;
            if (tab != SELL) {
                select(Math.min(count() - 1, np * O3Stage.PER_PAGE), 0);
            }
            O3Stage.pageSound();
        }
    }

    private void choose(int i) {
        List<Choice> cs = choices();
        if (i < 0 || i >= cs.size() || !cs.get(i).ok()) {
            return;
        }
        cs.get(i).run().run();
    }

    @Override
    public boolean keyPressed(int key, int scan, int mods) {
        boolean typing = coinsBox != null && coinsBox.isFocused();
        if (typing) {
            if (key == GLFW.GLFW_KEY_ENTER || key == GLFW.GLFW_KEY_KP_ENTER) {
                choose(0);
                return true;
            }
            if (key == GLFW.GLFW_KEY_ESCAPE) {
                coinsBox.setFocused(false);
                setFocused(null);
                return true;
            }
            return coinsBox.keyPressed(key, scan, mods) || true;
        }
        if (key >= GLFW.GLFW_KEY_0 && key <= GLFW.GLFW_KEY_9 && tab == SELL && coinsBox != null) {
            // 出すでは数字は値の欄へ (番号で選択肢を選ばない)
            talkPage = 0;
            coinsBox.visible = true;
            setFocused(coinsBox);
            coinsBox.setFocused(true);
            return true;
        }
        // 1〜4 = 選択肢 (上から)、← → = 札を選ぶ、↑ ↓ = 吹き出しを送る (自分のでは申請の人を替える)
        if (key >= GLFW.GLFW_KEY_1 && key <= GLFW.GLFW_KEY_4) {
            choose(key - GLFW.GLFW_KEY_1);
            return true;
        }
        if ((key == GLFW.GLFW_KEY_LEFT || key == GLFW.GLFW_KEY_RIGHT) && tab != SELL && count() > 0) {
            int cur = Math.max(0, focusIndex());
            int nf = Math.max(0, Math.min(count() - 1, cur + (key == GLFW.GLFW_KEY_LEFT ? -1 : 1)));
            select(nf, 0);
            page[tab] = nf / O3Stage.PER_PAGE;
            return true;
        }
        if (key == GLFW.GLFW_KEY_UP || key == GLFW.GLFW_KEY_DOWN) {
            nextTalk(key == GLFW.GLFW_KEY_UP ? -1 : 1);
            return true;
        }
        return super.keyPressed(key, scan, mods);
    }

    @Override
    public boolean charTyped(char c, int mods) {
        if (coinsBox != null && coinsBox.isFocused()) {
            return coinsBox.charTyped(c, mods);
        }
        return super.charTyped(c, mods);
    }

    @Override
    public boolean mouseScrolled(double mx, double my, double dx, double dy) {
        if (dy != 0 && O3Stage.pages(count()) > 1) {
            turn(dy < 0 ? 1 : -1);
            return true;
        }
        return super.mouseScrolled(mx, my, dx, dy);
    }
}
