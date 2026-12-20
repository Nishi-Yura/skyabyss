package jp.revati.skyabyss.client.quest;

import java.util.ArrayList;
import java.util.List;
import jp.revati.skyabyss.client.ui.FitText;
import jp.revati.skyabyss.client.ui.O3Stage;
import jp.revati.skyabyss.client.ui.PlaceSkin;
import jp.revati.skyabyss.quest.QuestDef;
import jp.revati.skyabyss.quest.free.Board;
import jp.revati.skyabyss.quest.free.BoardNetwork;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.network.PacketDistributor;
import org.jetbrains.annotations.Nullable;

// 言伝ての板の画面。今日の頼みごと (日替わり) と、今週の頼みごと (週替わり) を並べる。
// 受けられるものには「受ける」。まだ物語が届かないものは題を伏せる (「？？？」と、何をすれば開くか)。
// 状態はすべてサーバーが決めて送る (BoardNetwork.Open)。押すとサーバーが確かめ直して、新しい中身を送り返す
// 組み方は O3「吹き出しと品の札」(client/ui/O3Stage。docs/design/56 の 2.1)。世界は隠さない:
//   右上の台に頼みの札 4 × 2 (頼んだ人の顔、依頼主のない頼みは板の印。週替わりは左上に差し色の菱、下に状態か類。伏せた頼みは「？」)。
//   台の上の縁のつまみは板の名前。8 件を超えたら台の下の ◀ ▶ で頁を送る。台の上の右に今日受けた数。
//   左下の吹き出し (名前の札は板の名前) は選んだ頼みの題・類・全文・仲間の数・報酬・板の手引き・次の張り替え。3 行を超えたら ▼ (吹き出しを押すと送る)。
//   吹き出しの右に選択肢 (受ける / やめておく。番号キーでも)
public class BoardScreen extends Screen implements jp.revati.skyabyss.client.ui.TextBounded, O3Stage.Marked {
    private final jp.revati.skyabyss.client.ui.UiFit fit = new jp.revati.skyabyss.client.ui.UiFit();

    private BoardNetwork.Open data;
    private int page;
    private int focus;
    private int talkPage;
    // 受けると押してから、新しい中身が届くまで (二度送らない)
    private boolean pending;

    public BoardScreen(BoardNetwork.Open data) {
        super(Component.translatable(data.npc() ? "gui.skyabyss.board.title_npc" : "gui.skyabyss.board.title"));
        this.data = data;
    }

    public static void receive(BoardNetwork.Open payload) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.screen instanceof BoardScreen s) {
            s.data = payload;
            s.pending = false;
            s.clamp();
        } else if (mc.screen == null || mc.screen instanceof jp.revati.skyabyss.client.npc.DialogueScreen) {
            // NPC が代わりに見せるときは、会話の画面と入れ替える
            mc.setScreen(new BoardScreen(payload));
            mc.getSoundManager().play(SimpleSoundInstance.forUI(jp.revati.skyabyss.registry.SeSounds.BOOK_PAGE_TURN.get(), 0.9f, 0.6f));
        }
    }

    private int n() {
        return data.lines().size();
    }

    private void clamp() {
        focus = Math.max(0, Math.min(focus, n() - 1));
        page = Math.max(0, Math.min(page, O3Stage.pages(n()) - 1));
    }

    @Override
    protected void init() {
        fit.fit(width, height, O3Stage.W, O3Stage.H, 3f);
        clamp();
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }

    @Override
    public void onClose() {
        PacketDistributor.sendToServer(new BoardNetwork.Closed());
        super.onClose();
    }

    // 世界をそのまま見せる (ぼかしも暗くもしない)
    @Override
    public void renderBackground(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
    }

    private static boolean weekly(QuestDef def) {
        return def != null && def.repeat().equals("weekly");
    }

    private static String stateKey(int state) {
        return switch (state) {
            case Board.ACTIVE -> "gui.skyabyss.board.state.active";
            case Board.DONE -> "gui.skyabyss.board.state.done";
            case Board.FULL -> "gui.skyabyss.board.state.full";
            case Board.LOCKED, Board.CLOSED -> "gui.skyabyss.board.state.locked";
            default -> null;
        };
    }

    // 何をするか (伏せたものは、何をすれば開くか)
    private static String second(Board.Line line, QuestDef def) {
        if (def == null) {
            return "";
        }
        if (line.state() == Board.LOCKED) {
            return Component.translatable("gui.skyabyss.quest.locked." + def.minStage()).getString();
        }
        if (line.state() == Board.CLOSED) {
            return Component.translatable(QuestDef.keyBase(def.id()) + ".unlock_hint").getString();
        }
        return Component.translatable(def.summaryKey()).getString();
    }

    // 頼んだ人の顔 (依頼主のない頼みは null = 板の印)
    @Nullable
    private static ResourceLocation giverFace(QuestDef def) {
        if (def == null || def.giver() == null) {
            return null;
        }
        ResourceLocation rl = jp.revati.skyabyss.client.npc.DialogueScreen.faceOf(def.giver(), "neutral");
        return Minecraft.getInstance().getResourceManager().getResource(rl).isPresent() ? rl : null;
    }

    private boolean faint(Board.Line line) {
        return line.state() == Board.LOCKED || line.state() == Board.CLOSED || line.state() == Board.DONE || line.state() == Board.FULL;
    }

    // ---------------------------------------------------------------- 文
    private List<Component> choices() {
        Component leave = Component.translatable("gui.skyabyss.shop.leave");
        if (n() == 0) {
            return List.of(leave);
        }
        return List.of(Component.translatable("gui.skyabyss.board.accept"), leave);
    }

    private boolean[] choiceOk() {
        List<Component> cs = choices();
        boolean[] ok = new boolean[cs.size()];
        ok[cs.size() - 1] = true;
        if (cs.size() > 1) {
            ok[0] = !pending && focus < n() && data.lines().get(focus).state() == Board.OPEN;
        }
        return ok;
    }

    // 吹き出しの中: 題 ── 類、全文、仲間の数、報酬、板の手引き
    private List<O3Stage.Line> talk(Font font) {
        PlaceSkin sk = O3Stage.skin();
        List<O3Stage.Line> out = new ArrayList<>();
        if (n() == 0) {
            out.addAll(O3Stage.wrap(font, Component.translatable("gui.skyabyss.board.empty"), sk.ink));
            out.addAll(O3Stage.wrap(font, Component.translatable("gui.skyabyss.board.footer"), sk.soft));
            return out;
        }
        Board.Line line = data.lines().get(focus);
        QuestDef def = QuestClient.quest(line.quest());
        boolean locked = line.state() == Board.LOCKED || def == null;
        Component name = locked ? Component.translatable("gui.skyabyss.board.hidden") : Component.translatable(def.titleKey());
        Component head = def == null ? name
                : Component.literal(name.getString() + " ── " + Component.translatable("gui.skyabyss.quest.repeat." + def.repeat()).getString());
        out.addAll(O3Stage.wrap(font, head, sk.ink));
        String body = second(line, def);
        if (!body.isEmpty()) {
            out.addAll(O3Stage.wrap(font, Component.literal(body), sk.ink));
        }
        String st = stateKey(line.state());
        if (st != null && !locked) {
            out.addAll(O3Stage.wrap(font, Component.translatable(st), sk.soft));
        }
        if (line.mates() > 0) {
            out.addAll(O3Stage.wrap(font, Component.translatable("gui.skyabyss.board.mates", line.mates()), sk.soft));
        }
        String reward = locked ? "" : QuestLogScreen.rewardText(def);
        if (!reward.isEmpty()) {
            out.addAll(O3Stage.wrap(font, Component.translatable("gui.skyabyss.quest.reward", reward), sk.acc));
        }
        out.addAll(O3Stage.wrap(font, Component.translatable("gui.skyabyss.board.footer"), sk.soft));
        out.addAll(O3Stage.wrap(font, Component.translatable("gui.skyabyss.board.next", Math.max(1, Math.round(data.until() / 1200.0))), sk.soft));
        return out;
    }

    // ---------------------------------------------------------------- 描く
    // 札: 頼んだ人の顔 (なければ板の印)、週替わりは左上に差し色の菱、下に状態か類。伏せた頼みは「？」
    private void drawCard(GuiGraphics g, Font font, int i, int x, int y, boolean on, boolean hover) {
        PlaceSkin sk = O3Stage.skin();
        O3Stage.card(g, x, y, on, hover, 30 + i);
        Board.Line line = data.lines().get(i);
        QuestDef def = QuestClient.quest(line.quest());
        boolean locked = line.state() == Board.LOCKED || def == null;
        int fx = x + 8;
        int fy = y + 4;
        if (locked) {
            O3Stage.center(g, font, "？", x + O3Stage.CARD_W / 2, y + 12, sk.soft);
        } else {
            g.fill(fx, fy, fx + 24, fy + 24, 0xFF000000 | jp.revati.skyabyss.client.inventory.GearPanel.mixRgb(sk.card, sk.edge, 0.35f));
            ResourceLocation face = giverFace(def);
            if (face != null) {
                g.blit(face, fx, fy, 24, 24, 0, 0, 128, 128, 128, 128);
            } else {
                g.renderItem(new ItemStack(net.minecraft.world.item.Items.PAPER), fx + 4, fy + 4);
            }
        }
        if (weekly(def)) {
            sk.gem(g, x + 5, y + 5, 2, sk.acc);
        }
        String st = stateKey(line.state());
        Component label = st != null ? Component.translatable(st)
                : def == null ? Component.empty() : Component.translatable("gui.skyabyss.quest.repeat." + def.repeat());
        int c = line.state() == Board.ACTIVE ? sk.acc : faint(line) ? sk.soft : sk.ink;
        FitText.drawCentered(g, font, label, x + O3Stage.CARD_W / 2, y + 36, O3Stage.CARD_W - 6, 0xFF000000 | c, false);
    }

    @Override
    public void render(GuiGraphics g, int screenX, int screenY, float partialTick) {
        fit.fit(width, height, O3Stage.W, O3Stage.H, 3f);
        int mouseX = (int) Math.floor(fit.x(screenX));
        int mouseY = (int) Math.floor(fit.y(screenY));
        Font font = Minecraft.getInstance().font;
        PlaceSkin sk = O3Stage.skin();
        if (focus >= n()) {
            clamp();
        }
        fit.begin(g);
        O3Stage.table(g);
        List<Component> tabs = List.of(title);
        O3Stage.tabs(g, font, tabs, 0, -1);
        // 台の上の右: 次の張り替え (つまみの右の余り)
        Component next = Component.translatable("gui.skyabyss.board.quota", data.used(), data.quota());
        int tabEnd = O3Stage.TABLE_X + 8 + PlaceSkin.tabWidth(font, title) + 8;
        int room = O3Stage.TABLE_X + O3Stage.TABLE_W - tabEnd;
        Component nc = O3Stage.clip(font, next, room);
        O3Stage.say(g, font, nc, O3Stage.TABLE_X + O3Stage.TABLE_W - font.width(nc), O3Stage.TABLE_Y - 11, room, data.used() >= data.quota() ? sk.soft : sk.ink);
        int hoverCard = O3Stage.cardAt(mouseX, mouseY, page, n());
        if (n() == 0) {
            O3Stage.empty(g, font, Component.translatable("gui.skyabyss.board.empty"));
        }
        for (int k = 0; k < O3Stage.PER_PAGE; k++) {
            int i = page * O3Stage.PER_PAGE + k;
            if (i >= n()) {
                break;
            }
            drawCard(g, font, i, O3Stage.cardX(k), O3Stage.cardY(k), i == focus, i == hoverCard);
        }
        // 頁送りと、今日受けた数
        O3Stage.pager(g, font, page, O3Stage.pages(n()), O3Stage.pagerAt(mouseX, mouseY, O3Stage.pages(n())));
        // 吹き出しと選択肢
        O3Stage.bubble(g, font, title, talk(font), talkPage);
        List<Component> cs = choices();
        O3Stage.choices(g, font, cs, choiceOk(), O3Stage.choiceAt(mouseX, mouseY, font, cs));
        fit.end(g);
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
        int c = O3Stage.cardAt(mx, my, page, n());
        if (c >= 0) {
            select(c);
            return true;
        }
        int p = O3Stage.pagerAt(mx, my, O3Stage.pages(n()));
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
        if (i != focus) {
            focus = i;
            talkPage = 0;
            O3Stage.click(1.8f, 0.2f);
        }
    }

    private void turn(int d) {
        int np = Math.max(0, Math.min(O3Stage.pages(n()) - 1, page + d));
        if (np != page) {
            page = np;
            focus = Math.min(n() - 1, page * O3Stage.PER_PAGE);
            talkPage = 0;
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
        pending = true;
        PacketDistributor.sendToServer(new BoardNetwork.Accept(data.lines().get(focus).quest()));
        O3Stage.click(1.2f, 0.4f);
    }

    @Override
    public boolean keyPressed(int key, int scan, int mods) {
        // 1〜2 = 選択肢 (上から)、← → = 札を選ぶ
        if (key >= org.lwjgl.glfw.GLFW.GLFW_KEY_1 && key <= org.lwjgl.glfw.GLFW.GLFW_KEY_2) {
            choose(key - org.lwjgl.glfw.GLFW.GLFW_KEY_1);
            return true;
        }
        if (key == org.lwjgl.glfw.GLFW.GLFW_KEY_LEFT || key == org.lwjgl.glfw.GLFW.GLFW_KEY_RIGHT) {
            int nf = Math.max(0, Math.min(n() - 1, focus + (key == org.lwjgl.glfw.GLFW.GLFW_KEY_LEFT ? -1 : 1)));
            if (nf != focus) {
                select(nf);
                page = focus / O3Stage.PER_PAGE;
            }
            return true;
        }
        return super.keyPressed(key, scan, mods);
    }

    @Override
    public boolean mouseScrolled(double mx, double my, double scrollX, double scrollY) {
        if (scrollY != 0 && O3Stage.pages(n()) > 1) {
            turn(scrollY < 0 ? 1 : -1);
            return true;
        }
        return super.mouseScrolled(mx, my, scrollX, scrollY);
    }

    @Override
    public int[] textBounds() {
        return fit.screenRect(0, 0, O3Stage.W, O3Stage.H);
    }
}
