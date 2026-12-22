package jp.revati.skyabyss.client.npc;

import java.util.ArrayList;
import java.util.List;

import org.lwjgl.glfw.GLFW;

import jp.revati.skyabyss.SkyAbyss;
import jp.revati.skyabyss.client.ui.PlaceSkin;
import jp.revati.skyabyss.client.ui.UiFit;
import jp.revati.skyabyss.lore.LoreWrap;
import jp.revati.skyabyss.npc.Affinity;
import jp.revati.skyabyss.npc.DialogueService;
import jp.revati.skyabyss.npc.NpcBonds;
import jp.revati.skyabyss.npc.NpcNetwork;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.neoforged.neoforge.network.PacketDistributor;

// 会話の画面。組み方は店と同じ O3「吹き出しと品の札」(docs/review/ui_o3/O3.md の 1 章): 世界を隠さず、話し相手は 3D で見えたまま
// (手・照準・照準の先の縁取りは ShopScreen.onHand / onHighlight で消す)。
//   左下の吹き出し (店と同じ場所・同じ部品 PlaceSkin.bubble): 上の縁に名前の札、上へ向く尾。本文は 1 頁 3 行まで (2 行なら店と同じ高さ)。
//   長い本文は頁に分け、右下の ▼ で送る。本文は一字ずつ現れ、日本語の禁則を守って折り返す (伝承の書と同じ LoreWrap)。
//   肖像 (128x128 のドット絵) は吹き出しの左上に札として乗せる (画面の画素の整数倍)。名前の札はその右、親しさの印は名前の札の右に縁取りの字で。
//   選択肢は吹き出しの右に縁取りの字で (下の端を吹き出しにそろえ、多いときは上へ伸びる)。選んだ行は左の印と差し色。
// 皮 (色・面の材料・縁の飾り) は話し相手の立つ場所で替わる (サーバーが facility/ShopPlace で決めて Show に添える)。
// 操作: クリック / 数字キー / ↑↓ と Enter・Space。本文の途中でクリックすると頁の全文を出す。Esc で立ち去る。ゲームは止めない
public class DialogueScreen extends Screen {
    // 舞台 (論理の大きさ。店と同じ)
    static final int W = 400, H = 225;
    // 吹き出し (下の端は店と同じ 214。行が増えると上へ伸びる)
    static final int BUBBLE_X = 22, BUBBLE_BOTTOM = 214, BUBBLE_W = 258;
    static final int LINE_H = 14, PAGE_LINES = 3;
    // 選択肢 (吹き出しの右。字の幅は舞台の右の端まで)
    static final int CHOICE_X = 292, CHOICE_W = 104, CHOICE_LINE = 11, CHOICE_GAP = 4;
    // 肖像の札の目安の大きさ (論理)
    static final int FACE_TARGET = 50;
    private static final int PORTRAIT_PX = 128;
    // 1 tick に出す字の数 (2 = 毎秒 40 字)
    private static final float CHARS_PER_TICK = 2.0f;
    private static final int WHITE = 0xF4F0E6, GREY = 0x9A968C, RED = 0xD03A4A;

    private final UiFit fit = new UiFit();
    private NpcNetwork.Show show;
    private PlaceSkin skin;
    private final List<String> lines = new ArrayList<>();
    private final List<List<String>> optionLines = new ArrayList<>();
    private int pageIndex;
    private float revealed;
    private int selected;
    private boolean closedByServer;
    private boolean closeSent;
    // 選択を送ってから次の節が届くまで、二度押しを受けない
    private boolean waiting;

    public DialogueScreen(NpcNetwork.Show show) {
        super(Component.translatable("gui.skyabyss.npc.dialogue"));
        this.show = show;
        this.skin = PlaceSkin.of(show.place());
    }

    int npcId() {
        return show.npcId();
    }

    void setNode(NpcNetwork.Show next) {
        this.show = next;
        this.skin = PlaceSkin.of(next.place());
        this.waiting = false;
        this.revealed = 0;
        this.pageIndex = 0;
        this.selected = 0;
        layout();
    }

    void closeFromServer() {
        closedByServer = true;
        onClose();
    }

    @Override
    protected void init() {
        fit.fit(width, height, W, H, 3f);
        layout();
    }

    private int textW() {
        return BUBBLE_W - 28;
    }

    private void layout() {
        Font font = Minecraft.getInstance().font;
        lines.clear();
        lines.addAll(wrapBalanced(Component.translatable(show.textKey()).getString(), textW(), font));
        optionLines.clear();
        for (NpcNetwork.OptionView o : options()) {
            optionLines.add(wrapBalanced(Component.translatable(o.textKey()).getString(), CHOICE_W - 14, font));
        }
        pageIndex = Mth.clamp(pageIndex, 0, pages() - 1);
        selected = Mth.clamp(selected, 0, Math.max(0, optionLines.size() - 1));
    }

    // 段落ごとに折り返す。最後の行が「れど。」のように短く残る (幅の 1/4 未満) ときは、行の数を変えずに
    // 幅を少しずつ狭めて、前の行から字を送る (ゲーム画面で「勧めないけ／れど。」と切れていたため)
    static List<String> wrapBalanced(String text, int width, Font font) {
        List<String> out = new ArrayList<>();
        for (String para : text.split("\n", -1)) {
            List<String> best = LoreWrap.wrap(para, width, font::width);
            int n = best.size();
            for (int w = width - 4; n >= 2 && font.width(best.get(n - 1)) < width / 4 && w > width * 2 / 3; w -= 4) {
                List<String> narrower = LoreWrap.wrap(para, w, font::width);
                if (narrower.size() != n) {
                    break;
                }
                best = narrower;
            }
            out.addAll(best);
        }
        return out;
    }

    // ---------------------------------------------------------------- 頁
    private int pages() {
        return Math.max(1, (lines.size() + PAGE_LINES - 1) / PAGE_LINES);
    }

    private List<String> page() {
        int from = pageIndex * PAGE_LINES;
        return lines.subList(Math.min(from, lines.size()), Math.min(lines.size(), from + PAGE_LINES));
    }

    private int pageChars() {
        return page().stream().mapToInt(String::length).sum();
    }

    private boolean lastPage() {
        return pageIndex >= pages() - 1;
    }

    private boolean fullyShown() {
        return revealed >= pageChars();
    }

    // 選択肢を出してよいか (最後の頁を出しきった)
    private boolean optionsShown() {
        return lastPage() && fullyShown() && !continues();
    }

    // 選択肢のない「続き」の節
    private boolean continues() {
        return show.hasNext() && show.options().isEmpty();
    }

    // 画面に出す選択肢。選択肢も続きもない節には「立ち去る」を一つ置く
    private List<NpcNetwork.OptionView> options() {
        if (show.options().isEmpty() && !show.hasNext()) {
            return List.of(new NpcNetwork.OptionView(DialogueService.LEAVE, "gui.skyabyss.npc.leave", "leave"));
        }
        return show.options();
    }

    // 吹き出しの高さ (2 行までは店と同じ 54、3 行の頁がある節は 68)
    private int bubbleH() {
        int n = Math.min(PAGE_LINES, Math.max(2, lines.size()));
        return 54 + (n - 2) * LINE_H;
    }

    private int bubbleY() {
        return BUBBLE_BOTTOM - bubbleH();
    }

    @Override
    public void tick() {
        if (!fullyShown()) {
            int before = (int) revealed;
            revealed = Math.min(pageChars(), revealed + CHARS_PER_TICK);
            // 声の代わりに、6 字ごとにごく小さく紙の音
            if ((int) revealed / 6 != before / 6 && minecraft != null) {
                minecraft.getSoundManager().play(SimpleSoundInstance.forUI(jp.revati.skyabyss.registry.SeSounds.BOOK_PAGE_TURN.get(), 1.9f, 0.05f));
            }
        }
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }

    // 世界をそのまま見せる (ぼかしも暗くもしない)
    @Override
    public void renderBackground(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
    }

    // 話し相手の名前 (実体が見えていればその名。店と同じ字になる)
    private Component speakerName() {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level != null) {
            Entity e = mc.level.getEntity(show.npcId());
            if (e != null) {
                return Component.literal(e.getDisplayName().getString());
            }
        }
        return Component.literal(Component.translatable("entity." + show.role().replace(':', '.')).getString());
    }

    // ---------------------------------------------------------------- 選択肢の置き場
    private int optionH(int i) {
        return optionLines.get(i).size() * CHOICE_LINE + CHOICE_GAP;
    }

    // 選択肢 i の上の y (下の端を吹き出しにそろえ、上へ積む)
    private int optionY(int i) {
        int y = BUBBLE_BOTTOM - 4;
        for (int k = optionLines.size() - 1; k >= i; k--) {
            y -= optionH(k);
        }
        return y;
    }

    private int optionAt(double mx, double my) {
        if (!optionsShown()) {
            return -1;
        }
        for (int i = 0; i < optionLines.size(); i++) {
            int y = optionY(i);
            if (mx >= CHOICE_X - 10 && mx < W && my >= y - 2 && my < y + optionH(i) - 1) {
                return i;
            }
        }
        return -1;
    }

    // ---------------------------------------------------------------- 描く
    @Override
    public void render(GuiGraphics g, int screenX, int screenY, float partialTick) {
        fit.fit(width, height, W, H, 3f);
        int mouseX = (int) Math.floor(fit.x(screenX));
        int mouseY = (int) Math.floor(fit.y(screenY));
        Font font = Minecraft.getInstance().font;
        fit.begin(g);
        int by = bubbleY();
        int bh = bubbleH();
        // 肖像の札 (吹き出しの左上に乗せる。画面の画素の整数倍)
        float unit = fit.pixelUnit();
        int facePx = Math.max(1, Math.round(FACE_TARGET * unit / PORTRAIT_PX));
        float faceSize = PORTRAIT_PX * facePx / unit;
        int fs = (int) Math.ceil(faceSize);
        int fx = BUBBLE_X + 6;
        int fy = by - fs - 4;
        skin.card(g, fx - 3, fy - 3, fs + 6, fs + 6, false, false, 7);
        g.fill(fx - 1, fy - 1, fx + fs + 1, fy + fs + 1, 0xFF0C0A08);
        g.pose().pushPose();
        g.pose().translate(fx, fy, 0);
        float k = facePx / unit;
        g.pose().scale(k, k, 1);
        g.blit(faceTexture(), 0, 0, 0, 0, PORTRAIT_PX, PORTRAIT_PX, PORTRAIT_PX, PORTRAIT_PX);
        g.pose().popPose();
        // 吹き出し (名前の札は肖像の右)
        int tagRight = skin.bubble(g, font, BUBBLE_X, by, BUBBLE_W, bh, fs + 14, speakerName());
        // 親しさ (名前の札の右に、段階の名と菱形を縁取りの字で)
        int affinity = Minecraft.getInstance().player == null ? 0 : NpcBonds.of(Minecraft.getInstance().player).affinity(show.role());
        int tier = Affinity.tier(affinity);
        StringBuilder marks = new StringBuilder();
        if (tier == 0) {
            marks.append("◇");
        } else {
            for (int i = 1; i <= 4; i++) {
                marks.append(i <= tier ? "◆" : "◇");
            }
        }
        Component tierName = Component.translatable("gui.skyabyss.npc.tier." + tier);
        PlaceSkin.outlined(g, font, tierName, tagRight + 6, by - 4, WHITE);
        PlaceSkin.outlined(g, font, Component.literal(marks.toString()), tagRight + 10 + font.width(tierName), by - 4, tier == 0 ? RED : skin.choiceAcc);
        // 本文 (一字ずつ)
        int tx = BUBBLE_X + 14;
        int ty = by + 12;
        int left = (int) revealed;
        for (String line : page()) {
            if (left <= 0) {
                break;
            }
            String part = line.length() <= left ? line : line.substring(0, left);
            g.drawString(font, part, tx, ty, 0xFF000000 | skin.ink, false);
            left -= line.length();
            ty += LINE_H;
        }
        // 頁の数 (2 頁以上のとき、右下の送りの印の左に小さく) と送りの印 (次の頁・続きの節)
        int markX = BUBBLE_X + BUBBLE_W - 18;
        if (pages() > 1) {
            String pn = (pageIndex + 1) + "/" + pages();
            g.drawString(font, pn, markX - 4 - font.width(pn), BUBBLE_BOTTOM - 14, 0xFF000000 | skin.soft, false);
        }
        if (fullyShown() && (!lastPage() || continues())) {
            long t = Minecraft.getInstance().level == null ? 0 : Minecraft.getInstance().level.getGameTime();
            if ((t / 10) % 2 == 0) {
                g.drawString(font, "▼", markX, BUBBLE_BOTTOM - 14, 0xFF000000 | skin.acc, false);
            }
        }
        // 選択肢 (縁取りの字。番号はいつも出す。クエストは ◆、物を渡すものは ◇)
        if (optionsShown()) {
            List<NpcNetwork.OptionView> opts = options();
            int hover = optionAt(mouseX, mouseY);
            if (hover >= 0) {
                selected = hover;
            }
            if (!opts.isEmpty()) {
                skin.veil(g, CHOICE_X - 11, optionY(0) - 6, CHOICE_W + 21, BUBBLE_BOTTOM - optionY(0) + 6);
            }
            for (int i = 0; i < opts.size(); i++) {
                NpcNetwork.OptionView o = opts.get(i);
                boolean on = i == selected;
                int y = optionY(i);
                if (on) {
                    skin.choiceMark(g, CHOICE_X - 9, y + 1);
                }
                int c = on ? skin.choiceAcc : "leave".equals(o.kind()) ? GREY : WHITE;
                String mark = (i + 1) + switch (o.kind()) {
                    case "quest" -> "◆";
                    case "give" -> "◇";
                    default -> ".";
                };
                List<String> ol = optionLines.get(i);
                for (int l = 0; l < ol.size(); l++) {
                    if (l == 0) {
                        PlaceSkin.outlined(g, font, Component.literal(mark), CHOICE_X, y, c);
                    }
                    PlaceSkin.outlined(g, font, Component.literal(ol.get(l)), CHOICE_X + 14, y + l * CHOICE_LINE, c);
                }
            }
        }
        fit.end(g);
    }

    private ResourceLocation faceTexture() {
        return faceOf(show.role(), show.face());
    }

    // 役の肖像 (face = neutral・smile など)。頼みの帳の一覧も使う
    public static ResourceLocation faceOf(String role, String face) {
        String path = role.substring(role.indexOf(':') + 1);
        // 土地の町の人 (はじまりの島の渡し守も) は自分の肖像。なければ体の肖像 (町の案内人 = town_guide)、それもなければ都の町の人の肖像を借りる (town/RegionFolk)
        if (path.startsWith("guest_") && !hasFace(path, face)) {
            String id = path.substring(6);
            String body = "guest_" + jp.revati.skyabyss.town.RegionFolk.body(id);
            path = hasFace(body, face) ? body : "guest_" + jp.revati.skyabyss.town.RegionFolk.lookOf(id);
        }
        return face(path, face);
    }

    private static ResourceLocation face(String path, String face) {
        return ResourceLocation.fromNamespaceAndPath(SkyAbyss.MODID, "textures/gui/npc/face/" + path + "_" + face + ".png");
    }

    public static boolean hasFace(String path, String face) {
        return Minecraft.getInstance().getResourceManager().getResource(face(path, face)).isPresent();
    }

    // ---------------------------------------------------------------- 押す
    // 先へ進める: 頁の途中なら全文、頁が残れば次の頁、続きの節なら続きを頼む。進めたら true
    private boolean advance() {
        if (!fullyShown()) {
            revealed = pageChars();
            return true;
        }
        if (!lastPage()) {
            pageIndex++;
            revealed = 0;
            Minecraft.getInstance().getSoundManager().play(SimpleSoundInstance.forUI(jp.revati.skyabyss.registry.SeSounds.BOOK_PAGE_TURN.get(), 1.2f, 0.3f));
            return true;
        }
        if (continues()) {
            send(DialogueService.CONTINUE);
            return true;
        }
        return false;
    }

    @Override
    public boolean mouseClicked(double sx, double sy, int button) {
        if (button != 0) {
            return super.mouseClicked(sx, sy, button);
        }
        double mx = fit.x(sx);
        double my = fit.y(sy);
        int i = optionAt(mx, my);
        if (i >= 0) {
            pick(i);
            return true;
        }
        if (advance()) {
            return true;
        }
        return super.mouseClicked(sx, sy, button);
    }

    @Override
    public boolean keyPressed(int key, int scan, int mods) {
        if (key == GLFW.GLFW_KEY_ESCAPE) {
            onClose();
            return true;
        }
        boolean confirm = key == GLFW.GLFW_KEY_ENTER || key == GLFW.GLFW_KEY_SPACE || key == GLFW.GLFW_KEY_KP_ENTER;
        if (!optionsShown()) {
            if (confirm) {
                advance();
            }
            return true;
        }
        int n = optionLines.size();
        if (key == GLFW.GLFW_KEY_UP || key == GLFW.GLFW_KEY_W) {
            selected = (selected + n - 1) % Math.max(1, n);
            return true;
        }
        if (key == GLFW.GLFW_KEY_DOWN || key == GLFW.GLFW_KEY_S) {
            selected = (selected + 1) % Math.max(1, n);
            return true;
        }
        if (confirm) {
            pick(selected);
            return true;
        }
        if (key >= GLFW.GLFW_KEY_1 && key <= GLFW.GLFW_KEY_9 && key - GLFW.GLFW_KEY_1 < n) {
            pick(key - GLFW.GLFW_KEY_1);
            return true;
        }
        return super.keyPressed(key, scan, mods);
    }

    private void pick(int i) {
        List<NpcNetwork.OptionView> opts = options();
        if (i < 0 || i >= opts.size()) {
            return;
        }
        int index = opts.get(i).index();
        if (index == DialogueService.LEAVE) {
            send(DialogueService.LEAVE);
            onClose();
            return;
        }
        send(index);
    }

    private void send(int index) {
        if (waiting) {
            return;
        }
        waiting = true;
        if (minecraft != null) {
            minecraft.getSoundManager().play(SimpleSoundInstance.forUI(jp.revati.skyabyss.registry.SeSounds.UI_BUTTON_CLICK.value(), 1.4f, 0.25f));
        }
        PacketDistributor.sendToServer(new NpcNetwork.Choose(show.node(), index));
    }

    @Override
    public void onClose() {
        sendClosed();
        super.onClose();
    }

    // 別の画面 (場面・書・店など) に差し替えられたときも、サーバーの会話を閉じる (onClose は差し替えでは呼ばれない)
    @Override
    public void removed() {
        sendClosed();
        super.removed();
    }

    private void sendClosed() {
        if (!closedByServer && !closeSent) {
            closeSent = true;
            PacketDistributor.sendToServer(new NpcNetwork.Closed());
        }
    }

    // 撮影用: 皮を替えて見る / 頁の全文を出す
    public void showSkin(String key) {
        skin = PlaceSkin.of(key);
    }

    public void revealAll() {
        revealed = pageChars();
    }
}
