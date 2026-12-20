package jp.revati.skyabyss.rpg.client.skill;

import java.util.ArrayList;
import java.util.List;

import jp.revati.skyabyss.client.ui.Paper;
import jp.revati.skyabyss.client.ui.Plate;
import jp.revati.skyabyss.rpg.skill.Job;
import jp.revati.skyabyss.rpg.skill.JobChoice;
import jp.revati.skyabyss.rpg.skill.Skill;
import jp.revati.skyabyss.rpg.skill.net.JobChoosePayload;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.inventory.InventoryScreen;
import net.minecraft.client.resources.language.I18n;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.network.PacketDistributor;
import org.lwjgl.glfw.GLFW;

// 島の野営地で職を選ぶ画面 (docs/design/43 の 4 節) と、街の職の間で職を替える画面 (switching。docs/design/48 の 3 章)。
// 切り絵の舞台 (docs/design/56 の「切り絵」)。見せるものは絞る: 職の名・木の判子・役目の一行・間合いと難しさ・最初に覚える技 (ほかの技は絵だけ)。
//   下 = 六枚の職の札を桃色の山に挿して並べる (武器の絵と名)。選んだ札は跳ねて持ち上がり、桃色になる
//   右 = 尖った窓の台紙に、始めの武器を大きく (見せ絵)、その前に自分の姿。マウスに合わせて紙の層が少しずれる (奥ほど動かない)
// 動き (2026-11-24 の声「ボタンやアニメーションにも凝ってほしい」): 開くと山がせり上がり、台紙が立ち、札が一枚ずつ配られる。
//   職を替えると、字が左から入り、判子が押され、武器が振り込まれる。決めの釦は一度目で「もう一度押して決める」になり、残り時間の帯が減っていく。
//   入りは減速 (ease out)、跳ねる所だけ少し行き過ぎて戻す。出は入りより短い。菱は漂う
// 島の画面には「あとで」を置かない: 職を選ぶまで島は進まず、街の職の間は渡し船の先なので、ほかに選ぶ所がない
// (2026-11-03 の声「最初に選ばなかったら、どこで選ぶの？ 後での項目いらなくない？」)。Esc では閉じられ、野営地にいれば REOPEN_MS のあとでまた開く (JobChoice.prompt)
// 中身は論理の 408x228 (1280x720・GUI 3 でも 1 倍で入る) に置き、窓に合わせて画素ちょうどで大きくする。黒い紙と山は窓の端まで
public class JobChoiceScreen extends Screen implements jp.revati.skyabyss.client.ui.TextBounded {
    // 島の画面を閉じてから、また開くまで (この間に Esc をもう一度押せばゲームのメニューが開く)
    static final long REOPEN_MS = 5000;
    private static long closedAt;
    static final int W = 408;
    static final int H = 228;
    private static final int ARM_TICKS = 80;
    // 職ごとの間合い (0 近く・1 中ほど・2 遠く) と難しさ (1..5)。並びは Job の並び。遊びの数値ではなく、選ぶ人への目安
    private static final int[][] STYLE = {
            {0, 1}, // 戦士: 壁。崩れにくく、始めやすい
            {0, 2}, // 鍛冶師: 近くで重く打つ
            {2, 3}, // 魔法使い: 遠くから強いが脆い
            {2, 3}, // 弓使い: 遠くから射抜き、罠で縛る
            {0, 4}, // 暗殺者: 速く強いが、当たると脆い
            {1, 3}}; // 呪術師: 仲間を支え、敵を崩す
    private final jp.revati.skyabyss.client.ui.UiFit fit = new jp.revati.skyabyss.client.ui.UiFit();

    private Job picked;
    private long openedAt;
    private long pickedAt;
    // 札ごとの持ち上がり (跳ねる。0..1 を行き過ぎる)
    private final float[] lift = new float[6];
    private final float[] liftV = new float[6];
    private long lastFrame;
    private boolean armed;
    private int armedTicks;
    private boolean ctaDown;
    // 決めた時刻 (0 = まだ)。決めると札と字が退き、選んだ札だけが残ってから閉じる
    private long decidedAt;
    private static final int LEAVE_MS = 700;
    private int lastHover = -1;
    // 撮影の見本: 開いて少ししたら決めた動きだけ見せる (送らない・閉じない。ShotRunner の job_choice_decide)
    private boolean demoDecide;
    // 撮影の見本: この番の技に乗せたことにする (-1 = しない。ShotRunner の job_choice_hover)
    private int demoHover = -1;
    // 退く動きの字の透け (毎こま決める)
    private float exitMul = 1f;
    private final boolean switching;
    // 一つ前に選んでいた職 (見せ絵を拭って替えるあいだ、下に残す)
    private Job prevPicked;

    public JobChoiceScreen() {
        this(false);
    }

    public JobChoiceScreen(boolean switching) {
        super(Component.translatable(switching ? "gui.skyabyss.job_room.title" : "gui.skyabyss.job_choice.title"));
        this.switching = switching;
    }

    private Job current() {
        Minecraft mc = Minecraft.getInstance();
        return mc.player == null ? null : Job.byId(jp.revati.skyabyss.rpg.skill.SkillManager.get(mc.player).curJob);
    }

    public JobChoiceScreen pick(Job job) {
        if (job != picked) {
            prevPicked = picked;
            pickedAt = clock();
        }
        picked = job;
        armed = false;
        return this;
    }

    public JobChoiceScreen demoHover(int k) {
        demoHover = k;
        return this;
    }

    public JobChoiceScreen demoDecide() {
        demoDecide = true;
        return this;
    }

    private void layout() {
        fit.fit(width, height, W, H, 3f);
    }

    @Override
    protected void init() {
        layout();
        if (openedAt == 0) {
            openedAt = clock();
            if (pickedAt == 0) {
                pickedAt = openedAt;
            }
        }
        if (switching) {
            addRenderableWidget(new Plate.Btn(PX + PW - 7 - 44, PY + 5, 44, 13, Component.translatable("gui.skyabyss.job_room.later"), b -> onClose(), false));
        }
    }

    private boolean ctaEnabled() {
        return picked != null && !(switching && picked == current());
    }

    private void press() {
        if (!ctaEnabled()) {
            return;
        }
        Minecraft mc = Minecraft.getInstance();
        if (!armed) {
            armed = true;
            armedTicks = ARM_TICKS;
            mc.getSoundManager().play(SimpleSoundInstance.forUI(jp.revati.skyabyss.registry.SeSounds.UI_BUTTON_CLICK.value(), 1.4f, 0.6f));
            return;
        }
        PacketDistributor.sendToServer(new JobChoosePayload(picked.id));
        mc.getSoundManager().play(SimpleSoundInstance.forUI(jp.revati.skyabyss.registry.SeSounds.PLAYER_LEVELUP.get(), 1.6f, 0.5f));
        decidedAt = clock();
        armed = false;
        liftV[picked.ordinal()] += 0.2f;
    }

    private void choose(int i) {
        Job j = Job.values()[i];
        if (j == picked) {
            return;
        }
        pick(j);
        liftV[i] += 0.12f;
        // 板の絵柄では、職ごとに高さの違う小さな澄んだ音
        Minecraft.getInstance().getSoundManager().play(SimpleSoundInstance.forUI(jp.revati.skyabyss.registry.SeSounds.AMETHYST_BLOCK_CHIME.get(), 0.8f + i * 0.09f, 0.55f));
    }

    @Override
    public void tick() {
        super.tick();
        if (armedTicks > 0 && --armedTicks == 0) {
            armed = false;
        }
        if (demoDecide && decidedAt == 0 && openedAt > 0 && clock() - openedAt > 900) {
            decidedAt = clock();
        }
        if (!demoDecide && decidedAt > 0 && clock() - decidedAt >= LEAVE_MS) {
            onClose();
        }
    }

    // ---------- 動きの道具 ----------
    private static float clamp01(float t) {
        return Math.max(0f, Math.min(1f, t));
    }

    // 減速して着く
    private static float out(float t) {
        t = clamp01(t);
        return 1f - (1f - t) * (1f - t) * (1f - t);
    }

    private float since(long from, long delay, int span) {
        return (clock() - from - delay) / (float) span;
    }

    // 開いてからの進み。開くときの段ごとの入り・光の走りはやめたので、いつも入りきった姿 (docs/design/56 の 2.1「動き」)
    private float open(long delay, int span) {
        return delay == 0 && span == 1 ? since(openedAt, 0, 1) : 1f;
    }

    // 職を替えてからの進み。替えたときの段ごとの入りもやめた (いつも入りきった姿)
    private float swap(long delay, int span) {
        return 1f;
    }

    // 決めてからの進み (まだなら 0)
    private float leave(long delay, int span) {
        return decidedAt == 0 ? 0f : since(decidedAt, delay, span);
    }

    // 字の色に透けを掛ける (0 だと Font が不透明と見なすので下限を置く)。決めたあとは退く分も掛ける
    private int fade(int rgb, float a) {
        int al = Math.max(6, Math.round(255 * clamp01(a) * exitMul));
        return (al << 24) | (rgb & 0xFFFFFF);
    }

    // 札の跳ね (ばね)。選んだ札は 1、乗せた札は 0.25、ほかは 0 へ
    private void stepLift(int hover) {
        long now = clock();
        float dt = lastFrame == 0 ? 0.016f : Math.min(0.05f, (now - lastFrame) / 1000f);
        lastFrame = now;
        Job[] jobs = Job.values();
        for (int i = 0; i < jobs.length; i++) {
            // 選んだ札だけ持ち上がる (乗せても浮かない。待っているあいだの波打ちもやめた)
            float target = jobs[i] == picked ? 1f : 0f;
            float k = 260f;
            float d = 20f;
            liftV[i] += ((target - lift[i]) * k - liftV[i] * d) * dt;
            lift[i] += liftV[i] * dt;
        }
    }

    // ---------- 当たり ----------
    // 札の左上 {x, y} (配られる動き・持ち上がりを含む)
    private float[] card(int i) {
        return new float[] {IX + i * JT_STEP, JT_Y};
    }

    private int cardAt(double mx, double my) {
        for (int i = 0; i < Job.values().length; i++) {
            float[] c = card(i);
            if (mx >= c[0] && mx < c[0] + JT_W && my >= c[1] && my < c[1] + JT_H) {
                return i;
            }
        }
        return -1;
    }

    private boolean overCta(double mx, double my) {
        return mx >= SC_X && mx < SC_X + SC_W && my >= PCTA_Y && my < PCTA_Y + PCTA_H;
    }

    @Override
    public boolean mouseClicked(double sx, double sy, int button) {
        double mx = fit.x(sx);
        double my = fit.y(sy);
        if (decidedAt > 0) {
            return true;
        }
        if (button == 0 && overCta(mx, my)) {
            ctaDown = true;
            return true;
        }
        int i = cardAt(mx, my);
        if (i >= 0) {
            choose(i);
            return true;
        }
        return super.mouseClicked(mx, my, button);
    }

    @Override
    public boolean mouseReleased(double sx, double sy, int button) {
        double mx = fit.x(sx);
        double my = fit.y(sy);
        if (ctaDown && button == 0) {
            ctaDown = false;
            if (overCta(mx, my)) {
                press();
            }
            return true;
        }
        return super.mouseReleased(mx, my, button);
    }

    @Override
    public boolean keyPressed(int key, int scan, int mods) {
        Job[] jobs = Job.values();
        if (decidedAt > 0) {
            return true;
        }
        if (key == GLFW.GLFW_KEY_LEFT || key == GLFW.GLFW_KEY_RIGHT) {
            int i = picked == null ? 0 : (picked.ordinal() + (key == GLFW.GLFW_KEY_LEFT ? jobs.length - 1 : 1)) % jobs.length;
            choose(i);
            return true;
        }
        if (key == GLFW.GLFW_KEY_ENTER || key == GLFW.GLFW_KEY_KP_ENTER) {
            press();
            return true;
        }
        return super.keyPressed(key, scan, mods);
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }

    @Override
    public void removed() {
        super.removed();
        if (!switching) {
            closedAt = clock();
        }
    }

    // 島の画面をまた開いてよいか (閉じてから REOPEN_MS たった)
    static boolean mayReopen() {
        return clock() - closedAt >= REOPEN_MS;
    }

    @Override
    public void render(GuiGraphics g, int screenX, int screenY, float partialTick) {
        layout();
        renderPick(g, screenX, screenY, partialTick);
    }

    // ================= PA「人物と札の列」(docs/review/ui_pick/PICK.md の「決まり」。Clair Obscur・Slay the Spire) =================
    // 後ろは世界のまま (少しだけ沈める)。左上に題・職の名・役目の一行・間合いと難しさ・始めの武器と技 (縁取りの字で世界の上にじか)、
    // 右に自分の姿を大きく、下に六枚の札 (始めの武器と名。選んだ札は持ち上がる)、右下に決めの釦を一つ。皮は場所で替わる (PlaceSkin.here)
    private final jp.revati.skyabyss.client.ui.PlaceSkin skin = jp.revati.skyabyss.client.ui.PlaceSkin.here();
    private static final int WHITE = 0xF4F0E6, GREY = 0xB8B4AA;

    private void say(GuiGraphics g, Component c, int x, int y, int rgb) {
        jp.revati.skyabyss.client.ui.PlaceSkin.outlined(g, font, c, x, y, rgb);
    }

    private void renderPick(GuiGraphics g, int screenX, int screenY, float partialTick) {
        g.fill(0, 0, width, height, 0x50080A10);
        Minecraft mc = Minecraft.getInstance();
        int mouseX = (int) Math.floor(fit.x(screenX));
        int mouseY = (int) Math.floor(fit.y(screenY));
        int hover = decidedAt > 0 ? -1 : cardAt(mouseX, mouseY);
        if (hover != lastHover && hover >= 0) {
            mc.getSoundManager().play(SimpleSoundInstance.forUI(jp.revati.skyabyss.registry.SeSounds.UI_BUTTON_CLICK.value(), 2.0f, 0.12f));
        }
        lastHover = hover;
        stepLift(hover);
        // 自分の姿 (右に大きく。字と札の後ろ)
        if (mc.player != null) {
            int[] r = fit.screenRect(SC_X - 30, SC_Y, SC_W + 30, SC_H);
            int size = Math.round(64 * fit.scale());
            InventoryScreen.renderEntityInInventoryFollowsMouse(g, r[0], r[1], r[0] + r[2], r[1] + r[3], size, 0.0625f, screenX, screenY, mc.player);
        }
        g.pose().pushPose();
        g.pose().translate(0, 0, 200);
        fit.begin(g);
        // 題と、右上の添え (替えられること / 使った点)
        say(g, title, IX, 12, GREY);
        if (switching) {
            if (picked != null) {
                int spent = mc.player == null ? 0 : jp.revati.skyabyss.rpg.skill.SkillManager.get(mc.player).nodeSpent(picked);
                Component foot = Component.translatable("gui.skyabyss.job_room.points_short", spent);
                say(g, foot, W - 70 - font.width(foot), 12, GREY);
            }
        } else {
            Component foot = Component.translatable("gui.skyabyss.job_choice.switch_short");
            say(g, foot, W - 12 - font.width(foot), 12, GREY);
        }
        if (picked == null) {
            int y = 34;
            for (net.minecraft.util.FormattedCharSequence line : TextWrap.split(font, Component.translatable(switching ? "gui.skyabyss.job_room.lead" : "gui.skyabyss.job_choice.lead"), 240)) {
                jp.revati.skyabyss.client.ui.PlaceSkin.outlined(g, font, Component.literal(seqText(line)), IX, y, WHITE);
                y += 12;
            }
            say(g, Component.translatable("gui.skyabyss.job_choice.pick_short"), IX, y + 6, GREY);
        } else {
            renderPickInfo(g, mouseX, mouseY);
        }
        renderPickCards(g, hover);
        renderPickCta(g, mouseX, mouseY, partialTick);
        for (net.minecraft.client.gui.components.Renderable r : renderables) {
            r.render(g, mouseX, mouseY, partialTick);
        }
        fit.end(g);
        g.pose().popPose();
    }

    private static String seqText(net.minecraft.util.FormattedCharSequence seq) {
        StringBuilder sb = new StringBuilder();
        seq.accept((i, style, cp) -> {
            sb.appendCodePoint(cp);
            return true;
        });
        return sb.toString();
    }

    // 左上: 職の名 (職の色)・木の名・役目・間合いと難しさ・始めの武器・使える技
    private void renderPickInfo(GuiGraphics g, int mouseX, int mouseY) {
        int[] style = STYLE[Math.min(picked.ordinal(), STYLE.length - 1)];
        int acHi = Plate.job(picked.ordinal()).hi() & 0xFFFFFF;
        Component name = Component.translatable(picked.nameKey());
        say(g, name, IX, 30, acHi);
        say(g, Component.literal("（" + Component.translatable(picked.tree.nameKey()).getString() + "）"), IX + font.width(name) + 4, 30, GREY);
        int y = 46;
        for (net.minecraft.util.FormattedCharSequence line : TextWrap.split(font, Component.translatable(picked.nameKey() + ".role"), 250)) {
            say(g, Component.literal(seqText(line)), IX, y, WHITE);
            y += 11;
        }
        y += 4;
        String[] marks = {"near", "mid", "far"};
        Component rl = Component.translatable("gui.skyabyss.job_choice.range");
        say(g, rl, IX, y, GREY);
        say(g, Component.translatable("gui.skyabyss.job_choice.range." + marks[style[0]]), IX + 52, y, WHITE);
        y += 12;
        say(g, Component.translatable("gui.skyabyss.job_choice.rate.difficulty"), IX, y, GREY);
        for (int k = 0; k < 5; k++) {
            int x = IX + 52 + k * 9;
            g.fill(x - 1, y, x + 7, y + 8, 0xFF0C0A08);
            g.fill(x, y + 1, x + 6, y + 7, 0xFF000000 | (k < style[1] ? acHi : 0x3A3A44));
        }
        y += 16;
        // 始めの武器 (2 倍) と名
        net.minecraft.world.item.ItemStack w = JobChoice.starter(picked);
        g.pose().pushPose();
        g.pose().translate(IX, y, 0);
        g.pose().scale(2f, 2f, 1f);
        g.renderItem(w, 0, 0);
        g.pose().popPose();
        say(g, Component.translatable("gui.skyabyss.job_choice.starter"), IX + 38, y + 6, GREY);
        say(g, Component.literal(w.getHoverName().getString()), IX + 38, y + 18, WHITE);
        y += 40;
        // 使える技 (絵だけ。最初に覚える技は差し色の縁。乗せると名)
        List<Skill> actives = new ArrayList<>();
        for (Skill s : Skill.inTree(picked.tree)) {
            if (s.active && !s.keystone()) {
                actives.add(s);
            }
        }
        actives.sort(java.util.Comparator.comparingInt((Skill s) -> s.tier).thenComparingInt(s -> s.column));
        Skill first = JobChoice.firstSkill(picked);
        Skill tip = null;
        for (int k = 0; k < actives.size() && k < 12; k++) {
            Skill s = actives.get(k);
            int x = IX + k * 20;
            boolean hot = mouseX >= x && mouseX < x + 18 && mouseY >= y && mouseY < y + 18;
            g.fill(x - 1, y - 1, x + 19, y + 19, 0xFF000000 | (s == first ? skin.choiceAcc : 0x0C0A08));
            SkillHud.drawIcon(g, s.iconIndex(), x, y, 18);
            if (hot) {
                tip = s;
            }
        }
        if (tip != null) {
            say(g, Component.translatable(tip.nameKey()), IX, y + 22, WHITE);
        } else if (first != null) {
            say(g, Component.translatable("gui.skyabyss.job_choice.first_named", Component.translatable(first.nameKey())), IX, y + 22, GREY);
        }
    }

    // 下の札の列: 始めの武器 (2 倍) と名。選んだ札は持ち上がり、縁が差し色。いまの職には金の菱
    private void renderPickCards(GuiGraphics g, int hover) {
        Job cur = switching ? current() : null;
        Job[] jobs = Job.values();
        for (int i = 0; i < jobs.length; i++) {
            Job j = jobs[i];
            boolean on = j == picked;
            int x = IX + i * JT_STEP;
            int y = JT_Y - Math.round(Mth.clamp(lift[i], 0f, 1.15f) * 8f);
            skin.card(g, x, y, JT_W, JT_H, on, i == hover, 80 + i);
            int jc = Plate.job(i).hi() & 0xFFFFFF;
            g.fill(x + 4, y + 3, x + JT_W - 4, y + 5, 0xFF000000 | jc);
            g.pose().pushPose();
            g.pose().translate(x + (JT_W - 32) / 2f, y + 7, 0);
            g.pose().scale(2f, 2f, 1f);
            g.renderItem(JobChoice.starter(j), 0, 0);
            g.pose().popPose();
            Component name = Component.translatable(j.nameKey());
            g.pose().pushPose();
            g.pose().translate(0, 0, 250);
            jp.revati.skyabyss.client.ui.FitText.drawCentered(g, font, name, x + JT_W / 2, y + JT_H - 11, JT_W - 4, 0xFF000000 | (on ? skin.acc : skin.ink), false);
            if (j == cur) {
                Plate.gem(g, x + JT_W - 6, y + 8, 2, 0xFFF2C47C);
            }
            g.pose().popPose();
        }
    }

    // 決めの釦 (一つ)。一度目で「もう一度押して決める」になり、残り時間の帯が減る
    private void renderPickCta(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        boolean enabled = ctaEnabled();
        boolean over = overCta(mouseX, mouseY);
        boolean decided = decidedAt > 0;
        String key = decided ? "gui.skyabyss.job_choice.decided"
                : switching && picked != null && picked == current() ? "gui.skyabyss.job_room.same"
                : armed ? (switching ? "gui.skyabyss.job_room.confirm" : "gui.skyabyss.job_choice.confirm")
                : switching ? "gui.skyabyss.job_room.switch_btn" : "gui.skyabyss.job_choice.start";
        int dy = ctaDown && over ? 1 : 0;
        skin.card(g, SC_X, PCTA_Y + dy, SC_W, PCTA_H, enabled && (armed || over), over && enabled, 90);
        Component label = Component.translatable(key);
        int c = !enabled ? skin.soft : armed || over ? skin.acc : skin.ink;
        jp.revati.skyabyss.client.ui.FitText.drawCentered(g, font, label, SC_X + SC_W / 2, PCTA_Y + dy + 6, SC_W - 8, 0xFF000000 | c, false);
        if (armed) {
            float left = (armedTicks - partialTick) / ARM_TICKS;
            int bw = Math.round((SC_W - 8) * clamp01(left));
            g.fill(SC_X + 4, PCTA_Y + PCTA_H - 4, SC_X + 4 + bw, PCTA_Y + PCTA_H - 3, 0xFF000000 | skin.acc);
        }
    }

    // ================= 画素の板の絵柄 (部品は client/ui/Plate) =================
    // 真ん中に板を一枚 (後ろの景色はぼかして見せる)。上 = 見出し、左 = 職の名・役目・目盛り・技の升、左下 = 六つの職の升、
    // 右 = 見せ絵の窓 (止まった月と自分の姿と始めの武器)、その下に決めの釦。
    // 動き: 板が浮かび上がる → 見出しの線を光が渡る → 窓が上下に開く → 中身が左から順に出る。職を替えると窓の絵が左から拭われて替わり、
    //   字が入り直す。決めると縁を光が一周して、板が消える
    private static final int PX = 14;
    private static final int PY = 12;
    private static final int PW = 380;
    private static final int PH = 204;
    private static final int HEAD = 22;
    private static final int IX = 16;
    private static final int JT_Y = 166;
    private static final int JT_W = 44;
    private static final int JT_H = 50;
    private static final int JT_STEP = 48;
    private static final int SC_X = 300;
    private static final int SC_Y = 16;
    private static final int SC_W = 98;
    private static final int SC_H = 146;
    private static final int PCTA_Y = 194;
    private static final int PCTA_H = 20;
    // またたく星 (見せ絵の中の場所。Plate.showcase の星の並びから)
    private static final int[][] TWINKLE = {{62, 9}, {104, 12}, {96, 38}, {112, 55}};
    // 板の全体の濃さ (開く・閉じる)
    private float base = 1f;

    // 動きの時計。slow を 2 以上にすると、その分だけ動きがゆっくりになる (撮影で動きの途中を撮るため。台本の uislow)
    public static int slow = 1;

    private static long clock() {
        return net.minecraft.Util.getMillis() / Math.max(1, slow);
    }

    // これから描く絵・字・塗りの濃さ (板の濃さを掛ける)
    private void tex(GuiGraphics g, float a) {
        Plate.fade(g, base * clamp01(a));
    }

    // ずらす量を画面の画素ちょうどに
    private float snap(float v) {
        float u = fit.pixelUnit();
        return Math.round(v * u) / u;
    }

    // 窓の座標で切り抜く (変換を掛けずに渡す)
    private static void clip(GuiGraphics g, int x0, int y0, int x1, int y1) {
        g.pose().pushPose();
        g.pose().setIdentity();
        g.enableScissor(x0, y0, Math.max(x0, x1), Math.max(y0, y1));
        g.pose().popPose();
    }

    private static int ink(int rgb, float a) {
        return (Math.max(6, Math.round(255 * clamp01(a))) << 24) | (rgb & 0xFFFFFF);
    }


    @Override
    public int[] textBounds() {
        layout();
        return fit.screenRect(0, 0, W, H);
    }
}
