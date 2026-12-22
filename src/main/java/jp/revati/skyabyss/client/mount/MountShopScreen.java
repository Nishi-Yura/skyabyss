package jp.revati.skyabyss.client.mount;

import java.util.ArrayList;
import java.util.List;
import jp.revati.skyabyss.client.ui.FitText;
import jp.revati.skyabyss.client.ui.O3Stage;
import jp.revati.skyabyss.client.ui.PlaceSkin;
import jp.revati.skyabyss.facility.FacilitySetup;
import jp.revati.skyabyss.mount.MountEntity;
import jp.revati.skyabyss.mount.MountLook;
import jp.revati.skyabyss.mount.MountNetwork;
import jp.revati.skyabyss.mount.MountSetup;
import jp.revati.skyabyss.mount.MountStats;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.inventory.InventoryScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.network.PacketDistributor;

// 厩舎の画面 (docs/design/38 の 5 章)。決めるのはサーバー (MountService)。押すたびに新しい持ち物が届いて描き直す。
// 組み方は O3「吹き出しと品の札」(client/ui/O3Stage。docs/design/56 の 2.1)。世界は隠さない:
//   右上の台の上の縁につまみ (見た目 / 性能)。見た目 = 見た目の札 (小さな姿、下に値段か「いまの」「持っている」。まだ並ばない見た目は「？」)、
//   8 を超えたら台の下の ◀ ▶ で頁を送る。性能 = 速さ・跳び・人数の札 (段の菱と、次の段の値段か「最大」)。台の右下に手持ち、台の上の右に絆と乗った距離。
//   台の左に、選んだ (乗せた) 見た目の姿を大きく。左下の吹き出しは選んだ札について話す (名前・説明・人数 / 段と値段、手引き)。
//   吹き出しの右に選択肢: 見た目 = 買う・この姿にする / やめておく、性能 = 一段上げる・乗り笛をもらう・名付ける (絆 II から) / やめておく
public class MountShopScreen extends Screen implements O3Stage.Marked {
    private static final int LOOKS = 0, STATS = 1;

    private MountNetwork.View view;
    private final jp.revati.skyabyss.client.ui.UiFit fit = new jp.revati.skyabyss.client.ui.UiFit();
    private int mode = LOOKS;
    private int page;
    // 選んだ札 (見た目の ordinal / 性能の行)
    private int focusLook;
    private int focusStat;
    private int talkPage;
    private MountEntity preview;

    public MountShopScreen(MountNetwork.View view) {
        super(Component.translatable("gui.skyabyss.mount.title"));
        this.view = view;
        this.focusLook = Math.max(0, Math.min(MountLook.values().length - 1, view.chosen()));
        this.page = focusLook / O3Stage.PER_PAGE;
    }

    public void update(MountNetwork.View v) {
        this.view = v;
    }

    @Override
    protected void init() {
        fit.fit(width, height, O3Stage.W, O3Stage.H, 3f);
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }

    @Override
    public void removed() {
        if (Minecraft.getInstance().getConnection() != null) {
            PacketDistributor.sendToServer(new MountNetwork.Closed());
        }
    }

    // 世界をそのまま見せる (ぼかしも暗くもしない)
    @Override
    public void renderBackground(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
    }

    private int count() {
        return mode == LOOKS ? MountLook.values().length : MountStats.KEYS.length;
    }

    private int focus() {
        return mode == LOOKS ? focusLook : focusStat;
    }

    private List<Component> tabs() {
        return List.of(Component.translatable("gui.skyabyss.mount.looks"), Component.translatable("gui.skyabyss.mount.stats"));
    }

    private static ItemStack coin() {
        return new ItemStack(FacilitySetup.BELL_COIN.get());
    }

    // ---------------------------------------------------------------- 見た目と段
    private boolean locked(MountLook look) {
        return !view.owns(look) && view.chapter() < look.chapter;
    }

    // 決めの選択肢の字: 持っていれば「この姿にする」(いまの姿なら「いまの見た目」)、なければ「買う」
    private String actKey(MountLook look) {
        if (view.owns(look)) {
            return view.chosen() == look.ordinal() ? "gui.skyabyss.mount.chosen" : "gui.skyabyss.mount.choose";
        }
        return "gui.skyabyss.shop.buy";
    }

    private boolean canAct(MountLook look) {
        if (view.owns(look)) {
            return view.chosen() != look.ordinal();
        }
        return view.chapter() >= look.chapter && view.coins() >= look.price;
    }

    private boolean maxed(int kind) {
        return view.tier(kind) >= MountStats.tiers(MountStats.ROW_KIND[kind]);
    }

    private int upPrice(int kind) {
        return MountStats.price(MountStats.ROW_KIND[kind], view.tier(kind) + 1);
    }

    private Component statLabel(int kind) {
        if (MountStats.ROW_KIND[kind] == MountStats.SEATS) {
            // 人数: 今の見た目で何人乗れるか (荷車でない見た目は 2 人まで)
            MountLook chosen = MountLook.byOrdinal(Math.max(0, Math.min(MountLook.values().length - 1, view.chosen())));
            return Component.translatable("mount.skyabyss.stat.seats_now", MountStats.seats(view.tier(kind), chosen));
        }
        return Component.translatable("mount.skyabyss.stat." + MountStats.KEYS[kind]);
    }

    private Component lookState(MountLook look) {
        boolean owned = view.owns(look);
        if (owned && view.chosen() == look.ordinal()) {
            return Component.translatable("gui.skyabyss.mount.chosen");
        }
        if (owned) {
            return Component.translatable("gui.skyabyss.mount.owned");
        }
        if (locked(look)) {
            return Component.translatable(look.lockedKey("gui.skyabyss.mount.locked"), look.chapter - 1);
        }
        return Component.translatable("gui.skyabyss.mount.for_sale");
    }

    // ---------------------------------------------------------------- 選択肢
    private List<Component> choices() {
        Component leave = Component.translatable("gui.skyabyss.shop.leave");
        if (mode == LOOKS) {
            return List.of(Component.translatable(actKey(MountLook.byOrdinal(focusLook))), leave);
        }
        List<Component> cs = new ArrayList<>();
        cs.add(Component.translatable("gui.skyabyss.mount.up"));
        cs.add(Component.translatable(view.whistle() ? "gui.skyabyss.mount.whistle_have" : "gui.skyabyss.mount.whistle_get"));
        if (view.bond() >= 2) {
            cs.add(Component.translatable("gui.skyabyss.mount.name_button"));
        }
        cs.add(leave);
        return cs;
    }

    private boolean[] choiceOk() {
        List<Component> cs = choices();
        boolean[] ok = new boolean[cs.size()];
        ok[cs.size() - 1] = true;
        if (mode == LOOKS) {
            ok[0] = canAct(MountLook.byOrdinal(focusLook));
        } else {
            ok[0] = !maxed(focusStat) && view.coins() >= upPrice(focusStat);
            ok[1] = !view.whistle();
            if (cs.size() > 3) {
                ok[2] = true;
            }
        }
        return ok;
    }

    // 吹き出しの中
    private List<O3Stage.Line> talk(Font font) {
        PlaceSkin sk = O3Stage.skin();
        List<O3Stage.Line> out = new ArrayList<>();
        if (mode == LOOKS) {
            MountLook look = MountLook.byOrdinal(focusLook);
            out.addAll(O3Stage.wrap(font, Component.literal(Component.translatable(look.nameKey()).getString() + " ── " + lookState(look).getString()), sk.ink));
            out.addAll(O3Stage.wrap(font, Component.translatable("gui.skyabyss.mount.trait", Component.translatable(look.traitKey()), Component.translatable(look.traitKey() + ".desc")), sk.acc));
            out.addAll(O3Stage.wrap(font, Component.translatable(look.nameKey() + ".desc"), sk.ink));
            out.addAll(O3Stage.wrap(font, Component.translatable("gui.skyabyss.mount.seats_max", Component.translatable(view.owns(look) ? "gui.skyabyss.mount.owned_short" : "gui.skyabyss.mount.for_sale"), look.maxSeats), sk.soft));
        } else {
            int tier = view.tier(focusStat);
            int max = MountStats.tiers(MountStats.ROW_KIND[focusStat]);
            out.addAll(O3Stage.wrap(font, Component.literal(statLabel(focusStat).getString() + " ── " + tier + " / " + max), sk.ink));
            if (maxed(focusStat)) {
                out.addAll(O3Stage.wrap(font, Component.translatable("gui.skyabyss.mount.max"), sk.acc));
            } else {
                out.addAll(O3Stage.wrap(font, Component.translatable("gui.skyabyss.mount.up_price", upPrice(focusStat)),
                        view.coins() >= upPrice(focusStat) ? sk.ink : O3Stage.RED));
            }
        }
        out.addAll(O3Stage.wrap(font, Component.translatable("gui.skyabyss.mount.hint"), sk.soft));
        return out;
    }

    // ---------------------------------------------------------------- 描く
    @Override
    public void render(GuiGraphics g, int screenX, int screenY, float partialTick) {
        fit.fit(width, height, O3Stage.W, O3Stage.H, 3f);
        int mouseX = (int) Math.floor(fit.x(screenX));
        int mouseY = (int) Math.floor(fit.y(screenY));
        Font font = Minecraft.getInstance().font;
        PlaceSkin sk = O3Stage.skin();
        fit.begin(g);
        O3Stage.table(g);
        List<Component> tabs = tabs();
        int hoverTab = O3Stage.tabAt(mouseX, mouseY, font, tabs);
        O3Stage.tabs(g, font, tabs, mode, hoverTab == mode ? -1 : hoverTab);
        // 台の上の右: 絆と乗った距離
        Component bond = Component.translatable("gui.skyabyss.mount.bond", Component.translatable("gui.skyabyss.mount.bond." + view.bond()),
                String.format("%.1f", view.ridden() / 1000.0));
        int tabEnd = O3Stage.TABLE_X + 8 + PlaceSkin.tabWidth(font, tabs.get(0)) + PlaceSkin.tabWidth(font, tabs.get(1)) + 10;
        int room = O3Stage.TABLE_X + O3Stage.TABLE_W - tabEnd;
        Component bc = O3Stage.clip(font, bond, room);
        O3Stage.say(g, font, bc, O3Stage.TABLE_X + O3Stage.TABLE_W - font.width(bc), O3Stage.TABLE_Y - 11, room, sk.soft);
        int hoverCard = O3Stage.cardAt(mouseX, mouseY, page, count());
        for (int k = 0; k < O3Stage.PER_PAGE; k++) {
            int i = page * O3Stage.PER_PAGE + k;
            if (i >= count()) {
                break;
            }
            O3Stage.card(g, O3Stage.cardX(k), O3Stage.cardY(k), i == focus(), i == hoverCard, 30 + i);
        }
        fit.end(g);
        // 姿 (切り抜きが変換を通らないので変換の外で): 見た目の札の小さな姿と、台の左の大きな姿
        if (mode == LOOKS) {
            for (int k = 0; k < O3Stage.PER_PAGE; k++) {
                int i = page * O3Stage.PER_PAGE + k;
                if (i >= count()) {
                    break;
                }
                MountLook look = MountLook.byOrdinal(i);
                if (!locked(look)) {
                    int[] r = fit.screenRect(O3Stage.cardX(k) + 3, O3Stage.cardY(k) + 3, O3Stage.CARD_W - 6, 32);
                    renderLook(g, look, r[0], r[1], r[2], r[3], 200f, screenX, screenY, false);
                }
            }
        }
        MountLook shown = mode == LOOKS && hoverCard >= 0 ? MountLook.byOrdinal(hoverCard)
                : mode == LOOKS ? MountLook.byOrdinal(focusLook) : MountLook.byOrdinal(Math.max(0, Math.min(MountLook.values().length - 1, view.chosen())));
        if (!locked(shown)) {
            int[] r = fit.screenRect(40, 30, 140, 110);
            renderLook(g, shown, r[0], r[1], r[2], r[3], 210f, screenX, screenY, true);
        }
        fit.begin(g);
        g.pose().pushPose();
        g.pose().translate(0, 0, 200);
        for (int k = 0; k < O3Stage.PER_PAGE; k++) {
            int i = page * O3Stage.PER_PAGE + k;
            if (i >= count()) {
                break;
            }
            if (mode == LOOKS) {
                lookCard(g, font, MountLook.byOrdinal(i), O3Stage.cardX(k), O3Stage.cardY(k));
            } else {
                statCard(g, font, i, O3Stage.cardX(k), O3Stage.cardY(k));
            }
        }
        // 頁送りと手持ち
        O3Stage.pager(g, font, page, O3Stage.pages(count()), O3Stage.pagerAt(mouseX, mouseY, O3Stage.pages(count())));
        O3Stage.purse(g, font, coin(), String.format("%,d", view.coins()));
        // 吹き出しと選択肢
        O3Stage.bubble(g, font, title, talk(font), talkPage);
        List<Component> cs = choices();
        O3Stage.choices(g, font, cs, choiceOk(), O3Stage.choiceAt(mouseX, mouseY, font, cs));
        g.pose().popPose();
        fit.end(g);
    }

    // 見た目の札の字: まだ並ばない見た目は「？」と何章から、ほかは値段か「いまの」「持っている」
    private void lookCard(GuiGraphics g, Font font, MountLook look, int x, int y) {
        PlaceSkin sk = O3Stage.skin();
        int cx = x + O3Stage.CARD_W / 2;
        if (locked(look)) {
            O3Stage.center(g, font, "？", cx, y + 15, sk.soft);
            FitText.drawCentered(g, font, Component.translatable(look.lockedKey("gui.skyabyss.mount.locked"), look.chapter - 1), cx, y + 38,
                    O3Stage.CARD_W - 6, 0xFF000000 | sk.soft, false);
            return;
        }
        if (view.owns(look)) {
            boolean chosen = view.chosen() == look.ordinal();
            FitText.drawCentered(g, font, Component.translatable(chosen ? "gui.skyabyss.mount.chosen_short" : "gui.skyabyss.mount.owned_short"), cx, y + 38,
                    O3Stage.CARD_W - 6, 0xFF000000 | (chosen ? sk.acc : sk.soft), false);
            return;
        }
        O3Stage.small(g, coin(), x + 5, y + 37);
        String p = Integer.toString(look.price);
        g.drawString(font, p, x + O3Stage.CARD_W - 5 - font.width(p), y + 38, 0xFF000000 | (view.coins() >= look.price ? sk.ink : O3Stage.RED), false);
    }

    // 性能の札: 名前、段の菱 (2 段に折る)、次の段の値段か「最大」
    private void statCard(GuiGraphics g, Font font, int kind, int x, int y) {
        PlaceSkin sk = O3Stage.skin();
        FitText.drawCentered(g, font, statLabel(kind), x + O3Stage.CARD_W / 2, y + 5, O3Stage.CARD_W - 6, 0xFF000000 | sk.ink, false);
        int tiers = MountStats.tiers(MountStats.ROW_KIND[kind]);
        int tier = view.tier(kind);
        for (int t = 0; t < tiers; t++) {
            int row = t / 4;
            int col = t % 4;
            sk.gem(g, x + 9 + col * 7, y + 21 + row * 7, 2, t < tier ? sk.acc : jp.revati.skyabyss.client.inventory.GearPanel.mixRgb(sk.card, sk.edge, 0.4f));
        }
        if (maxed(kind)) {
            FitText.drawCentered(g, font, Component.translatable("gui.skyabyss.mount.max"), x + O3Stage.CARD_W / 2, y + 38, O3Stage.CARD_W - 6, 0xFF000000 | sk.acc, false);
            return;
        }
        int price = upPrice(kind);
        O3Stage.small(g, coin(), x + 5, y + 37);
        String p = Integer.toString(price);
        g.drawString(font, p, x + O3Stage.CARD_W - 5 - font.width(p), y + 38, 0xFF000000 | (view.coins() >= price ? sk.ink : O3Stage.RED), false);
    }

    private void renderLook(GuiGraphics g, MountLook look, int x, int y, int pw, int ph, float yaw, int mx, int my, boolean follow) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) {
            return;
        }
        if (preview == null || preview.level() != mc.level) {
            preview = new MountEntity(MountSetup.MOUNT.get(), mc.level);
        }
        preview.setLook(look);
        preview.tickCount = (int) (mc.level.getGameTime());
        preview.yBodyRot = yaw;
        preview.setYRot(yaw);
        preview.yHeadRot = yaw;
        preview.yBodyRotO = yaw;
        preview.yRotO = yaw;
        preview.yHeadRotO = yaw;
        int scale = Math.max(4, Math.round(ph / 3f));
        if (follow) {
            InventoryScreen.renderEntityInInventoryFollowsMouse(g, x, y + 8, x + pw, y + ph, scale, 0.0625f, mx, my, preview);
        } else {
            // 小さな姿は動かさない (札が多いので、指の向きで首を振らない)
            InventoryScreen.renderEntityInInventoryFollowsMouse(g, x, y, x + pw, y + ph, scale, 0.0625f, x + pw / 2f, y + ph / 2f, preview);
        }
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
        int t = O3Stage.tabAt(mx, my, font, tabs());
        if (t >= 0) {
            if (t != mode) {
                mode = t;
                page = mode == LOOKS ? focusLook / O3Stage.PER_PAGE : 0;
                talkPage = 0;
                O3Stage.pageSound();
            }
            return true;
        }
        int c = O3Stage.cardAt(mx, my, page, count());
        if (c >= 0) {
            select(c);
            return true;
        }
        int p = O3Stage.pagerAt(mx, my, O3Stage.pages(count()));
        if (p != 0) {
            turn(p);
            return true;
        }
        int ch = O3Stage.choiceAt(mx, my, font, choices());
        if (ch >= 0) {
            choose(ch);
            return true;
        }
        if (O3Stage.inBubble(mx, my)) {
            int pages = O3Stage.talkPages(talk(font));
            if (pages > 1) {
                talkPage = (talkPage + 1) % pages;
                O3Stage.click(1.6f, 0.2f);
            }
            return true;
        }
        return super.mouseClicked(sx, sy, button);
    }

    private void select(int i) {
        if (i != focus()) {
            if (mode == LOOKS) {
                focusLook = i;
            } else {
                focusStat = i;
            }
            talkPage = 0;
            O3Stage.click(1.8f, 0.2f);
        }
    }

    private void turn(int d) {
        int np = Math.max(0, Math.min(O3Stage.pages(count()) - 1, page + d));
        if (np != page) {
            page = np;
            select(Math.min(count() - 1, page * O3Stage.PER_PAGE));
            O3Stage.pageSound();
        }
    }

    // 選択肢を決める (最後の一つは「やめておく」)
    private void choose(int i) {
        List<Component> cs = choices();
        if (i < 0 || i >= cs.size() || !choiceOk()[i]) {
            return;
        }
        if (i == cs.size() - 1) {
            O3Stage.click(1.0f, 0.4f);
            onClose();
            return;
        }
        if (mode == LOOKS) {
            MountLook look = MountLook.byOrdinal(focusLook);
            send(view.owns(look) ? MountNetwork.CHOOSE_LOOK : MountNetwork.BUY_LOOK, look.ordinal());
        } else if (i == 0) {
            send(MountNetwork.BUY_TIER, focusStat);
        } else if (i == 1) {
            send(MountNetwork.WHISTLE, 0);
        } else {
            Minecraft.getInstance().setScreen(new MountNameScreen(this, view.name()));
        }
    }

    @Override
    public boolean keyPressed(int key, int scan, int mods) {
        // 1〜4 = 選択肢 (上から)、← → = 札を選ぶ
        if (key >= org.lwjgl.glfw.GLFW.GLFW_KEY_1 && key <= org.lwjgl.glfw.GLFW.GLFW_KEY_4) {
            choose(key - org.lwjgl.glfw.GLFW.GLFW_KEY_1);
            return true;
        }
        if (key == org.lwjgl.glfw.GLFW.GLFW_KEY_LEFT || key == org.lwjgl.glfw.GLFW.GLFW_KEY_RIGHT) {
            int nf = Math.max(0, Math.min(count() - 1, focus() + (key == org.lwjgl.glfw.GLFW.GLFW_KEY_LEFT ? -1 : 1)));
            select(nf);
            page = focus() / O3Stage.PER_PAGE;
            return true;
        }
        return super.keyPressed(key, scan, mods);
    }

    @Override
    public boolean mouseScrolled(double mx, double my, double dx, double dy) {
        if (dy != 0 && O3Stage.pages(count()) > 1) {
            turn(dy < 0 ? 1 : -1);
            return true;
        }
        return super.mouseScrolled(mx, my, dx, dy);
    }

    private void send(int action, int arg) {
        PacketDistributor.sendToServer(new MountNetwork.Act(action, arg));
        O3Stage.click(1.2f, 0.4f);
    }
}
