package jp.revati.skyabyss.client.ui;

import java.util.Random;

import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;

// 店 (O3「吹き出しと品の札」) の場所の皮 (docs/review/ui_o3/O3.md の 2 章、ラフは tools/rough/ui_o3_skins.py)。
// 組み方はどこでも同じで、替えるのは色・面の材料 (模様)・縁の飾りだけ。面は紙に見えない重い材料 (濃い木・漆・黒い鉄・石・骨・殻。12/02 にユーザーが A を選んだ)。場所はサーバーが店主の立つ土地から決める (facility/ShopPlace)。
// 描くのは論理の 1 画素ずつ (UiFit の中で画素ちょうど)。模様の乱れは種で決まるので、毎フレーム同じ絵になる。
public enum PlaceSkin {
    CAPITAL("capital", Pat.LACQUER, Pat.LACQUER, Orn.GOLD, 0x2A1A16, 0x0C0806, 0x8A6430, 0xF2E8D4, 0xB8A68A, 0xE8B868,
            new int[] {0xFFE9B0, 0xE8B868, 0xB87C3A, 0x6E4220}, 0x2A1808, 0x3A2620, 0x6E4E2C, 0xE8B868, 0xFFD080),
    WHALE_TOWN("whale_town", Pat.PLANKS, Pat.PLANKS, Orn.BOLTS, 0x3A2A1E, 0x100A06, 0x4A4A50, 0xF0E2C8, 0xB09A7C, 0xE8A860,
            new int[] {0xFFE9B0, 0xE8B868, 0xB87C3A, 0x6E4220}, 0x2A1808, 0x4A3626, 0x6E5640, 0xE8B868, 0xFFD080),
    TIDE_PORT("tide_port", Pat.PLANKS, Pat.PLANKS, Orn.ROPE, 0x2E3A42, 0x0A1218, 0x56666E, 0xEAF2F4, 0x9CB0B8, 0x7FD0E0,
            new int[] {0xE8F4F8, 0x9CC8D8, 0x5A8CA8, 0x2A4A60}, 0x102838, 0x3A4852, 0x6A8088, 0x7FD0E0, 0x9FE0F0),
    STORM_VILLAGE("storm_village", Pat.PLANKS, Pat.PLANKS, Orn.STORM, 0x302E2C, 0x0C0C0E, 0x4A4E56, 0xE8EAEC, 0x9EA2A8, 0xE8C850,
            new int[] {0xF8EEB0, 0xE0C860, 0xA88C30, 0x5A4810}, 0x2A2008, 0x3E3C3A, 0x62666E, 0xE8C850, 0xF4E070),
    EMBER_VILLAGE("ember_village", Pat.IRON, Pat.IRON, Orn.EMBERS, 0x3A3A40, 0x0A0A0C, 0x5A5A62, 0xECE6D6, 0xA9A4A0, 0xF0904A,
            new int[] {0x8A8E98, 0x5A5E68, 0x3A3E48, 0x1A1C22}, 0xF0E6DA, 0x2C2C32, 0x4A4A52, 0xE8703A, 0xFFB070),
    WHALE_BACK("whale_back", Pat.CLOTH, Pat.CLOTH, Orn.BONE, 0x1C2236, 0x0A0C14, 0x2A3048, 0xECE6D6, 0xA9ABB8, 0x8FE0D0,
            new int[] {0xFFFFFF, 0xECE0C4, 0xD2C29C, 0x6A5A40}, 0x3A2A18, 0x232A40, 0x4A5470, 0x5FB8A8, 0x8FE0D0),
    TIDE_BACK("tide_back", Pat.SHELL, Pat.SHELL, Orn.PEARL, 0x2A3E4C, 0x0A1418, 0x4E7A88, 0xEEF6F8, 0xA8C0C8, 0x9FE0E8,
            new int[] {0xF4FAFC, 0xC8DCE4, 0x8AA8B4, 0x3A5460}, 0x1A2A30, 0x334E5C, 0x5A8090, 0x9FE0E8, 0xC8F4F8),
    STORM_BACK("storm_back", Pat.CLOTH, Pat.CLOTH, Orn.STORM, 0x262438, 0x0C0A14, 0x3C3A58, 0xF0ECF8, 0xACA8C0, 0xF4E070,
            new int[] {0xFFF8C8, 0xE8D068, 0xA89030, 0x504010}, 0x2A2008, 0x302E48, 0x56527A, 0xF4E070, 0xF4E070),
    EMBER_BACK("ember_back", Pat.MAGMA, Pat.IRON, Orn.EMBERS, 0x221A18, 0x080404, 0x4A2A20, 0xF0E2D8, 0xB09A90, 0xF0904A,
            new int[] {0xE8A070, 0xB8683A, 0x7A3A1C, 0x3A1A0C}, 0xFFF0E0, 0x2E2220, 0x5A3A30, 0xE8703A, 0xFFB070),
    ABYSS("abyss", Pat.BLOCKS, Pat.BLOCKS, Orn.RUNES, 0x1A1D27, 0x06070C, 0x4C5264, 0xE6E8F0, 0x9CA2B6, 0x8FE0D0,
            new int[] {0xB8BED0, 0x646A7E, 0x4E5466, 0x343848}, 0xE6E8F0, 0x22252F, 0x444A5E, 0x6CC8B6, 0x8FE0D0),
    MOON("moon", Pat.LACQUER, Pat.LACQUER, Orn.PEARL, 0x1E2034, 0x080A14, 0x6A7098, 0xE8ECF8, 0xA0A6C4, 0xB8C4FF,
            new int[] {0xFFFFFF, 0xD8DCF0, 0x9CA2C4, 0x4A5070}, 0x1A1E30, 0x2A2C44, 0x5A6088, 0xB8C4FF, 0xD8E0FF),
    CLOUD_SEA("cloud_sea", Pat.PLANKS, Pat.PLANKS, Orn.GOLD, 0x302820, 0x0E0A06, 0xA87C30, 0xF4EEDC, 0xB8AE96, 0xF0C860,
            new int[] {0xFFF4C8, 0xF0D080, 0xC8A050, 0x7A5A20}, 0x3A2A08, 0x3E342A, 0x7A6440, 0xF0C860, 0xFFE090);

    enum Pat { PLANKS, LACQUER, CLOTH, BLOCKS, IRON, SHELL, MAGMA }

    enum Orn { BOLTS, BONE, RUNES, ROPE, GOLD, EMBERS, STORM, PEARL }

    public final String key;
    final Pat pat;
    final Pat cardPat;
    final Orn orn;
    // 面・外の線・縁・地の字・添えの字・差し色
    public final int face, edge, rim, ink, soft, acc;
    // 名前の札 (明・面・面の下・影) と札の字
    final int[] tag;
    final int tagInk;
    // 品の札の面と縁、選んだ札の縁、選択肢の差し色
    public final int card, cardEdge, sel, choiceAcc;

    PlaceSkin(String key, Pat pat, Pat cardPat, Orn orn, int face, int edge, int rim, int ink, int soft, int acc, int[] tag, int tagInk,
            int card, int cardEdge, int sel, int choiceAcc) {
        this.key = key;
        this.pat = pat;
        this.cardPat = cardPat;
        this.orn = orn;
        this.face = face;
        this.edge = edge;
        this.rim = rim;
        this.ink = ink;
        this.soft = soft;
        this.acc = acc;
        this.tag = tag;
        this.tagInk = tagInk;
        this.card = card;
        this.cardEdge = cardEdge;
        this.sel = sel;
        this.choiceAcc = choiceAcc;
    }

    public static PlaceSkin of(String key) {
        for (PlaceSkin s : values()) {
            if (s.key.equals(key)) {
                return s;
            }
        }
        return CAPITAL;
    }

    // 撮影用: here() の答えを決め打つ (client/dev/ShotRunner の shopskin。null = 立つ場所のまま)
    public static PlaceSkin shotOverride;

    // 話し相手のいない画面 (頼みの帳・持ち物・地図・技・選ぶ画面) の皮: 自分の立つ場所で (店と同じ決め方 facility/ShopPlace)
    public static PlaceSkin here() {
        if (shotOverride != null) {
            return shotOverride;
        }
        net.minecraft.client.player.LocalPlayer p = net.minecraft.client.Minecraft.getInstance().player;
        if (p == null) {
            return CAPITAL;
        }
        return of(jp.revati.skyabyss.facility.ShopPlace.of(p.level().dimension().location().getPath(), p.getBlockX(), p.getBlockZ()));
    }

    // 今の画面の皮 (here() を画面ごとに一度だけ決めて覚える。帳・集まりの型と皮の Tag が使う)
    private static Object screenOwner;
    private static PlaceSkin screenSkin;

    public static PlaceSkin forScreen() {
        Object s = net.minecraft.client.Minecraft.getInstance().screen;
        if (s != screenOwner || screenSkin == null) {
            screenOwner = s;
            screenSkin = here();
        }
        return screenSkin;
    }

    // 面に彫った横の溝 (見出しの段の下・下の段の上の区切り): 暗い線と、その下の明るい線
    public void groove(GuiGraphics g, int x, int y, int w) {
        batch(g, () -> {
            hl(g, x, y, w, mix(face, edge, 0.55f));
            hl(g, x, y + 1, w, mix(face, 0xFFFFFF, 0.1f));
        });
    }

    // 目盛り (経験値・数の進み): 面に彫った暗い溝に、差し色の塗り。塗りの上の辺と先の 1 画素だけ明るい
    public void gauge(GuiGraphics g, int x, int y, int w, int h, float frac, int rgb) {
        int well = 0xFF000000 | mix(edge, 0x000000, 0.45f);
        int fill = Math.max(frac > 0 ? 1 : 0, Math.min(w - 2, Math.round((w - 2) * frac)));
        batch(g, () -> {
            g.fill(x, y, x + w, y + h, 0xFF000000 | mix(face, edge, 0.75f));
            g.fill(x + 1, y + 1, x + w - 1, y + h - 1, well);
            hl(g, x + 1, y + h - 1, w - 1, mix(face, 0xFFFFFF, 0.12f));
            if (fill > 0) {
                g.fill(x + 1, y + 1, x + 1 + fill, y + h - 1, 0xFF000000 | rgb);
                if (h >= 4) {
                    hl(g, x + 1, y + 1, fill, mix(rgb, 0xFFFFFF, 0.35f));
                }
                g.fill(x + fill, y + 1, x + 1 + fill, y + h - 1, 0xFF000000 | mix(rgb, 0xFFFFFF, 0.55f));
            }
        });
    }

    // 送り棒 (一覧の右の辺): 溝とつまみ
    public void scrollBar(GuiGraphics g, int x, int y, int w, int h, int knobY, int knobH) {
        g.fill(x, y, x + w, y + h, 0xFF000000 | mix(face, edge, 0.75f));
        g.fill(x, knobY, x + w, knobY + knobH, 0xFF000000 | mix(acc, face, 0.25f));
    }

    // 小さな札 (種類・基礎の名)。on なら縁が差し色
    public void tagPlate(GuiGraphics g, int x, int y, int w, int h, boolean on) {
        rounded(g, x, y, w, h, 2, 0xFF000000 | (on ? mix(acc, face, 0.2f) : cardEdge));
        rounded(g, x + 1, y + 1, w - 2, h - 2, 1, 0xFF000000 | mix(face, edge, 0.5f));
    }

    // まだ取っていない升・目盛りの色 (面の上で見える、静かな色)
    public int unlit() {
        return 0xFF000000 | mix(face, soft, 0.42f);
    }

    // 世界の上に書く文の後ろに敷く、薄い暗い幕 (字のまとまりだけ。箱にはしない)
    public void veil(GuiGraphics g, int x, int y, int w, int h) {
        // 透ける色なので一段ずつ、重ねずに塗る
        int c = 0x96000000 | mix(edge, 0x000000, 0.35f);
        g.fill(x + 2, y, x + w - 2, y + 1, c);
        g.fill(x + 1, y + 1, x + w - 1, y + 2, c);
        g.fill(x, y + 2, x + w, y + h - 2, c);
        g.fill(x + 1, y + h - 2, x + w - 1, y + h - 1, c);
        g.fill(x + 2, y + h - 1, x + w - 2, y + h, c);
    }

    // 菱 (縁の外の線つき)。rgb は面の色
    public void gem(GuiGraphics g, int cx, int cy, int r, int rgb) {
        batch(g, () -> gem0(g, cx, cy, r, rgb));
    }

    private void gem0(GuiGraphics g, int cx, int cy, int r, int rgb) {
        for (int k = 0; k <= 1; k++) {
            int rr = r + 1 - k;
            int c = k == 0 ? edge : rgb;
            for (int dy = -rr; dy <= rr; dy++) {
                int half = rr - Math.abs(dy);
                hl(g, cx - half, cy + dy, 2 * half + 1, c);
            }
        }
    }

    // ---------------------------------------------------------------- 色の手当て
    static int mix(int a, int b, float t) {
        int r = Math.round(((a >> 16) & 255) * (1 - t) + ((b >> 16) & 255) * t);
        int g = Math.round(((a >> 8) & 255) * (1 - t) + ((b >> 8) & 255) * t);
        int bl = Math.round((a & 255) * (1 - t) + (b & 255) * t);
        return (r << 16) | (g << 8) | bl;
    }

    static final int OUTLINE = 0x18100A;
    static final int[] BRONZE = {0xFFE9B0, 0xE8B868, 0xB87C3A, 0x6E4220};
    static final int[] BONE = {0xFFF8E8, 0xECE0C4, 0xD2C29C, 0xA08C66, 0x6A5A40};
    static final int[] CRYSTAL = {0xE0FFF8, 0x6CC8B6, 0x2F8076, 0x123430};
    static final int GLOW = 0x3FA090;
    static final String[][] RUNES = {{"#...#", ".#.#.", "..#..", ".#.#.", "#...#"}, {"####.", "#....", "###..", "#....", "####."},
            {"..#..", ".###.", "#.#.#", "..#..", "..#.."}, {"#....", "##...", "#.#..", "#..#.", "#####"}, {"#####", "...#.", "..#..", ".#...", "#####"},
            {"#.#.#", "#.#.#", "#####", "..#..", "..#.."}};

    // ---------------------------------------------------------------- 画素の筆
    // 筆の一続き (fill だけ) を一度の描画にまとめる。GuiGraphics.fill は drawManaged の外だと 1 回ごとに GL へ送って描くので、
    // 1 画素の点や 1 行の線を何百も重ねる箱・札で、1 枚の画面に数千回の描画になっていた (地図 18 fps・技の画面 12 fps)。
    // 中で字や絵 (drawString・blit) を描かないこと (まとめた fill が最後に描かれ、重ねの順が変わる)。入れ子は外側でまとめる
    private static int batching;

    public static void batch(GuiGraphics g, Runnable fills) {
        if (batching > 0) {
            fills.run();
            return;
        }
        batching++;
        try {
            g.drawManaged(fills);
        } finally {
            batching--;
        }
    }

    static void rect(GuiGraphics g, int x, int y, int w, int h, int c) {
        if (w > 0 && h > 0) {
            g.fill(x, y, x + w, y + h, 0xFF000000 | c);
        }
    }

    static void dot(GuiGraphics g, int x, int y, int c) {
        g.fill(x, y, x + 1, y + 1, 0xFF000000 | c);
    }

    static void hl(GuiGraphics g, int x, int y, int w, int c) {
        rect(g, x, y, w, 1, c);
    }

    static void vl(GuiGraphics g, int x, int y, int h, int c) {
        rect(g, x, y, 1, h, c);
    }

    // 文字の絵 (# など 1 字 = 1 画素)。pal は字と色を交互に {'#', 色, 'o', 色 ...}
    static void sprite(GuiGraphics g, String[] rows, int x, int y, boolean flipX, boolean flipY, int... pal) {
        int h = rows.length;
        for (int j = 0; j < h; j++) {
            String row = rows[flipY ? h - 1 - j : j];
            int w = row.length();
            for (int i = 0; i < w; i++) {
                char ch = row.charAt(flipX ? w - 1 - i : i);
                for (int k = 0; k + 1 < pal.length; k += 2) {
                    if (ch == pal[k]) {
                        dot(g, x + i, y + j, pal[k + 1]);
                    }
                }
            }
        }
    }

    private static final int[][] CUT = {{}, {1}, {2, 1}, {3, 1, 1}, {4, 2, 1, 1}, {5, 3, 2, 1, 1}};

    // 角を丸めた矩形 (r = 0〜5)
    public static void rounded(GuiGraphics g, int x, int y, int w, int h, int r, int c) {
        int[] cut = CUT[Math.max(0, Math.min(5, r))];
        batch(g, () -> {
            for (int j = 0; j < h; j++) {
                int k = j < cut.length ? cut[j] : (h - 1 - j < cut.length ? cut[h - 1 - j] : 0);
                hl(g, x + k, y + j, w - 2 * k, c);
            }
        });
    }

    static void bolt(GuiGraphics g, int x, int y, int[] ramp) {
        sprite(g, new String[] {".oo.", "ohbo", "obmo", ".oo."}, x, y, false, false, 'o', OUTLINE, 'h', ramp[0], 'b', ramp[1], 'm', ramp[3]);
    }

    // ---------------------------------------------------------------- 面の模様
    void paintFace(GuiGraphics g, int x, int y, int w, int h, int seed, boolean forCard) {
        int base = forCard ? card : face;
        Pat k = forCard ? cardPat : pat;
        rect(g, x, y, w, h, base);
        Random rnd = new Random(seed * 7919L + ordinal());
        switch (k) {
            case PLANKS -> {
                int step = forCard ? 10 : 9;
                for (int j = y + step; j < y + h - 2; j += step) {
                    hl(g, x + 1, j, w - 2, mix(base, 0, 0.30f));
                    hl(g, x + 1, j + 1, w - 2, mix(base, 0xFFFFFF, 0.05f));
                    if (w > 34) {
                        vl(g, x + 16 + rnd.nextInt(w - 32), j - step + 1, step - 1, mix(base, 0, 0.22f));
                    }
                }
                for (int n = w * h / 70; n > 0; n--) {
                    hl(g, x + 2 + rnd.nextInt(Math.max(1, w - 4)), y + 2 + rnd.nextInt(Math.max(1, h - 4)), 3 + rnd.nextInt(6), mix(base, 0, 0.07f));
                }
            }
            case CLOTH -> {
                int c = mix(base, 0xFFFFFF, 0.08f);
                for (int j = 0; j < h; j++) {
                    for (int i = (j % 2) * 3; i < w; i += 7) {
                        dot(g, x + i, y + j, c);
                    }
                }
            }
            case BLOCKS -> {
                int line = mix(base, 0, 0.3f);
                for (int j = 0; j < h; j += 10) {
                    hl(g, x, y + j, w, line);
                    int off = ((j / 10) % 2 == 0) ? 9 : 0;
                    for (int i = off; i < w; i += 18) {
                        vl(g, x + i, y + j, Math.min(10, h - j), line);
                    }
                }
                for (int n = w * h / 60; n > 0; n--) {
                    dot(g, x + rnd.nextInt(w), y + rnd.nextInt(h), mix(base, 0xFFFFFF, 0.06f));
                }
            }
            case IRON -> {
                for (int j = 14; j < h; j += 14) {
                    hl(g, x, y + j, w, mix(base, 0, 0.35f));
                    hl(g, x, y + j + 1, w, mix(base, 0xFFFFFF, 0.08f));
                }
                for (int n = w * h / 45; n > 0; n--) {
                    dot(g, x + rnd.nextInt(w), y + rnd.nextInt(h), mix(base, 0, 0.2f));
                }
            }
            case SHELL -> {
                int[] cols = k == Pat.SHELL
                        ? new int[] {mix(base, 0xFFFFFF, 0.25f), mix(base, 0x9FE0E8, 0.25f), mix(base, 0xF0D0E0, 0.2f)}
                        : new int[] {mix(base, 0x9FE0E8, 0.22f), mix(base, 0xC8B8F0, 0.2f), mix(base, 0xF4F0FF, 0.18f)};
                // 斜めの細い光の帯 (7 画素ごとに 2 画素)
                for (int j = 0; j < h; j++) {
                    for (int i = 0; i < w; i++) {
                        int d = i - j;
                        if (Math.floorMod(d, 7) < 2) {
                            dot(g, x + i, y + j, cols[Math.floorMod(Math.floorDiv(d, 7), cols.length)]);
                        }
                    }
                }
            }
            case MAGMA -> {
                for (int n = Math.max(3, w / 30); n > 0; n--) {
                    int cx = rnd.nextInt(w), cy = rnd.nextInt(h);
                    for (int s = 8 + rnd.nextInt(10); s > 0; s--) {
                        if (cx >= 0 && cx < w - 1 && cy >= 0 && cy < h) {
                            dot(g, x + cx, y + cy, mix(base, 0xE8703A, forCard ? 0.35f : 0.5f));
                            dot(g, x + cx + 1, y + cy, mix(base, 0x7A2A10, 0.5f));
                        }
                        cx += rnd.nextInt(3) - 1;
                        cy += rnd.nextInt(2);
                    }
                }
            }
            case LACQUER -> {
                // 漆を塗った濃い板: 縦の細い木目と、左上から斜めに走る鈍い艶の帯
                for (int n = w * h / 40; n > 0; n--) {
                    int yy = rnd.nextInt(Math.max(1, h)), len = 2 + rnd.nextInt(7);
                    vl(g, x + rnd.nextInt(w), y + yy, Math.min(len, h - yy), mix(base, 0, 0.18f));
                }
                int sheen = mix(base, 0xFFE0B0, 0.10f);
                for (int j = 0; j < h; j++) {
                    for (int i = 0; i < w; i++) {
                        int d = i + j - h / 2;
                        if (d >= 0 && d < 3 && i < w * 2 / 3) {
                            dot(g, x + i, y + j, sheen);
                        }
                    }
                }
            }
        }
    }

    // ---------------------------------------------------------------- 縁の飾り
    void ornament(GuiGraphics g, int x, int y, int w, int h) {
        switch (orn) {
            case BOLTS -> {
                bolt(g, x + 4, y + 4, BRONZE);
                bolt(g, x + w - 8, y + 4, BRONZE);
                bolt(g, x + 4, y + h - 8, BRONZE);
                bolt(g, x + w - 8, y + h - 8, BRONZE);
            }
            case BONE -> {
                boneRun(g, x + 2, y - 3, w - 4, 7, 5);
                boneRun(g, x + 2, y + h - 4, w - 4, 7, 6);
            }
            case RUNES -> {
                Random rnd = new Random(7);
                // 低い箱 (下の段など) では字に重なるので、下の縁の文字は描かない
                for (int xx = x + 12; h >= 60 && xx < x + w - 14; xx += 9) {
                    String[] r = RUNES[rnd.nextInt(RUNES.length)];
                    sprite(g, r, xx, y + h - 9, false, false, '#', GLOW);
                }
                crystal(g, x - 3, y - 4, false);
                crystal(g, x + w - 4, y - 4, true);
            }
            case ROPE -> {
                for (int i = x + 2; i < x + w - 2; i++) {
                    int c = ((i / 2) % 2 == 1) ? 0xC8A878 : 0x8A6A40;
                    dot(g, i, y + 1, c);
                    dot(g, i, y + h - 2, c);
                }
                String[] buoy = {".oo.", "obbo", "obbo", ".oo."};
                sprite(g, buoy, x - 2, y - 2, false, false, 'o', 0x3A2A18, 'b', 0xE8F0F4);
                sprite(g, buoy, x + w - 6, y - 2, false, false, 'o', 0x3A2A18, 'b', 0xE8F0F4);
            }
            case GOLD -> {
                String[] c = {"ggggggggg", "gwww.....", "gw.......", "gw.g.....", "g..g.....", "g........", "g........", "g........", "g........"};
                sprite(g, c, x - 1, y - 1, false, false, 'g', 0xE8B868, 'w', 0xFFF0C8);
                sprite(g, c, x + w - 8, y - 1, true, false, 'g', 0xE8B868, 'w', 0xFFF0C8);
                sprite(g, c, x - 1, y + h - 8, false, true, 'g', 0xE8B868, 'w', 0xFFF0C8);
                sprite(g, c, x + w - 8, y + h - 8, true, true, 'g', 0xE8B868, 'w', 0xFFF0C8);
            }
            case EMBERS -> {
                Random rnd = new Random(3);
                for (int n = 0; n < 14; n++) {
                    dot(g, x + rnd.nextInt(Math.max(1, w)), y - 2 - rnd.nextInt(5), rnd.nextFloat() < 0.6f ? 0xE8703A : 0xFFC060);
                }
                int[] iron = {0x8A8E98, 0x5A5E68, 0x3A3E48, 0x1A1C22};
                bolt(g, x + 4, y + 4, iron);
                bolt(g, x + w - 8, y + 4, iron);
            }
            case STORM -> {
                String[] bolt = {"...#", "..##", ".##.", "####", ".##.", "##..", "#..."};
                sprite(g, bolt, x + w - 30, y - 6, false, false, '#', 0xF4E070);
                sprite(g, bolt, x + 18, y + h - 2, false, false, '#', 0xF4E070);
            }
            case PEARL -> {
                String[] p = {".oo.", "owho", "ohho", ".oo."};
                sprite(g, p, x - 3, y - 3, false, false, 'o', 0x3A4858, 'w', 0xFFFFFF, 'h', 0xD8E8F0);
                sprite(g, p, x + w - 5, y - 3, false, false, 'o', 0x3A4858, 'w', 0xFFFFFF, 'h', 0xD8E8F0);
                sprite(g, p, x - 3, y + h - 5, false, false, 'o', 0x3A4858, 'w', 0xFFFFFF, 'h', 0xD8E8F0);
                sprite(g, p, x + w - 5, y + h - 5, false, false, 'o', 0x3A4858, 'w', 0xFFFFFF, 'h', 0xD8E8F0);
            }
        }
    }

    // 骨の縁: 長い骨をつないだ形。つなぎ目は丸く張り出す関節、胴は少し細い
    static void boneRun(GuiGraphics g, int x, int y, int length, int thick, int seed) {
        Random rnd = new Random(seed);
        int pos = 0;
        while (pos < length) {
            int seg = Math.min(length - pos, 46 + rnd.nextInt(24));
            for (int k = 0; k < seg; k++) {
                int e = Math.min(k, seg - 1 - k);
                int bulge = e < 2 ? 2 : e < 4 ? 1 : 0;
                int waist = seg > 20 && Math.abs(k - seg / 2f) < seg / 4f ? 1 : 0;
                int t = thick + 2 * bulge - 2 * waist;
                int off = -bulge + waist;
                for (int d = 0; d < t; d++) {
                    float f = d / (float) Math.max(1, t - 1);
                    int c = f < 0.2f ? BONE[0] : f < 0.5f ? BONE[1] : f < 0.78f ? BONE[2] : BONE[3];
                    if (d == 0 || d == t - 1) {
                        c = OUTLINE;
                    }
                    dot(g, x + pos + k, y + off + d, c);
                }
            }
            pos += seg;
        }
    }

    static void crystal(GuiGraphics g, int x, int y, boolean flip) {
        sprite(g, new String[] {"...o...", "..oho..", "..ohmo.", ".oohmo.", "ohbohmo", "ohbbmmo", "obbmmdo", "ooooooo"}, x, y, flip, false,
                'o', 0x0C0E14, 'h', CRYSTAL[0], 'b', CRYSTAL[1], 'm', CRYSTAL[2], 'd', CRYSTAL[3]);
    }

    // ---------------------------------------------------------------- 部品
    // 台・吹き出しの箱: 外の線・縁・面の模様・縁の飾り
    public void box(GuiGraphics g, int x, int y, int w, int h, int seed) {
        batch(g, () -> {
            rounded(g, x, y, w, h, 5, edge);
            rounded(g, x + 1, y + 1, w - 2, h - 2, 4, rim);
            rounded(g, x + 3, y + 3, w - 6, h - 6, 3, face);
            paintFace(g, x + 4, y + 4, w - 8, h - 8, seed, false);
            ornament(g, x, y, w, h);
        });
    }

    // 品の札 (on = 選んだ札。縁が差し色)
    public void card(GuiGraphics g, int x, int y, int w, int h, boolean on, boolean hover, int seed) {
        int e = on ? sel : hover ? mix(cardEdge, sel, 0.5f) : cardEdge;
        batch(g, () -> {
            rounded(g, x, y, w, h, 3, e);
            rounded(g, x + 1, y + 1, w - 2, h - 2, 2, e);
            rounded(g, x + 2, y + 2, w - 4, h - 4, 2, card);
            paintFace(g, x + 3, y + 3, w - 6, h - 6, seed, true);
            hl(g, x + 3, y + 2, w - 6, mix(card, 0xFFFFFF, 0.15f));
        });
    }

    // 皮の釦 (選ぶ画面の決め・地図の段で同じ): 札の上に字。乗せると縁と字が差し色、押すと 1 画素沈む、押せないときは添えの色
    public void button(GuiGraphics g, Font font, int x, int y, int w, int h, Component label, boolean active, boolean over, boolean down, int seed) {
        boolean on = active && over;
        int dy = on && down ? 1 : 0;
        card(g, x, y + dy, w, h, on, false, seed);
        int c = !active ? soft : on ? acc : ink;
        FitText.drawCentered(g, font, label, x + w / 2, y + dy + (h - 8) / 2, w - 8, 0xFF000000 | c, false);
    }

    // 吹き出しの尾 (上へ向く。x, y は尾の根もとの左)
    public void tail(GuiGraphics g, int x, int y) {
        batch(g, () -> sprite(g, new String[] {"....o.....", "...ofo....", "..offfo...", ".offfffo..", "offfffffo."}, x, y - 5, false, false, 'o', edge, 'f', rim));
    }

    // 吹き出し (会話と店で同じ。docs/review/ui_o3/O3.md の 1 章): 箱・上へ向く尾・上の縁の名前の札。
    // tagX = 名前の札の左 (箱の左からの距離)。名前の札の右の端を返す
    public int bubble(GuiGraphics g, Font font, int x, int y, int w, int h, int tagX, Component name) {
        box(g, x, y, w, h, 41);
        // 尾は名前の札の右 (店では x + 98。会話は肖像のぶん名前の札が右へ寄るので、その先)
        tail(g, Math.max(x + 98, x + tagX + font.width(name) + 20), y);
        return x + tagX + nameTag(g, font, x + tagX, y - 7, name);
    }

    // 名前の札 (吹き出しの上の縁)。幅を返す
    public int nameTag(GuiGraphics g, Font font, int x, int y, Component name) {
        int w = font.width(name) + 12;
        batch(g, () -> {
            rounded(g, x, y, w, 14, 2, edge);
            rounded(g, x + 1, y + 1, w - 2, 12, 1, tag[1]);
            rect(g, x + 2, y + 7, w - 4, 5, tag[2]);
            hl(g, x + 2, y + 1, w - 4, tag[0]);
            hl(g, x + 2, y + 12, w - 4, tag[3]);
        });
        g.drawString(font, name, x + 6, y + 3, 0xFF000000 | tagInk, false);
        return w;
    }

    // つまみ: 台の上の縁から出る耳。選んだ耳は台の面とつながり、ほかは一段暗い。耳の幅を返す
    public int tab(GuiGraphics g, Font font, int x, int y, Component label, boolean on, boolean hover) {
        int w = font.width(label) + 14;
        int top = on ? y - 13 : y - 11;
        int f = on ? face : mix(face, 0, hover ? 0.1f : 0.22f);
        batch(g, () -> {
            rounded(g, x, top, w, (y - top) + 3, 3, edge);
            rounded(g, x + 1, top + 1, w - 2, (y - top) + 2, 2, rim);
            rect(g, x + 2, top + 2, w - 4, (y - top) + 1, f);
            hl(g, x + 3, top + 2, w - 6, mix(f, 0xFFFFFF, 0.25f));
            if (on) {
                rect(g, x + 2, y, w - 4, 4, face);
            } else {
                hl(g, x + 1, y + 1, w - 2, edge);
            }
        });
        g.drawString(font, label, x + (w - font.width(label)) / 2, top + 3, 0xFF000000 | (on ? acc : mix(ink, f, 0.25f)), false);
        return w;
    }

    public static int tabWidth(Font font, Component label) {
        return font.width(label) + 14;
    }

    // 手持ちの札 (右寄せ。右の端 x1)
    public void purse(GuiGraphics g, int x1, int y, int w) {
        batch(g, () -> {
            rounded(g, x1 - w, y, w, 16, 4, edge);
            rounded(g, x1 - w + 1, y + 1, w - 2, 14, 3, rim);
            rounded(g, x1 - w + 2, y + 2, w - 4, 12, 2, face);
        });
    }

    // 世界の上にじかに書く字 (8 方向に暗い縁)
    public static void outlined(GuiGraphics g, Font font, Component s, int x, int y, int color) {
        int ol = 0xFF0C0A08;
        for (int dx = -1; dx <= 1; dx++) {
            for (int dy = -1; dy <= 1; dy++) {
                if (dx != 0 || dy != 0) {
                    g.drawString(font, s, x + dx, y + dy, ol, false);
                }
            }
        }
        g.drawString(font, s, x, y, 0xFF000000 | color, false);
    }

    // 選んだ選択肢の印 (右向きの三角)
    public void choiceMark(GuiGraphics g, int x, int y) {
        batch(g, () -> sprite(g, new String[] {"#..", "##.", "###", "##.", "#.."}, x, y, false, false, '#', choiceAcc));
    }
}
