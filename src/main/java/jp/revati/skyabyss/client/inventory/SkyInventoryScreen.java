package jp.revati.skyabyss.client.inventory;

import java.util.ArrayList;
import java.util.List;

import jp.revati.skyabyss.SkyAbyss;
import jp.revati.skyabyss.client.ui.PlaceSkin;
import jp.revati.skyabyss.item.accessory.AccessorySlots;
import jp.revati.skyabyss.lore.LoreWrap;
import jp.revati.skyabyss.rpg.Growth;
import jp.revati.skyabyss.rpg.GrowthData;
import jp.revati.skyabyss.rpg.GrowthRules;
import jp.revati.skyabyss.rpg.skill.Job;
import jp.revati.skyabyss.rpg.skill.Skill;
import jp.revati.skyabyss.rpg.skill.SkillData;
import jp.revati.skyabyss.rpg.skill.SkillManager;
import jp.revati.skyabyss.rpg.skill.SkillRules;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.AbstractButton;
import net.minecraft.client.gui.narration.NarrationElementOutput;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.client.gui.screens.inventory.InventoryScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.InventoryMenu;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ScreenEvent;

// 持ち物の画面。組み方は ID「小さな箱」(docs/review/ui_inv/INV.md の「決まり」。Stardew・バニラ): 世界がいちばん見える小さな箱を真ん中に、左右に小さな札。
//   真ん中の箱: バニラと同じ枠の位置 (防具 4・人形・袋 27・手もと 9)。作業台はない。人物の右 (もと作業台の場所) に装飾 3 と技の枠 4 (見るだけ)、逆手は人物の右下。
//   左の札: 名前・Lv と職・経験・体力・マナ・攻撃・守り・攻撃の速さ・足の速さ。下にいつも鐘銭 (袋と持ち物の合計)。
//   右の札: 品に指を置けば R1 (選んだ品: 絵・名・種類・説明)、技の枠に置けば R5 (技の説明: 名・型・マナ・待ち・効果)。何にも置いていなければ利き手の品。
// 皮 (色・面の材料・縁の飾り) は自分の立つ場所で替わる (client/ui/PlaceSkin.here)。入れ物はバニラと同じ (InventoryMenu)。
// つまみ (持ち物・旅袋・封印の箱) は箱の上の縁の耳。クリエイティブはバニラの画面のまま
@EventBusSubscriber(modid = SkyAbyss.MODID, value = Dist.CLIENT)
public class SkyInventoryScreen extends AbstractContainerScreen<InventoryMenu> implements jp.revati.skyabyss.client.ui.TextBounded {
    static final ResourceLocation ACC_TEXTURE = ResourceLocation.fromNamespaceAndPath(SkyAbyss.MODID, "textures/gui/accessory/accessory.png");
    static final int CORE_H = 166;
    // 技の枠 (真ん中の箱の中、装飾の下)
    static final int SKILL_X = 98, SKILL_Y = 52, SKILL_DX = 18;
    private static final int OFF = -10000;
    private static final int RED = 0xD03A4A;
    private final Player player;
    private int[][] saved;
    private PlaceSkin skin = PlaceSkin.here();

    public SkyInventoryScreen(Player player) {
        super(player.inventoryMenu, player.getInventory(), Component.translatable("skyabyss_gear.screen.tab_inventory"));
        this.player = player;
        imageWidth = GearPanel.W;
        imageHeight = GearPanel.H;
    }

    @SubscribeEvent
    static void onOpening(ScreenEvent.Opening event) {
        Minecraft mc = Minecraft.getInstance();
        if (event.getNewScreen() instanceof InventoryScreen && mc.player != null && mc.gameMode != null && !mc.gameMode.hasInfiniteItems()) {
            event.setNewScreen(new SkyInventoryScreen(mc.player));
        }
    }

    @Override
    protected void init() {
        super.init();
        skin = PlaceSkin.here();
        place();
        GearPanel.addTabs(this::addRenderableWidget, () -> leftPos, () -> topPos, 0, () -> skin);
        ProfileButton profile = new ProfileButton();
        profile.place();
        addRenderableWidget(profile);
    }

    // 枠の置き場 (バニラの持ち物の画面と同じ。真ん中の板の左上から): 0 できる物・1〜4 クラフト (外へ)、5〜8 防具、9〜35 袋、36〜44 手もと、
    // 45 逆手、46〜48 装飾 (作業台の場所)
    private void place() {
        if (saved == null) {
            saved = new int[menu.slots.size()][];
            for (int i = 0; i < saved.length; i++) {
                saved[i] = new int[] {menu.slots.get(i).x, menu.slots.get(i).y};
            }
        }
        int cx = GearPanel.CORE_X;
        int cy = GearPanel.CORE_Y;
        for (int i = 0; i < menu.slots.size(); i++) {
            Slot s = menu.slots.get(i);
            if (i <= 4) {
                s.x = OFF;
                s.y = OFF;
            } else if (i <= 8) {
                s.x = cx + 8;
                s.y = cy + 8 + (i - 5) * 18;
            } else if (i <= 35) {
                s.x = cx + 8 + (i - 9) % 9 * 18;
                s.y = cy + 84 + (i - 9) / 9 * 18;
            } else if (i <= 44) {
                s.x = cx + 8 + (i - 36) * 18;
                s.y = cy + 142;
            } else if (i == 45) {
                s.x = cx + 77;
                s.y = cy + 62;
            } else if (AccessorySlots.isAccessory(i)) {
                int a = i - AccessorySlots.FIRST;
                s.x = cx + AccessorySlots.X[a];
                s.y = cy + AccessorySlots.Y;
            }
        }
    }

    // バニラの画面 (クリエイティブに替えたときなど) のために、置き場を戻す
    @Override
    public void removed() {
        if (saved != null) {
            for (int i = 0; i < saved.length && i < menu.slots.size(); i++) {
                menu.slots.get(i).x = saved[i][0];
                menu.slots.get(i).y = saved[i][1];
            }
            saved = null;
        }
        super.removed();
    }

    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        super.render(g, mouseX, mouseY, partialTick);
        // 品の説明は右の札に出す。右の札に入りきらない長い説明だけ、いつもの札も出す
        if (menu.getCarried().isEmpty() && hoveredSlot != null && hoveredSlot.hasItem() && !fitsRight(hoveredSlot.getItem())) {
            renderTooltip(g, mouseX, mouseY);
        }
    }

    // 世界は見せたまま、少しだけ沈める
    @Override
    public void renderBackground(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        g.fill(0, 0, width, height, 0x40080A10);
        // AbstractContainerScreen.renderBackground は板 (renderBg) もここで描く
        renderBg(g, partialTick, mouseX, mouseY);
    }

    @Override
    protected void renderBg(GuiGraphics g, float partialTick, int mouseX, int mouseY) {
        g.pose().pushPose();
        g.pose().translate(leftPos, topPos, 0);
        int cx = GearPanel.CORE_X;
        int cy = GearPanel.CORE_Y;
        jp.revati.skyabyss.client.ui.Golden.Box l = GearPanel.left(CORE_H);
        jp.revati.skyabyss.client.ui.Golden.Box r = GearPanel.right(CORE_H);
        skin.box(g, l.x(), l.y(), l.w(), l.h(), 13);
        skin.box(g, r.x(), r.y(), r.w(), r.h(), 17);
        skin.box(g, cx, cy, GearPanel.CORE_W, CORE_H, 19);
        drawSelf(g, font);
        // 枠
        for (Slot s : menu.slots) {
            if (s.x > OFF && s.isActive()) {
                slot(g, s.x - 1, s.y - 1);
            }
        }
        // 選んでいる手もとの枠
        int sel = cx + 8 + player.getInventory().selected * 18;
        outline(g, sel - 2, cy + 140, 20, 20, skin.sel);
        // 人形の窓
        g.fill(cx + 26, cy + 8, cx + 75, cy + 78, 0xFF000000 | mix(skin.face, skin.edge, 0.55f));
        // 装飾の 3 枠 (空の枠には印。護符 = 首飾り、装飾 = 輪) と技の枠 4 (見るだけ)
        g.drawString(font, Component.translatable("skyabyss_gear.screen.title"), cx + AccessorySlots.X[0], cy + 11, 0xFF000000 | skin.soft, false);
        for (int a = 0; a < AccessorySlots.SIZE; a++) {
            int x = cx + AccessorySlots.X[a];
            int y = cy + AccessorySlots.Y;
            if (menu.getSlot(AccessorySlots.FIRST + a).getItem().isEmpty()) {
                g.setColor(1f, 1f, 1f, 0.45f);
                g.blit(ACC_TEXTURE, x, y, 16, 16, a == 0 ? 0 : 40, 380, 32, 32, 512, 512);
                g.setColor(1f, 1f, 1f, 1f);
            }
        }
        g.drawString(font, Component.translatable("gui.skyabyss.gear.skills"), cx + SKILL_X, cy + SKILL_Y - 10, 0xFF000000 | skin.soft, false);
        SkillData sd = SkillManager.get(player);
        int hoverSkill = skillAt(mouseX, mouseY);
        for (int i = 0; i < 4; i++) {
            int x = cx + SKILL_X + i * SKILL_DX;
            int y = cy + SKILL_Y;
            slot(g, x - 1, y - 1);
            Skill s = i < sd.slotCount() ? sd.slot(i) : null;
            if (s != null) {
                jp.revati.skyabyss.rpg.client.skill.SkillHud.drawIcon(g, jp.revati.skyabyss.rpg.skill.SkillChanges.icon(player, s), x, y);
            }
            if (i == hoverSkill) {
                outline(g, x - 1, y - 1, 18, 18, skin.sel);
            }
        }
        // 袋の数 (人形の右下、袋の上)
        int used = 0;
        for (int i = 9; i < 36; i++) {
            if (!player.getInventory().items.get(i).isEmpty()) {
                used++;
            }
        }
        String count = used + " / 27";
        g.drawString(font, count, cx + 168 - font.width(count), cy + 73, 0xFF000000 | skin.soft, false);
        drawRight(g, font, mouseX, mouseY);
        g.pose().popPose();
        InventoryScreen.renderEntityInInventoryFollowsMouse(g, leftPos + cx + 26, topPos + cy + 8, leftPos + cx + 75, topPos + cy + 78, 30, 0.0625f, mouseX, mouseY, player);
    }

    private void slot(GuiGraphics g, int x, int y) {
        g.fill(x, y, x + 18, y + 18, 0xFF000000 | mix(skin.face, skin.edge, 0.45f));
        g.fill(x + 1, y + 1, x + 17, y + 17, 0xFF000000 | mix(skin.face, skin.edge, 0.22f));
        g.fill(x + 1, y + 1, x + 17, y + 2, 0xFF000000 | mix(skin.face, skin.edge, 0.35f));
    }

    private static void outline(GuiGraphics g, int x, int y, int w, int h, int c) {
        int col = 0xFF000000 | c;
        g.fill(x, y, x + w, y + 1, col);
        g.fill(x, y + h - 1, x + w, y + h, col);
        g.fill(x, y, x + 1, y + h, col);
        g.fill(x + w - 1, y, x + w, y + h, col);
    }

    // 技の枠の番号 (画面の座標。-1 = なし)
    private int skillAt(double mx, double my) {
        int x0 = leftPos + GearPanel.CORE_X + SKILL_X;
        int y0 = topPos + GearPanel.CORE_Y + SKILL_Y;
        if (my < y0 || my >= y0 + 16 || mx < x0 || mx >= x0 + 4 * SKILL_DX) {
            return -1;
        }
        return (int) ((mx - x0) / SKILL_DX);
    }

    // ---------------------------------------------------------------- 左の札
    private void drawSelf(GuiGraphics g, Font font) {
        jp.revati.skyabyss.client.ui.Golden.Box b = GearPanel.left(CORE_H);
        int x = b.x() + 9;
        int w = b.w() - 18;
        int y = b.y() + 9;
        GrowthData data = Growth.get(player);
        SkillData sd = SkillManager.get(player);
        g.drawString(font, player.getName(), x, y, 0xFF000000 | skin.acc, false);
        y += 11;
        Job job = sd.curJob == null || sd.curJob.isEmpty() ? null : Job.byId(sd.curJob);
        Component lv = job == null ? Component.translatable("gui.skyabyss.growth.hud_level", data.level)
                : Component.translatable("gui.skyabyss.growth.hud_level", data.level).append(" ").append(Component.translatable(job.nameKey()));
        jp.revati.skyabyss.client.ui.FitText.draw(g, font, lv, x, y, w, 0xFF000000 | skin.ink, false);
        y += 13;
        boolean top = data.level >= GrowthRules.MAX_LEVEL;
        float xf = top ? 1f : (float) data.xp / Math.max(1, data.xpNeed());
        bar(g, font, "gui.skyabyss.gear.xp", x, y, w, xf, 0xE8B848, Math.round(Mth.clamp(xf, 0f, 1f) * 100) + "%");
        y += 15;
        float max = Math.max(1f, player.getMaxHealth());
        float hp = Mth.clamp(player.getHealth(), 0f, max);
        bar(g, font, "gui.skyabyss.gear.hp", x, y, w, hp / max, 0xD45864,
                (int) Math.ceil(jp.revati.skyabyss.Hp.shown(hp) - 1e-4) + "/" + (int) Math.ceil(jp.revati.skyabyss.Hp.shown(max) - 1e-4));
        y += 15;
        double maxMana = SkillManager.maxMana(player);
        double mana = Mth.clamp(Math.max(0, sd.mana), 0, Math.max(0, maxMana));
        bar(g, font, "gui.skyabyss.gear.mana", x, y, w, maxMana <= 0 ? 0f : (float) (mana / maxMana), 0x3C82D2,
                (int) Math.floor(mana) + "/" + (int) Math.ceil(maxMana));
        y += 16;
        rule(g, x, w, y);
        y += 5;
        stat(g, font, "gui.skyabyss.gear.attack", Integer.toString((int) Math.round(jp.revati.skyabyss.Hp.shown(player.getAttributeValue(Attributes.ATTACK_DAMAGE)))), x, y, w);
        y += 11;
        stat(g, font, "gui.skyabyss.gear.armor", Integer.toString(player.getArmorValue()), x, y, w);
        y += 11;
        stat(g, font, "gui.skyabyss.gear.attack_speed", String.format("%.1f", player.getAttributeValue(Attributes.ATTACK_SPEED)), x, y, w);
        y += 11;
        stat(g, font, "gui.skyabyss.gear.move_speed", Math.round(player.getAttributeValue(Attributes.MOVEMENT_SPEED) / 0.1 * 100) + "%", x, y, w);
        // 鐘銭 (いつも左の札の下。袋と持ち物の合計)
        int cy = b.y() + b.h() - 22;
        rule(g, x, w, cy - 3);
        int coins = jp.revati.skyabyss.pouch.Pouch.countAll(player, jp.revati.skyabyss.facility.FacilitySetup.BELL_COIN.get());
        g.pose().pushPose();
        g.pose().translate(x, cy + 2, 0);
        g.pose().scale(10f / 16f, 10f / 16f, 1f);
        g.renderItem(new ItemStack(jp.revati.skyabyss.facility.FacilitySetup.BELL_COIN.get()), 0, 0);
        g.pose().popPose();
        g.drawString(font, Component.translatable("gui.skyabyss.gear.coins"), x + 13, cy + 3, 0xFF000000 | skin.soft, false);
        String c = String.format("%,d", coins);
        g.drawString(font, c, x + w - font.width(c), cy + 3, 0xFF000000 | skin.acc, false);
    }

    private void bar(GuiGraphics g, Font font, String key, int x, int y, int w, float frac, int color, String text) {
        g.drawString(font, Component.translatable(key), x, y, 0xFF000000 | skin.soft, false);
        g.drawString(font, text, x + w - font.width(text), y, 0xFF000000 | skin.ink, false);
        int by = y + 10;
        g.fill(x, by, x + w, by + 4, 0xFF000000 | skin.edge);
        int fill = Math.round((w - 2) * Mth.clamp(frac, 0f, 1f));
        if (fill > 0) {
            g.fill(x + 1, by + 1, x + 1 + fill, by + 3, 0xFF000000 | color);
        }
    }

    private void rule(GuiGraphics g, int x, int w, int y) {
        for (int i = 0; i < w; i += 2) {
            g.fill(x + i, y, x + i + 1, y + 1, 0xFF000000 | mix(skin.face, skin.edge, 0.4f));
        }
    }

    private void stat(GuiGraphics g, Font font, String key, String value, int x, int y, int w) {
        g.drawString(font, Component.translatable(key), x, y, 0xFF000000 | skin.soft, false);
        g.drawString(font, value, x + w - font.width(value), y, 0xFF000000 | skin.ink, false);
    }

    // ---------------------------------------------------------------- 右の札 (R1 選んだ品 / R5 技の説明)
    private static final int RIGHT_LINES = 10;

    private boolean fitsRight(ItemStack s) {
        return rightLines(s).size() <= RIGHT_LINES;
    }

    // 品の説明の行 (1 行目の名と 2 行目の種類は別に出すので、3 行目から。右の札の幅で折り返す)
    private List<String> rightLines(ItemStack s) {
        List<Component> tip = Screen.getTooltipFromItem(Minecraft.getInstance(), s);
        List<String> out = new ArrayList<>();
        int w = GearPanel.WING - 18;
        for (int i = 2; i < tip.size(); i++) {
            String t = tip.get(i).getString();
            if (t.isBlank()) {
                if (!out.isEmpty() && !out.get(out.size() - 1).isEmpty()) {
                    out.add("");
                }
                continue;
            }
            out.addAll(LoreWrap.wrap(t, w, font::width));
        }
        while (!out.isEmpty() && out.get(out.size() - 1).isEmpty()) {
            out.remove(out.size() - 1);
        }
        return out;
    }

    private void drawRight(GuiGraphics g, Font font, int mouseX, int mouseY) {
        jp.revati.skyabyss.client.ui.Golden.Box b = GearPanel.right(CORE_H);
        int x = b.x() + 9;
        int w = b.w() - 18;
        int y = b.y() + 9;
        int sk = skillAt(mouseX, mouseY);
        if (sk >= 0) {
            drawSkill(g, font, sk, x, y, w);
            return;
        }
        ItemStack s = hoveredSlot != null && hoveredSlot.hasItem() ? hoveredSlot.getItem() : player.getMainHandItem();
        if (s.isEmpty()) {
            jp.revati.skyabyss.client.ui.FitText.draw(g, font, Component.translatable("gui.skyabyss.gear.pick_hint"), x, y + 2, w, 0xFF000000 | skin.soft, false);
            return;
        }
        g.renderItem(s, x, y);
        List<Component> tip = Screen.getTooltipFromItem(Minecraft.getInstance(), s);
        jp.revati.skyabyss.client.ui.FitText.draw(g, font, Component.literal(s.getHoverName().getString()), x + 20, y, w - 20, 0xFF000000 | skin.acc, false);
        if (tip.size() > 1) {
            jp.revati.skyabyss.client.ui.FitText.draw(g, font, Component.literal(tip.get(1).getString()), x + 20, y + 10, w - 20, 0xFF000000 | skin.soft, false);
        }
        y += 24;
        List<String> lines = rightLines(s);
        for (int i = 0; i < lines.size() && i < RIGHT_LINES; i++) {
            g.drawString(font, lines.get(i), x, y, 0xFF000000 | skin.ink, false);
            y += 10;
        }
    }

    private void drawSkill(GuiGraphics g, Font font, int i, int x, int y, int w) {
        SkillData sd = SkillManager.get(player);
        Skill s = i < sd.slotCount() ? sd.slot(i) : null;
        String key = i < jp.revati.skyabyss.rpg.client.skill.SkillClientSetup.SLOT_KEYS.length
                ? jp.revati.skyabyss.rpg.client.skill.SkillClientSetup.SLOT_KEYS[i].getTranslatedKeyMessage().getString() : "";
        if (s == null) {
            jp.revati.skyabyss.client.ui.FitText.draw(g, font, Component.translatable("gui.skyabyss.gear.skill_empty", key), x, y + 2, w, 0xFF000000 | skin.soft, false);
            return;
        }
        int rank = Math.max(1, sd.rank(s));
        jp.revati.skyabyss.rpg.client.skill.SkillHud.drawIcon(g, jp.revati.skyabyss.rpg.skill.SkillChanges.icon(player, s), x, y);
        jp.revati.skyabyss.client.ui.FitText.draw(g, font, Component.translatable(s.nameKey()), x + 20, y, w - 20, 0xFF000000 | skin.acc, false);
        jp.revati.skyabyss.client.ui.FitText.draw(g, font, Component.translatable("gui.skyabyss.gear.skill_key", key, rank), x + 20, y + 10, w - 20, 0xFF000000 | skin.soft, false);
        y += 24;
        String cost = Component.translatable("gui.skyabyss.gear.skill_cost", SkillRules.manaCost(s, rank),
                String.format("%.1f", SkillRules.cooldownTicks(s, rank) / 20.0)).getString();
        g.drawString(font, cost, x, y, 0xFF000000 | skin.ink, false);
        y += 13;
        List<String> lines = LoreWrap.wrap(Component.translatable(s.effectKey(), SkillRules.describeArgs(s, rank)).getString(), w, font::width);
        for (int k = 0; k < lines.size() && k < RIGHT_LINES - 1; k++) {
            g.drawString(font, lines.get(k), x, y, 0xFF000000 | skin.ink, false);
            y += 10;
        }
    }

    private static int mix(int a, int b, float t) {
        int r = Math.round(((a >> 16) & 255) * (1 - t) + ((b >> 16) & 255) * t);
        int gg = Math.round(((a >> 8) & 255) * (1 - t) + ((b >> 8) & 255) * t);
        int bl = Math.round((a & 255) * (1 - t) + (b & 255) * t);
        return (r << 16) | (gg << 8) | bl;
    }

    @Override
    protected void renderLabels(GuiGraphics g, int mouseX, int mouseY) {
    }

    @Override
    public int[] textBounds() {
        return new int[] {leftPos, topPos, imageWidth, GearPanel.CORE_Y + CORE_H};
    }

    // 撮影用: 皮を替えて見る
    public void showSkin(String key) {
        skin = PlaceSkin.of(key);
    }

    // プロフィールを開く釦 (右の札の下)
    private final class ProfileButton extends AbstractButton {
        ProfileButton() {
            super(0, 0, GearPanel.WING - 18, 14, Component.translatable("gui.skyabyss.profile.title"));
        }

        private void place() {
            jp.revati.skyabyss.client.ui.Golden.Box r = GearPanel.right(CORE_H);
            setX(leftPos + r.x() + 9);
            setY(topPos + r.bottom() - 9 - 14);
        }

        @Override
        public void onPress() {
            jp.revati.skyabyss.endgame.client.ProfileScreen.open();
        }

        @Override
        protected void renderWidget(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
            place();
            boolean hot = isHoveredOrFocused();
            skin.card(g, getX(), getY(), getWidth(), getHeight(), false, hot, 61);
            Component m = getMessage();
            g.drawString(font, m, getX() + (getWidth() - font.width(m)) / 2, getY() + 3, 0xFF000000 | (hot ? skin.acc : skin.ink), false);
        }

        @Override
        public boolean isMouseOver(double mouseX, double mouseY) {
            place();
            return super.isMouseOver(mouseX, mouseY);
        }

        @Override
        protected void updateWidgetNarration(NarrationElementOutput output) {
            defaultButtonNarrationText(output);
        }
    }
}
