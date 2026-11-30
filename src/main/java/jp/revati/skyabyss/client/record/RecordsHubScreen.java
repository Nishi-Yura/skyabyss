package jp.revati.skyabyss.client.record;

import jp.revati.skyabyss.client.ui.LedgerStage;
import java.util.ArrayList;
import java.util.List;

import jp.revati.skyabyss.SkyAbyss;
import jp.revati.skyabyss.client.ui.Golden;
import jp.revati.skyabyss.client.ui.ScrollPanel;
import jp.revati.skyabyss.client.ui.UiFit;
import jp.revati.skyabyss.record.RecordsHub;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.util.FormattedCharSequence;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.fml.event.lifecycle.FMLClientSetupEvent;
import net.neoforged.neoforge.network.PacketDistributor;
import jp.revati.skyabyss.client.ui.Paper;

// 記録 (record/RecordsHub。2026-11-05 の ct_records = one)。見出しの下につまみ 7 (踏破・塔・深み・釣り・早駆け・転生・空見)、
// その下の欄に頁の行 (サーバーが作った文。見出しは金)。行は欄の幅で折り返し、目盛りつきで送る。つまみを押すとその頁をサーバーへ頼む
public class RecordsHubScreen extends Screen implements jp.revati.skyabyss.client.ui.TextBounded {
    // 組み方は帳の類の「黒に書いて、目録は帯に」(client/ui/LedgerStage。docs/design/56 の 2.1): 頁の行は左の黒い紙にじかに、
    // つまみは右の生成りの帯の目録 (選んだ頁は桃色の付箋)。転生の頁の「順位表に載せる」は下の山の上
    static final Golden.Box LIST = new Golden.Box(LedgerStage.PAGE_X - Golden.S8, LedgerStage.BODY_Y, LedgerStage.PAGE_W + Golden.S8, LedgerStage.BODY_H);
    static final int TAB_ROW = 16;
    static final int LINE_H = Golden.ROW;

    private final UiFit fit = new UiFit();
    private final ScrollPanel panel = new ScrollPanel(LINE_H * 3);
    private int tab;
    private List<Component> lines = List.of();
    private final List<FormattedCharSequence> wrapped = new ArrayList<>();
    private final List<GoldTab> tabButtons = new ArrayList<>();
    // 転生の順位表に載せない (「転生」の頁だけ釦を出す)
    private boolean hidden;
    private Button hideButton;

    public RecordsHubScreen(int tab, boolean hidden, List<Component> lines) {
        super(Component.translatable("gui.skyabyss.records_hub.title"));
        this.tab = tab;
        this.hidden = hidden;
        this.lines = lines;
    }

    // 届いた頁: 開いていれば中身を替え、閉じていれば開く
    public static void receive(RecordsHub.View v) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.screen instanceof RecordsHubScreen s) {
            s.hidden = v.hidden();
            s.show(v.tab(), v.lines());
        } else {
            mc.setScreen(new RecordsHubScreen(v.tab(), v.hidden(), v.lines()));
        }
    }

    // 手元から頁を頼む (旅の記録の釦)
    public static void request(int tab) {
        PacketDistributor.sendToServer(new RecordsHub.Request(tab));
    }

    void show(int tab, List<Component> lines) {
        this.tab = tab;
        this.lines = lines;
        panel.setScroll(0);
        rewrap();
        for (int i = 0; i < tabButtons.size(); i++) {
            tabButtons.get(i).selected = i == tab;
        }
        if (hideButton != null) {
            hideButton.visible = tab == RecordsHub.REBIRTH;
            hideButton.setMessage(hideLabel());
        }
    }

    private Component hideLabel() {
        return Component.translatable("skyabyss_rebirth.gui.toggle.board", Component.translatable(hidden ? "options.off" : "options.on"));
    }

    private void layout() {
        fit.fit(width, height, LedgerStage.W, LedgerStage.H, 3f);
        panel.setViewport(LIST.x() + Golden.S5, LIST.y(), LIST.w() - Golden.S5, LIST.h());
    }

    private void rewrap() {
        wrapped.clear();
        int w = LIST.w() - Golden.S5 - Golden.S13;
        for (Component c : lines) {
            if (c.getString().isEmpty()) {
                wrapped.add(FormattedCharSequence.EMPTY);
            } else {
                wrapped.addAll(font.split(c, w));
            }
        }
        panel.setContentHeight(wrapped.size() * LINE_H);
    }

    @Override
    protected void init() {
        layout();
        tabButtons.clear();
        int n = RecordsHub.TABS.length;
        for (int i = 0; i < n; i++) {
            GoldTab b = addRenderableWidget(new GoldTab(LedgerStage.INDEX_X - 4, LedgerStage.LIST_Y + i * TAB_ROW, LedgerStage.INDEX_W + 6, i));
            b.selected = i == tab;
            tabButtons.add(b);
        }
        // 転生の頁: 順位表に載せる・載せない (見出しの帯の左)
        hideButton = addRenderableWidget(Paper.skinTag(hideLabel(), x -> {
            hidden = !hidden;
            PacketDistributor.sendToServer(new jp.revati.skyabyss.rebirth.RebirthNet.HiddenPayload(hidden));
            x.setMessage(hideLabel());
        }).bounds(LedgerStage.PAGE_X + LedgerStage.PAGE_W - Golden.S89 - Golden.S55, LedgerStage.footBtn(LedgerStage.FOOT_Y), Golden.S89 + Golden.S55, Golden.BTN).build());
        hideButton.visible = tab == RecordsHub.REBIRTH;
        rewrap();
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }

    @Override
    public void renderBackground(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        jp.revati.skyabyss.client.ui.PickStage.dim(g, width, height);
    }

    @Override
    public void render(GuiGraphics g, int screenX, int screenY, float partialTick) {
        layout();
        renderBackground(g, screenX, screenY, partialTick);
        int mx = (int) Math.floor(fit.x(screenX));
        int my = (int) Math.floor(fit.y(screenY));
        fit.begin(g);
        LedgerStage.backdrop(g, fit, width, height, LedgerStage.HEAD_PAGE, tab == RecordsHub.REBIRTH);
        LedgerStage.indexHead(g, font, title);
        LedgerStage.pageTitle(g, font, Component.translatable("gui.skyabyss.records_hub.tab." + RecordsHub.TABS[tab]), null);
        panel.begin(g);
        for (int i = 0; i < wrapped.size(); i++) {
            int y = panel.top() + i * LINE_H;
            if (y + LINE_H < panel.y() || y > panel.y() + panel.height()) {
                continue;
            }
            g.drawString(font, wrapped.get(i), LIST.x() + Golden.S8, Golden.textY(y, LINE_H), Golden.TEXT, false);
        }
        panel.end(g);
        panel.drawBar(g, 0xFF1C1A26, 0x88C48A44);
        for (net.minecraft.client.gui.components.Renderable r : renderables) {
            r.render(g, mx, my, partialTick);
        }
        fit.end(g);
    }

    @Override
    public boolean mouseClicked(double sx, double sy, int button) {
        double mx = fit.x(sx);
        double my = fit.y(sy);
        return panel.mouseClicked(mx, my, button) || super.mouseClicked(mx, my, button);
    }

    @Override
    public boolean mouseDragged(double sx, double sy, int button, double sdx, double sdy) {
        return panel.mouseDragged(fit.x(sx), fit.y(sy), button, sdx / fit.scale(), sdy / fit.scale()) || super.mouseDragged(fit.x(sx), fit.y(sy), button, sdx, sdy);
    }

    @Override
    public boolean mouseReleased(double sx, double sy, int button) {
        return panel.mouseReleased(fit.x(sx), fit.y(sy), button) || super.mouseReleased(fit.x(sx), fit.y(sy), button);
    }

    @Override
    public boolean mouseScrolled(double sx, double sy, double dx, double dy) {
        return panel.mouseScrolled(fit.x(sx), fit.y(sy), dy) || super.mouseScrolled(sx, sy, dx, dy);
    }

    @Override
    public boolean keyPressed(int key, int scan, int mods) {
        if (key == org.lwjgl.glfw.GLFW.GLFW_KEY_PAGE_UP || key == org.lwjgl.glfw.GLFW.GLFW_KEY_PAGE_DOWN) {
            return panel.keyPressed(key) || super.keyPressed(key, scan, mods);
        }
        return super.keyPressed(key, scan, mods);
    }

    @Override
    public int[] textBounds() {
        layout();
        return fit.screenRect(0, 0, LedgerStage.W, LedgerStage.H);
    }

    // つまみ (金縁の板の絵柄。旅の記録のつまみと同じ Golden.tab)。選んでいる頁を押しても頼み直さない
    final class GoldTab extends net.minecraft.client.gui.components.AbstractButton {
        final int which;
        boolean selected;

        GoldTab(int x, int y, int w, int which) {
            super(x, y, w, TAB_ROW - 2, Component.translatable("gui.skyabyss.records_hub.tab." + RecordsHub.TABS[which]));
            this.which = which;
        }

        @Override
        public void onPress() {
            if (!selected) {
                request(which);
            }
        }

        @Override
        protected void renderWidget(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
            // 目録の一行 (選んでいる頁は桃色の付箋)
            if (selected) {
                LedgerStage.flag(g, getY(), getHeight());
            } else if (isHoveredOrFocused()) {
                LedgerStage.hover(g, getY(), getHeight());
            }
            jp.revati.skyabyss.client.ui.FitText.draw(g, font, getMessage(), getX() + Golden.S13, getY() + (getHeight() - 7) / 2, getWidth() - Golden.S13 - 2,
                    selected ? LedgerStage.ON_PINK : Paper.INK, false);
        }

        @Override
        protected void updateWidgetNarration(net.minecraft.client.gui.narration.NarrationElementOutput out) {
            defaultButtonNarrationText(out);
        }
    }

    // 撮影用: 見本の頁 (`open jp.revati.skyabyss.client.record.RecordsHubScreen$Sample`)
    public static final class Sample extends RecordsHubScreen {
        public Sample() {
            super(RecordsHub.FISHING, false, List.of(Component.literal("釣り大会（今週）").withStyle(s -> s.withColor(0xF2C47C)),
                    Component.literal("1. Alice　黄金のマス 52.3 cm"), Component.literal("2. Bob　岩魚 41.0 cm"), Component.empty(),
                    Component.literal("自分の一番: 岩魚 38.2 cm")));
        }
    }

    @EventBusSubscriber(modid = SkyAbyss.MODID, value = Dist.CLIENT)
    static final class Setup {
        @SubscribeEvent
        static void onClientSetup(FMLClientSetupEvent event) {
            RecordsHub.clientOpen = RecordsHubScreen::receive;
        }
    }
}
