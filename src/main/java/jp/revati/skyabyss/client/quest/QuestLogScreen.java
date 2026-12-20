package jp.revati.skyabyss.client.quest;

import java.util.ArrayList;
import java.util.List;

import org.jetbrains.annotations.Nullable;
import org.lwjgl.glfw.GLFW;

import jp.revati.skyabyss.SkyAbyss;
import jp.revati.skyabyss.client.ui.FitText;
import jp.revati.skyabyss.client.ui.PlaceSkin;
import jp.revati.skyabyss.client.ui.UiFit;
import jp.revati.skyabyss.lore.LoreWrap;
import jp.revati.skyabyss.quest.QuestDef;
import jp.revati.skyabyss.quest.QuestLog;
import jp.revati.skyabyss.quest.QuestNetwork;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.item.Item;
import net.neoforged.neoforge.network.PacketDistributor;

// 頼みの帳 (U)。組み方は QC「地図と頼み」(docs/review/ui_quest/QUEST.md の「決まり」。Horizon・サイバーパンクの頼みの帳):
//   左の札 = 頼んだ人の顔つきの一覧 (上の縁のつまみ: メイン / サブ / 済み / 日と週)。行は顔・題・次の一歩。
//   右上の札 = 行き先の地図 (旅の地図と同じ 4 ブロック = 1 点の絵。自分と行き先の印、そのあいだの点線)。つまみで「書き付け」(物語の文) に替えられる。
//   右下の札 = 題と依頼主・次の一歩 (やることを数つきで)・ここからの方角と距離・報酬、釦「地図を開く」「追跡する」。
// 皮 (色・面の材料・縁の飾り) は自分の立つ場所で替わる (client/ui/PlaceSkin.here。店と同じ決め方)。字は等倍。
// 「やること」を書く帳面で、「知ったこと」は伝承の書に分ける。日と週のつまみは、日・週で戻るものを一行ずつ (quest/Clocks。開いているあいだ 2 秒ごとにサーバーへ頼む)
public class QuestLogScreen extends Screen {
    // 「日と週」の行 (クエストの id とぶつからない印)
    static final String CLOCK = "#clock";
    // 舞台 (論理の大きさ。UiFit で画素ちょうどに広げる)
    static final int W = 400, H = 225;
    static final int LIST_X = 8, LIST_Y = 22, LIST_W = 152, LIST_H = 196;
    static final int ROW_X = LIST_X + 6, ROW_Y = LIST_Y + 8, ROW_H = 30, ROWS = 6;
    static final int MAP_X = 168, MAP_Y = 22, MAP_W = 224, MAP_H = 100;
    static final int INFO_X = 168, INFO_Y = 128, INFO_W = 224, INFO_H = 90;
    static final int BTN_H = 14;
    static final int RED = 0xD03A4A, DIM_OUT = 0x707070;

    private static final int MAIN = 0, SUB = 1, DONE = 2, CLOCKS = 3;
    private static final int TAB_MAP = 0, TAB_NOTE = 1;

    private final UiFit fit = new UiFit();
    private PlaceSkin skin = PlaceSkin.here();
    private int tab = MAIN;
    private int mapTab = TAB_MAP;
    private int scroll;
    private int noteScroll;
    @Nullable
    private String selected;
    // 今のつまみの行 (クエストの id。日と週は Clocks の id に CLOCK を付けたもの)。伏せた行は null
    private final List<String> rows = new ArrayList<>();
    private int hiddenAhead;

    public QuestLogScreen() {
        super(Component.translatable("gui.skyabyss.quest.log"));
    }

    @Override
    protected void init() {
        fit.fit(width, height, W, H, 3f);
        skin = PlaceSkin.here();
        if (selected == null) {
            QuestLog log = log();
            String first = log != null && !log.tracked().isEmpty() ? log.tracked() : null;
            if (first != null) {
                QuestDef d = QuestClient.quest(first);
                tab = d != null && !d.main() ? SUB : MAIN;
            }
            rebuild();
            if (rows.isEmpty()) {
                tab = SUB;
                rebuild();
            }
            if (rows.isEmpty()) {
                tab = CLOCKS;
                rebuild();
            }
            selected = first != null && rows.contains(first) ? first : rows.isEmpty() ? null : rows.get(0);
        } else {
            rebuild();
        }
        reveal();
    }

    @Nullable
    private QuestLog log() {
        return Minecraft.getInstance().player == null ? null : QuestLog.of(Minecraft.getInstance().player);
    }

    // ---------------------------------------------------------------- 行
    private void rebuild() {
        rows.clear();
        hiddenAhead = 0;
        QuestLog log = log();
        if (log == null) {
            return;
        }
        if (tab == CLOCKS) {
            for (jp.revati.skyabyss.quest.Clocks.Row r : jp.revati.skyabyss.quest.Clocks.CLIENT) {
                rows.add(CLOCK + r.id());
            }
            return;
        }
        List<QuestDef> list = new ArrayList<>();
        for (QuestDef def : QuestClient.all()) {
            QuestLog.Entry e = log.entry(def.id());
            if (e == null) {
                continue;
            }
            int t = e.done ? DONE : def.main() ? MAIN : SUB;
            if (t == tab) {
                list.add(def);
            }
        }
        // 章の順 (章のないものが先)。一覧の中の順 (order) は保つ
        list.sort(java.util.Comparator.comparingInt(d -> d.chapterOrNull() == null ? -1 : d.chapterOrNull().number()));
        for (QuestDef d : list) {
            rows.add(d.id());
        }
        // サブ: 一つ先の段階で開く頼みごとを、題を伏せて数だけ見せる (二つ先は出さない)
        if (tab == SUB) {
            int stage = jp.revati.skyabyss.party.client.PartyClient.state().stage();
            for (QuestDef def : QuestClient.all()) {
                if (!def.board() && !def.main() && def.minStage() == stage + 1 && log.entry(def.id()) == null) {
                    hiddenAhead++;
                }
            }
        }
    }

    private int rowCount() {
        return rows.size() + (hiddenAhead > 0 ? 1 : 0);
    }

    private void reveal() {
        int i = selected == null ? -1 : rows.indexOf(selected);
        if (i >= 0) {
            if (i < scroll) {
                scroll = i;
            } else if (i >= scroll + ROWS) {
                scroll = i - ROWS + 1;
            }
        }
        scroll = Mth.clamp(scroll, 0, Math.max(0, rowCount() - ROWS));
    }

    @Nullable
    private jp.revati.skyabyss.quest.Clocks.Row clockRow(String id) {
        if (id == null || !id.startsWith(CLOCK)) {
            return null;
        }
        for (jp.revati.skyabyss.quest.Clocks.Row r : jp.revati.skyabyss.quest.Clocks.CLIENT) {
            if (id.equals(CLOCK + r.id())) {
                return r;
            }
        }
        return null;
    }

    // ---------------------------------------------------------------- 文
    private static Component tabLabel(int t) {
        return Component.translatable(switch (t) {
            case MAIN -> "gui.skyabyss.quest.section.main";
            case SUB -> "gui.skyabyss.quest.section.sub";
            case DONE -> "gui.skyabyss.quest.tab.done";
            default -> "gui.skyabyss.quest.tab.clock";
        });
    }

    // 行の 2 行目 (次の一歩。済みは章、日と週は様子)
    private String rowSub(String id, Font font) {
        jp.revati.skyabyss.quest.Clocks.Row r = clockRow(id);
        if (r != null) {
            return jp.revati.skyabyss.quest.Clocks.status(r).getString();
        }
        QuestDef def = QuestClient.quest(id);
        QuestLog log = log();
        QuestLog.Entry e = log == null || def == null ? null : log.entry(id);
        if (def == null || e == null) {
            return "";
        }
        if (e.done || e.stage >= def.stages().size()) {
            return def.chapterOrNull() != null ? def.chapterOrNull().label().getString() : Component.translatable("gui.skyabyss.quest.finished").getString();
        }
        return QuestHud.firstObjective(font, def, e, 1000);
    }

    private Component rowTitle(String id) {
        jp.revati.skyabyss.quest.Clocks.Row r = clockRow(id);
        if (r != null) {
            return Component.translatable("quest.skyabyss.clock.name." + r.id());
        }
        QuestDef def = QuestClient.quest(id);
        return def == null ? Component.literal(id) : Component.translatable(def.titleKey());
    }

    // 頼んだ人の顔 (依頼主のない頼みは null = 板の印)
    @Nullable
    private static ResourceLocation giverFace(QuestDef def) {
        if (def == null || def.giver() == null) {
            return null;
        }
        String role = def.giver();
        String path = role.substring(role.indexOf(':') + 1);
        ResourceLocation rl = jp.revati.skyabyss.client.npc.DialogueScreen.faceOf(role, "neutral");
        if (Minecraft.getInstance().getResourceManager().getResource(rl).isPresent()) {
            return rl;
        }
        return path.isEmpty() ? null : null;
    }

    // 終えたクエストの書き付け (終わりの文。無ければ最後の段の書き付け。quest.QuestDoneView)
    static String doneText(QuestDef def) {
        net.minecraft.locale.Language lang = net.minecraft.locale.Language.getInstance();
        return Component.translatable(jp.revati.skyabyss.quest.QuestDoneView.journalKey(def, lang::has)).getString();
    }

    // 受けた日と終えた日 (記録が無ければ空)
    static String daysText(QuestLog.Entry entry) {
        long[] d = jp.revati.skyabyss.quest.QuestDoneView.days(entry);
        if (d == null) {
            return "";
        }
        return d[0] < d[1]
                ? Component.translatable("gui.skyabyss.quest.days", d[0], d[1]).getString()
                : Component.translatable("gui.skyabyss.quest.day_done", d[1]).getString();
    }

    static String rewardText(QuestDef def) {
        List<String> parts = new ArrayList<>();
        int xp = def.reward().xp();
        for (QuestDef.Stage s : def.stages()) {
            xp += s.xp();
        }
        if (xp > 0) {
            parts.add(Component.translatable("gui.skyabyss.quest.reward_xp", xp).getString());
        }
        for (QuestDef.ItemReward r : def.reward().items()) {
            ResourceLocation key = ResourceLocation.tryParse(r.item());
            Item item = key == null ? null : BuiltInRegistries.ITEM.getOptional(key).orElse(null);
            if (item != null) {
                String name = r.name() != null ? Component.translatable(r.name()).getString() : item.getDescription().getString();
                parts.add(name + (r.count() > 1 ? " ×" + r.count() : ""));
            }
        }
        return String.join(Component.translatable("gui.skyabyss.quest.reward_sep").getString(), parts);
    }

    // 書き付けの行 (物語の文。済みは受けた日・終えた日と終わりの文)
    private List<String> noteLines(Font font, int w) {
        List<String> out = new ArrayList<>();
        jp.revati.skyabyss.quest.Clocks.Row r = clockRow(selected);
        if (r != null) {
            out.addAll(LoreWrap.wrap(Component.translatable("quest.skyabyss.clock.lead").getString(), w, font::width));
            return out;
        }
        QuestDef def = selected == null ? null : QuestClient.quest(selected);
        QuestLog log = log();
        QuestLog.Entry e = log == null || def == null ? null : log.entry(def.id());
        if (def == null || e == null) {
            return out;
        }
        if (def.repeats()) {
            out.addAll(LoreWrap.wrap(Component.translatable("gui.skyabyss.quest.repeat_note." + def.repeat()).getString(), w, font::width));
        }
        if (e.done) {
            String days = daysText(e);
            if (!days.isEmpty()) {
                out.add(days);
            }
        }
        String journal = e.done ? doneText(def) : Component.translatable(def.journalKey(def.stages().get(Math.min(e.stage, def.stages().size() - 1)))).getString();
        out.addAll(LoreWrap.wrap(journal, w, font::width));
        return out;
    }

    // ---------------------------------------------------------------- 当たり
    private static boolean in(double mx, double my, int x, int y, int w, int h) {
        return mx >= x && mx < x + w && my >= y && my < y + h;
    }

    private int rowAt(double mx, double my) {
        if (!in(mx, my, LIST_X + 3, ROW_Y, LIST_W - 6, ROWS * ROW_H)) {
            return -1;
        }
        int i = scroll + (int) ((my - ROW_Y) / ROW_H);
        return i < rows.size() ? i : -1;
    }

    private int tabAt(double mx, double my, Font font, int x0, int count, java.util.function.IntFunction<Component> label) {
        int x = x0;
        for (int t = 0; t < count; t++) {
            int w = PlaceSkin.tabWidth(font, label.apply(t));
            if (in(mx, my, x, LIST_Y - 13, w, 14)) {
                return t;
            }
            x += w + 2;
        }
        return -1;
    }

    private Component mapTabLabel(int t) {
        return Component.translatable(t == TAB_MAP ? "gui.skyabyss.quest.tab.map" : "gui.skyabyss.quest.tab.note");
    }

    // 釦 (右下の札の下の端): 0 = 地図を開く、1 = 追跡する。{x, y, w}
    private int[] button(int i, Font font) {
        Component l0 = Component.translatable("gui.skyabyss.quest.open_map");
        Component l1 = trackLabel();
        int w1 = font.width(l1) + 16;
        int w0 = font.width(l0) + 16;
        int y = INFO_Y + INFO_H - BTN_H - 6;
        int x1 = INFO_X + INFO_W - 8 - w1;
        return i == 1 ? new int[] {x1, y, w1} : new int[] {x1 - 4 - w0, y, w0};
    }

    private Component trackLabel() {
        QuestLog log = log();
        return Component.translatable(log != null && selected != null && log.tracked().equals(selected) ? "gui.skyabyss.quest.untrack" : "gui.skyabyss.quest.track");
    }

    // 追える頼み (受けていて済んでいない)
    private boolean trackable() {
        QuestDef def = selected == null ? null : QuestClient.quest(selected);
        QuestLog log = log();
        QuestLog.Entry e = log == null || def == null ? null : log.entry(def.id());
        return e != null && !e.done;
    }

    // ---------------------------------------------------------------- 描く
    @Override
    public boolean isPauseScreen() {
        return false;
    }

    // 世界は見せたまま、少しだけ沈める
    @Override
    public void renderBackground(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        g.fill(0, 0, width, height, 0x40080A10);
    }

    @Override
    public void render(GuiGraphics g, int screenX, int screenY, float partialTick) {
        fit.fit(width, height, W, H, 3f);
        renderBackground(g, screenX, screenY, partialTick);
        int mouseX = (int) Math.floor(fit.x(screenX));
        int mouseY = (int) Math.floor(fit.y(screenY));
        Font font = Minecraft.getInstance().font;
        fit.begin(g);
        drawList(g, font, mouseX, mouseY);
        drawMap(g, font, mouseX, mouseY);
        drawInfo(g, font, mouseX, mouseY);
        fit.end(g);
    }

    private void drawList(GuiGraphics g, Font font, int mouseX, int mouseY) {
        skin.box(g, LIST_X, LIST_Y, LIST_W, LIST_H, 11);
        int hoverTab = tabAt(mouseX, mouseY, font, LIST_X + 8, 4, QuestLogScreen::tabLabel);
        int tx = LIST_X + 8;
        for (int t = 0; t < 4; t++) {
            tx += skin.tab(g, font, tx, LIST_Y, tabLabel(t), t == tab, t == hoverTab) + 2;
        }
        if (rowCount() == 0) {
            FitText.drawCentered(g, font, Component.translatable(tab == DONE ? "gui.skyabyss.quest.none_done" : "gui.skyabyss.quest.empty"),
                    LIST_X + LIST_W / 2, LIST_Y + 40, LIST_W - 20, 0xFF000000 | skin.soft, false);
            return;
        }
        int hover = rowAt(mouseX, mouseY);
        QuestLog log = log();
        for (int k = 0; k < ROWS; k++) {
            int i = scroll + k;
            int y = ROW_Y + k * ROW_H;
            if (i >= rowCount()) {
                break;
            }
            if (i >= rows.size()) {
                // 伏せた先の頼み (数だけ)
                FitText.draw(g, font, Component.translatable("gui.skyabyss.quest.hidden_ahead", hiddenAhead), ROW_X + 4, y + 10, LIST_W - 20, 0xFF000000 | skin.soft, false);
                break;
            }
            String id = rows.get(i);
            boolean on = id.equals(selected);
            if (on || i == hover) {
                PlaceSkin.rounded(g, ROW_X - 2, y, LIST_W - 10, ROW_H - 2, 2, mix(skin.face, on ? skin.sel : skin.ink, on ? 0.22f : 0.08f));
            }
            if (on) {
                skin.choiceMark(g, ROW_X - 5, y + 10);
            }
            // 顔 (24。板の頼み・日と週は印)
            QuestDef def = QuestClient.quest(id);
            ResourceLocation face = giverFace(def);
            int fx = ROW_X + 3, fy = y + 2;
            g.fill(fx - 1, fy - 1, fx + 25, fy + 25, 0xFF000000 | skin.edge);
            g.fill(fx, fy, fx + 24, fy + 24, 0xFF000000 | mix(skin.face, skin.edge, 0.35f));
            if (face != null) {
                g.blit(face, fx, fy, 24, 24, 0, 0, 128, 128, 128, 128);
            } else {
                g.renderItem(new net.minecraft.world.item.ItemStack(clockRow(id) != null ? net.minecraft.world.item.Items.CLOCK : net.minecraft.world.item.Items.PAPER), fx + 4, fy + 4);
            }
            int tcol = on ? skin.acc : skin.ink;
            int textX = fx + 30;
            int tw = LIST_X + LIST_W - 8 - textX;
            if (log != null && id.equals(log.tracked())) {
                g.drawString(font, "◆", LIST_X + LIST_W - 15, y + 3, 0xFF000000 | skin.acc, false);
                tw -= 8;
            }
            g.drawString(font, cut(font, rowTitle(id).getString(), tw), textX, y + 3, 0xFF000000 | tcol, false);
            g.drawString(font, cut(font, rowSub(id, font), LIST_X + LIST_W - 8 - textX), textX, y + 15, 0xFF000000 | skin.soft, false);
        }
        // 送りの印 (上下にまだあるとき)
        if (scroll > 0) {
            g.drawString(font, "▲", LIST_X + LIST_W - 14, LIST_Y + 2, 0xFF000000 | skin.soft, false);
        }
        if (scroll + ROWS < rowCount()) {
            g.drawString(font, "▼", LIST_X + LIST_W - 14, LIST_Y + LIST_H - 11, 0xFF000000 | skin.soft, false);
        }
    }

    // ---------------------------------------------------------------- 地図
    static final ResourceLocation BLOCKS_1024 = ResourceLocation.fromNamespaceAndPath(SkyAbyss.MODID, "textures/gui/map/blocks/all_1024.png");
    static final int BLOCK_ORIGIN = -2048, BLOCK_SPAN = 4096;

    @Nullable
    private BlockPos target() {
        if (selected == null || clockRow(selected) != null) {
            return null;
        }
        QuestDef def = QuestClient.quest(selected);
        QuestLog log = log();
        QuestLog.Entry e = log == null || def == null ? null : log.entry(def.id());
        if (def == null || e == null || e.done) {
            return null;
        }
        return ObjectiveStrip.resolveQuest(def, e).pos();
    }

    private boolean showsNote() {
        return mapTab == TAB_NOTE || target() == null || !jp.revati.skyabyss.client.opening.SiteTargets.inOverworld();
    }

    private void drawMap(GuiGraphics g, Font font, int mouseX, int mouseY) {
        skin.box(g, MAP_X, MAP_Y, MAP_W, MAP_H, 23);
        int hoverTab = tabAt(mouseX, mouseY, font, MAP_X + 8, 2, this::mapTabLabel);
        int tx = MAP_X + 8;
        boolean note = showsNote();
        for (int t = 0; t < 2; t++) {
            tx += skin.tab(g, font, tx, MAP_Y, mapTabLabel(t), (t == TAB_NOTE) == note, t == hoverTab) + 2;
        }
        if (note) {
            drawNote(g, font);
            return;
        }
        BlockPos to = target();
        Minecraft mc = Minecraft.getInstance();
        int ix = MAP_X + 6, iy = MAP_Y + 6, iw = MAP_W - 12, ih = MAP_H - 12;
        g.fill(ix - 1, iy - 1, ix + iw + 1, iy + ih + 1, 0xFF000000 | skin.edge);
        g.fill(ix, iy, ix + iw, iy + ih, 0xFF1A2230);
        double px = mc.player.getX(), pz = mc.player.getZ();
        double cxB = (px + to.getX() + 0.5) / 2, czB = (pz + to.getZ() + 0.5) / 2;
        // 1 論理画素あたりのブロック数 (4 = 絵の 1 点が 1 画素)。両方の印が入るまで引く
        double span = Math.max(Math.abs(to.getX() - px) / (iw - 24.0), Math.abs(to.getZ() - pz) / (ih - 24.0));
        double bpp = 2;
        while (bpp < span && bpp < 64) {
            bpp *= 2;
        }
        // 見える範囲を絵の座標に
        double bx0 = cxB - iw / 2.0 * bpp, bz0 = czB - ih / 2.0 * bpp;
        float u = (float) ((bx0 - BLOCK_ORIGIN) / 4.0), v = (float) ((bz0 - BLOCK_ORIGIN) / 4.0);
        int uw = (int) Math.round(iw * bpp / 4.0), vh = (int) Math.round(ih * bpp / 4.0);
        g.enableScissor(fitX(ix), fitY(iy), fitX(ix + iw), fitY(iy + ih));
        g.blit(BLOCKS_1024, ix, iy, iw, ih, u, v, uw, vh, 1024, 1024);
        g.disableScissor();
        // 印: 自分 (矢じり) と行き先 (紅の菱形)、あいだの点線
        int sx = (int) Math.round(ix + (px - bx0) / bpp), sz = (int) Math.round(iy + (pz - bz0) / bpp);
        int ex = (int) Math.round(ix + (to.getX() + 0.5 - bx0) / bpp), ez = (int) Math.round(iy + (to.getZ() + 0.5 - bz0) / bpp);
        double len = Math.hypot(ex - sx, ez - sz);
        for (double d = 5; d < len - 4; d += 4) {
            int dx = (int) Math.round(sx + (ex - sx) * d / len), dz = (int) Math.round(sz + (ez - sz) * d / len);
            g.fill(dx, dz, dx + 1, dz + 1, 0xFFFFE9A0);
        }
        drawDiamond(g, ex, ez);
        drawMe(g, sx, sz, mc.player.getYRot());
        PlaceSkin.outlined(g, font, Component.translatable("gui.skyabyss.quest.me"), Math.min(sx + 6, ix + iw - 24), Math.max(iy + 2, sz - 4), 0xF4F0E6);
    }

    private int fitX(int x) {
        return fit.screenRect(x, 0, 0, 0)[0];
    }

    private int fitY(int y) {
        return fit.screenRect(0, y, 0, 0)[1];
    }

    private static void drawDiamond(GuiGraphics g, int x, int y) {
        int[] w = {1, 3, 5, 7, 5, 3, 1};
        for (int r = 0; r < w.length; r++) {
            g.fill(x - w[r] / 2 - 1, y - 4 + r, x + w[r] / 2 + 2, y - 3 + r, 0xFF1A0A0A);
        }
        for (int r = 1; r < w.length - 1; r++) {
            g.fill(x - w[r] / 2 + 1 - 1, y - 4 + r, x + w[r] / 2, y - 3 + r, 0xFFE04848);
        }
    }

    // 自分の印 (向きに合わせた矢じり)
    private static void drawMe(GuiGraphics g, int x, int y, float yaw) {
        g.pose().pushPose();
        g.pose().translate(x + 0.5f, y + 0.5f, 0);
        g.pose().mulPose(com.mojang.math.Axis.ZP.rotationDegrees(yaw + 180));
        int[][] rows = {{0, 0}, {-1, 1}, {-1, 1}, {-2, 2}, {-2, 2}, {-3, -1}, {1, 3}};
        for (int r = 0; r < rows.length; r++) {
            g.fill(rows[r][0] - 1, -4 + r, rows[r][1] + 2, -3 + r, 0xFF101010);
        }
        for (int r = 0; r < rows.length; r++) {
            g.fill(rows[r][0], -4 + r, rows[r][1] + 1, -3 + r, 0xFFF4F0E6);
        }
        g.pose().popPose();
    }

    private void drawNote(GuiGraphics g, Font font) {
        int x = MAP_X + 12, w = MAP_W - 24;
        List<String> lines = noteLines(font, w);
        if (target() == null && selected != null && clockRow(selected) == null && mapTab == TAB_MAP) {
            // 行き先の分からない頼み・背中や他の次元の中: 地図の代わりに一言
            QuestDef def = QuestClient.quest(selected);
            QuestLog log = log();
            QuestLog.Entry e = log == null || def == null ? null : log.entry(def.id());
            if (e != null && !e.done) {
                lines.add(0, Component.translatable("gui.skyabyss.quest.no_map").getString());
                lines.add(1, "");
            }
        }
        int max = (MAP_H - 16) / 11;
        noteScroll = Mth.clamp(noteScroll, 0, Math.max(0, lines.size() - max));
        for (int i = 0; i < max && i + noteScroll < lines.size(); i++) {
            g.drawString(font, lines.get(i + noteScroll), x, MAP_Y + 9 + i * 11, 0xFF000000 | skin.ink, false);
        }
        if (noteScroll + max < lines.size()) {
            g.drawString(font, "▼", MAP_X + MAP_W - 14, MAP_Y + MAP_H - 12, 0xFF000000 | skin.soft, false);
        }
    }

    // ---------------------------------------------------------------- 右下の札
    private void drawInfo(GuiGraphics g, Font font, int mouseX, int mouseY) {
        skin.box(g, INFO_X, INFO_Y, INFO_W, INFO_H, 31);
        int x = INFO_X + 12, w = INFO_W - 24;
        if (selected == null) {
            return;
        }
        jp.revati.skyabyss.quest.Clocks.Row cr = clockRow(selected);
        if (cr != null) {
            FitText.draw(g, font, rowTitle(selected), x, INFO_Y + 9, w, 0xFF000000 | skin.acc, false);
            int y = INFO_Y + 22;
            for (String l : LoreWrap.wrap(jp.revati.skyabyss.quest.Clocks.status(cr).getString(), w, font::width)) {
                if (y > INFO_Y + INFO_H - 22) {
                    break;
                }
                g.drawString(font, l, x, y, 0xFF000000 | skin.ink, false);
                y += 11;
            }
            if (cr.reset() != jp.revati.skyabyss.quest.Clocks.NONE) {
                String key = cr.reset() == jp.revati.skyabyss.quest.Clocks.DAY ? "quest.skyabyss.clock.reset.day" : "quest.skyabyss.clock.reset.week";
                FitText.draw(g, font, Component.translatable(key, jp.revati.skyabyss.quest.Clocks.left(cr.ticks())), x, INFO_Y + INFO_H - 30, w, 0xFF000000 | skin.soft, false);
            }
            FitText.draw(g, font, Component.translatable("quest.skyabyss.clock.where", Component.translatable(cr.where())), x, INFO_Y + INFO_H - 18, w, 0xFF000000 | skin.soft, false);
            return;
        }
        QuestDef def = QuestClient.quest(selected);
        QuestLog log = log();
        QuestLog.Entry e = log == null || def == null ? null : log.entry(def.id());
        if (def == null || e == null) {
            return;
        }
        // 題・依頼主
        Component who = def.giver() != null ? Component.translatable("entity." + def.giver().replace(':', '.'))
                : Component.translatable(def.board() ? "gui.skyabyss.quest.board_short" : "gui.skyabyss.quest.section.main");
        Component head = Component.literal(Component.translatable(def.titleKey()).getString() + " ・ ")
                .append(Component.translatable("gui.skyabyss.quest.giver", who));
        FitText.draw(g, font, head, x, INFO_Y + 9, w, 0xFF000000 | skin.acc, false);
        int y = INFO_Y + 22;
        if (!e.done && e.stage < def.stages().size()) {
            // 次の一歩 (やることを数つきで。入りきらない分は「ほか n」)
            QuestDef.Stage stage = def.stages().get(e.stage);
            int shown = 0;
            for (int i = 0; i < stage.objectives().size(); i++) {
                QuestDef.Objective ob = stage.objectives().get(i);
                int have = Math.min(e.progress(i), ob.count());
                if (!ob.type().equals("turn_in") || Minecraft.getInstance().player == null) {
                } else if (have < ob.count()) {
                    have = Math.min(jp.revati.skyabyss.quest.QuestItems.count(Minecraft.getInstance().player, ob.targets().get(0), ob.token()), ob.count());
                }
                boolean ok = have >= ob.count();
                if (shown >= 2) {
                    continue;
                }
                String text = (ok ? "■ " : "□ ") + QuestHud.objectiveText(def, stage, ob) + (ob.count() > 1 ? "（" + have + "/" + ob.count() + "）" : "");
                FitText.draw(g, font, Component.literal(text), x, y, w, 0xFF000000 | (ok ? skin.soft : skin.ink), false);
                y += 11;
                shown++;
            }
            // 方角と距離
            BlockPos to = target();
            Minecraft mc = Minecraft.getInstance();
            Component where;
            if (to != null && jp.revati.skyabyss.client.opening.SiteTargets.inOverworld()) {
                int dist = (int) Math.round(Math.sqrt(to.distToCenterSqr(mc.player.position())));
                where = Component.translatable("gui.skyabyss.quest.where", ObjectiveStrip.direction(mc.player.position(), to), dist);
            } else {
                where = Component.translatable("gui.skyabyss.quest.progress", e.stage + 1, def.stages().size());
            }
            FitText.draw(g, font, where, x, y, w, 0xFF000000 | skin.soft, false);
        } else {
            FitText.draw(g, font, Component.translatable("gui.skyabyss.quest.finished"), x, y, w, 0xFF000000 | skin.soft, false);
        }
        // 報酬 (釦の左)
        String reward = rewardText(def);
        if (!reward.isEmpty()) {
            String rt = Component.translatable(e.done ? "gui.skyabyss.quest.reward_got" : "gui.skyabyss.quest.reward", reward).getString();
            g.drawString(font, cut(font, rt, w), x, INFO_Y + INFO_H - 33, 0xFF000000 | skin.soft, false);
        }
        if (trackable()) {
            for (int i = 0; i < 2; i++) {
                int[] b = button(i, font);
                boolean hot = in(mouseX, mouseY, b[0], b[1], b[2], BTN_H);
                boolean primary = i == 1;
                skin.card(g, b[0], b[1], b[2], BTN_H, primary, hot, 50 + i);
                Component l = i == 0 ? Component.translatable("gui.skyabyss.quest.open_map") : trackLabel();
                g.drawString(font, l, b[0] + (b[2] - font.width(l)) / 2, b[1] + 3, 0xFF000000 | (hot || primary ? skin.acc : skin.ink), false);
            }
        }
    }

    // 幅に入らなければ「…」で切る (縮めて読めなくしない)
    static String cut(Font font, String s, int w) {
        if (font.width(s) <= w) {
            return s;
        }
        return font.plainSubstrByWidth(s, Math.max(0, w - font.width("…"))) + "…";
    }

    private static int mix(int a, int b, float t) {
        int r = Math.round(((a >> 16) & 255) * (1 - t) + ((b >> 16) & 255) * t);
        int gg = Math.round(((a >> 8) & 255) * (1 - t) + ((b >> 8) & 255) * t);
        int bl = Math.round((a & 255) * (1 - t) + (b & 255) * t);
        return 0xFF000000 | (r << 16) | (gg << 8) | bl;
    }

    // ---------------------------------------------------------------- 押す
    @Override
    public void tick() {
        if (tab == CLOCKS) {
            if (clockAsk-- <= 0) {
                clockAsk = 40;
                PacketDistributor.sendToServer(new jp.revati.skyabyss.quest.Clocks.Request());
            }
            if (clockVersion != jp.revati.skyabyss.quest.Clocks.clientVersion) {
                clockVersion = jp.revati.skyabyss.quest.Clocks.clientVersion;
                rebuild();
                if (selected == null && !rows.isEmpty()) {
                    selected = rows.get(0);
                }
            }
        }
        // 記録が変わったら (目的が進んだ等) 作り直す
        QuestLog log = log();
        if (log != null) {
            int hash = log.hashCode() * 31 + log.tracked().hashCode() + log.quests().values().stream().mapToInt(QuestLog.Entry::hashCode).sum();
            if (hash != lastHash) {
                lastHash = hash;
                rebuild();
            }
        }
    }

    private int clockVersion = -1;
    private int clockAsk;
    private int lastHash;

    private void setTab(int t) {
        if (t == tab) {
            return;
        }
        tab = t;
        scroll = 0;
        rebuild();
        selected = rows.isEmpty() ? null : rows.get(0);
        noteScroll = 0;
        clockAsk = 0;
        Minecraft.getInstance().getSoundManager().play(SimpleSoundInstance.forUI(jp.revati.skyabyss.registry.SeSounds.BOOK_PAGE_TURN.get(), 1.0f, 0.5f));
    }

    private void select(String id) {
        if (!id.equals(selected)) {
            selected = id;
            noteScroll = 0;
            reveal();
            Minecraft.getInstance().getSoundManager().play(SimpleSoundInstance.forUI(jp.revati.skyabyss.registry.SeSounds.BOOK_PAGE_TURN.get(), 1.2f, 0.4f));
        }
    }

    @Override
    public boolean mouseClicked(double sx, double sy, int button) {
        if (button != 0) {
            return super.mouseClicked(sx, sy, button);
        }
        double mx = fit.x(sx);
        double my = fit.y(sy);
        Font font = Minecraft.getInstance().font;
        int t = tabAt(mx, my, font, LIST_X + 8, 4, QuestLogScreen::tabLabel);
        if (t >= 0) {
            setTab(t);
            return true;
        }
        int mt = tabAt(mx, my - (MAP_Y - LIST_Y), font, MAP_X + 8, 2, this::mapTabLabel);
        if (mt >= 0) {
            mapTab = mt;
            noteScroll = 0;
            Minecraft.getInstance().getSoundManager().play(SimpleSoundInstance.forUI(jp.revati.skyabyss.registry.SeSounds.BOOK_PAGE_TURN.get(), 1.0f, 0.5f));
            return true;
        }
        int r = rowAt(mx, my);
        if (r >= 0) {
            select(rows.get(r));
            return true;
        }
        if (trackable()) {
            for (int i = 0; i < 2; i++) {
                int[] b = button(i, font);
                if (in(mx, my, b[0], b[1], b[2], BTN_H)) {
                    Minecraft.getInstance().getSoundManager().play(SimpleSoundInstance.forUI(jp.revati.skyabyss.registry.SeSounds.UI_BUTTON_CLICK.value(), 1.2f, 0.4f));
                    if (i == 0) {
                        jp.revati.skyabyss.client.map.MapClient.open();
                    } else {
                        toggleTrack();
                    }
                    return true;
                }
            }
        }
        return super.mouseClicked(sx, sy, button);
    }

    private void toggleTrack() {
        QuestLog log = log();
        if (log == null || selected == null) {
            return;
        }
        String next = log.tracked().equals(selected) ? "" : selected;
        PacketDistributor.sendToServer(new QuestNetwork.Track(next));
    }

    @Override
    public boolean mouseScrolled(double sx, double sy, double dx, double dy) {
        double mx = fit.x(sx);
        double my = fit.y(sy);
        if (in(mx, my, MAP_X, MAP_Y, MAP_W, MAP_H)) {
            noteScroll += dy > 0 ? -2 : 2;
            return true;
        }
        scroll = Mth.clamp(scroll + (dy > 0 ? -1 : 1), 0, Math.max(0, rowCount() - ROWS));
        return true;
    }

    @Override
    public boolean keyPressed(int key, int scan, int mods) {
        if (QuestClient.LOG_KEY.matches(key, scan)) {
            onClose();
            return true;
        }
        if (key == GLFW.GLFW_KEY_UP || key == GLFW.GLFW_KEY_DOWN) {
            if (!rows.isEmpty()) {
                int i = selected == null ? -1 : rows.indexOf(selected);
                i = Mth.clamp(i + (key == GLFW.GLFW_KEY_DOWN ? 1 : -1), 0, rows.size() - 1);
                select(rows.get(i));
            }
            return true;
        }
        if (key == GLFW.GLFW_KEY_LEFT || key == GLFW.GLFW_KEY_RIGHT || key == GLFW.GLFW_KEY_TAB) {
            setTab(Math.floorMod(tab + (key == GLFW.GLFW_KEY_LEFT ? -1 : 1), 4));
            return true;
        }
        if (key == GLFW.GLFW_KEY_T && trackable()) {
            toggleTrack();
            return true;
        }
        return super.keyPressed(key, scan, mods);
    }

    // 撮影用: つまみを開く / 皮を替える
    public void showTab(int t) {
        setTab(Mth.clamp(t, 0, 3));
    }

    public void showSkin(String key) {
        skin = PlaceSkin.of(key);
    }
}
