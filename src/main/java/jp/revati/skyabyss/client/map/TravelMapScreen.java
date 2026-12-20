package jp.revati.skyabyss.client.map;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

import org.jetbrains.annotations.Nullable;

import com.mojang.math.Axis;

import jp.revati.skyabyss.Config;
import jp.revati.skyabyss.SkyAbyss;
import jp.revati.skyabyss.client.quest.ObjectiveStrip;
import jp.revati.skyabyss.client.ui.Plate;
import jp.revati.skyabyss.map.MapMarks;
import jp.revati.skyabyss.party.PartyLocator;
import jp.revati.skyabyss.party.client.PartyMarkers;
import jp.revati.skyabyss.titan.travel.TravelDest;
import jp.revati.skyabyss.titan.travel.TravelNetwork;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.core.BlockPos;
import net.minecraft.locale.Language;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.util.Mth;
import net.minecraft.world.level.Level;
import net.neoforged.neoforge.network.PacketDistributor;

// 旅の地図 (M キー)。北が上。大陸の絵 (continent.png) の上に印を置く (座標の数字は出さない)。土地の名前は縁取りの大きな字、左上の隅に方位盤。
// 縮尺はホイール (と ＋／− のキー・右上のつまみ) でなめらかに替える: 半径 96 (都の中) 〜 2,200 (大陸とはじまりの島が収まる)。指した所を中心に寄る。
// 印を指すと名前と「北東 420」(自分からの方角と距離)。大事な印 (都・巨神・章の場所・祠・仲間・目的・墓) は、名前の札を常に出す (重なる札は出さない)。
// 輪には距離の数字。自分の矢印は 2 倍で、暗い丸の上に。寄せると都の壁の四角 (2026-10-23: 地図を読みやすく・もっと寄せて・もっと引いて)。
// 巨神の子に乗っているとき (chart != null) は、子の海図 (旧 TravelChartScreen) をこの画面に重ねる: 行ける行き先の印が光り、
// 印か右の一覧で選んで「出発」。印の出どころはサーバーの MapMarks (一か所) と、クライアントが持つ自分・仲間・墓・目的の標。
// 見た目は 3 案 (設定 mapStyle。SLATE = 石板の枠に丸い海図 (既定)、PARCHMENT = 骨の枠に羊皮紙、INK = 枠なしの墨の夜図)。
// 絵は tools/gen/world/gen_travel_map_assets.py (印 marks.png・地 paper.png)。枠・一覧・釦は鐘の銅の板 (client/ui/Plate)、海図の chart.png は行を消す印だけ
public class TravelMapScreen extends Screen {
    static final ResourceLocation MARKS = ResourceLocation.fromNamespaceAndPath(SkyAbyss.MODID, "textures/gui/map/marks.png");
    static final ResourceLocation PAPER = ResourceLocation.fromNamespaceAndPath(SkyAbyss.MODID, "textures/gui/map/paper.png");
    static final ResourceLocation CHART = ResourceLocation.fromNamespaceAndPath(SkyAbyss.MODID, "textures/gui/travel/chart.png");

    // 印の絵の番号 (marks.png の並び。tools/gen/world/gen_travel_map_assets.py の SPRITES と同じ)
    static final int S_TOWN = 0, S_CAMP = 1, S_FOOTPRINT = 2, S_RIBS = 3, S_WAYMARK = 4, S_SITE = 5, S_TITAN = 6, S_GRAVE = 7,
            S_PARTY = 8, S_OBJECTIVE = 9, S_RUMOR = 10, S_SELF = 11, S_SPAWN = 12, S_SHRINE = 13, S_GLOW = 14,
            S_POI_FIGHT = 15, S_POI_HAMLET = 16, S_POI_TOWER = 17, S_FOE = 18;
    // 見どころの種類ごとの印 (それ以外の見どころは碑)
    static final java.util.Set<String> POI_FIGHT = java.util.Set.of("bandit_camp", "barrow", "mine", "graveyard", "cave", "burnt_fort");
    static final java.util.Set<String> POI_TOWER = java.util.Set.of("watchtower", "lighthouse", "rod_tower", "ruined_tower", "windmill");

    // 縮尺 (中心から縁までのブロック): いちばん寄せた / いちばん引いた / 開いたとき (町のまわり・世界)。ホイール一目盛りで 1.25 倍
    static final double MIN_RANGE = 96;
    // いちばん引いた所は大陸がちょうど盤に収まる半径 (前は 4,800 で、大陸が小さくなり名前が重なった。2026-11-02 の声「マップが見にくい」)
    static final double MAX_RANGE = 2200;
    static final double NEAR = 600;
    static final double FAR = 1600;
    static final double ZOOM_STEP = 1.25;
    // 輪の間の候補 (半径の中に輪が 2〜4 本になるものを選ぶ)
    // 都の壁 (真ん中から壁の外の面まで。tools/capital/town.py の W)
    static final int TOWN_HALF = 100;

    // 見た目ごとの色
    record Palette(int text, int dim, int accent, int pale, int ring, int ringStrong, int road, int rim, int lost) {
    }

    static final Palette SLATE = new Palette(0xFFE2D9C2, 0xFF8E8A7C, 0xFF7FD6D0, 0xFF9FE8FF, 0xFF2A5E6A, 0xFF4E9AA4, 0xCC9FE8FF, 0xFFC4BAA0, 0xFF6A6862);
    static final Palette PARCH = new Palette(0xFF3B2A1A, 0xFF7A6448, 0xFF2E5E60, 0xFF1F4E58, 0x996B5236, 0xCC5A4228, 0xCC5A4228, 0xFF3B2A1A, 0xFF9A8A70);
    static final Palette INK = new Palette(0xFFCFE6E4, 0xFF6F8A8C, 0xFF7FD6D0, 0xFF9FE8FF, 0x664A9AA0, 0xAA6FC4C8, 0xAA9FE8FF, 0xFF7FD6D0, 0xFF55605F);

    // 子の海図の一覧 (GUI 単位)
    private static final int ROW_W = 132;
    private static final int ROW_H = 22;
    private static final int BTN_W = 60;
    private static final int BTN_H = 15;
    private static final int LIST_W = 140;

    @Nullable
    private TravelNetwork.Chart chart;
    @Nullable
    private MapMarks.Sheet sheet;
    // MC の左右の札 (幅・上・高さ) と場所の皮
    static final int SIDE_L = 108, SIDE_R = 118;
    private int sideY, sideH;
    private final jp.revati.skyabyss.client.ui.PlaceSkin skin = jp.revati.skyabyss.client.ui.PlaceSkin.here();
    private boolean demo;
    // いま描いている縮尺 (なめらかに target へ寄る) と、寄せる先。anchor = 寄るときに動かない画面の点
    private double view;
    private double target;
    private double anchorX;
    private double anchorY;
    private long lastFrame;
    private int scroll;
    @Nullable
    private String selected;
    @Nullable
    private Config.MapStyle styleOverride;

    // 配置 (init で決める)
    private int fx, fy, fw, fh;
    // 天と淵の大陸: 丸く切らず、地図の枠いっぱいの四角に描く (2026-10-25「円の範囲にのみうつさなくていい」)
    private int rx0, ry0, rx1, ry1;
    private int cx, cy, radius;
    private int listX, listY, listRows, btnY;

    public TravelMapScreen(@Nullable TravelNetwork.Chart chart, @Nullable MapMarks.Sheet sheet) {
        super(Component.translatable("gui.skyabyss.map.title"));
        this.chart = chart;
        this.sheet = sheet;
        // 海図は遠くまで行くので世界の縮尺から
        this.view = chart != null ? FAR : onMoon() ? MOON_NEAR : NEAR;
        // 町の中で開いたら、町の地図 (LocalArea) が見えるところまで寄せる
        if (chart == null && !onMoon() && LocalArea.inTown(Minecraft.getInstance())) {
            this.view = LocalArea.TOWN_VIEW;
        }
        this.target = view;
        LocalArea.rebuild(Minecraft.getInstance());
        pickDefault();
    }

    // 撮影の見本 (サーバーに頼まない。仲間・墓・目的も見本を描く)
    public static TravelMapScreen demo(boolean voyage) {
        Minecraft mc = Minecraft.getInstance();
        BlockPos at = mc.player == null ? BlockPos.ZERO : mc.player.blockPosition();
        TravelMapScreen s = new TravelMapScreen(voyage ? MapClient.demoChart(at) : null, MapClient.demoSheet(at));
        s.demo = true;
        return s;
    }

    public boolean demo() {
        return demo;
    }

    public boolean voyage() {
        return chart != null;
    }

    void sheet(MapMarks.Sheet sheet) {
        this.sheet = sheet;
    }

    void chart(TravelNetwork.Chart chart) {
        this.chart = chart;
        if (selected != null && chart.dests().stream().noneMatch(d -> d.id().equals(selected))) {
            selected = null;
        }
        pickDefault();
    }

    private void pickDefault() {
        if (chart == null) {
            return;
        }
        if (!chart.chosen().isEmpty()) {
            selected = chart.chosen();
        }
        if (selected == null) {
            // いちばん遠い、行ける行き先から選んでおく (近すぎる所は選べない)
            selected = chart.dests().stream().filter(this::reachable).max(Comparator.comparingDouble(this::distance)).map(TravelNetwork.Dest::id).orElse(null);
        }
    }

    Config.MapStyle style() {
        if (styleOverride != null) {
            return styleOverride;
        }
        try {
            return Config.MAP_STYLE.get();
        } catch (IllegalStateException e) {
            return Config.MapStyle.SLATE;
        }
    }

    // 撮影の台本 (mapscale) から縮尺を替える (0 = 町のまわり、1 = 世界)
    public void scale(int s) {
        zoomTo(s <= 0 ? NEAR : FAR);
    }

    // 撮影の台本 (mapscale <ブロック>) から: その半径にすぐ替える
    public void zoomTo(double range) {
        view = target = Mth.clamp(range, MIN_RANGE, MAX_RANGE);
        clampPan();
    }

    public double range() {
        return view;
    }

    // ホイール・キー・つまみ: steps 目盛り寄せる (負なら引く)。(ax, ay) の画面の点のまわりで (丸の外なら真ん中)
    private void zoomBy(double steps, double ax, double ay) {
        double next = Mth.clamp(target / Math.pow(ZOOM_STEP, steps), MIN_RANGE, MAX_RANGE);
        if (Math.abs(next - target) < 1e-6) {
            return;
        }
        boolean inDisc = Math.hypot(ax - cx, ay - cy) <= radius;
        anchorX = inDisc ? ax : cx;
        anchorY = inDisc ? ay : cy;
        target = next;
        click(steps > 0 ? 1.3f : 1.0f);
    }

    // 毎フレーム: 縮尺を寄せる先へなめらかに (寄る点の下の世界の場所は動かさない)
    private void animateZoom() {
        long now = net.minecraft.Util.getMillis();
        double dt = lastFrame == 0 ? 0.016 : Math.min(0.1, (now - lastFrame) / 1000.0);
        lastFrame = now;
        if (view == target || radius <= 0) {
            return;
        }
        double next = view + (target - view) * (1 - Math.exp(-dt * 14));
        if (Math.abs(next - target) < target * 0.003) {
            next = target;
        }
        double k0 = view / radius;
        double k1 = next / radius;
        panX += (anchorX - cx) * (k0 - k1);
        panZ += (anchorY - cy) * (k0 - k1);
        view = next;
        clampPan();
    }

    // 撮影の台本 (mapstyle) から見た目を替える
    public void styleOverride(@Nullable Config.MapStyle s) {
        this.styleOverride = s;
        init();
    }

    Palette palette() {
        return switch (style()) {
            case PARCHMENT -> PARCH;
            case INK -> INK;
            default -> SLATE;
        };
    }

    @Override
    protected void init() {
        int margin = style() == Config.MapStyle.INK ? 0 : 10;
        fx = margin;
        fy = margin;
        fw = width - margin * 2;
        fh = height - margin * 2;
        // 鐘の譜面 (docs/design/56 の 2.1): 題・上の罫 (fy + 20)・地図・下の罫 (地図の下 + 4)・下の段 (縮尺と鐘の釦)
        int inX = fx + 12;
        int inY = fy + 26;
        int inW = fw - 24;
        int inH = fh - 26 - 28;
        btnY = fy + fh - 4 - BTN_H;
        // MC「地図と一覧」(docs/review/ui_map/MAP.md): 左に印の種類と数の札、右に土地のまとめと選んだ印の札。地図は真ん中
        sideY = inY;
        sideH = inH;
        if (!onMoon()) {
            inX += SIDE_L + 8;
            inW -= SIDE_L + 8;
            if (chart == null) {
                inW -= SIDE_R + 8;
            }
        }
        if (chart != null) {
            listX = fx + fw - 12 - LIST_W + 4;
            listY = inY + 16;
            // 皮の箱の下の縁 (と下送りの矢) に掛からないよう 10 画素あける
            listRows = Math.max(2, (inY + inH - 10 - listY) / ROW_H);
            inW -= LIST_W + 10;
        }
        cx = inX + inW / 2;
        cy = inY + inH / 2;
        radius = Math.max(40, Math.min(inW, inH) / 2 - 10);
        rx0 = inX;
        ry0 = inY;
        rx1 = inX + inW;
        ry1 = inY + inH;
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }

    // ---------------------------------------------------------------- 位置
    // 盤の真ん中は自分 (地上にいないときは町)。左ボタンで引くと動かせる (知っている所 = 自分・町・載っている印の範囲まで)。右クリックで自分へ戻す。
    // 2026-10-21 の試遊: 「自分の周りを映したい」「通ってきた範囲ならマウスで動かしたい」
    private double panX;
    private double panZ;

    private int baseX() {
        double[] me = self();
        if (me != null && !demo) {
            return (int) Math.floor(me[0]);
        }
        if (sheet != null) {
            return sheet.centerX();
        }
        Minecraft mc = Minecraft.getInstance();
        return mc.player == null ? 0 : mc.player.getBlockX();
    }

    private int baseZ() {
        double[] me = self();
        if (me != null && !demo) {
            return (int) Math.floor(me[1]);
        }
        if (sheet != null) {
            return sheet.centerZ();
        }
        Minecraft mc = Minecraft.getInstance();
        return mc.player == null ? 0 : mc.player.getBlockZ();
    }

    private int centerX() {
        return baseX() + (int) Math.round(panX);
    }

    private int centerZ() {
        return baseZ() + (int) Math.round(panZ);
    }

    // 動かせる範囲 (世界の座標の {x0, z0, x1, z1}): 自分・町・載っている印を囲む長方形
    private int[] knownBounds() {
        if (onMoon()) {
            return new int[] {MOON_X0 + 64, MOON_Z0 + 64, MOON_X0 + MOON_SIZE - 64, MOON_Z0 + MOON_SIZE - 64};
        }
        int x0 = baseX();
        int x1 = x0;
        int z0 = baseZ();
        int z1 = z0;
        if (sheet != null) {
            if (sheet.townKnown()) {
                x0 = Math.min(x0, sheet.centerX());
                x1 = Math.max(x1, sheet.centerX());
                z0 = Math.min(z0, sheet.centerZ());
                z1 = Math.max(z1, sheet.centerZ());
            }
            for (MapMarks.Mark m : sheet.marks()) {
                x0 = Math.min(x0, m.x());
                x1 = Math.max(x1, m.x());
                z0 = Math.min(z0, m.z());
                z1 = Math.max(z1, m.z());
            }
        }
        return new int[] {x0, z0, x1, z1};
    }

    private void clampPan() {
        int[] b = knownBounds();
        double bx = baseX();
        double bz = baseZ();
        panX = Mth.clamp(panX, b[0] - bx, b[2] - bx);
        panZ = Mth.clamp(panZ, b[1] - bz, b[3] - bz);
    }

    @Override
    public boolean mouseDragged(double mx, double my, int button, double dx, double dy) {
        if (button == 0 && radius > 0 && inMap(mx, my) && !inLayerPanel((int) mx, (int) my)) {
            double k = view / radius;
            panX -= dx * k;
            panZ -= dy * k;
            clampPan();
            return true;
        }
        return super.mouseDragged(mx, my, button, dx, dy);
    }

    // 世界の (x, z) を画面へ。縁より外は縁に寄せる (out[2] = 1 なら縁に寄せた)
    private int[] project(double x, double z) {
        double k = radius / view;
        double dx = (x - centerX()) * k;
        double dz = (z - centerZ()) * k;
        int beyond = 0;
        double hx = (rx1 - rx0) / 2.0 - 5;
        double hy = (ry1 - ry0) / 2.0 - 5;
        double ox = (rx0 + rx1) / 2.0 - cx;
        double oy = (ry0 + ry1) / 2.0 - cy;
        double ux = dx - ox;
        double uy = dz - oy;
        double f = Math.max(Math.abs(ux) / hx, Math.abs(uy) / hy);
        if (f > 1) {
            ux /= f;
            uy /= f;
            beyond = 1;
        }
        return new int[]{cx + (int) Math.round(ux + ox), cy + (int) Math.round(uy + oy), beyond};
    }

    @Nullable
    private double[] self() {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || mc.level == null || (mc.level.dimension() != Level.OVERWORLD && !onMoon())) {
            return null;
        }
        return new double[]{mc.player.getX(), mc.player.getZ(), mc.player.getYRot()};
    }

    // 地図に描く世界 (月にいれば月、ほかは地上) の名前。墓・仲間の印はこの世界のものだけ
    static String here() {
        return (onMoon() ? jp.revati.skyabyss.story.ch6.MoonWorld.LEVEL : Level.OVERWORLD).location().toString();
    }

    // 月にいる (旅の地図は月の絵に替わる。地上の印は出さない)
    static boolean onMoon() {
        Minecraft mc = Minecraft.getInstance();
        return mc.level != null && mc.level.dimension() == jp.revati.skyabyss.story.ch6.MoonWorld.LEVEL;
    }

    private boolean onGround() {
        return self() != null;
    }

    // ---------------------------------------------------------------- 描く
    @Override
    public void renderBackground(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        // 景色を少し暗くする (INK は地図そのものが景色の上に乗るので、ここで濃く)
        // 鐘の譜面: 窓の全体を同じ濃さで暗くする (地図の外に箱の縁を作らない)
        // MC (場所の皮): 世界をそのまま見せる (暗くしない。地図と左右の札だけを置く)
        if (style() == Config.MapStyle.INK) {
            g.fill(0, 0, width, height, 0xC00F121A);
        } else if (style() == Config.MapStyle.PARCHMENT) {
            g.fill(0, 0, width, height, 0x60080A10);
        }
    }

    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        super.render(g, mouseX, mouseY, partialTick);
        animateZoom();
        Palette p = palette();
        drawSheet(g, p);
        drawContinent(g);
        drawTown(g, p);
        List<Hit> hits = new ArrayList<>();
        drawLocal(g, hits);
        drawMarks(g, p, hits, mouseX, mouseY);
        drawCompass(g, p);
        drawHeader(g, p, mouseX, mouseY);
        drawLayers(g, p, mouseX, mouseY, hits);
        if (chart != null) {
            drawList(g, p, mouseX, mouseY);
            drawButtons(g, p, mouseX, mouseY);
        }
        Hit hover = nearest(hits, mouseX, mouseY);
        drawSummary(g, mouseX, mouseY, hover);
        if (layerAt(mouseX, mouseY) != null || inLayerPanel(mouseX, mouseY)) {
            MapPrefs.Layer l = layerAt(mouseX, mouseY);
            if (l != null) {
                g.renderTooltip(font, Component.translatable(MapPrefs.shows(l) ? "gui.skyabyss.map.layer_hide" : "gui.skyabyss.map.layer_show",
                        Component.translatable(l.key())), mouseX, mouseY);
            }
        } else if (!(chart != null && mouseX >= listX - 4)) {
            if (hover != null && (chart != null || onMoon())) {
                g.renderTooltip(font, hover.lines(), mouseX, mouseY);
            } else if (hover == null && inMap(mouseX, mouseY)) {
                List<Component> place = placeAt(mouseX, mouseY);
                if (!place.isEmpty()) {
                    g.renderComponentTooltip(font, place, mouseX, mouseY);
                }
            }
        }
    }

    // 地図には字を書かない (2026-11-05 の声「マップに文字出るのやめてほしい。上にホバーしたら出てもいいと思うけど」)。
    // 印のない所を指したら、そこの名前: 地上は町・鐘の都・土地の名前と目安の Lv (海の上は何も出さない)、月は近い場所の名前
    private List<Component> placeAt(double mx, double my) {
        double k = radius / view;
        if (k <= 0) {
            return List.of();
        }
        int x = (int) Math.floor(centerX() + (mx - cx) / k);
        int z = (int) Math.floor(centerZ() + (my - cy) / k);
        if (onMoon()) {
            String[] keys = {"landing", "valley", "cliff", "field", "rift"};
            int[][] at = {{0, -12}, {-60, 120}, {150, -78}, {-170, 30}, {150, 300}};
            int best = -1;
            double bd = 90;
            for (int i = 0; i < at.length; i++) {
                double d = Math.hypot(at[i][0] - x, at[i][1] - z);
                if (d < bd) {
                    bd = d;
                    best = i;
                }
            }
            return best < 0 ? List.of() : List.of(Component.translatable("map.skyabyss.moon." + keys[best]));
        }
        jp.revati.skyabyss.world.continent.ContinentMap map = jp.revati.skyabyss.world.continent.ContinentMap.get();
        if (!map.inside(x, z) || map.surface(x, z) < jp.revati.skyabyss.world.continent.ContinentChunkGenerator.SEA_LEVEL - 1) {
            return List.of();
        }
        return jp.revati.skyabyss.world.continent.ContinentAreas.mapName(x, z);
    }

    private boolean inMap(double mx, double my) {
        return mx >= rx0 && mx < rx1 && my >= ry0 && my < ry1;
    }

    private void drawSheet(GuiGraphics g, Palette p) {
        Config.MapStyle st = style();
        if (st == Config.MapStyle.SLATE) {
            // MC: 飾り罫は引かない (左右の札と地図だけ)。空の海図の行き先の一覧は右の皮の箱に入れる
            if (chart != null) {
                skin.box(g, listX - 8, sideY, fx + fw - 12 - (listX - 8), sideH, 23);
            }
            return;
        }
        switch (st) {
            case PARCHMENT -> {
                // 譜面の内側に羊皮紙
                rules(g);
                int inset = 5;
                g.enableScissor(fx + inset, fy + inset, fx + fw - inset, fy + fh - inset);
                tile(g, 1, fx + inset, fy + inset, fw - inset * 2, fh - inset * 2);
                g.disableScissor();
                // 焼けた縁 (内側へ薄くなる茶)
                for (int i = 0; i < 6; i++) {
                    int a = (0x50 - i * 0x0C) << 24;
                    outlineRect(g, fx + inset + i, fy + inset + i, fw - (inset + i) * 2, fh - (inset + i) * 2, a | 0x4A3018);
                }
                if (chart != null) {
                    Plate.dotsV(g, listX - 8, ry0, ry1);
                }
            }
            case INK -> {
                g.setColor(1f, 1f, 1f, 0.55f);
                tile(g, 2, 0, 0, width, height);
                g.setColor(1f, 1f, 1f, 1f);
                if (chart != null) {
                    g.fill(listX - 4, fy + 14, listX - 4 + LIST_W, fy + fh - 14, 0x90080B10);
                    g.fill(listX - 5, fy + 14, listX - 4, fy + fh - 14, 0x80C48A44);
                }
            }
        }
    }

    // 暗い地と、上 (題の下) と下 (地図の下) の飾り罫
    private void rules(GuiGraphics g) {
        Plate.ornament(g, fx + 2, fx + fw - 2, fy + 20, Plate.Motif.STELE);
        Plate.ornament(g, fx + 2, fx + fw - 2, ry1 + 4, Plate.Motif.STELE);
    }

    // ---------------------------------------------------------------- 天と淵の大陸 (docs/design/40 の 3 章)
    // 大陸の世界では、ブロックを写した大陸の絵 (下の drawBlocks) を敷き、引いたときは土地の名前と目安のレベルを書く
    // 外の海の色 (continent.png の海と同じ。gen_continent.py の deep_ocean と紙の色を混ぜたもの)
    static final int SEA_COLOR = 0xFF33569A;

    // ---------------------------------------------------------------- 月 (docs/design/46 の 3.6。2026-10-28 の試遊「月行ったらマップ変わる様にしてほしい」)
    // 月にいる間は、月の絵 (moon.png。tools/gen/ch6/gen_moon_map.py。512 x 512 で x -256..256、z -128..384) を敷く
    static final ResourceLocation MOON = ResourceLocation.fromNamespaceAndPath(SkyAbyss.MODID, "textures/gui/map/moon.png");
    static final int MOON_X0 = -256;
    static final int MOON_Z0 = -128;
    static final int MOON_SIZE = 512;
    // 月で開いたときの縮尺 (着く所と谷が盤に収まる)
    static final double MOON_NEAR = 150;
    // 月の地の色 (絵の外の透けた所)
    static final int MOON_GROUND = 0xFF2A2C38;

    private void drawMoon(GuiGraphics g) {
        double k = radius / view;
        int x0 = cx + (int) Math.round((MOON_X0 - centerX()) * k);
        int y0 = cy + (int) Math.round((MOON_Z0 - centerZ()) * k);
        int size = (int) Math.round(MOON_SIZE * k);
        g.fill(rx0 - 1, ry0 - 1, rx1 + 1, ry1 + 1, 0xFF1A1C24);
        g.fill(rx0, ry0, rx1, ry1, MOON_GROUND);
        com.mojang.blaze3d.systems.RenderSystem.enableBlend();
        g.enableScissor(rx0, ry0, rx1, ry1);
        g.blit(MOON, x0, y0, size, size, 0, 0, MOON_SIZE, MOON_SIZE, MOON_SIZE, MOON_SIZE);
        g.disableScissor();
        com.mojang.blaze3d.systems.RenderSystem.disableBlend();
    }


    private void drawContinent(GuiGraphics g) {
        if (radius <= 0) {
            return;
        }
        if (onMoon()) {
            drawMoon(g);
            return;
        }
        double k = radius / view;
        // 枠いっぱいの四角に描く。絵の外は海の色
        g.fill(rx0 - 1, ry0 - 1, rx1 + 1, ry1 + 1, 0xFF4A3E2E);
        g.fill(rx0, ry0, rx1, ry1, SEA_COLOR);
        com.mojang.blaze3d.systems.RenderSystem.enableBlend();
        g.enableScissor(rx0, ry0, rx1, ry1);
        drawBlocks(g, k);
        g.disableScissor();
        com.mojang.blaze3d.systems.RenderSystem.disableBlend();
    }

    // ブロックを真上から写した大陸の絵 (tools/gen/world/map/render_map.py)。x・z -2048〜2047 を 1024 x 1024 に縮めた絵で、
    // どの縮尺でも 4 ブロックで 1 点 (2026-11-30 ユーザー「地図は 4 ブロックで 1 ピクセルにして」)。道の線は重ねない (ブロックの絵で道が見える)
    static final int BLOCK_SPAN = 4096;
    static final int BLOCK_ORIGIN = -2048;
    static final ResourceLocation BLOCKS_1024 = ResourceLocation.fromNamespaceAndPath(SkyAbyss.MODID, "textures/gui/map/blocks/all_1024.png");

    // k = 画面の 1 点あたりのブロック数の逆数 (radius / view)
    private void drawBlocks(GuiGraphics g, double k) {
        int x0 = (int) Math.floor(cx + (BLOCK_ORIGIN - centerX()) * k);
        int y0 = (int) Math.floor(cy + (BLOCK_ORIGIN - centerZ()) * k);
        int x1 = (int) Math.ceil(cx + (BLOCK_ORIGIN + BLOCK_SPAN - centerX()) * k);
        int y1 = (int) Math.ceil(cy + (BLOCK_ORIGIN + BLOCK_SPAN - centerZ()) * k);
        g.blit(BLOCKS_1024, x0, y0, x1 - x0, y1 - y0, 0, 0, 1024, 1024, 1024, 1024);
    }

    // 町の地図: 寄せたとき、読み込んである土地を上から描いた絵を重ね、施設の係の人を名前つきの点で載せる (LocalArea)
    private void drawLocal(GuiGraphics g, List<Hit> hits) {
        net.minecraft.resources.ResourceLocation tex = LocalArea.id();
        if (tex == null || view > LocalArea.SHOW_BELOW || onMoon() || radius <= 0 || self() == null) {
            return;
        }
        // 寄せたときだけ係の人の点を出す。町の絵は重ねない (ブロックを写した大陸の絵がもう町まで描いている。2026-11-26)
        float a = (float) Mth.clamp((LocalArea.SHOW_BELOW - view) / 80.0, 0, 1);
        com.mojang.blaze3d.systems.RenderSystem.enableBlend();
        g.enableScissor(rx0, ry0, rx1, ry1);
        if (a > 0.5f) {
            for (LocalArea.Keeper kp : LocalArea.keepers(Minecraft.getInstance())) {
                int[] at = project(kp.x(), kp.z());
                if (at[2] == 1) {
                    continue;
                }
                g.fill(at[0] - 2, at[1] - 2, at[0] + 3, at[1] + 3, 0xFF2A2018);
                g.fill(at[0] - 1, at[1] - 1, at[0] + 2, at[1] + 2, 0xFFF2D27A);
                hits.add(hit(at, 0, List.of(kp.name()), null));
            }
        }
        g.disableScissor();
        com.mojang.blaze3d.systems.RenderSystem.disableBlend();
    }

    // 方位: 地図の左上の隅に小さな方位盤 (北が上)。前は四辺の真ん中に東西南北を書いていたが、縁の印と重なった (2026-11-02 の声「マップが見にくい」)
    private void drawCompass(GuiGraphics g, Palette p) {
        int x = rx0 + 17;
        int y = ry0 + 17;
        disc(g, x, y, 13, 0xD00A0D12);
        circle(g, x, y, 13, p.accent(), 1, 0);
        // 北の針 (上の三角) と南の針 (下の細い線)
        for (int i = 0; i < 7; i++) {
            g.fill(x - (6 - i) / 2, y - 2 - i, x + (6 - i) / 2 + 1, y - 1 - i, 0xFFE24A3A);
        }
        g.fill(x, y, x + 1, y + 8, p.dim());
        Component n = Component.translatable("gui.skyabyss.travel.dir.n");
        haloText(g, n, x, y - 22, 1f, p.accent(), 0xE00A0D12);
    }

    // 縁取りの字 (地図の上の名前。どの地の色の上でも読める)。x は真ん中、y は上
    private void haloText(GuiGraphics g, Component text, int x, int y, float scale, int color, int halo) {
        g.pose().pushPose();
        g.pose().translate(x, y, 0);
        g.pose().scale(scale, scale, 1f);
        int w = font.width(text);
        for (int dx = -1; dx <= 1; dx++) {
            for (int dy = -1; dy <= 1; dy++) {
                if (dx != 0 || dy != 0) {
                    g.drawString(font, text, -w / 2 + dx, dy, halo, false);
                }
            }
        }
        g.drawString(font, text, -w / 2, 0, color, false);
        g.pose().popPose();
    }

    // 寄せたとき (半径 400 まで): 都の壁の四角 (点線) と大通りの十字
    private void drawTown(GuiGraphics g, Palette p) {
        if (view > 400 || sheet == null || !sheet.townKnown() || onMoon()) {
            return;
        }
        MapMarks.Mark town = null;
        for (MapMarks.Mark m : sheet.marks()) {
            if (m.kind() == MapMarks.Kind.TOWN && !m.rumor()) {
                town = m;
            }
        }
        if (town == null) {
            return;
        }
        int[] a = project(town.x() - TOWN_HALF, town.z() - TOWN_HALF);
        int[] b = project(town.x() + TOWN_HALF, town.z() + TOWN_HALF);
        if (a[2] == 1 || b[2] == 1) {
            return;
        }
        boolean parch = style() == Config.MapStyle.PARCHMENT;
        int c = (p.rim() & 0x00FFFFFF) | 0xB0000000;
        g.fill(a[0], a[1], b[0] + 1, b[1] + 1, parch ? 0x206B5236 : 0x28E2D9C2);
        dashed(g, a[0], a[1], b[0], a[1], c, 3, 2);
        dashed(g, a[0], b[1], b[0], b[1], c, 3, 2);
        dashed(g, a[0], a[1], a[0], b[1], c, 3, 2);
        dashed(g, b[0], a[1], b[0], b[1], c, 3, 2);
        int mx = (a[0] + b[0]) / 2;
        int my = (a[1] + b[1]) / 2;
        int sc = (p.rim() & 0x00FFFFFF) | 0x48000000;
        g.fill(a[0] + 1, my - 1, b[0], my + 1, sc);
        g.fill(mx - 1, a[1] + 1, mx + 1, b[1], sc);
    }

    private void drawCentered(GuiGraphics g, Component c, int x, int y, int color) {
        g.drawString(font, c, x - font.width(c) / 2, y, color, style() != Config.MapStyle.PARCHMENT);
    }

    // 下の段: 左に「半径 600」と手引き、右に寄せ・引きの鐘の釦 (− ＋) と閉じる
    private static final int ZB = 19;
    private static final int CLOSE_W = 52;

    private int closeX() {
        return fx + fw - 12 - CLOSE_W;
    }

    private int zoomRight() {
        return chart != null ? listX - 14 : closeX() - 10;
    }

    private int plusX() {
        return zoomRight() - ZB;
    }

    private int minusX() {
        return plusX() - 8 - ZB;
    }

    private void drawHeader(GuiGraphics g, Palette p, int mouseX, int mouseY) {
        boolean shadow = style() == Config.MapStyle.INK;
        Component t = chart != null ? chartTitle() : title;
        boolean parch = style() == Config.MapStyle.PARCHMENT;
        // 世界の上にじかに置く字は皮の縁取りの字 (PlaceSkin.outlined)。羊皮紙と墨の夜図は前の字のまま
        worldText(g, t, fx + fw / 2 - font.width(t) / 2, fy + 7, parch ? p.pale() : skin.acc, shadow);
        if (chart != null) {
            Component sub = chart.leader() ? Component.translatable("gui.skyabyss.travel.choose")
                    : Component.translatable("gui.skyabyss.travel.leader_chooses", chart.leaderName());
            jp.revati.skyabyss.client.ui.FitText.draw(g, font, sub, listX, sideY + 8, ROW_W - 16, 0xFF000000 | skin.soft, false);
        }
        zoomButton(g, minusX(), false, mouseX, mouseY);
        zoomButton(g, plusX(), true, mouseX, mouseY);
        if (chart == null) {
            skinButton(g, closeX(), CLOSE_W, Component.translatable("gui.skyabyss.shop.close"), true, mouseX, mouseY);
        }
        Component sc = Component.translatable("gui.skyabyss.map.scale", String.format("%,d", (int) Math.round(view / 10.0) * 10));
        int ty = btnY + 4;
        worldText(g, sc, fx + 14, ty, parch ? p.pale() : skin.ink, shadow);
        Component foot = sheet == null ? Component.translatable("gui.skyabyss.map.waiting")
                : !onGround() ? Component.translatable("gui.skyabyss.map.elsewhere") : Component.translatable("gui.skyabyss.map.hint");
        int hx = fx + 14 + font.width(sc) + 14;
        int right = minusX() - 10;
        // 手引きは等倍で入るときだけ (縮めない)
        if (font.width(foot) <= right - hx) {
            worldText(g, foot, hx, ty, parch ? p.dim() : skin.soft, shadow);
        }
    }

    // 世界の上の字: MC は皮の縁取りの字、羊皮紙・墨の夜図は前のまま
    private void worldText(GuiGraphics g, Component c, int x, int y, int color, boolean shadow) {
        if (style() == Config.MapStyle.SLATE) {
            jp.revati.skyabyss.client.ui.PlaceSkin.outlined(g, font, c, x, y, color & 0xFFFFFF);
        } else {
            g.drawString(font, c, x, y, 0xFF000000 | color, shadow);
        }
    }

    // 寄せ・引きの皮の釦 (押せないときは添えの色)
    private void zoomButton(GuiGraphics g, int x, boolean plus, int mouseX, int mouseY) {
        boolean can = plus ? target > MIN_RANGE + 1e-6 : target < MAX_RANGE - 1e-6;
        skinButton(g, x, ZB, Component.literal(plus ? "+" : "-"), can, mouseX, mouseY);
    }

    // 下の段の皮の釦 (選ぶ画面の決めの釦と同じ PlaceSkin.button。押している間は 1 画素沈む)
    private int downX = Integer.MIN_VALUE;

    private void skinButton(GuiGraphics g, int x, int w, Component label, boolean active, int mouseX, int mouseY) {
        skin.button(g, font, x, btnY, w, BTN_H, label, active, inside(mouseX, mouseY, x, btnY, w, BTN_H), downX == x, 61);
    }

    @Override
    public boolean mouseReleased(double mx, double my, int button) {
        downX = Integer.MIN_VALUE;
        return super.mouseReleased(mx, my, button);
    }

    private Component chartTitle() {
        String key = "gui.skyabyss.travel.title." + chart.titan();
        return Component.translatable(Language.getInstance().has(key) ? key : "gui.skyabyss.travel.title");
    }

    // ---------------------------------------------------------------- 印
    // 指したときの札 (画面の位置と、出す文)
    record Hit(int x, int y, int order, List<FormattedCharSequence> lines, @Nullable String destId) {
    }

    private void drawMarks(GuiGraphics g, Palette p, List<Hit> hits, int mouseX, int mouseY) {
        double[] me = self();
        long time = Minecraft.getInstance().level == null ? 0 : Minecraft.getInstance().level.getGameTime();
        // 月にいる間は地上の印を出さない (自分の矢印だけ)
        List<MapMarks.Mark> marks = sheet == null || onMoon() ? List.of() : sheet.marks();
        // 道 (町から道しるべをつなぐ線) は描かない (2026-10-21 の試遊: ごちゃつく)
        // 下から: 噂 → 章の場所・碑・足跡・骨 → 野営地・町 → 巨神
        List<MapMarks.Mark> ordered = new ArrayList<>(marks);
        ordered.sort(Comparator.comparingInt(TravelMapScreen::layer));
        for (MapMarks.Mark m : ordered) {
            if (chart != null && (m.kind() == MapMarks.Kind.WAYMARK || m.kind() == MapMarks.Kind.TITAN || m.kind() == MapMarks.Kind.SPAWN)) {
                // 海図の行き先として描く (下)
                continue;
            }
            // 切った組の印は出さない (左下の組の札)
            if (!MapPrefs.shows(MapPrefs.layerOf(m))) {
                continue;
            }
            int[] at = project(m.x(), m.z());
            int rim = m.color() == 0 ? p.rim() : 0xFF000000 | m.color();
            boolean unfound = m.kind() == MapMarks.Kind.WAYMARK && m.extra().startsWith("poi~:");
            boolean poi = unfound || m.kind() == MapMarks.Kind.WAYMARK && m.extra().startsWith("poi:");
            if (poi && at[2] == 1) {
                continue; // 見どころは数が多いので、枠の外のものは縁に寄せない
            }
            if (poi && view > 650) {
                // 大きく引いたときは小さな点だけ (指すと名前)
                g.fill(at[0] - 2, at[1] - 2, at[0] + 2, at[1] + 2, 0xFF3A3328);
                g.fill(at[0] - 1, at[1] - 1, at[0] + 1, at[1] + 1, 0xFFE8DCC0);
                hits.add(hit(at, layer(m), List.of(MapText.name(m), MapText.where(me, m.x(), m.z())), null));
                continue;
            }
            if (m.kind() == MapMarks.Kind.TERRITORY) {
                // 組合の旗: 竿と、組合の色の布 (縁は暗く)。札は「旗: 組合の名前」を組合の色で
                if (at[2] == 1) {
                    continue;
                }
                int c = 0xFF000000 | m.color();
                g.fill(at[0] - 1, at[1] - 9, at[0] + 1, at[1] + 7, 0xFF2A2018);
                g.fill(at[0] + 1, at[1] - 9, at[0] + 11, at[1] - 1, 0xFF05070A);
                g.fill(at[0] + 1, at[1] - 8, at[0] + 10, at[1] - 2, c);
                g.fill(at[0] + 1, at[1] - 4, at[0] + 10, at[1] - 3, 0x40000000);
                hits.add(hit(at, layer(m), List.of(MapText.name(m), Component.translatable("map.skyabyss.territory.how")), null));
                continue;
            }
            if (m.rumor()) {
                sprite(g, S_RUMOR, at[0], at[1], 0, 0.85f);
            } else {
                backing(g, at[0], at[1], at[2] == 1 ? 0.45f : 0.75f);
                sprite(g, poi ? poiSprite(m.extra().substring(m.extra().indexOf(':') + 1)) : sprite(m.kind()), at[0], at[1], rim, at[2] == 1 || unfound ? 0.5f : 1f);
            }
            List<Component> lines = new ArrayList<>();
            lines.add(MapText.name(m));
            if (m.kind() == MapMarks.Kind.FOE) {
                lines.add(Component.translatable(m.id().equals("world_event") ? "map.skyabyss.world_event.here"
                        : m.extra().equals("alive") ? "map.skyabyss.foe.alive" : "map.skyabyss.foe.away"));
            }
            lines.add(m.rumor() ? MapText.rumor(me, m.x(), m.z()) : MapText.where(me, m.x(), m.z()));
            hits.add(hit(at, layer(m), lines, null));
        }
        // 海図の行き先: 行けるものは光の輪が明滅する
        if (chart != null) {
            TravelNetwork.Dest sel = selectedDest();
            if (sel != null && (time / 8) % 2 == 0) {
                int[] a = project(chart.originX(), chart.originZ());
                int[] b = project(sel.x() + 0.5, sel.z() + 0.5);
                dashed(g, a[0], a[1], b[0], b[1], p.road(), 1, 4);
            }
            for (TravelNetwork.Dest d : chart.dests()) {
                int[] at = project(d.x() + 0.5, d.z() + 0.5);
                boolean ok = reachable(d);
                boolean isSel = d.id().equals(selected);
                if (ok) {
                    float pulse = 0.65f;
                    sprite(g, S_GLOW, at[0], at[1], 0, 0f, isSel ? 0xFF9FE8FF : 0xFF7FD6D0, isSel ? 0.95f : pulse);
                }
                int sp = d.kind() == 4 ? S_TOWN : d.kind() == 0 ? S_SPAWN : d.kind() == 2 ? S_TITAN : S_WAYMARK;
                int rim = d.kind() == 2 ? 0xFF000000 | TravelDest.titanColor(d.name()) : isSel ? 0xFF9FE8FF : p.rim();
                backing(g, at[0], at[1], ok ? 0.75f : 0.4f);
                sprite(g, sp, at[0], at[1], rim, ok ? 1f : 0.45f);
                List<Component> lines = new ArrayList<>();
                lines.add(TravelDest.destName(d));
                lines.add(MapText.where(me, d.x() + 0.5, d.z() + 0.5));
                lines.add(destDetail(d));
                hits.add(hit(at, 50, lines, d.valid() ? d.id() : null));
            }
        }
        // ピン (手もとに置いた印。一人一本)
        if (MapPrefs.shows(MapPrefs.Layer.PINS) && !onMoon()) {
            List<MapPrefs.Pin> pins = MapPrefs.pins();
            for (int i = 0; i < pins.size(); i++) {
                MapPrefs.Pin pin = pins.get(i);
                int[] at = project(pin.x() + 0.5, pin.z() + 0.5);
                pin(g, at[0], at[1], 0, at[2] == 1 ? 0.55f : 1f);
                hits.add(hit(new int[] {at[0], at[1] - 8}, 60, List.of(Component.translatable("map.skyabyss.mark.pin").withColor(PIN_COLOR & 0xFFFFFF),
                        MapText.where(me, pin.x() + 0.5, pin.z() + 0.5), Component.translatable("map.skyabyss.mark.pin_remove")), null));
            }
            // パーティーの仲間のピン (水色。party/PartyPins)
            for (jp.revati.skyabyss.party.PartyPins.Pin mp : PinMarkers.mates()) {
                int[] at = project(mp.x() + 0.5, mp.z() + 0.5);
                pin(g, at[0], at[1], 0, at[2] == 1 ? 0.55f : 1f, PinMarkers.MATE);
                hits.add(hit(new int[] {at[0], at[1] - 8}, 59, List.of(Component.translatable("map.skyabyss.mark.pin_mate", mp.owner()).withColor(PinMarkers.MATE),
                        MapText.where(me, mp.x() + 0.5, mp.z() + 0.5)), null));
            }
        }
        // 仲間・目的・自分 (クライアントが持っているもの)
        for (PartyLocator.Entry e : party()) {
            if (!e.dimension().equals(here())) {
                continue;
            }
            int[] at = project(e.x() + 0.5, e.z() + 0.5);
            backing(g, at[0], at[1], 0.75f);
            sprite(g, S_PARTY, at[0], at[1], 0xFF8FE0FF, at[2] == 1 ? 0.6f : 1f);
            hits.add(hit(at, 70, List.of(Component.literal(e.name()), MapText.where(me, e.x() + 0.5, e.z() + 0.5)), null));
        }
        BlockPos obj = objective();
        if (obj != null) {
            int[] at = project(obj.getX() + 0.5, obj.getZ() + 0.5);
            // 目的は光の輪の上に (いちばん目立つ印。明滅はさせない)
            float pulse = 0.6f;
            sprite(g, S_GLOW, at[0], at[1], 0, 0f, 0xFFF2C47C, pulse);
            backing(g, at[0], at[1], 0.8f);
            sprite(g, S_OBJECTIVE, at[0], at[1], 0, at[2] == 1 ? 0.75f : 1f);
            hits.add(hit(at, 80, List.of(Component.translatable("map.skyabyss.mark.objective"), MapText.where(me, obj.getX() + 0.5, obj.getZ() + 0.5)), null));
        }
        int[] selfAt = null;
        if (me != null) {
            selfAt = project(me[0], me[1]);
            // 自分: 暗い丸と、ゆっくり広がる輪の上に、2 倍の矢印
            float t = (time % 40 + Minecraft.getInstance().getTimer().getGameTimeDeltaPartialTick(true)) / 40f;
            int ring = 9 + (int) (t * 7);
            circle(g, selfAt[0], selfAt[1], ring, ((int) ((1 - t) * 0xB0) << 24) | (p.accent() & 0xFFFFFF), 1, 0);
            disc(g, selfAt[0], selfAt[1], 10, 0xC00A0D12);
            circle(g, selfAt[0], selfAt[1], 10, p.accent(), 1, 0);
            g.pose().pushPose();
            g.pose().translate(selfAt[0], selfAt[1], 0);
            g.pose().mulPose(Axis.ZP.rotationDegrees((float) me[2] + 180f));
            g.pose().scale(1.5f, 1.5f, 1f);
            sprite(g, S_SELF, 0, 0, 0xFFFFFFFF, 1f);
            g.pose().popPose();
            hits.add(hit(selfAt, 90, List.of(Component.translatable("map.skyabyss.mark.self")), null));
        }
    }

    // 印の下の暗い丸 (どんな地の上でも印が浮く)
    private void backing(GuiGraphics g, int x, int y, float alpha) {
        int a = (int) (alpha * (style() == Config.MapStyle.PARCHMENT ? 0x50 : 0x90));
        disc(g, x, y, 8, a << 24 | (style() == Config.MapStyle.PARCHMENT ? 0x3B2A1A : 0x05070A));
    }

    // 塗りつぶした丸 (半分の画素で)
    private static void disc(GuiGraphics g, int cx, int cy, int r, int color) {
        // 1 画素の fill を何十も重ねるので、一度の描画にまとめる (PlaceSkin.batch。中は fill だけ)
        jp.revati.skyabyss.client.ui.PlaceSkin.batch(g, () -> disc0(g, cx, cy, r, color));
    }

    private static void disc0(GuiGraphics g, int cx, int cy, int r, int color) {
        g.pose().pushPose();
        g.pose().scale(0.5f, 0.5f, 1f);
        int rr = r * 2;
        for (int dy = -rr; dy <= rr; dy++) {
            int half = (int) Math.floor(Math.sqrt(rr * rr - dy * dy));
            g.fill(cx * 2 - half, cy * 2 + dy, cx * 2 + half + 1, cy * 2 + dy + 1, color);
        }
        g.pose().popPose();
    }

    private static int layer(MapMarks.Mark m) {
        if (m.rumor()) {
            return 0;
        }
        return switch (m.kind()) {
            case SITE, WAYMARK, SHRINE -> 10;
            case FOOTPRINT, RIBS, SPAWN -> 20;
            case FOE -> 38;
            case TERRITORY -> 36;
            case LOOTCAMP -> 34;
            case FISHING -> 28;
            case CAMP -> 30;
            case TOWN -> 35;
            case TITAN -> 40;
        };
    }

    static int poiSprite(String kind) {
        if (POI_FIGHT.contains(kind)) {
            return S_POI_FIGHT;
        }
        if (POI_TOWER.contains(kind)) {
            return S_POI_TOWER;
        }
        return kind.startsWith("hamlet_") ? S_POI_HAMLET : S_WAYMARK;
    }

    static int sprite(MapMarks.Kind kind) {
        return switch (kind) {
            case TOWN -> S_TOWN;
            case CAMP -> S_CAMP;
            case FOOTPRINT -> S_FOOTPRINT;
            case RIBS -> S_RIBS;
            case WAYMARK -> S_WAYMARK;
            case SITE -> S_SITE;
            case TITAN -> S_TITAN;
            case SHRINE -> S_SHRINE;
            case SPAWN -> S_SPAWN;
            case FOE -> S_FOE;
            case TERRITORY -> S_TOWN;
            case LOOTCAMP -> S_CAMP;
            case FISHING -> S_WAYMARK;
        };
    }

    private Hit hit(int[] at, int order, List<Component> lines, @Nullable String destId) {
        List<FormattedCharSequence> out = new ArrayList<>();
        for (Component c : lines) {
            out.add(c.getVisualOrderText());
        }
        return new Hit(at[0], at[1], order, out, destId);
    }

    @Nullable
    private static Hit nearest(List<Hit> hits, int mx, int my) {
        Hit best = null;
        double bestD = 7;
        for (Hit h : hits) {
            double d = Math.hypot(h.x() - mx, h.y() - my);
            if (d < bestD || (best != null && d <= bestD + 0.01 && h.order() > best.order())) {
                best = h;
                bestD = d;
            }
        }
        return best;
    }

    private List<PartyLocator.Entry> party() {
        if (demo) {
            Minecraft mc = Minecraft.getInstance();
            BlockPos at = mc.player == null ? BlockPos.ZERO : mc.player.blockPosition();
            return List.of(new PartyLocator.Entry("demo", "Alice", Level.OVERWORLD.location().toString(), at.getX() + 60, 64, at.getZ() - 20, 80));
        }
        return PartyMarkers.entries();
    }

    @Nullable
    private BlockPos objective() {
        Minecraft mc = Minecraft.getInstance();
        if (demo) {
            BlockPos at = mc.player == null ? BlockPos.ZERO : mc.player.blockPosition();
            return at.offset(-170, 0, -40);
        }
        ObjectiveStrip.Resolved r = ObjectiveStrip.resolve(mc);
        return r.inside() ? null : r.pos();
    }

    // ---------------------------------------------------------------- 子の海図の一覧とつまみ (旧 TravelChartScreen)
    private double distance(TravelNetwork.Dest d) {
        return Math.hypot(d.x() + 0.5 - chart.originX(), d.z() + 0.5 - chart.originZ());
    }

    private boolean reachable(TravelNetwork.Dest d) {
        return d.valid() && distance(d) >= 64;
    }

    @Nullable
    private TravelNetwork.Dest selectedDest() {
        if (chart == null) {
            return null;
        }
        for (TravelNetwork.Dest d : chart.dests()) {
            if (d.id().equals(selected)) {
                return d;
            }
        }
        return null;
    }

    private Component destDetail(TravelNetwork.Dest d) {
        if (!d.valid()) {
            return d.lock().isEmpty() ? Component.translatable("gui.skyabyss.travel.lost") : Component.translatable("gui.skyabyss.young.lock." + d.lock());
        }
        double dist = distance(d);
        if (dist < 64) {
            return Component.translatable("gui.skyabyss.travel.here");
        }
        return Component.translatable("gui.skyabyss.travel.detail", String.format("%,d", (int) dist), MapText.dir(d.x() + 0.5 - chart.originX(),
                d.z() + 0.5 - chart.originZ()), d.seconds());
    }

    private void drawList(GuiGraphics g, Palette p, int mouseX, int mouseY) {
        List<TravelNetwork.Dest> dests = chart.dests();
        scroll = Mth.clamp(scroll, 0, Math.max(0, dests.size() - listRows));
        for (int i = 0; i < listRows && scroll + i < dests.size(); i++) {
            TravelNetwork.Dest d = dests.get(scroll + i);
            int x = listX;
            int y = listY + i * ROW_H;
            boolean hover = d.valid() && inside(mouseX, mouseY, x, y, ROW_W, ROW_H - 1);
            boolean sel = d.id().equals(selected);
            // 選んだ行は左の印と字の色、乗せた行は字の色だけ (地は塗らない)。行のあいだは点線
            if (sel) {
                skin.choiceMark(g, x - 1, y + ROW_H / 2 - 3);
            }
            if (i + 1 < listRows && scroll + i + 1 < dests.size()) {
                for (int dx = x + 4; dx < x + ROW_W; dx += 2) {
                    g.fill(dx, y + ROW_H - 1, dx + 1, y + ROW_H, 0xFF000000 | skin.soft);
                }
            }
            int lost = 0xFF000000 | mixSkin(skin.soft, skin.face, 0.45f);
            int color = !d.valid() ? lost : 0xFF000000 | (reachable(d) ? skin.ink : skin.soft);
            if (d.kind() == 2 && d.valid() && reachable(d)) {
                color = 0xFF000000 | TravelDest.titanColor(d.name());
            }
            if ((sel || hover) && d.valid() && reachable(d)) {
                color = 0xFF000000 | skin.acc;
            }
            jp.revati.skyabyss.client.ui.FitText.draw(g, font, net.minecraft.network.chat.Component.literal(TravelDest.destName(d).getString()), x + 5, y + 3, ROW_W - 18, color, false);
            g.drawString(font, destDetail(d), x + 5, y + 12, d.valid() ? 0xFF000000 | skin.soft : lost, false);
            if (d.kind() == 1 && d.valid() && chart.leader() && hover) {
                chartBlit(g, x + ROW_W - 11, y + 3, 464, 432, 16, 16);
            }
        }
        if (scroll > 0) {
            jp.revati.skyabyss.client.ui.BookPlate.arrow(g, listX + ROW_W - 9, listY - 9, true, 0xFF000000 | skin.acc);
        }
        if (scroll + listRows < dests.size()) {
            jp.revati.skyabyss.client.ui.BookPlate.arrow(g, listX + ROW_W - 9, listY + listRows * ROW_H, false, 0xFF000000 | skin.acc);
        }
        if (dests.size() <= 1) {
            g.drawString(font, Component.translatable("gui.skyabyss.travel.no_waymarks"), listX + 4, listY + ROW_H + 4, 0xFF000000 | skin.soft, false);
            g.drawString(font, Component.translatable("gui.skyabyss.travel.no_waymarks2"), listX + 4, listY + ROW_H + 14, 0xFF000000 | skin.soft, false);
        }
    }

    private int departX() {
        return listX + 2;
    }

    private int leaveX() {
        return listX + 2 + BTN_W + 8;
    }

    private boolean canDepart() {
        TravelNetwork.Dest sel = selectedDest();
        return chart.leader() && chart.chosen().isEmpty() && sel != null && reachable(sel);
    }

    private boolean canLeave() {
        return chart.chosen().isEmpty() || !chart.leader();
    }

    private void drawButtons(GuiGraphics g, Palette p, int mouseX, int mouseY) {
        button(g, departX(), Component.translatable(chart.chosen().isEmpty() ? "gui.skyabyss.travel.depart" : "gui.skyabyss.travel.departing"),
                canDepart(), true, mouseX, mouseY);
        button(g, leaveX(), Component.translatable("gui.skyabyss.travel.disembark"), canLeave(), false, mouseX, mouseY);
    }

    private void button(GuiGraphics g, int x, Component label, boolean active, boolean primary, int mouseX, int mouseY) {
        skinButton(g, x, BTN_W, label, active, mouseX, mouseY);
    }

    // ---------------------------------------------------------------- 操作
    @Override
    public boolean keyPressed(int key, int scan, int mods) {
        if (MapClient.MAP_KEY.matches(key, scan)) {
            onClose();
            return true;
        }
        // ＋／− (テンキーも) で寄せる・引く。0 で開いたときの縮尺と自分へ戻す
        if (key == org.lwjgl.glfw.GLFW.GLFW_KEY_EQUAL || key == org.lwjgl.glfw.GLFW.GLFW_KEY_KP_ADD) {
            zoomBy(1, cx, cy);
            return true;
        }
        if (key == org.lwjgl.glfw.GLFW.GLFW_KEY_MINUS || key == org.lwjgl.glfw.GLFW.GLFW_KEY_KP_SUBTRACT) {
            zoomBy(-1, cx, cy);
            return true;
        }
        if (key == org.lwjgl.glfw.GLFW.GLFW_KEY_0 || key == org.lwjgl.glfw.GLFW.GLFW_KEY_KP_0) {
            target = chart != null ? FAR : NEAR;
            anchorX = cx;
            anchorY = cy;
            panX = 0;
            panZ = 0;
            click(1.1f);
            return true;
        }
        return super.keyPressed(key, scan, mods);
    }

    @Override
    public boolean mouseScrolled(double mx, double my, double dx, double dy) {
        if (chart != null && mx >= listX - 4) {
            scroll = Mth.clamp(scroll - (int) Math.signum(dy), 0, Math.max(0, chart.dests().size() - listRows));
            return true;
        }
        if (dy != 0) {
            zoomBy(Math.signum(dy), mx, my);
        }
        return true;
    }

    @Override
    public boolean mouseClicked(double mx, double my, int button) {
        int mouseX = (int) mx;
        int mouseY = (int) my;
        // 下の段の釦は押している間 1 画素沈む (どの釦かは左の端で覚える)
        if (button == 0 && mouseY >= btnY && mouseY < btnY + BTN_H) {
            for (int bx : chart == null ? new int[] {minusX(), plusX(), closeX()} : new int[] {minusX(), plusX(), departX(), leaveX()}) {
                int bw = bx == closeX() && chart == null ? CLOSE_W : bx == minusX() || bx == plusX() ? ZB : BTN_W;
                if (mouseX >= bx && mouseX < bx + bw) {
                    downX = bx;
                }
            }
        }
        if (button == 0 && inside(mouseX, mouseY, minusX(), btnY, ZB, BTN_H)) {
            click(0.9f);
            zoomBy(-1, cx, cy);
            return true;
        }
        if (button == 0 && inside(mouseX, mouseY, plusX(), btnY, ZB, BTN_H)) {
            click(1.1f);
            zoomBy(1, cx, cy);
            return true;
        }
        if (button == 0 && chart == null && inside(mouseX, mouseY, closeX(), btnY, CLOSE_W, BTN_H)) {
            click(0.9f);
            onClose();
            return true;
        }
        if (button == 0) {
            MapPrefs.Layer l = layerAt(mouseX, mouseY);
            if (l != null) {
                MapPrefs.toggle(l);
                click(MapPrefs.shows(l) ? 1.2f : 0.9f);
                return true;
            }
            if (inLayerPanel(mouseX, mouseY)) {
                return true;
            }
        }
        // ピン: ホイールを押す・Shift + 左クリック。ピンの上なら消す
        if (radius > 0 && inMap(mx, my) && !onMoon() && (button == 2 || button == 0 && hasShiftDown())
                && !(chart != null && mouseX >= listX - 4)) {
            togglePin(mouseX, mouseY);
            return true;
        }
        if (button == 1 && radius > 0 && inMap(mx, my)) {
            panX = 0;
            panZ = 0;
            return true;
        }
        if (chart == null) {
            return super.mouseClicked(mx, my, button);
        }
        List<TravelNetwork.Dest> dests = chart.dests();
        for (int i = 0; i < listRows && scroll + i < dests.size(); i++) {
            TravelNetwork.Dest d = dests.get(scroll + i);
            int x = listX;
            int y = listY + i * ROW_H;
            if (inside(mouseX, mouseY, x, y, ROW_W, ROW_H - 1)) {
                if (!d.valid()) {
                    return true;
                }
                if (d.kind() == 1 && chart.leader() && inside(mouseX, mouseY, x + ROW_W - 12, y + 2, 10, 10)) {
                    if (!demo) {
                        PacketDistributor.sendToServer(new TravelNetwork.Forget(d.id()));
                    }
                    click(0.8f);
                    return true;
                }
                selected = d.id();
                click(1.2f);
                return true;
            }
        }
        // 地図の上の行き先の印
        TravelNetwork.Dest best = null;
        double bestD = 7;
        for (TravelNetwork.Dest d : dests) {
            int[] at = project(d.x() + 0.5, d.z() + 0.5);
            double dist = Math.hypot(at[0] - mouseX, at[1] - mouseY);
            if (d.valid() && dist < bestD) {
                best = d;
                bestD = dist;
            }
        }
        if (best != null && mouseX < listX - 4) {
            selected = best.id();
            click(1.2f);
            return true;
        }
        TravelNetwork.Dest sel = selectedDest();
        if (inside(mouseX, mouseY, departX(), btnY, BTN_W, BTN_H) && canDepart() && sel != null) {
            if (!demo) {
                PacketDistributor.sendToServer(new TravelNetwork.Choose(sel.id()));
            }
            click(0.7f);
            onClose();
            return true;
        }
        if (inside(mouseX, mouseY, leaveX(), btnY, BTN_W, BTN_H) && canLeave()) {
            if (!demo) {
                PacketDistributor.sendToServer(new TravelNetwork.Disembark());
            }
            click(0.9f);
            onClose();
            return true;
        }
        return super.mouseClicked(mx, my, button);
    }

    // ---------------------------------------------------------------- 載せる物の組 (左下) とピン
    static final int PIN_COLOR = 0xFFE8564A;
    private static final int LAYER_ROW = 14;
    private static final int LAYER_W = SIDE_L - 12;

    private int layerX() {
        return fx + 12 + 6;
    }

    private int layerY() {
        return sideY + 6;
    }

    private boolean inLayerPanel(int mx, int my) {
        return radius > 0 && !onMoon() && inside(mx, my, layerX(), layerY(), LAYER_W, 13 + MapPrefs.Layer.values().length * LAYER_ROW + 2);
    }

    @Nullable
    private MapPrefs.Layer layerAt(int mx, int my) {
        if (radius <= 0 || onMoon()) {
            return null;
        }
        int y0 = layerY() + 13;
        for (MapPrefs.Layer l : MapPrefs.Layer.values()) {
            if (inside(mx, my, layerX() + 2, y0 + l.ordinal() * LAYER_ROW, LAYER_W - 4, LAYER_ROW)) {
                return l;
            }
        }
        return null;
    }

    // 左の札 (MC): 組ごとに、目の印 (出す / 出さない)・絵・名前・数 (見つけた数 / 知っている数)。切った組は暗く
    private void drawLayers(GuiGraphics g, Palette p, int mouseX, int mouseY, List<Hit> hits) {
        if (radius <= 0 || onMoon()) {
            return;
        }
        int x = layerX();
        int y = layerY();
        skin.box(g, fx + 12, sideY, SIDE_L, sideH, 13);
        g.drawString(font, Component.translatable("gui.skyabyss.map.layers"), x + 2, y + 3, 0xFF000000 | skin.soft, false);
        for (MapPrefs.Layer l : MapPrefs.Layer.values()) {
            int ry = y + 16 + l.ordinal() * LAYER_ROW;
            boolean on = MapPrefs.shows(l);
            boolean hover = inside(mouseX, mouseY, x, ry, LAYER_W, LAYER_ROW);
            if (hover) {
                jp.revati.skyabyss.client.ui.PlaceSkin.rounded(g, x - 1, ry - 1, LAYER_W + 2, LAYER_ROW, 2, mixSkin(skin.face, skin.ink, 0.1f));
            }
            // 組の絵 (小さく)
            int ix = x + 6;
            int iy = ry + LAYER_ROW / 2 - 1;
            g.pose().pushPose();
            g.pose().translate(ix, iy, 0);
            g.pose().scale(0.6f, 0.6f, 1f);
            if (l == MapPrefs.Layer.PINS) {
                pin(g, 0, 7, 0, on ? 1f : 0.4f);
            } else {
                sprite(g, layerSprite(l), 0, 0, 0, on ? 1f : 0.4f);
            }
            g.pose().popPose();
            int c = !on ? skin.soft : hover ? skin.acc : skin.ink;
            g.drawString(font, Component.translatable(l.key()), x + 14, ry + 2, 0xFF000000 | c, false);
            // 目の印と数 (右寄せ)
            String n = layerCount(l);
            g.drawString(font, n, x + LAYER_W - 2 - font.width(n), ry + 2, 0xFF000000 | (on ? skin.ink : skin.soft), false);
            eye(g, x + LAYER_W - 12 - font.width(n), ry + 4, on);
        }
        // 下の操作の案内
        int hy = sideY + sideH - 30;
        for (String k : new String[] {"gui.skyabyss.map.hint_pin", "gui.skyabyss.map.hint_zoom"}) {
            jp.revati.skyabyss.client.ui.FitText.draw(g, font, Component.translatable(k), x + 2, hy, LAYER_W - 2, 0xFF000000 | skin.soft, false);
            hy += 11;
        }
    }

    // 目の印 (出す = 開いた目、出さない = 閉じた線)
    private void eye(GuiGraphics g, int x, int y, boolean open) {
        int c = 0xFF000000 | (open ? skin.acc : skin.soft);
        if (open) {
            g.fill(x + 1, y, x + 6, y + 1, c);
            g.fill(x, y + 1, x + 7, y + 3, c);
            g.fill(x + 1, y + 3, x + 6, y + 4, c);
            g.fill(x + 3, y + 1, x + 4, y + 3, 0xFF000000 | skin.face);
        } else {
            g.fill(x, y + 2, x + 7, y + 3, c);
        }
    }

    // 組の数: 見つけた印 / 知っている印 (噂だけの印を含む)。ピンは置いた数
    private String layerCount(MapPrefs.Layer l) {
        if (l == MapPrefs.Layer.PINS) {
            return MapPrefs.pins().size() + "/" + MapPrefs.MAX_PINS;
        }
        int found = 0, all = 0;
        if (sheet != null) {
            for (MapMarks.Mark m : sheet.marks()) {
                if (MapPrefs.layerOf(m) == l) {
                    all++;
                    if (!m.rumor()) {
                        found++;
                    }
                }
            }
        }
        return found == all ? Integer.toString(all) : found + "/" + all;
    }

    // 右の札 (MC): 今いる土地の名前・見つけた割合・種類ごとの数、その下に選んだ印 (指した印の名と方角・距離)
    private void drawSummary(GuiGraphics g, int mouseX, int mouseY, @Nullable Hit hover) {
        if (chart != null || onMoon()) {
            return;
        }
        int bx = fx + fw - 12 - SIDE_R;
        skin.box(g, bx, sideY, SIDE_R, sideH, 17);
        int x = bx + 9, w = SIDE_R - 18, y = sideY + 9;
        Minecraft mc = Minecraft.getInstance();
        int px = mc.player == null ? 0 : mc.player.getBlockX(), pz = mc.player == null ? 0 : mc.player.getBlockZ();
        jp.revati.skyabyss.world.continent.ContinentMap map = jp.revati.skyabyss.world.continent.ContinentMap.get();
        List<Component> name = map.inside(px, pz) ? jp.revati.skyabyss.world.continent.ContinentAreas.mapName(px, pz) : List.of();
        Component land = name.isEmpty() ? Component.translatable("gui.skyabyss.map.offshore") : name.get(0);
        jp.revati.skyabyss.client.ui.FitText.draw(g, font, land, x, y, w, 0xFF000000 | skin.acc, false);
        y += 13;
        int region = map.inside(px, pz) ? map.region(px, pz) : -1;
        int[] found = new int[MapPrefs.Layer.values().length];
        int[] all = new int[found.length];
        int f = 0, a = 0;
        if (sheet != null) {
            for (MapMarks.Mark m : sheet.marks()) {
                if (region >= 0 && (!map.inside(m.x(), m.z()) || map.region(m.x(), m.z()) != region)) {
                    continue;
                }
                int li = MapPrefs.layerOf(m).ordinal();
                all[li]++;
                a++;
                if (!m.rumor()) {
                    found[li]++;
                    f++;
                }
            }
        }
        int pct = a == 0 ? 0 : Math.round(f * 100f / a);
        String ps = Component.translatable("gui.skyabyss.map.found", pct).getString();
        g.drawString(font, ps, x, y, 0xFF000000 | skin.ink, false);
        y += 11;
        g.fill(x, y, x + w, y + 4, 0xFF000000 | skin.edge);
        g.fill(x + 1, y + 1, x + 1 + Math.round((w - 2) * pct / 100f), y + 3, 0xFF000000 | skin.acc);
        y += 10;
        for (MapPrefs.Layer l : MapPrefs.Layer.values()) {
            if (l == MapPrefs.Layer.PINS || all[l.ordinal()] == 0) {
                continue;
            }
            g.drawString(font, Component.translatable(l.key()), x, y, 0xFF000000 | skin.soft, false);
            String n = found[l.ordinal()] + "/" + all[l.ordinal()];
            g.drawString(font, n, x + w - font.width(n), y, 0xFF000000 | skin.ink, false);
            y += 11;
        }
        // 選んだ印
        y = Math.max(y + 6, sideY + sideH / 2 + 10);
        for (int i = 0; i < w; i += 2) {
            g.fill(x + i, y - 5, x + i + 1, y - 4, 0xFF000000 | skin.soft);
        }
        g.drawString(font, Component.translatable("gui.skyabyss.map.picked"), x, y, 0xFF000000 | skin.soft, false);
        y += 12;
        if (hover == null) {
            jp.revati.skyabyss.client.ui.FitText.draw(g, font, Component.translatable("gui.skyabyss.map.pick_hint"), x, y, w, 0xFF000000 | skin.soft, false);
            return;
        }
        boolean first = true;
        for (net.minecraft.util.FormattedCharSequence line : hover.lines()) {
            if (y > sideY + sideH - 14) {
                break;
            }
            g.drawString(font, line, x, y, 0xFF000000 | (first ? skin.acc : skin.ink), false);
            first = false;
            y += 11;
        }
    }

    private static int mixSkin(int a, int b, float t) {
        int r = Math.round(((a >> 16) & 255) * (1 - t) + ((b >> 16) & 255) * t);
        int gg = Math.round(((a >> 8) & 255) * (1 - t) + ((b >> 8) & 255) * t);
        int bl = Math.round((a & 255) * (1 - t) + (b & 255) * t);
        return 0xFF000000 | (r << 16) | (gg << 8) | bl;
    }

    private static int layerSprite(MapPrefs.Layer l) {
        return switch (l) {
            case TOWNS -> S_TOWN;
            case SIGHTS -> S_POI_TOWER;
            case SHRINES -> S_SHRINE;
            case FOES -> S_FOE;
            case CIRCUITS -> S_CAMP;
            default -> S_WAYMARK;
        };
    }

    // ピン: 赤い頭と細い針、頭に番号 (n = 0 なら番号なし)。針の先が (x, y)
    private void pin(GuiGraphics g, int x, int y, int n, float alpha) {
        pin(g, x, y, n, alpha, PIN_COLOR & 0xFFFFFF);
    }

    private void pin(GuiGraphics g, int x, int y, int n, float alpha, int rgb) {
        int a = (int) (alpha * 255) << 24;
        g.fill(x, y - 6, x + 1, y + 1, a | 0x2A2018);
        g.fill(x - 4, y - 14, x + 5, y - 5, a | 0x05070A);
        g.fill(x - 3, y - 13, x + 4, y - 6, a | rgb);
        g.fill(x - 2, y - 12, x, y - 10, a | 0xFFB0A8);
        if (n > 0) {
            String t = String.valueOf(n);
            // 番号は等倍 (頭の 7 段に収まる)
            g.drawString(font, t, x + 1 - font.width(t) / 2, y - 13, a | 0xFFFFFF, false);
        }
    }

    // 指した所にピンを置く (近くのピンの上なら消す)
    private void togglePin(int mouseX, int mouseY) {
        for (MapPrefs.Pin pin : MapPrefs.pins()) {
            int[] at = project(pin.x() + 0.5, pin.z() + 0.5);
            if (Math.hypot(at[0] - mouseX, at[1] - 8 - mouseY) < 9) {
                MapPrefs.remove(pin);
                click(0.8f);
                return;
            }
        }
        double k = radius / view;
        int x = (int) Math.floor(centerX() + (mouseX - cx) / k);
        int z = (int) Math.floor(centerZ() + (mouseY - cy) / k);
        MapPrefs.add(x, z);
        if (!MapPrefs.shows(MapPrefs.Layer.PINS)) {
            MapPrefs.toggle(MapPrefs.Layer.PINS);
        }
        click(1.4f);
    }

    private void click(float pitch) {
        Minecraft.getInstance().getSoundManager().play(SimpleSoundInstance.forUI(jp.revati.skyabyss.registry.SeSounds.UI_BUTTON_CLICK.value(), pitch, 0.5f));
    }

    private static boolean inside(int mx, int my, int x, int y, int w, int h) {
        return mx >= x && my >= y && mx < x + w && my < y + h;
    }

    // ---------------------------------------------------------------- 描く道具
    private static void chartBlit(GuiGraphics g, int x, int y, int u, int v, int w, int h) {
        g.blit(CHART, x, y, w / 2, h / 2, u, v, w, h, 1024, 512);
    }

    // 印を中心 (x, y) に 16x16 で。rim = 縁取りの色 (0 なら縁なし)、alpha = 濃さ
    private static void sprite(GuiGraphics g, int index, int x, int y, int rim, float alpha) {
        sprite(g, index, x, y, rim, alpha, 0, 0f);
    }

    private static void sprite(GuiGraphics g, int index, int x, int y, int rim, float alpha, int tint, float tintAlpha) {
        com.mojang.blaze3d.systems.RenderSystem.enableBlend();
        if (tint != 0) {
            g.setColor(((tint >> 16) & 0xFF) / 255f, ((tint >> 8) & 0xFF) / 255f, (tint & 0xFF) / 255f, tintAlpha);
            g.blit(MARKS, x - 8, y - 8, 16, 16, index * 32, 0, 32, 32, 1024, 64);
            g.setColor(1f, 1f, 1f, 1f);
            return;
        }
        if (rim != 0) {
            g.setColor(((rim >> 16) & 0xFF) / 255f, ((rim >> 8) & 0xFF) / 255f, (rim & 0xFF) / 255f, alpha);
            g.blit(MARKS, x - 8, y - 8, 16, 16, index * 32, 32, 32, 32, 1024, 64);
        }
        g.setColor(1f, 1f, 1f, alpha);
        g.blit(MARKS, x - 8, y - 8, 16, 16, index * 32, 0, 32, 32, 1024, 64);
        g.setColor(1f, 1f, 1f, 1f);
    }

    // 地の模様 (paper.png の which 番目の 128x128 = GUI 64x64) を敷き詰める
    private static void tile(GuiGraphics g, int which, int x, int y, int w, int h) {
        g.enableScissor(x, y, x + w, y + h);
        for (int ty = y; ty < y + h; ty += 64) {
            for (int tx = x; tx < x + w; tx += 64) {
                g.blit(PAPER, tx, ty, 64, 64, which * 128, 0, 128, 128, 384, 128);
            }
        }
        g.disableScissor();
    }

    private static void outlineRect(GuiGraphics g, int x, int y, int w, int h, int c) {
        g.fill(x, y, x + w, y + 1, c);
        g.fill(x, y + h - 1, x + w, y + h, c);
        g.fill(x, y + 1, x + 1, y + h - 1, c);
        g.fill(x + w - 1, y + 1, x + w, y + h - 1, c);
    }

    // 円 (半分の画素で点を打つ)。dash > 0 なら点線
    private static void circle(GuiGraphics g, int cx, int cy, int r, int color, int thick, int dash) {
        // 1 画素の fill を何十も重ねるので、一度の描画にまとめる (PlaceSkin.batch。中は fill だけ)
        jp.revati.skyabyss.client.ui.PlaceSkin.batch(g, () -> circle0(g, cx, cy, r, color, thick, dash));
    }

    private static void circle0(GuiGraphics g, int cx, int cy, int r, int color, int thick, int dash) {
        g.pose().pushPose();
        g.pose().scale(0.5f, 0.5f, 1f);
        for (int t = 0; t < thick; t++) {
            double rr = r * 2 + t;
            int steps = (int) Math.ceil(Math.PI * 2 * rr);
            for (int i = 0; i < steps; i++) {
                if (dash > 0 && (i / (dash * 2)) % 2 == 1) {
                    continue;
                }
                double a = i / (double) steps * Math.PI * 2;
                int x = (int) Math.round(cx * 2 + Math.cos(a) * rr);
                int y = (int) Math.round(cy * 2 + Math.sin(a) * rr);
                g.fill(x, y, x + 1, y + 1, color);
            }
        }
        g.pose().popPose();
    }

    // 点線 (GUI の画素で)。on = 点の長さ、gap = 間
    private static void dashed(GuiGraphics g, int x0, int y0, int x1, int y1, int color, int on, int gap) {
        // 1 画素の fill を何十も重ねるので、一度の描画にまとめる (PlaceSkin.batch。中は fill だけ)
        jp.revati.skyabyss.client.ui.PlaceSkin.batch(g, () -> dashed0(g, x0, y0, x1, y1, color, on, gap));
    }

    private static void dashed0(GuiGraphics g, int x0, int y0, int x1, int y1, int color, int on, int gap) {
        double len = Math.hypot(x1 - x0, y1 - y0);
        if (len < 1) {
            return;
        }
        for (double t = 0; t < len; t += on + gap) {
            for (int k = 0; k < on && t + k < len; k++) {
                int x = x0 + (int) Math.round((x1 - x0) * (t + k) / len);
                int y = y0 + (int) Math.round((y1 - y0) * (t + k) / len);
                g.fill(x, y, x + 1, y + 1, color);
            }
        }
    }
}
