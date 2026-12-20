package jp.revati.skyabyss.client.dungeon;

import jp.revati.skyabyss.client.ui.PickStage;
import java.util.List;

import jp.revati.skyabyss.client.ui.Golden;
import jp.revati.skyabyss.client.ui.UiFit;
import jp.revati.skyabyss.dungeon.DeepChoice;
import jp.revati.skyabyss.rpg.client.skill.TextWrap;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.FormattedCharSequence;
import net.neoforged.neoforge.network.PacketDistributor;

// 層の門で「ふつうに入る / 深く潜る」を選ぶ画面 (dungeon/DeepChoice)。左右二枚の札: ふつう (石の色) と深く潜る (淵の紫、何が変わるかを三行)。
// 札を押すと入る。Esc で閉じれば入らない。組み方は選ぶ画面の PA (client/ui/PickStage): 世界の上に札を立て、右に層の気配 (縁取りの字)
public class DeepChoiceScreen extends Screen {
    // 組み方は選ぶ類の「三枚を扇に」(client/ui/PickStage。docs/design/56 の 2.1): 二枚の札 (ふつう・深く潜る) を扇に、乗せた札は桃色で持ち上がる。
    // 深く潜る札には大きな桃色の菱を留める。右の黒い紙の上に、層の気配と仲間への手引き
    private final DeepChoice.Open data;
    private final UiFit fit = new UiFit();

    public DeepChoiceScreen(DeepChoice.Open data) {
        super(Component.translatable("gui.skyabyss.dungeon.deep.title", Component.translatable("dungeon.skyabyss." + data.dungeon())));
        this.data = data;
    }

    public static void open(DeepChoice.Open data) {
        Minecraft.getInstance().setScreen(new DeepChoiceScreen(data));
    }

    @Override
    protected void init() {
        fit.fit(width, height, PickStage.W, PickStage.H, 3f);
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }

    @Override
    public void renderBackground(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        PickStage.dim(g, width, height);
    }

    @Override
    public void render(GuiGraphics g, int sx, int sy, float partialTick) {
        fit.fit(width, height, PickStage.W, PickStage.H, 3f);
        renderBackground(g, sx, sy, partialTick);
        int mx = (int) Math.floor(fit.x(sx));
        int my = (int) Math.floor(fit.y(sy));
        fit.begin(g);
        PickStage.backdrop(g, fit, width, height);
        PickStage.title(g, font, title, null);
        int hot = PickStage.at(mx, my, 2);
        for (int i = 0; i < 2; i++) {
            boolean deep = i == 1;
            boolean lift = i == hot;
            PickStage.card(g, i, 2, lift, lift);
            int[] c = PickStage.center(i, 2, lift);
            if (deep) {
                // 深い層の札の印 (右上の差し色の菱)
                int px = c[0] + PickStage.CARD_W / 2 - 12, py = c[1] - PickStage.cardH() / 2 + 7;
                g.fill(px + 2, py, px + 3, py + 5, PickStage.acc());
                g.fill(px, py + 2, px + 5, py + 3, PickStage.acc());
                g.fill(px + 1, py + 1, px + 4, py + 4, PickStage.acc());
            }
            int[] in = PickStage.inner(i, 2, lift);
            int x = in[0];
            int y = in[1];
            int w = in[2];
            int head = lift ? PickStage.acc() : PickStage.ink();
            int soft = PickStage.ink();
            g.drawString(font, Component.literal(Component.translatable(deep ? "gui.skyabyss.dungeon.deep.dive" : "gui.skyabyss.dungeon.deep.normal").getString()), x, y + 2, head, false);
            g.fill(x, y + 14, x + w, y + 15, PickStage.soft());
            y += Golden.ROW + Golden.S5;
            List<String> keys = deep ? List.of("gui.skyabyss.dungeon.deep.dive_desc1", "gui.skyabyss.dungeon.deep.dive_desc2", "gui.skyabyss.dungeon.deep.dive_desc3")
                    : List.of("gui.skyabyss.dungeon.deep.normal_desc");
            for (String k : keys) {
                for (FormattedCharSequence line : TextWrap.split(font, Component.literal("・" + Component.translatable(k).getString()), w)) {
                    g.drawString(font, line, x, y, soft, false);
                    y += 11;
                }
                y += 3;
            }
        }
        // 右の列: 層の気配と、仲間への手引き
        int rx = PickStage.RIGHT_X;
        int ry = PickStage.colY(44);
        ry = PickStage.para(g, font, Component.translatable("gui.skyabyss.dungeon.deep.mood", Component.translatable(data.moodName())), rx, ry, PickStage.RIGHT_W, 6, PickStage.WHITE);
        ry += Golden.S8;
        PickStage.para(g, font, Component.translatable("gui.skyabyss.dungeon.deep.party"), rx, ry, PickStage.RIGHT_W, 8, PickStage.GREY);
        fit.end(g);
    }

    @Override
    public boolean mouseClicked(double sx, double sy, int button) {
        double mx = fit.x(sx);
        double my = fit.y(sy);
        int i = PickStage.at(mx, my, 2);
        if (button == 0 && i >= 0) {
            boolean deep = i == 1;
            PacketDistributor.sendToServer(new DeepChoice.Choose(data.dungeon(), deep));
            Minecraft.getInstance().getSoundManager().play(SimpleSoundInstance.forUI(jp.revati.skyabyss.registry.SeSounds.UI_BUTTON_CLICK.value(), deep ? 0.7f : 1.0f, 0.5f));
            onClose();
            return true;
        }
        return super.mouseClicked(sx, sy, button);
    }
}
