package jp.revati.skyabyss.client.ui;

import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;

// 画素の板の絵柄「鐘の銅」(docs/design/56 の 2.1)。枠・欄・升・釦を、字と同じ画素の格子で一画素ずつ塗る。
// 絵は Paper.draw が名前ごとに一度塗って使い回す (名前に大きさ・状態・色を入れる)。色は Pal、差し色は Accent (職・土地の色)。
// 透かし: fade(g, a) 〜 fadeEnd(g) のあいだに描いた絵・字・塗りは、まとめて a 倍の濃さになる (品と姿は透けないので、半分を超えたら描く)
public final class Plate {
    private Plate() {
    }

    public static final int REST = 0, HOVER = 1, PRESS = 2, FLAT = 3, ON = 4;

    // ---------- 色 ----------
    public static final class Pal {
        // 絵の色 (ARGB)
        public final int outline, slab, slabHi, slabLo, well, wellTL, wellBR, fHi, f, fLo, fDeep, pat, patLo;
        // 暗い地 (板・欄) の上の字 (RGB): 地の文・添え・まだ・見出し・値
        public final int text, soft, dim, head, value;
        // 板の上にじかに書く字 (石板は墨、ほかは暗い地と同じ)
        public final int ink, inkSoft, inkHead;
        // 文の塊の下に暗い欄が要るか (石板)

        Pal(int outline, int slab, int slabHi, int slabLo, int well, int wellTL, int wellBR, int fHi, int f, int fLo, int fDeep, int pat, int patLo,
                int text, int soft, int dim, int head, int value, int ink, int inkSoft, int inkHead) {
            this.outline = outline;
            this.slab = slab;
            this.slabHi = slabHi;
            this.slabLo = slabLo;
            this.well = well;
            this.wellTL = wellTL;
            this.wellBR = wellBR;
            this.fHi = fHi;
            this.f = f;
            this.fLo = fLo;
            this.fDeep = fDeep;
            this.pat = pat;
            this.patLo = patLo;
            this.text = text;
            this.soft = soft;
            this.dim = dim;
            this.head = head;
            this.value = value;
            this.ink = ink;
            this.inkSoft = inkSoft;
            this.inkHead = inkHead;
        }
    }

    // 鐘の銅: 深い石の板・銅の縁 (明 → 暗)・緑青・骨色の字・鐘の金の見出し・碑文の青緑の値
    private static final Pal BRONZE = new Pal(0xFF07080C, 0xFF181C28, 0xFF252B3C, 0xFF0F121A, 0xFF10131C, 0xFF08090E, 0xFF2A3044,
            0xFFF2C47C, 0xFFC48A44, 0xFF83502A, 0xFF4C2C1A, 0xFF5FB8A8, 0xFF2F8076,
            0xECE6D6, 0xA9ABB8, 0x6C7084, 0xF2C47C, 0x8FE0D0, 0xECE6D6, 0xA9ABB8, 0xF2C47C);
    public static Pal pal() {
        return BRONZE;
    }

    // 二つの色を混ぜる (t = 0 で a、1 で b)。不透明の ARGB を返す
    public static int mix(int a, int b, float t) {
        t = Math.max(0f, Math.min(1f, t));
        int r = Math.round(((a >> 16) & 255) + (((b >> 16) & 255) - ((a >> 16) & 255)) * t);
        int gr = Math.round(((a >> 8) & 255) + (((b >> 8) & 255) - ((a >> 8) & 255)) * t);
        int bl = Math.round((a & 255) + ((b & 255) - (a & 255)) * t);
        return 0xFF000000 | (r << 16) | (gr << 8) | bl;
    }

    // 差し色 (明・中・暗・板に沈めた色)
    public record Accent(int hi, int mid, int lo, int deep) {
        public static Accent of(int rgb) {
            int c = 0xFF000000 | rgb;
            return new Accent(mix(c, 0xFFFFFFFF, 0.42f), c, mix(c, 0xFF000000, 0.48f), mix(c, 0xFF11131B, 0.80f));
        }
    }

    // 職を選ぶ前・職によらない所の差し色 (月の銀)
    public static final Accent NEUTRAL = Accent.of(0x9AA8D0);
    // 職の差し色 (Job の並び): 戦士 = 鐘の金、鍛冶師 = 熾火、魔法使い = 月、弓使い = 苔、暗殺者 = 淵の紅、呪術師 = 碑文の青緑
    private static final Accent[] JOBS = {Accent.of(0xE2A64E), Accent.of(0xE8703A), Accent.of(0x8E9CF2), Accent.of(0x8CC460), Accent.of(0xDA4E6C),
            Accent.of(0x4FC8B6)};

    // 職によらない画面の差し色 (鐘の金)
    public static final Accent GOLD = Accent.of(0xE2A64E);

    public static Accent job(int ordinal) {
        return ordinal < 0 || ordinal >= JOBS.length ? NEUTRAL : JOBS[ordinal];
    }

    // ---------- 透かし ----------
    public static void fade(GuiGraphics g, float a) {
        // 絵 (blit) は混ぜる設定が切れていると透けないので、ここで入れる
        com.mojang.blaze3d.systems.RenderSystem.enableBlend();
        com.mojang.blaze3d.systems.RenderSystem.defaultBlendFunc();
        g.setColor(1f, 1f, 1f, Math.max(0f, Math.min(1f, a)));
    }

    public static void fadeEnd(GuiGraphics g) {
        g.setColor(1f, 1f, 1f, 1f);
    }

    // ---------- 塗りの道具 ----------
    private static void clear(Paper.Sheet s, int x, int y) {
        if (x >= 0 && y >= 0 && x < s.w && y < s.h) {
            s.img.setPixelRGBA(x, y, 0);
        }
    }

    // 一画素の輪。上と左は tl、下と右は br
    private static void ring(Paper.Sheet s, int x, int y, int w, int h, int tl, int br) {
        s.rect(x, y, w, 1, tl);
        s.rect(x, y + 1, 1, h - 2, tl);
        s.rect(x, y + h - 1, w, 1, br);
        s.rect(x + w - 1, y + 1, 1, h - 1, br);
    }

    private static final int[][] BAYER = {{0, 8, 2, 10}, {12, 4, 14, 6}, {3, 11, 1, 9}, {15, 7, 13, 5}};

    // 色の段 ramp を t (0..1) で引く。段のあいだは 4x4 の網で混ぜる
    private static int dither(int[] ramp, float t, int x, int y) {
        float f = Math.max(0f, Math.min(1f, t)) * (ramp.length - 1);
        int i = (int) Math.floor(f);
        if (i >= ramp.length - 1) {
            return ramp[ramp.length - 1];
        }
        return f - i > (BAYER[y & 3][x & 3] + 0.5f) / 16f ? ramp[i + 1] : ramp[i];
    }

    // 画面を開いたときの入り: 舞台ごと 100ms で一度濃くなる (ずらさない。UiFit.end が戻す)。舞台の地を描く前に呼ぶ
    private static Object fadeOwner;
    private static long fadeAt;

    public static void openFade(GuiGraphics g) {
        fade(g, openAlpha());
    }

    // 開いてからの濃さ (0..1。100ms で 1)
    public static float openAlpha() {
        Object s = net.minecraft.client.Minecraft.getInstance().screen;
        if (s != fadeOwner) {
            fadeOwner = s;
            fadeAt = net.minecraft.Util.getMillis();
        }
        return Math.max(0f, Math.min(1f, (net.minecraft.Util.getMillis() - fadeAt) / OPEN_MS));
    }

    public static final float OPEN_MS = 100f;

    // 切り絵の紙一枚 (Paper.cut) の代わり: 紙の色で部品を決める。生成り = 沈んだ欄、桃色 = 灯った升、黒 = 浮いた升、ほか = 平らな升
    public static void piece(GuiGraphics g, int x, int y, int w, int h, int body) {
        if (w < 4 || h < 4) {
            g.fill(x, y, x + w, y + h, body);
            return;
        }
        switch (body & 0xFFFFFF) {
            case 0xECE4D6, 0xFFF6EA, 0xC9BFAE, 0x2A3044 -> well(g, x, y, w, h);
            case 0xE45A9C, 0xF89CD2, 0xCC4A8A, 0xC48A44, 0xF2C47C, 0xA8743A -> tile(g, x, y, w, h, ON, GOLD);
            case 0x181722, 0x0E0D14, 0x181C28, 0x0F121A -> tile(g, x, y, w, h, REST, GOLD);
            default -> tile(g, x, y, w, h, FLAT, GOLD);
        }
    }

    // ---------- HUD の部品 (docs/design/56 の 5 章) ----------
    // HUD の札・帯・印は、どれもここの部品で描く。大きさが字で変わるので絵 (Paper.draw) にせず g.fill で塗る。
    // 色は Pal からじかに取る (切り絵の色の写し Plate.paint には頼らない)。a = 全体の濃さ (0..1。出入りの透かし)

    // 札の地の濃さ (少し透ける。後ろの景色が分かる)
    public static final int HUD_ALPHA = 0xDC;

    // 色に濃さを掛ける (base = a が 1 のときの濃さ 0..255)
    public static int alpha(int rgb, int base, float a) {
        int v = Math.round(base * Math.max(0f, Math.min(1f, a)));
        return (v << 24) | (rgb & 0xFFFFFF);
    }

    // HUD の札の地: 少し透ける石の板。上の端に銅の線 (左の 3 画素は明るい)、その下に一段明るい石、下の端に暗い縁、右と下に 1 画素の影。角は 1 画素落とす
    public static void hud(GuiGraphics g, int x0, int y0, int x1, int y1) {
        hudCard(g, x0, y0, x1, y1, 0, 1f);
    }

    // accent = 左の端の 2 画素の筋の色 (意味の色。0 = 筋なし)
    public static void hudCard(GuiGraphics g, int x0, int y0, int x1, int y1, int accent, float a) {
        if (a <= 0.02f || x1 - x0 < 4 || y1 - y0 < 4) {
            return;
        }
        Pal p = pal();
        g.fill(x0 + 2, y1, x1 + 1, y1 + 1, alpha(0, 0x70, a));
        g.fill(x1, y0 + 2, x1 + 1, y1, alpha(0, 0x70, a));
        g.fill(x0 + 1, y0, x0 + 4, y0 + 1, alpha(p.fHi, 0xFF, a));
        g.fill(x0 + 4, y0, x1 - 1, y0 + 1, alpha(p.f, 0xFF, a));
        g.fill(x0, y0 + 1, x1, y0 + 2, alpha(p.slabHi, HUD_ALPHA, a));
        g.fill(x0, y0 + 2, x1, y1 - 1, alpha(p.slab, HUD_ALPHA, a));
        g.fill(x0 + 1, y1 - 1, x1 - 1, y1, alpha(p.slabLo, 0xF0, a));
        if ((accent & 0xFFFFFF) != 0 || (accent >>> 24) != 0) {
            int ac = 0xFF000000 | accent;
            g.fill(x0, y0 + 1, x0 + 2, y1 - 1, alpha(ac, 0xFF, a));
            g.fill(x0, y1 - 2, x0 + 2, y1 - 1, alpha(mix(ac, 0xFF000000, 0.40f), 0xFF, a));
        }
    }

    // 札の中の区切り (暗い溝と、その下の明るい線)
    public static void hudRule(GuiGraphics g, int x, int y, int w, float a) {
        Pal p = pal();
        g.fill(x, y, x + w, y + 1, alpha(p.outline, 0xC0, a));
        g.fill(x, y + 1, x + w, y + 2, alpha(p.slabHi, 0xC0, a));
    }

    // HUD の帯: 溝の中に塗り。塗りは上の一行が光、下の一行が暗い縁、先の一画素が明るい。ghost = 減った分の遅れて縮む影 (frac より大きいときだけ出る)。
    // 高さ 7 以上は銅の縁つき (rim = 縁の色。0 = 銅。打たれた・足りないときに光らせる)、それより細いものは縁なしの溝 (上と左が暗く、下が明るい)
    public static void bar(GuiGraphics g, int x, int y, int w, int h, float frac, float ghost, int color, int rim, float a) {
        Pal p = pal();
        boolean framed = h >= 7;
        int ix = x + 1;
        int iy = y + 1;
        int iw = w - 2;
        int ih = h - 2;
        if (framed) {
            int hi = rim != 0 ? rim : p.f;
            int lo = rim != 0 ? mix(0xFF000000 | rim, 0xFF000000, 0.35f) : p.fLo;
            g.fill(x + 1, y, x + w - 1, y + 1, alpha(hi, 0xFF, a));
            g.fill(x, y + 1, x + 1, y + h - 1, alpha(hi, 0xFF, a));
            g.fill(x + w - 1, y + 1, x + w, y + h - 1, alpha(lo, 0xFF, a));
            g.fill(x + 1, y + h - 1, x + w - 1, y + h, alpha(lo, 0xFF, a));
            g.fill(x + 2, y + h, x + w, y + h + 1, alpha(0, 0x70, a));
            g.fill(ix, iy, ix + iw, iy + 1, alpha(p.wellTL, 0xFF, a));
            g.fill(ix, iy + 1, ix + iw, iy + ih, alpha(p.well, 0xFF, a));
        } else {
            g.fill(x, y, x + w, y + 1, alpha(p.outline, 0xFF, a));
            g.fill(x, y + 1, x + 1, y + h - 1, alpha(p.outline, 0xFF, a));
            g.fill(x + w - 1, y + 1, x + w, y + h - 1, alpha(p.outline, 0xFF, a));
            g.fill(x, y + h - 1, x + w, y + h, alpha(p.wellBR, 0xFF, a));
            g.fill(ix, iy, ix + iw, iy + ih, alpha(p.well, 0xFF, a));
        }
        int fill = Math.round(iw * Math.max(0f, Math.min(1f, frac)));
        int gh = Math.round(iw * Math.max(0f, Math.min(1f, ghost)));
        int c = 0xFF000000 | color;
        if (gh > fill) {
            g.fill(ix + fill, iy, ix + gh, iy + ih, alpha(mix(c, 0xFFFFFFFF, 0.70f), 0xFF, a));
        }
        if (fill > 0) {
            g.fill(ix, iy, ix + fill, iy + ih, alpha(c, 0xFF, a));
            if (ih >= 2) {
                g.fill(ix, iy, ix + fill, iy + 1, alpha(mix(c, 0xFFFFFFFF, 0.40f), 0xFF, a));
            }
            if (ih >= 3) {
                g.fill(ix, iy + ih - 1, ix + fill, iy + ih, alpha(mix(c, 0xFF000000, 0.38f), 0xFF, a));
            }
            if (fill >= 3 && fill < iw && ih >= 3) {
                g.fill(ix + fill - 1, iy + 1, ix + fill, iy + ih - 1, alpha(mix(c, 0xFFFFFFFF, 0.55f), 0xFF, a));
            }
        }
    }

    // 帯の目盛り (n 等分の細い暗い線。帯の内側に引く)
    public static void barTicks(GuiGraphics g, int x, int y, int w, int h, int n, float a) {
        for (int i = 1; i < n; i++) {
            int tx = x + 1 + (w - 2) * i / n;
            g.fill(tx, y + 1, tx + 1, y + h - 1, alpha(0, 0x60, a));
        }
    }

    // 小さな菱の印 (5x5。暗い縁の中に色)。x・y は左上
    public static void pip(GuiGraphics g, int x, int y, int color, float a) {
        int o = alpha(pal().outline, 0xFF, a);
        int c = alpha(0xFF000000 | color, 0xFF, a);
        g.fill(x + 2, y, x + 3, y + 5, o);
        g.fill(x, y + 2, x + 5, y + 3, o);
        g.fill(x + 1, y + 1, x + 4, y + 4, o);
        g.fill(x + 2, y + 1, x + 3, y + 4, c);
        g.fill(x + 1, y + 2, x + 4, y + 3, c);
    }

    // 品や技の升 (size 角。沈んだ欄。edge = 縁の色。0 = 欄の縁)。濃さが変わる所 (出入りする札) で使う。止まった升は Plate.well
    public static void hudSlot(GuiGraphics g, int x, int y, int size, int edge, float a) {
        Pal p = pal();
        g.fill(x + 1, y + 1, x + size - 1, y + size - 1, alpha(p.well, 0xF0, a));
        boolean own = edge != 0;
        g.fill(x, y, x + size, y + 1, alpha(own ? edge : p.wellTL, 0xFF, a));
        g.fill(x, y + 1, x + 1, y + size - 1, alpha(own ? edge : p.wellTL, 0xFF, a));
        g.fill(x + size - 1, y + 1, x + size, y + size - 1, alpha(own ? mix(0xFF000000 | edge, 0xFF000000, 0.30f) : p.wellBR, 0xFF, a));
        g.fill(x, y + size - 1, x + size, y + size, alpha(own ? mix(0xFF000000 | edge, 0xFF000000, 0.30f) : p.wellBR, 0xFF, a));
    }

    // HUD の字の色 (RGB に濃さを付ける): 見出し = 鐘の金、地の文 = 骨色、添え = 灰、値 = 碑文の青緑
    public static int hudHead(float a) {
        return alpha(pal().head, 0xFF, Math.max(0.04f, a));
    }

    public static int hudText(float a) {
        return alpha(pal().text, 0xFF, Math.max(0.04f, a));
    }

    public static int hudSoft(float a) {
        return alpha(pal().soft, 0xFF, Math.max(0.04f, a));
    }

    public static int hudValue(float a) {
        return alpha(pal().value, 0xFF, Math.max(0.04f, a));
    }

    // 後ろの景色をぼかす (バニラのメニューと同じぼかし。renderBackground を自分で描く画面から呼ぶ)
    public static void blur() {
        net.minecraft.client.Minecraft mc = net.minecraft.client.Minecraft.getInstance();
        if (mc.level != null) {
            mc.gameRenderer.processBlurEffect(mc.getTimer().getGameTimeDeltaPartialTick(false));
            mc.getMainRenderTarget().bindWrite(false);
        }
    }

    // ---------- 地 ----------
    // 窓の全体を暗くする (後ろの景色はバニラのぼかしのまま。うっすら分かる濃さ)。上と下は少し濃く
    public static void backdrop(GuiGraphics g, int width, int height, float a) {
        int al = Math.round(0xC8 * Math.max(0f, Math.min(1f, a)));
        g.fill(0, 0, width, height, (al << 24) | 0x0A0C12);
        int e = Math.round(0x60 * Math.max(0f, Math.min(1f, a)));
        g.fillGradient(0, 0, width, height / 4, (e << 24) | 0x0A0C12, 0x000A0C12);
        g.fillGradient(0, height * 3 / 4, width, height, 0x000A0C12, (e << 24) | 0x0A0C12);
    }

    // ---------- 譜面 (板を敷かない。docs/design/56 の 2.1) ----------
    // 飾り罫の形 (世界の物を額にする): 鐘 = 店・取引・預け、骨 = 装備・持ち物・組、碑 = 帳・頼み・地図・技
    public enum Motif {
        BELL, BONE, STELE
    }

    // 読む所の地: 縁を引かない暗い面 (端の 12 画素で世界へ溶ける)。字の下に景色が透けないように
    public static void ground(GuiGraphics g, int x, int y, int w, int h) {
        int soft = Math.min(12, Math.min(w, h) / 4);
        for (int i = 0; i < soft; i++) {
            int al = Math.round(GROUND_A * (i + 1) / (float) (soft + 1));
            int c = (al << 24) | 0x0A0C12;
            g.fill(x + i, y + i, x + w - i, y + i + 1, c);
            g.fill(x + i, y + h - i - 1, x + w - i, y + h - i, c);
            g.fill(x + i, y + i + 1, x + i + 1, y + h - i - 1, c);
            g.fill(x + w - i - 1, y + i + 1, x + w - i, y + h - i - 1, c);
        }
        g.fill(x + soft, y + soft, x + w - soft, y + h - soft, (GROUND_A << 24) | 0x0A0C12);
    }

    private static final int GROUND_A = 0xC0;

    // head = 上の飾り罫の高さ (板の上の端から。0 なら上の端のすぐ下)
    public static void panel(GuiGraphics g, int x, int y, int w, int h, int head, Accent ac) {
        panel(g, x, y, w, h, head, Motif.BELL);
    }

    // 譜面一枚: 暗い地と、上下の銅の飾り罫 (端は渦・骨・碑、真ん中に鐘・椎骨・碑)。
    // 舞台の大きさの板 (論理の 0,0) は、窓の全体を暗くした地 (Paper.dim) の上なので地を敷かない (箱の縁を作らない)
    public static void panel(GuiGraphics g, int x, int y, int w, int h, int head, Motif m) {
        if (x != 0 || y != 0) {
            ground(g, x, y, w, h);
        }
        ornament(g, x + 2, x + w - 2, y + (head > 0 ? head : 3), m);
        ornament(g, x + 2, x + w - 2, y + h - 3, m);
    }

    // 窓の大きさで変わる板 (旅の地図など)
    public static void panelFor(GuiGraphics g, String slot, int x, int y, int w, int h, int head) {
        panel(g, x, y, w, h, head, Motif.STELE);
    }

    // 窓の大きさで変わる欄 (panelFor と同じく slot ごとに一枚)
    public static void wellFor(GuiGraphics g, String slot, int x, int y, int w, int h) {
        Pal p = pal();
        Paper.draw(g, "plate_well_" + slot, w + "x" + h, x, y, w, h, s -> {
            s.rect(0, 0, w, h, p.well);
            ring(s, 0, 0, w, h, p.wellTL, p.wellBR);
            s.rect(1, 1, w - 2, 1, mix(p.well, 0xFF000000, 0.35f));
        });
    }

    // 端と真ん中の形 (行 = 罫の y からのずれ。端は左の形、右は左右を返す)。'h' = 明るい色、'#' = 色、'l' = 暗い色、'g' = 碑文の青緑
    private static final String[] BELL_END = {".hhh..", "h...h.", "h.##.#", "h.#...", ".h...."};
    private static final String[] BELL_MID = {"...h...", "..hhh..", "..h##..", ".h####.", "#######", "...l..."};
    private static final String[] BONE_END = {".hh...", "hh##..", "..####", "hh##..", ".hh...."};
    private static final String[] BONE_MID = {"..h.h..", ".hh#hh.", "hh###h#", ".l###l.", "..l.l.."};
    private static final String[] STELE_END = {"..h...", ".h#...", "h#g###", ".l#...", "..l..."};
    private static final String[] STELE_MID = {"..hhh..", ".h###l.", ".hg#gl.", ".h#g#l.", ".hg#gl.", "#######"};
    // 上の段のずれ (行 0 が罫の y から何段上か)
    private static final int END_UP = 2;

    // 飾り罫 (x0〜x1、罫の y)。罫は二本 (上が暗い銅、下が銅の影)
    public static void ornament(GuiGraphics g, int x0, int x1, int y, Motif m) {
        Pal p = pal();
        int[] cols = colors(m, p);
        String[] end = m == Motif.BONE ? BONE_END : m == Motif.STELE ? STELE_END : BELL_END;
        String[] mid = m == Motif.BONE ? BONE_MID : m == Motif.STELE ? STELE_MID : BELL_MID;
        int ew = end[0].length();
        g.fill(x0 + ew, y - 1, x1 - ew, y, p.fDeep);
        g.fill(x0 + ew, y, x1 - ew, y + 1, p.fLo);
        stamp(g, end, x0, y - END_UP, false, cols);
        stamp(g, end, x1 - ew, y - END_UP, true, cols);
        int mw = mid[0].length();
        int up = m == Motif.BONE ? 2 : mid.length - 2;
        stamp(g, mid, (x0 + x1) / 2 - mw / 2, y - up, false, cols);
    }

    // {明るい, 色, 暗い, 青緑}
    private static int[] colors(Motif m, Pal p) {
        return switch (m) {
            case BONE -> new int[] {0xFFECE6D6, 0xFFB8AE96, 0xFF6E6656, p.pat};
            case STELE -> new int[] {0xFFA4A8B4, 0xFF6C7084, 0xFF3A3E4C, p.pat};
            default -> new int[] {p.fHi, p.f, p.fLo, p.pat};
        };
    }

    private static void stamp(GuiGraphics g, String[] rows, int x, int y, boolean flip, int[] cols) {
        for (int j = 0; j < rows.length; j++) {
            String r = rows[j];
            int n = r.length();
            for (int i = 0; i < n; i++) {
                char ch = r.charAt(flip ? n - 1 - i : i);
                int c = switch (ch) {
                    case 'h' -> cols[0];
                    case '#' -> cols[1];
                    case 'l' -> cols[2];
                    case 'g' -> cols[3];
                    default -> 0;
                };
                if (c != 0) {
                    g.fill(x + i, y + j, x + i + 1, y + j + 1, c);
                }
            }
        }
    }

    // 譜面の中の縦の点線 (一覧と説明の区切り。3 画素おき)
    public static void dotsV(GuiGraphics g, int x, int y0, int y1) {
        for (int y = y0; y < y1; y += 3) {
            g.fill(x, y, x + 1, y + 1, pal().fDeep);
        }
    }

    // 行のあいだの横の点線
    public static void dotsH(GuiGraphics g, int x0, int x1, int y) {
        for (int x = x0; x < x1; x += 3) {
            g.fill(x, y, x + 1, y + 1, 0xFF2A2E3C);
        }
    }

    // 選んだ行の印 (左の小さな三角。5 段)。地は塗らない
    public static void mark(GuiGraphics g, int x, int cy) {
        int c = 0xFF000000 | pal().head;
        for (int k = 0; k < 3; k++) {
            g.fill(x + k, cy - 2 + k, x + k + 1, cy + 3 - k, c);
        }
    }

    // 選んだ行の印が移る (60ms)。key = 一覧ごとの名前、y = 印の行の真ん中。今の印の y を返す
    private static final class Mark {
        float from;
        float to;
        float cur;
        long last;
        long at;
    }

    private static final java.util.Map<String, Mark> MARKS = new java.util.HashMap<>();

    public static int markY(String key, int y) {
        long now = net.minecraft.Util.getMillis();
        Mark m = MARKS.computeIfAbsent(key, k -> new Mark());
        // しばらく描いていなければ (乗せていなかった) 移らずにその行へ
        if (now - m.last > 200) {
            m.from = m.to = m.cur = y;
            m.at = now - 1000;
        } else if (m.to != y) {
            m.from = m.cur;
            m.to = y;
            m.at = now;
        }
        float t = Math.min(1f, (now - m.at) / 60f);
        m.cur = m.from + (m.to - m.from) * t;
        m.last = now;
        return Math.round(m.cur);
    }

    // 見出しの下の罫 (板の一部だけ。帳の左の頁など)。head = 板の上の端から罫まで
    public static void headBand(GuiGraphics g, int x, int w, int head) {
        Pal p = pal();
        g.fill(x, head - 1, x + w, head, p.fDeep);
        g.fill(x, head, x + w, head + 1, p.fLo);
    }

    // ---------- 欄 (沈んだ面) ----------
    public static void well(GuiGraphics g, int x, int y, int w, int h) {
        Pal p = pal();
        Paper.draw(g, "plate_well_" + w + "x" + h, "", x, y, w, h, s -> {
            s.rect(0, 0, w, h, p.well);
            ring(s, 0, 0, w, h, p.wellTL, p.wellBR);
            s.rect(1, 1, w - 2, 1, mix(p.well, 0xFF000000, 0.35f));
        });
    }

    // 区切りの溝
    public static void rule(GuiGraphics g, int x, int y, int w) {
        Pal p = pal();
        g.fill(x, y, x + w, y + 1, p.slabLo);
        g.fill(x, y + 1, x + w, y + 2, p.slabHi);
    }

    // ---------- 升 (沈んだ四角。浮かない) ----------
    // 上と左が暗く、下と右が明るい縁。ON = 選んだ升 (銅の縁)、HOVER = 乗せた升 (縁が少し明るい)、FLAT = 使えない升 (縁なし)
    public static void tile(GuiGraphics g, int x, int y, int w, int h, int state, Accent ac) {
        Pal p = pal();
        String name = "plate_slot_" + w + "x" + h + "_" + state;
        Paper.draw(g, name, "", x, y, w, h, s -> {
            s.rect(0, 0, w, h, p.well);
            switch (state) {
                case ON -> {
                    ring(s, 0, 0, w, h, p.fLo, p.fHi);
                    s.rect(1, 1, w - 2, 1, mix(p.well, 0xFF000000, 0.35f));
                }
                case HOVER -> {
                    ring(s, 0, 0, w, h, p.wellTL, 0xFF4A5068);
                    s.rect(1, 1, w - 2, 1, mix(p.well, 0xFF000000, 0.35f));
                }
                case FLAT -> ring(s, 0, 0, w, h, 0xFF0C0E14, 0xFF161A24);
                default -> {
                    ring(s, 0, 0, w, h, p.wellTL, p.wellBR);
                    s.rect(1, 1, w - 2, 1, mix(p.well, 0xFF000000, 0.35f));
                }
            }
        });
    }

    // 升の上の字の色 (RGB)
    public static int tileInk(int state, Accent ac) {
        Pal p = pal();
        return state == ON ? p.head : state == FLAT ? p.dim : p.text;
    }

    // ---------- 釦 (鐘の形。押せる物だけの形) ----------
    // 丸い肩・広がる裾 (左右に 1 画素)・吊る輪 (上に 2 画素)・下 2 画素の厚み。PRESS は 1 画素沈む (厚みが 1 画素になる)。
    // 絵は箱の外に 1 画素 (裾) と上に 2 画素 (輪) はみ出す。当たり判定は箱のまま。字の色を返す
    public static int button(GuiGraphics g, Font font, int x, int y, int w, int h, Component label, boolean primary, int state, Accent ac) {
        Pal p = pal();
        int[] c = buttonColors(p, primary, state);
        boolean press = state == PRESS;
        boolean off = state == FLAT;
        String name = "plate_bellbtn_" + w + "x" + h + "_" + (primary ? "p" : "s") + state;
        Paper.draw(g, name, "", x - 1, y - 2, w + 2, h + 2, s -> paintBell(s, w, h, press, off, c));
        if (label != null) {
            int bh = h - 2;
            int top = y + (press ? 1 : 0);
            int ty = top + Math.max(1, (bh - 8) / 2 + 1);
            int tw = font.width(label);
            int room = w - 4;
            if (tw <= room) {
                g.drawString(font, label, x + (w - tw) / 2, ty, 0xFF000000 | c[4], false);
            } else {
                FitText.draw(g, font, label, x + 2, ty, room, 0xFF000000 | c[4], false);
            }
        }
        return c[4];
    }

    // 鐘の絵 (紙の座標: 箱の左上が (1, 2))
    private static void paintBell(Paper.Sheet s, int w, int h, boolean press, boolean off, int[] c) {
        int ox = 1;
        int oy = 2 + (press ? 1 : 0);
        int bh = h - 2;
        int sh = Math.min(3, w / 5);
        int[] ins = new int[bh];
        for (int j = 0; j < bh; j++) {
            ins[j] = j == 0 ? sh : j == 1 ? Math.min(1, sh) : j == bh - 1 ? -1 : 0;
        }
        // 厚み (押せないものは平ら)
        if (!off) {
            int lip = press ? 1 : 2;
            s.rect(ox - 1, oy + bh, w + 2, lip, c[5]);
        }
        for (int j = 0; j < bh; j++) {
            int d = ins[j];
            s.rect(ox + d, oy + j, w - 2 * d, 1, c[2]);
            if (j > 0 && j < bh - 1) {
                int in = Math.max(d + 1, ins[j - 1]);
                s.rect(ox + in, oy + j, w - 2 * in, 1, j == 1 ? c[1] : c[0]);
            }
        }
        // 吊る輪
        if (!off) {
            int lx = ox + w / 2 - 2;
            s.rect(lx, oy - 2, 4, 2, c[2]);
            s.rect(lx + 1, oy - 2, 2, 1, c[1]);
        }
    }

    // {地, 上の光, 縁, (未使用), 字 (RGB), 厚み}
    private static int[] buttonColors(Pal p, boolean primary, int state) {
        if (state == FLAT) {
            return new int[] {0xFF151821, 0xFF151821, 0xFF2A3044, 0, p.dim, 0};
        }
        boolean hot = state == HOVER;
        if (primary) {
            int face = hot ? mix(p.f, p.fHi, 0.45f) : p.f;
            return new int[] {face, hot ? mix(p.fHi, 0xFFFFFFFF, 0.35f) : p.fHi, p.fDeep, 0, 0x2A1808, 0xFF2E1A0E};
        }
        int face = hot ? 0xFF3C4459 : 0xFF2C3242;
        return new int[] {face, hot ? 0xFF59627C : 0xFF454D63, hot ? p.f : p.fDeep, 0, p.text, 0xFF2E1A0E};
    }

    // つまみ: 厚みなし。字と、選んだものだけ下の線
    public static void tab(GuiGraphics g, Font font, int x, int y, int w, int h, Component label, boolean on, boolean hover) {
        Pal p = pal();
        int tw = Math.min(font.width(label), w - 2);
        int tx = x + (w - tw) / 2;
        int ty = y + Math.max(0, (h - 11) / 2);
        int rgb = on ? p.head : hover ? p.text : p.soft;
        FitText.draw(g, font, label, tx, ty, w - 2, 0xFF000000 | rgb, false);
        if (on) {
            g.fill(tx - 1, ty + 10, tx + tw + 1, ty + 11, 0xFF000000 | p.head);
        }
    }

    // 画面に置く釦 (Button.builder の代わり)
    public static class Btn extends net.minecraft.client.gui.components.Button {
        private final boolean primary;

        public Btn(int x, int y, int w, int h, Component text, OnPress onPress, boolean primary) {
            super(x, y, w, h, text, onPress, DEFAULT_NARRATION);
            this.primary = primary;
        }

        @Override
        protected void renderWidget(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
            int state = !active ? FLAT : isHovered() ? (pressed() ? PRESS : HOVER) : REST;
            button(g, net.minecraft.client.Minecraft.getInstance().font, getX(), getY(), getWidth(), getHeight(), getMessage(), primary, state, NEUTRAL);
        }
    }

    // 左の釦を押している間か (釦の 1 画素の沈み)
    public static boolean pressed() {
        return net.minecraft.client.Minecraft.getInstance().mouseHandler.isLeftPressed();
    }

    // ---------- 小さな札・目盛り ----------
    // 字の入る小さな札 (高さ 11)。幅を返す
    public static int chip(GuiGraphics g, Font font, int x, int y, Component label, int fill, int textRgb) {
        int w = font.width(label) + 7;
        g.fill(x + 1, y, x + w - 1, y + 11, fill);
        g.fill(x, y + 1, x + 1, y + 10, fill);
        g.fill(x + w - 1, y + 1, x + w, y + 10, fill);
        g.fill(x + 1, y + 10, x + w - 1, y + 11, mix(fill, 0xFF000000, 0.35f));
        g.fill(x + 1, y, x + w - 1, y + 1, mix(fill, 0xFFFFFFFF, 0.25f));
        g.drawString(font, label, x + 4, y + 2, 0xFF000000 | textRgb, false);
        return w;
    }

    // 目盛りの一区切り (on = 差し色、off = 沈んだ升)
    public static void seg(GuiGraphics g, int x, int y, int w, int h, boolean on, int color) {
        Pal p = pal();
        if (on) {
            g.fill(x, y, x + w, y + h, color);
            g.fill(x, y, x + w, y + 1, mix(color, 0xFFFFFFFF, 0.45f));
            g.fill(x, y + h - 1, x + w, y + h, mix(color, 0xFF000000, 0.40f));
        } else {
            g.fill(x, y, x + w, y + h, mix(p.slab, 0xFF000000, 0.45f));
            g.fill(x, y + h - 1, x + w, y + h, p.slabHi);
        }
    }

    // 縁を走る光 (HUD の技の枠が使えるようになった一度きりの合図だけ。画面では使わない)。u = 0..1 で一周、尾は len 画素
    public static void runLight(GuiGraphics g, int x, int y, int w, int h, int inset, float u, int len, int rgb) {
        int rw = w - inset * 2;
        int rh = h - inset * 2;
        int total = 2 * (rw - 1) + 2 * (rh - 1);
        int head = Math.round(u * total);
        for (int i = 0; i < len; i++) {
            int d = ((head - i) % total + total) % total;
            int px;
            int py;
            if (d < rw - 1) {
                px = d;
                py = 0;
            } else if (d < rw - 1 + rh - 1) {
                px = rw - 1;
                py = d - (rw - 1);
            } else if (d < 2 * (rw - 1) + rh - 1) {
                px = rw - 1 - (d - (rw - 1) - (rh - 1));
                py = rh - 1;
            } else {
                px = 0;
                py = rh - 1 - (d - 2 * (rw - 1) - (rh - 1));
            }
            int a = Math.round(255 * (1f - i / (float) len));
            g.fill(x + inset + px, y + inset + py, x + inset + px + 1, y + inset + py + 1, (a << 24) | (i < 3 ? 0xFFFFFF : rgb));
        }
    }

    // ---------- 小さな印 ----------
    private static final String[] BELL = {"....#....", "...###...", "..#####..", "..#####..", "..#####..", ".#######.", ".#######.", "#########", "...##...."};

    // 鐘の印 (9x9)。color = 本体、下の一段は暗く
    public static void bell(GuiGraphics g, int x, int y, int color) {
        Paper.draw(g, "plate_bell_" + Integer.toHexString(color), "", x, y, 9, 9, s -> {
            for (int j = 0; j < 9; j++) {
                for (int i = 0; i < 9; i++) {
                    if (BELL[j].charAt(i) == '#') {
                        s.px(i, j, j == 7 ? mix(color, 0xFF000000, 0.35f) : i <= 3 && j > 1 && j < 7 ? mix(color, 0xFFFFFFFF, 0.35f) : color);
                    }
                }
            }
        });
    }

    // 小さな菱 (最初の技・いまの職の印)
    public static void gem(GuiGraphics g, int x, int y, int r, int color) {
        Paper.draw(g, "plate_gem_" + r + "_" + Integer.toHexString(color), "", x - r - 1, y - r - 1, r * 2 + 3, r * 2 + 3, s -> {
            s.diamond(r + 1, r + 1, r + 1, 0xFF07080C, 0);
            s.diamond(r + 1, r + 1, r, color, mix(color, 0xFFFFFFFF, 0.5f));
        });
    }

    // ---------- 見せ絵 (止まった月と、巨神の背と、鐘楼) ----------
    // 窓の中の絵。月のまわりが差し色に明るく、左の端は板の色へ溶ける (bleed)
    public static void showcase(GuiGraphics g, int x, int y, int w, int h, Accent ac, boolean bleed) {
        Pal p = pal();
        Paper.draw(g, "plate_show_" + w + "x" + h + "_" + Integer.toHexString(ac.mid()) + (bleed ? "b" : ""), "", x, y, w, h, s -> {
            int base = bleed ? p.slab : p.well;
            int[] ramp = {base, mix(base, ac.mid(), 0.07f), mix(base, ac.mid(), 0.14f), mix(base, ac.mid(), 0.22f), mix(base, ac.mid(), 0.31f), mix(base, ac.mid(), 0.41f),
                    mix(base, ac.mid(), 0.52f)};
            float mx = w * 0.30f;
            float my = h * 0.24f;
            int ground = h - 13;
            for (int j = 0; j < h; j++) {
                for (int i = 0; i < w; i++) {
                    float dx = (i - mx) / (w * 0.95f);
                    float dy = (j - my) / (h * 0.80f);
                    float v = (float) Math.pow(Math.max(0f, 1f - (float) Math.sqrt(dx * dx + dy * dy)), 1.35f);
                    float hz = Math.max(0f, 1f - Math.abs(j - (ground - 6)) / 30f) * 0.42f;
                    v = Math.max(v * 0.92f, hz);
                    if (bleed) {
                        v *= Math.min(1f, i / 34f);
                    }
                    s.px(i, j, dither(ramp, v, i, j));
                }
            }
            // 星
            int[][] stars = {{62, 9}, {81, 21}, {104, 12}, {96, 38}, {112, 55}, {70, 44}, {8, 58}, {20, 76}, {88, 70}, {108, 84}, {54, 62}, {14, 12}, {74, 88}};
            for (int k = 0; k < stars.length; k++) {
                int sx = stars[k][0] * w / 120;
                int sy = stars[k][1] * h / 147;
                int c = k % 3 == 0 ? ac.hi() : 0xFFECE6D6;
                s.px(sx, sy, c);
                if (k % 4 == 1) {
                    int c2 = mix(c, base, 0.45f);
                    s.px(sx - 1, sy, c2);
                    s.px(sx + 1, sy, c2);
                    s.px(sx, sy - 1, c2);
                    s.px(sx, sy + 1, c2);
                }
            }
            // 月
            float r = Math.min(w, h) * 0.225f;
            int moon = mix(0xFFE8ECF4, ac.hi(), 0.22f);
            int moonLo = mix(moon, ac.lo(), 0.42f);
            int moonRim = mix(moon, 0xFFFFFFFF, 0.6f);
            for (int j = (int) (my - r - 1); j <= (int) (my + r + 1); j++) {
                for (int i = (int) (mx - r - 1); i <= (int) (mx + r + 1); i++) {
                    float dx = i + 0.5f - mx;
                    float dy = j + 0.5f - my;
                    float d = (float) Math.sqrt(dx * dx + dy * dy);
                    if (d > r) {
                        continue;
                    }
                    float sh = (dx + dy) / (r * 1.4f);
                    int c = sh > 0.20f + (BAYER[j & 3][i & 3] / 16f) * 0.30f ? moonLo : moon;
                    if (d > r - 1.2f && dx + dy < 0) {
                        c = moonRim;
                    }
                    s.px(i, j, c);
                }
            }
            float[][] craters = {{-0.38f, -0.30f, 0.16f}, {0.22f, -0.46f, 0.10f}, {-0.10f, 0.30f, 0.20f}, {0.42f, 0.12f, 0.11f}, {-0.52f, 0.20f, 0.08f}};
            int crater = mix(moon, ac.lo(), 0.30f);
            for (float[] c : craters) {
                s.disc(mx + c[0] * r, my + c[1] * r, Math.max(1.2f, c[2] * r), crater);
            }
            // 遠くの巨神の背 (背に古い街の小さな角)
            int far = mix(base, ac.lo(), 0.50f);
            for (int i = 0; i < w; i++) {
                float t = (i - w * 0.18f) / (w * 0.95f);
                if (t <= 0f || t >= 1f) {
                    continue;
                }
                int top = ground - Math.round((float) Math.sin(Math.PI * Math.pow(t, 0.72)) * 15f);
                if ((i * 7) % 23 < 3 && t > 0.2f && t < 0.75f) {
                    top -= 2 + (i % 3);
                }
                s.rect(i, top, 1, ground - top, far);
            }
            // 鐘楼 (右の端): 尖った屋根・鐘の間 (灯りと鐘)・細い窓
            int tx = bleed ? 24 : 9;
            int dark = mix(base, 0xFF000000, 0.55f);
            int top = ground - 44;
            s.rect(tx, top, 7, 44, dark);
            s.rect(tx - 1, top - 1, 9, 1, dark);
            s.rect(tx, top - 3, 7, 2, dark);
            s.rect(tx + 1, top - 5, 5, 2, dark);
            s.rect(tx + 2, top - 7, 3, 2, dark);
            s.rect(tx + 3, top - 11, 1, 4, dark);
            s.rect(tx + 2, top + 3, 3, 5, mix(base, ac.mid(), 0.42f));
            s.px(tx + 3, top + 2, mix(base, ac.mid(), 0.42f));
            s.px(tx + 3, top + 4, ac.hi());
            s.px(tx + 3, top + 5, ac.mid());
            s.rect(tx + 3, top + 16, 1, 2, mix(dark, ac.mid(), 0.45f));
            s.rect(tx + 3, top + 28, 1, 2, mix(dark, ac.mid(), 0.30f));
            s.rect(tx - 1, ground - 2, 9, 2, dark);
            // 足もとの石の段
            int stone = mix(base, 0xFF000000, 0.40f);
            s.rect(0, ground, w, h - ground, stone);
            s.rect(0, ground, w, 1, mix(stone, ac.mid(), 0.55f));
            s.rect(0, ground + 1, w, 1, mix(stone, ac.mid(), 0.22f));
            for (int j = ground + 2; j < h; j += 5) {
                s.rect(0, j + 4, w, 1, mix(stone, 0xFF000000, 0.45f));
                for (int i = ((j / 5) % 2) * 7; i < w; i += 14) {
                    s.rect(i, j, 1, 4, mix(stone, 0xFF000000, 0.45f));
                }
            }
            if (bleed) {
                // 左の端は板の色へ (石の段も)
                for (int j = 0; j < h; j++) {
                    for (int i = 0; i < 20; i++) {
                        if (i / 20f < (BAYER[j & 3][i & 3] + 0.5f) / 16f) {
                            s.px(i, j, p.slab);
                        }
                    }
                }
            }
        });
    }
}
