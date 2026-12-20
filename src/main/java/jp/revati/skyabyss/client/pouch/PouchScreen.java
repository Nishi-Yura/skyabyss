package jp.revati.skyabyss.client.pouch;

import jp.revati.skyabyss.client.inventory.GearPanel;
import jp.revati.skyabyss.client.ui.Golden;
import jp.revati.skyabyss.pouch.Pouch;
import jp.revati.skyabyss.pouch.PouchData;
import jp.revati.skyabyss.pouch.PouchConfig;
import jp.revati.skyabyss.pouch.PouchEntries;
import jp.revati.skyabyss.pouch.PouchLayout;
import jp.revati.skyabyss.pouch.PouchMenu;
import jp.revati.skyabyss.pouch.PouchUsable;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.ItemStack;

// 旅袋の画面 (docs/design/22 の 9 章 A つまみ・56 の 4 章)。持ち物 / 旅袋 / 封印の箱 のつまみの二つ目。持ち物と同じ組み方 (client/inventory/GearPanel) で、
//   左の板: ページの栞 (大事な物・巨神の素材・土地の素材・細工)
//   真ん中の板 (幅 176・高さ 200): 品ごとに決まった枠 (区分の名札つき)。まだ手に入れていない品は「？」、いちど手に入れて今は 0 の品は暗い影。
//       枠の置く・取り出す・シフトクリックは PouchMenu が決める (取り出せない決まりのときは何も起きない)
//   右の板: 重ねた品の説明 (名前・数・使い方)、心臓の遺物の釦
// 枠の並び (pouch/PouchLayout) は幅 176 の升目のまま、真ん中の板に置く
public class PouchScreen extends AbstractContainerScreen<PouchMenu> implements jp.revati.skyabyss.client.ui.TextBounded {
    // 皮 (色・面の材料) は自分の立つ場所で替わる (client/ui/PlaceSkin.here。持ち物 ID と同じ箱とつまみ)
    private jp.revati.skyabyss.client.ui.PlaceSkin skin = jp.revati.skyabyss.client.ui.PlaceSkin.here();
    static final int CORE_H = PouchLayout.H;
    private static final Golden.Box LEFT = GearPanel.left(CORE_H);
    private static final Golden.Box RIGHT = GearPanel.right(CORE_H);
    // 升目 (PouchLayout の座標) を真ん中の板へ
    private static final int DX = GearPanel.CORE_X;
    private static final int DY = GearPanel.CORE_Y;
    // 左の板: 栞の行。右の板: 説明、遺物の釦
    private static final int BOOK_H = 21;
    private static final int INFO_X = RIGHT.x() + GearPanel.PAD;
    private static final int INFO_W = RIGHT.w() - 2 * GearPanel.PAD;
    private static final int INFO_Y = RIGHT.y() + GearPanel.PAD + 1;

    public PouchScreen(PouchMenu menu, Inventory inventory, Component title) {
        super(menu, inventory, title);
        imageWidth = GearPanel.W;
        imageHeight = GearPanel.H;
    }

    @Override
    protected void init() {
        super.init();
        // 枠の置き場 (メニューの並び: 品の枠・転生の余白・細工)
        int n = menu.pouchSlotCount();
        for (int i = 0; i < menu.slots.size(); i++) {
            int[] at = i < n ? new int[] {menu.layout().spots().get(i).x(), menu.layout().spots().get(i).y()}
                    : i < n + menu.spareCount() ? menu.layout().spare().get(i - n) : PouchLayout.part(i - n - menu.spareCount());
            menu.slots.get(i).x = at[0] + DX;
            menu.slots.get(i).y = at[1] + DY;
        }
        skin = jp.revati.skyabyss.client.ui.PlaceSkin.here();
        GearPanel.addTabs(this::addRenderableWidget, () -> leftPos, () -> topPos, 1, () -> skin);
    }

    // 撮影用: 皮を替える (client/dev/ShotRunner の shopskin)
    public void showSkin(String key) {
        skin = jp.revati.skyabyss.client.ui.PlaceSkin.of(key);
    }

    private int ink() {
        return 0xFF000000 | skin.ink;
    }

    private int soft() {
        return 0xFF000000 | skin.soft;
    }

    private int acc() {
        return 0xFF000000 | skin.acc;
    }

    private int ok() {
        return 0xFF000000 | skin.choiceAcc;
    }

    // 世界は見せたまま、少しだけ沈める (持ち物 ID と同じ)
    @Override
    public void renderBackground(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        g.fill(0, 0, width, height, 0x40080A10);
        renderBg(g, partialTick, mouseX, mouseY);
    }

    // ---------------------------------------------------------------- 描く
    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        super.render(g, mouseX, mouseY, partialTick);
        renderNewBadges(g);
        PouchEntries.Entry hovered = hoveredEntry();
        if (hovered != null) {
            // 重ねて見た品の "NEW" は外す
            PouchNew.viewed(hovered.id());
        }
        renderTooltip(g, mouseX, mouseY);
        renderExtraTooltips(g, mouseX, mouseY);
    }

    // 新しく入ってまだ見ていない品の枠に "NEW" の札 (枠の絵の上に重ねる)
    private void renderNewBadges(GuiGraphics g) {
        if (minecraft == null || minecraft.player == null) {
            return;
        }
        PouchData d = Pouch.data(minecraft.player);
        for (int i = 0; i < menu.pouchSlotCount(); i++) {
            PouchLayout.Spot spot = menu.layout().spots().get(i);
            if (spot.page() == menu.page() && d.isFresh(spot.entry().id()) && d.count(spot.entry().id()) > 0) {
                PouchNew.badge(g, font, leftPos + spot.x() + DX, topPos + spot.y() + DY);
            }
        }
    }

    private boolean seen(PouchEntries.Entry e) {
        PouchData d = Pouch.data(minecraft.player);
        return d.hasSeen(e.id()) || d.count(e.id()) > 0;
    }

    @Override
    protected void renderBg(GuiGraphics g, float partialTick, int mouseX, int mouseY) {
        int x = leftPos;
        int y = topPos;
        g.pose().pushPose();
        g.pose().translate(x, y, 0);
        GearPanel.panels(g, CORE_H, skin);
        g.pose().popPose();
        if (minecraft == null || minecraft.player == null) {
            return;
        }
        renderBookmarks(g, x, y, mouseX, mouseY);
        int gx = x + DX;
        int gy = y + DY;
        if (menu.page() == PouchConfig.Page.KEEP) {
            for (int i = 0; i < menu.spareCount(); i++) {
                boolean has = !menu.getSlot(menu.pouchSlotCount() + i).getItem().isEmpty();
                int[] at = menu.layout().spare().get(i);
                frame(g, gx + at[0], gy + at[1], has ? 1 : 0);
            }
        }
        if (menu.page() == PouchConfig.Page.PARTS) {
            PouchData pd = Pouch.data(minecraft.player);
            for (int i = 0; i < PouchData.PARTS; i++) {
                int[] at = PouchLayout.part(i);
                frame(g, gx + at[0], gy + at[1], pd.part(i).isEmpty() ? 0 : 1);
            }
        }
        for (int i = 0; i < menu.pouchSlotCount(); i++) {
            PouchLayout.Spot spot = menu.layout().spots().get(i);
            if (spot.page() != menu.page()) {
                continue;
            }
            PouchEntries.Entry e = spot.entry();
            int n = Pouch.data(minecraft.player).count(e.id());
            boolean usable = n > 0 && e.item() instanceof PouchUsable;
            int sx = gx + spot.x();
            int sy = gy + spot.y();
            // 枠: 持っている品は空色の縁、使える道具は金の縁、ないものは空
            frame(g, sx, sy, usable ? 2 : n > 0 ? 1 : 0);
            if (usable && QuickCard.isPinned(e.id())) {
                // 札に置いた印 (角の金の点)
                g.fill(sx - 1, sy - 1, sx + 2, sy, acc());
                g.fill(sx - 1, sy - 1, sx, sy + 2, acc());
            }
            if (n <= 0) {
                if (seen(e)) {
                    // いちど手に入れた品: 暗い影 (今は手もとにない)
                    g.renderItem(new ItemStack(e.item()), sx, sy);
                    g.fill(sx, sy, sx + 16, sy + 16, 0xC80F121A);
                } else {
                    g.drawString(font, "?", sx + 8 - font.width("?") / 2, sy + 4, soft(), false);
                }
            }
        }
    }

    // 品の枠 (16 角の品の左上から)。state 0 空 / 1 持っている (空色の縁) / 2 使える道具 (金の縁)
    private void frame(GuiGraphics g, int x, int y, int state) {
        GearPanel.slot(g, skin, x - 1, y - 1);
        if (state > 0) {
            GearPanel.slotEdge(g, x - 1, y - 1, state == 2 ? skin.acc : GearPanel.mixRgb(skin.face, skin.ink, 0.35f));
        }
    }

    private static boolean hit(int mx, int my, int x, int y, int w, int h) {
        return mx >= x && mx < x + w && my >= y && my < y + h;
    }

    // 旅袋の枠の鐘銭は、枠の上に数を出さない (2026-11-01「数字がすごいため見せなくていい」。数は下の説明の行と店の画面に出る)
    @Override
    protected void renderSlot(GuiGraphics g, net.minecraft.world.inventory.Slot slot) {
        ItemStack s = slot.getItem();
        if (!(slot.container instanceof net.minecraft.world.entity.player.Inventory) && s.is(jp.revati.skyabyss.facility.FacilitySetup.BELL_COIN.get())) {
            g.renderItem(s, slot.x, slot.y);
            return;
        }
        super.renderSlot(g, slot);
    }

    @Override
    protected void renderLabels(GuiGraphics g, int mouseX, int mouseY) {
        if (minecraft == null || minecraft.player == null) {
            return;
        }
        for (PouchLayout.Label label : menu.layout().labels()) {
            if (label.page() != menu.page()) {
                continue;
            }
            g.drawString(font, Component.translatable("skyabyss_pouch.category." + label.category().id), label.x() + DX, label.y() + DY, acc(), false);
        }
        if (menu.page() == PouchConfig.Page.PARTS) {
            g.drawString(font, Component.translatable("skyabyss_pouch.category.parts"), PouchLayout.X0 + DX, PouchLayout.TOP + DY, acc(), false);
        }
        if (menu.spareCount() > 0 && menu.page() == PouchConfig.Page.KEEP) {
            int[] at = menu.layout().spareLabel();
            g.drawString(font, Component.translatable("skyabyss_pouch.category.spare"), at[0] + DX, at[1] + DY, acc(), false);
        }
        renderInfo(g);
    }

    // 左の欄の説明: 枠の上にいるときは品名と数と使い方、いないときは「倒れても残る」の一行 (何も入っていなければ最初の案内)
    private void renderInfo(GuiGraphics g) {
        int y1 = INFO_Y;
        int y2 = y1 + Golden.ROW;
        PouchEntries.Entry e = hoveredEntry();
        if (e == null && menu.page() == PouchConfig.Page.PARTS) {
            ItemStack part = hoveredSlot != null ? hoveredSlot.getItem() : ItemStack.EMPTY;
            Component line = part.isEmpty() ? Component.translatable("skyabyss_pouch.screen.parts_hint")
                    : Component.empty().append(part.getHoverName()).append(" ×" + part.getCount());
            drawWrapped(g, line, y1);
            return;
        }
        if (e == null) {
            boolean empty = Pouch.data(minecraft.player).isEmpty();
            Component line = Component.translatable(empty ? "skyabyss_pouch.screen.empty" : "skyabyss_pouch.screen.kept");
            drawWrapped(g, line, y1);
            return;
        }
        PouchData d = Pouch.data(minecraft.player);
        int n = d.count(e.id());
        if (!seen(e)) {
            g.drawString(font, Component.translatable("skyabyss_pouch.screen.unknown"), INFO_X, y1, soft(), false);
            wrap(g, Component.translatable("skyabyss_pouch.screen.unknown_hint"), y2, 4, soft());
            return;
        }
        Component count = Component.translatable("skyabyss_pouch.screen.count", n, e.limit());
        int y = wrap(g, e.item().getDescription(), y1, 3, n > 0 ? acc() : soft());
        g.drawString(font, count, INFO_X, y, n > 0 ? ink() : soft(), false);
        y += Golden.ROW;
        Component hint;
        int color = soft();
        if (n <= 0) {
            hint = Component.translatable("skyabyss_pouch.screen.missing");
        } else if (e.item() instanceof PouchUsable) {
            hint = Component.translatable("skyabyss_pouch.screen.use_key", PouchClient.USE_KEY.getTranslatedKeyMessage());
            color = ok();
        } else if (e.withdrawable() && menu.withdrawAllowed()) {
            hint = Component.translatable("skyabyss_pouch.screen.withdraw_on");
        } else {
            hint = Component.translatable("skyabyss_pouch.screen.kept");
        }
        y = wrap(g, hint, y, 4, color);
        if (n > 0 && e.item() instanceof PouchUsable) {
            wrap(g, Component.translatable(QuickCard.isPinned(e.id()) ? "skyabyss_pouch.screen.unpin" : "skyabyss_pouch.screen.pin"), y, 2, soft());
        }
    }

    // 左の欄の幅で折り返して描き、次の行の y を返す
    private int wrap(GuiGraphics g, Component text, int y, int maxLines, int color) {
        var lines = font.split(text, INFO_W);
        int n = Math.min(maxLines, lines.size());
        for (int i = 0; i < n; i++) {
            g.drawString(font, lines.get(i), INFO_X, y + i * Golden.ROW, color, false);
        }
        return y + Math.max(1, n) * Golden.ROW;
    }

    private void drawWrapped(GuiGraphics g, Component line, int y) {
        wrap(g, line, y, 9, soft());
    }

    private PouchEntries.Entry hoveredEntry() {
        if (hoveredSlot == null) {
            return null;
        }
        int i = hoveredSlot.index;
        return i >= 0 && i < menu.pouchSlotCount() ? menu.entryAt(i) : null;
    }

    // 空の枠の名札
    private void renderExtraTooltips(GuiGraphics g, int mouseX, int mouseY) {
        if (minecraft == null || minecraft.player == null) {
            return;
        }
        int mx = mouseX - leftPos;
        int my = mouseY - topPos;
        if (hoveredSlot != null && !hoveredSlot.hasItem() && hoveredSlot.index >= menu.pouchSlotCount() + menu.spareCount()) {
            return;
        }
        if (hoveredSlot != null && !hoveredSlot.hasItem() && hoveredSlot.index >= menu.pouchSlotCount()) {
            g.renderTooltip(font, Component.translatable("skyabyss_pouch.screen.spare_empty"), mouseX, mouseY);
            return;
        }
        if (hoveredSlot != null && !hoveredSlot.hasItem() && hoveredSlot.index < menu.pouchSlotCount()) {
            PouchEntries.Entry e = menu.entryAt(hoveredSlot.index);
            Component name = seen(e) ? e.item().getDescription() : Component.translatable("skyabyss_pouch.screen.unknown");
            g.renderTooltip(font, name, mouseX, mouseY);
        }
    }

    // ---------------------------------------------------------------- ページの栞 (左の欄の上。絵と名前の行)
    private static net.minecraft.world.item.Item bookmarkIcon(PouchConfig.Page p) {
        return switch (p) {
            case KEEP -> jp.revati.skyabyss.registry.ModItems.SKY_KEY_FRAGMENT.get();
            case TITAN -> jp.revati.skyabyss.registry.ModItems.STONE_WHALE_SHARD.get();
            case LAND -> jp.revati.skyabyss.guide.GuideSetup.BONE_CHIP.get();
            case PARTS -> jp.revati.skyabyss.registry.ModItems.ASPECT_CORE.get();
        };
    }

    private static Golden.Box bookmark(PouchConfig.Page p) {
        return new Golden.Box(LEFT.x() + 4, LEFT.y() + 6 + p.ordinal() * (BOOK_H + 1), LEFT.w() - 8, BOOK_H);
    }

    private PouchConfig.Page bookmarkAt(int mouseX, int mouseY) {
        for (PouchConfig.Page p : PouchConfig.Page.values()) {
            if (bookmark(p).contains(mouseX - leftPos, mouseY - topPos)) {
                return p;
            }
        }
        return null;
    }

    // そのページに、まだ見ていない新しい品があるか (栞の点)
    private boolean pageFresh(PouchConfig.Page p) {
        PouchData d = Pouch.data(minecraft.player);
        for (PouchLayout.Spot spot : menu.layout().spots()) {
            if (spot.page() == p && d.isFresh(spot.entry().id()) && d.count(spot.entry().id()) > 0) {
                return true;
            }
        }
        return false;
    }

    private void renderBookmarks(GuiGraphics g, int x, int y, int mouseX, int mouseY) {
        for (PouchConfig.Page p : PouchConfig.Page.values()) {
            boolean on = p == menu.page();
            Golden.Box b = bookmark(p);
            Golden.Box at = new Golden.Box(x + b.x(), y + b.y(), b.w(), b.h());
            if (on || at.contains(mouseX, mouseY)) {
                skin.card(g, at.x(), at.y(), at.w(), at.h(), on, !on, 71 + p.ordinal());
            }
            g.renderItem(new ItemStack(bookmarkIcon(p)), at.x() + 5, at.y() + 2);
            g.drawString(font, Component.translatable("skyabyss_pouch.page." + p.id), at.x() + 26, Golden.textY(at.y(), at.h()), on ? acc() : soft(), false);
            if (pageFresh(p)) {
                g.fill(at.right() - 6, at.y() + 9, at.right() - 3, at.y() + 12, ok());
            }
        }
    }

    // ---------------------------------------------------------------- 押す
    @Override
    public boolean mouseClicked(double mouseX, double mouseY, int button) {
        int mx = (int) mouseX - leftPos;
        int my = (int) mouseY - topPos;
        PouchConfig.Page tab = bookmarkAt((int) mouseX, (int) mouseY);
        if (button == 0 && tab != null) {
            if (tab != menu.page()) {
                menu.setPage(tab);
                minecraft.gameMode.handleInventoryButtonClick(menu.containerId, tab.ordinal());
                minecraft.player.playSound(jp.revati.skyabyss.registry.SeSounds.BOOK_PAGE_TURN.get(), 0.6f, 1.1f);
            }
            return true;
        }
        if (button == 1 && hoveredSlot != null && hoveredSlot.index >= 0 && hoveredSlot.index < menu.pouchSlotCount()) {
            // 使える道具の枠を右クリック: 一枚札に置く／はずす
            PouchEntries.Entry e = menu.entryAt(hoveredSlot.index);
            if (e != null && e.item() instanceof PouchUsable && Pouch.data(minecraft.player).count(e.id()) > 0) {
                boolean on = QuickCard.togglePin(e.id());
                minecraft.player.playSound(jp.revati.skyabyss.registry.SeSounds.UI_BUTTON_CLICK.value(), 0.5f, on ? 1.2f : 0.9f);
                return true;
            }
        }
        return super.mouseClicked(mouseX, mouseY, button);
    }

    @Override
    public boolean keyPressed(int keyCode, int scanCode, int modifiers) {
        if (PouchClient.OPEN_KEY.matches(keyCode, scanCode)) {
            onClose();
            return true;
        }
        return super.keyPressed(keyCode, scanCode, modifiers);
    }

    @Override
    public int[] textBounds() {
        return new int[] {leftPos, topPos, imageWidth, GearPanel.CORE_Y + CORE_H};
    }
}
