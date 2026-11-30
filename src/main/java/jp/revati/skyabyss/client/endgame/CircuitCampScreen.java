package jp.revati.skyabyss.client.endgame;

import java.util.ArrayList;
import java.util.List;

import jp.revati.skyabyss.client.ui.Golden;
import jp.revati.skyabyss.client.ui.PickStage;
import jp.revati.skyabyss.client.ui.UiFit;
import jp.revati.skyabyss.endgame.CircuitCamps;
import jp.revati.skyabyss.item.ModGear;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.network.PacketDistributor;

// 巡り路の野営地の画面 (endgame/CircuitCamps。報いの箱を押すと開く)。
// 組み方は選ぶ画面の PA「人物と札の列」(client/ui/PickStage。docs/review/ui_pick/PICK.md): 世界の上に縁取りの字と皮の札:
//   左上に題と野営地の名。左に階級ごとの段 (階級の名と出やすさは階級の色、品は皮の升。指すと縁が差し色で品の説明)。
//   右の列に入れ替えまでの時間・引き方・決まり・今日の残り、右下に決めの釦を一つ「歩き出す」(歩いているあいだは「やめる」)。左下に神器の出やすさ
public class CircuitCampScreen extends Screen implements jp.revati.skyabyss.client.ui.TextBounded {
    // 段 (階級 4 + 薬・糧・鐘銭)
    private static final int ROW_X = 16;
    private static final int LABEL_W = 70;
    private static final int TILE = 26;
    private static final int TILE_STEP = 32;
    private static final int ROW_Y = 40;
    private static final int ROW_STEP = 32;
    private static final int BTN_W = 96;

    private final UiFit fit = new UiFit();
    private final CircuitCamps.View view;
    private ItemStack hovered = ItemStack.EMPTY;

    public CircuitCampScreen(CircuitCamps.View view) {
        super(Component.translatable("gui.skyabyss.camp.title"));
        this.view = view;
    }

    public static void receive(CircuitCamps.View v) {
        Minecraft.getInstance().setScreen(new CircuitCampScreen(v));
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }

    static int tierRgb(ItemStack s) {
        return s.getItem() instanceof ModGear g ? g.tier().rgb() : 0x9A929C;
    }

    static Component time(int seconds) {
        int h = seconds / 3600;
        return h >= 24 ? Component.translatable("gui.skyabyss.camp.time", h / 24, h % 24) : Component.translatable("gui.skyabyss.camp.time_h", h, seconds / 60 % 60);
    }

    @Override
    protected void init() {
        fit.fit(width, height, PickStage.W, PickStage.H, 3f);
        addRenderableWidget(new PickStage.Btn(PickStage.RIGHT_X + PickStage.RIGHT_W - BTN_W, PickStage.FOOT_Y - 2, BTN_W, 18,
                Component.translatable(view.running() ? "gui.skyabyss.camp.stop" : "gui.skyabyss.camp.start"), b -> {
            PacketDistributor.sendToServer(view.running() ? new CircuitCamps.Stop() : new CircuitCamps.Start(view.camp()));
            onClose();
        }));
    }

    @Override
    public boolean mouseClicked(double screenX, double screenY, int button) {
        return super.mouseClicked(fit.x(screenX), fit.y(screenY), button);
    }

    @Override
    public void renderBackground(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        PickStage.dim(g, width, height);
    }

    // 段ごとの品 (階級 0..3、4 = 薬・糧・鐘銭)
    private List<List<ItemStack>> rows() {
        List<List<ItemStack>> out = new ArrayList<>();
        for (int t = 0; t <= CircuitCamps.TIERS.length; t++) {
            out.add(new ArrayList<>());
        }
        for (ItemStack st : view.pool()) {
            int t = CircuitCamps.TIERS.length;
            if (st.getItem() instanceof ModGear gear) {
                for (int k = 0; k < CircuitCamps.TIERS.length; k++) {
                    if (CircuitCamps.TIERS[k] == gear.tier()) {
                        t = k;
                    }
                }
            }
            out.get(t).add(st);
        }
        return out;
    }

    @Override
    public void render(GuiGraphics g, int screenX, int screenY, float partialTick) {
        fit.fit(width, height, PickStage.W, PickStage.H, 3f);
        renderBackground(g, screenX, screenY, partialTick);
        int mx = (int) Math.floor(fit.x(screenX));
        int my = (int) Math.floor(fit.y(screenY));
        fit.begin(g);
        PickStage.backdrop(g, fit, width, height);
        PickStage.title(g, font, title, Component.translatable("label.skyabyss.facility.circuit_camp_" + view.camp() + ".sub"));
        // 階級ごとの段
        int total = CircuitCamps.SUPPLY_WEIGHT;
        for (int w : CircuitCamps.WEIGHTS) {
            total += w;
        }
        hovered = ItemStack.EMPTY;
        List<List<ItemStack>> rows = rows();
        for (int t = 0; t < rows.size(); t++) {
            int y = (ROW_Y + 4) + t * ROW_STEP;
            boolean supply = t == CircuitCamps.TIERS.length;
            int weight = supply ? CircuitCamps.SUPPLY_WEIGHT : CircuitCamps.WEIGHTS[t];
            double pct = weight * 100.0 / total;
            Component name = supply ? Component.translatable("gui.skyabyss.camp.supply")
                    : Component.literal(Component.translatable("gear.skyabyss.tier." + CircuitCamps.TIERS[t].key).getString());
            int rgb = supply ? Golden.TEXT : CircuitCamps.TIERS[t].rgb();
            PickStage.say(g, font, Component.literal(PickStage.cut(font, name.getString(), LABEL_W - 4)), ROW_X, y + 4, rgb);
            PickStage.say(g, font, Component.literal(String.format(java.util.Locale.ROOT, pct < 1 ? "%.1f%%" : "%.0f%%", pct)), ROW_X, y + 15, PickStage.GREY);
            List<ItemStack> items = rows.get(t);
            for (int i = 0; i < items.size(); i++) {
                int x = ROW_X + LABEL_W + i * TILE_STEP;
                boolean on = mx >= x && mx < x + TILE && my >= y && my < y + TILE;
                PickStage.skin().card(g, x, y, TILE, TILE, on, false, t * 7 + i);
                g.pose().pushPose();
                g.pose().translate(x + 1, y + 1, 0);
                g.pose().scale(1.5f, 1.5f, 1f);
                g.renderItem(items.get(i), 0, 0);
                g.pose().popPose();
                if (on) {
                    hovered = items.get(i);
                }
            }
        }
        // 右の列: 入れ替えまでの時間・引き方・決まり・今日の残り
        int rx = PickStage.RIGHT_X;
        int rw = PickStage.RIGHT_W;
        int ry = PickStage.colY(40);
        ry = PickStage.para(g, font, Component.translatable("gui.skyabyss.camp.pool", time(view.secondsToRotate())), rx, ry, rw, 3, PickStage.WHITE) + Golden.S5;
        ry = PickStage.para(g, font, Component.translatable("gui.skyabyss.camp.how"), rx, ry, rw, 4, PickStage.GREY) + Golden.S5;
        PickStage.para(g, font, Component.translatable("gui.skyabyss.camp.rules"), rx, ry, rw, Math.max(1, (176 - ry) / 11), PickStage.GREY);
        PickStage.say(g, font, Component.literal(PickStage.cut(font, Component.translatable("gui.skyabyss.camp.left", view.runsLeft()).getString(), rw)), rx, 186,
                view.runsLeft() > 0 ? PickStage.skin().acc : PickStage.GREY);
        PickStage.hint(g, font, Component.translatable("gui.skyabyss.camp.chance"));
        for (net.minecraft.client.gui.components.Renderable r : renderables) {
            r.render(g, mx, my, partialTick);
        }
        fit.end(g);
        if (!hovered.isEmpty()) {
            g.renderTooltip(font, hovered, screenX, screenY);
        }
    }

    @Override
    public int[] textBounds() {
        fit.fit(width, height, PickStage.W, PickStage.H, 3f);
        return fit.screenRect(0, 0, PickStage.W, PickStage.H);
    }
}
