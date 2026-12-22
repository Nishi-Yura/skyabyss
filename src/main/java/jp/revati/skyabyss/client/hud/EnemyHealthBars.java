package jp.revati.skyabyss.client.hud;

import org.joml.Matrix4f;


import jp.revati.skyabyss.Config;
import jp.revati.skyabyss.SkyAbyss;
import net.minecraft.client.Minecraft;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Enemy;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.BufferUploader;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.Tesselator;
import com.mojang.blaze3d.vertex.VertexFormat;
import net.minecraft.client.gui.Font;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.GameRenderer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;

// 敵の頭の上の体力の帯とレベル (2026-10-23 の試遊: 雑魚でも残りの体力が見たい。12/05: 豪華にして Lv を足す。docs/design/56 の 5 章)。
// 敵 (Enemy) なら mod の敵もバニラの敵も。画面上の大きな帯が出るボス (ボスの帯の持ち主) と、見えない・死にかけの体は描かない。近い RANGE マスまで。
// 形は銅の札 (12/05 のラフ A): 左に Lv の札、右に鐘の銅 (Plate の色) の帯 (暗い溝・銅の縁・体力の色の塗り・四分の一の目盛り)。Lv は自分との差で色が変わる (FoeLevelClient)。
// 傷を受けていない敵は薄く (群れのとき画面がうるさくならないように。Lv の字は読める濃さ)、傷を受けると濃く出る。
// 白い遅れの帯が、減った分を少し遅れて追う。設定 enemyHealthBars で消せる。
// 形は画素の升 (PX ブロック) で組み、字はバニラの字を同じ升で置く (縮めた字は使わない)
@EventBusSubscriber(modid = SkyAbyss.MODID, value = Dist.CLIENT)
public final class EnemyHealthBars {
    static final double RANGE = 24;
    // 1 画素の大きさ (ブロック)。帯は 50 画素 = 1 ブロック
    static final float PX = 0.02f;
    static final int BAR_W = 50;

    // 鐘の銅 (client/ui/Plate の BRONZE と同じ色)
    static final int OUTLINE = 0x07080C;
    static final int SLAB = 0x181C28;
    static final int SLAB_HI = 0x252B3C;
    static final int WELL = 0x10131C;
    static final int WELL_TL = 0x08090E;
    static final int BRONZE_HI = 0xF2C47C;
    static final int BRONZE = 0xC48A44;
    static final int BRONZE_LO = 0x83502A;
    static final int GHOST = 0xF0E6D8;

    // 狙っている敵 (照準の先にいた最後の一体。FOCUS_TICKS のあいだ覚える): 名前と体力の数を帯に足す
    static final int FOCUS_TICKS = 50;
    private static int focus = -1;
    private static long focusTick;
    // 減った瞬間に減った分を白く光らせる (体の id → {前の割合, 減った tick})
    private static final java.util.Map<Integer, float[]> HIT = new java.util.HashMap<>();
    static final float FLASH = 3f;
    // 狙っている敵の帯が、見かけの大きさを保ち始める距離 (ブロック) と、育ち具合 (体の id → 0〜1)
    static final float READ_AT = 5f;
    private static final java.util.Map<Integer, Float> GROW = new java.util.HashMap<>();
    // 倒れた敵の帯は、残りの影が縮みきるまで DEATH_TICKS 残す
    static final int DEATH_TICKS = 9;

    // 遅れの帯 (体の id → 表示中の割合)
    private static final java.util.Map<Integer, Float> LAG = new java.util.HashMap<>();
    // 近くの敵の一覧は tick に一度だけ探す (毎フレーム探すと敵の多い所で描画が重い。2026-11-02 の監査)
    private static java.util.List<LivingEntity> near = java.util.List.of();
    private static long nearTick = Long.MIN_VALUE;
    private static ClientLevel nearLevel;
    private static long lagTick;

    private EnemyHealthBars() {
    }

    // 描く一体ぶん (帯の下の真ん中 c・大きさ s・画素の高さ h・字)
    private record Plate(Vec3 c, float s, int h, java.util.List<Label> labels, java.util.List<FoeStatusClient.Shown> icons) {
    }

    // 字 (画素の升の上で左上 x, y。y は下向き)
    private record Label(String text, float x, float y, int argb, boolean outlined) {
    }

    // GeckoLib の敵は RenderLivingEvent を出さないので、世界の描画段階 (半透明の後) で全部まとめて描く
    @SubscribeEvent
    static void onRenderLevel(RenderLevelStageEvent event) {
        if (event.getStage() != RenderLevelStageEvent.Stage.AFTER_TRANSLUCENT_BLOCKS) {
            return;
        }
        Minecraft mc = Minecraft.getInstance();
        ClientLevel level = mc.level;
        if (level == null || mc.player == null || mc.options.hideGui || !Config.ENEMY_HEALTH_BARS.get()
                || jp.revati.skyabyss.client.titan.BossIntroClient.showing()) {
            return;
        }
        long tick = level.getGameTime();
        if (tick != nearTick || nearLevel != level) {
            nearTick = tick;
            nearLevel = level;
            near = level.getEntitiesOfClass(LivingEntity.class, new AABB(mc.player.blockPosition()).inflate(RANGE), e -> e instanceof Enemy);
            aim(mc, tick);
        }
        var list = near;
        if (list.isEmpty()) {
            return;
        }
        Vec3 cam = event.getCamera().getPosition();
        Vector3f left = event.getCamera().getLeftVector();
        Vector3f up = event.getCamera().getUpVector();
        Matrix4f pose = event.getPoseStack().last().pose();
        float partial = event.getPartialTick().getGameTimeDeltaPartialTick(false);
        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        RenderSystem.enableDepthTest();
        RenderSystem.disableCull();
        RenderSystem.setShader(GameRenderer::getPositionColorShader);
        BufferBuilder buf = Tesselator.getInstance().begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_COLOR);
        java.util.List<Plate> drawn = new java.util.ArrayList<>();
        for (LivingEntity e : list) {
            Plate p = draw(buf, mc, e, pose, cam, left, up, partial);
            if (p != null) {
                drawn.add(p);
            }
        }
        if (!drawn.isEmpty()) {
            BufferUploader.drawWithShader(buf.buildOrThrow());
        } else {
            buf.build();
        }
        // Lv の字 (帯と同じ升。カメラに向けた板の上に、バニラの字で)
        MultiBufferSource.BufferSource src = mc.renderBuffers().bufferSource();
        boolean anyText = false;
        for (Plate p : drawn) {
            if (p.labels().isEmpty()) {
                continue;
            }
            anyText = true;
            PoseStack ps = new PoseStack();
            ps.mulPose(pose);
            Vec3 toCam = cam.subtract(p.c()).normalize().scale(0.012);
            ps.translate(p.c().x - cam.x + toCam.x, p.c().y - cam.y + toCam.y, p.c().z - cam.z + toCam.z);
            // 帯と同じ向き: x は画面の右 (-left)、y は上、z はカメラの方
            Vector3f rx = new Vector3f(left).negate();
            Vector3f rz = new Vector3f(rx).cross(up);
            ps.last().pose().mul(new Matrix4f(rx.x, rx.y, rx.z, 0, up.x, up.y, up.z, 0, rz.x, rz.y, rz.z, 0, 0, 0, 0, 1));
            float k = PX * p.s();
            ps.scale(k, -k, k);
            ps.translate(0, -p.h(), 0);
            Matrix4f m = ps.last().pose();
            for (Label l : p.labels()) {
                if (l.outlined()) {
                    // 縁は奥、字は手前 (同じ奥行きに重ねると字がつぶれる)
                    mc.font.drawInBatch8xOutline(net.minecraft.util.FormattedCharSequence.forward(l.text(), net.minecraft.network.chat.Style.EMPTY),
                            l.x(), l.y(), l.argb(), l.argb() & 0xFF000000 | OUTLINE, m, src, 0xF000F0);
                } else {
                    mc.font.drawInBatch(l.text(), l.x(), l.y(), l.argb(), false, m, src, Font.DisplayMode.NORMAL, 0, 0xF000F0);
                }
            }
        }
        if (anyText) {
            src.endBatch();
        }
        // 状態のアイコン (帯の真上に横一列。FoeStatusClient)
        boolean anyIcon = false;
        for (Plate p : drawn) {
            anyIcon |= !p.icons().isEmpty();
        }
        if (anyIcon) {
            RenderSystem.enableBlend();
            RenderSystem.enableDepthTest();
            RenderSystem.disableCull();
            RenderSystem.setShader(GameRenderer::getPositionTexColorShader);
            RenderSystem.setShaderTexture(0, FoeStatusClient.ICONS);
            BufferBuilder ib = Tesselator.getInstance().begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_TEX_COLOR);
            for (Plate row : drawn) {
                int n = row.icons().size();
                if (n == 0) {
                    continue;
                }
                float step = ICON_SIZE + ICON_GAP;
                float x0 = -(n * step - ICON_GAP) / 2f;
                float iy = row.h() * PX + ICON_LIFT;
                for (int i = 0; i < n; i++) {
                    FoeStatusClient.Shown sh = row.icons().get(i);
                    float x = x0 + i * step;
                    int a = Math.round(255 * sh.alpha());
                    iconQuad(ib, pose, cam, left, up, row.c(), row.s(), x, iy, x + ICON_SIZE, iy + ICON_SIZE, 0.008f,
                            FoeStatusClient.uOf(sh.kind()), FoeStatusClient.uEnd(sh.kind()), a << 24 | 0xFFFFFF);
                }
            }
            BufferUploader.drawWithShader(ib.buildOrThrow());
        }
        RenderSystem.enableCull();
        RenderSystem.disableBlend();
    }

    // 一体ぶんを積む。描いたら字とアイコンの置き場を返す
    private static Plate draw(BufferBuilder buf, Minecraft mc, LivingEntity e, Matrix4f pose, Vec3 cam, Vector3f left,
            Vector3f up, float partial) {
        boolean dying = e.getHealth() <= 0;
        if (e.isRemoved() || e.isInvisible() || (dying && e.deathTime > DEATH_TICKS) || e.distanceToSqr(mc.player) > RANGE * RANGE
                || jp.revati.skyabyss.client.BossOwners.owns(e)) {
            return null;
        }
        float max = Math.max(1f, e.getMaxHealth());
        float frac = Mth.clamp(e.getHealth() / max, 0f, 1f);
        boolean hurt = frac < 0.999f;
        // 遅れの帯
        long now = mc.level.getGameTime();
        if (now != lagTick) {
            lagTick = now;
            if (LAG.size() > 256) {
                LAG.clear();
                HIT.clear();
                GROW.clear();
            }
        }
        float lag = LAG.getOrDefault(e.getId(), frac);
        // 減りの速さは 1 tick あたり (描く回数に左右されない)
        float dt = Mth.clamp(mc.getTimer().getRealtimeDeltaTicks(), 0f, 2f);
        lag = lag < frac ? frac : Math.max(frac, lag - Math.max(0.004f, (lag - frac) * 0.08f) * dt);
        LAG.put(e.getId(), Math.max(lag, frac));
        float[] hit = HIT.computeIfAbsent(e.getId(), id -> new float[] {frac, -100f});
        if (frac < hit[0] - 1e-4f) {
            hit[1] = now & 0xFFFFF;
        }
        hit[0] = frac;
        float since = (now & 0xFFFFF) - hit[1] + partial;
        float flash = since < 0 ? 0f : Math.max(0f, 1f - since / FLASH);

        Vec3 c = new Vec3(Mth.lerp(partial, e.xo, e.getX()), Mth.lerp(partial, e.yo, e.getY()), Mth.lerp(partial, e.zo, e.getZ()))
                .add(0, e.getBbHeight() + 0.45 + (e.shouldShowName() ? 0.3 : 0), 0);
        // 大きな体ほど少し大きく (最大 1.6 倍)
        float s = Mth.clamp(e.getBbWidth() * 0.9f, 0.8f, 1.6f);
        int lv = FoeLevelClient.level(e);
        boolean focused = !dying && e.getId() == focus && now - focusTick <= FOCUS_TICKS;
        // 狙っている敵は、離れても名前と数が読める大きさまで育てる (見かけの大きさを READ_AT ブロック先のところで止める)
        float grow = GROW.getOrDefault(e.getId(), 0f);
        grow = Mth.clamp(grow + (focused ? 0.25f : -0.15f) * dt, 0f, 1f);
        if (grow > 0) {
            GROW.put(e.getId(), grow);
        } else {
            GROW.remove(e.getId());
        }
        float far = Mth.clamp((float) cam.distanceTo(c) / READ_AT, 1f, 2.6f);
        s *= Mth.lerp(grow * grow * (3 - 2 * grow), 1f, far);
        // 遠い端では薄れて消える (急に出たり消えたりしない)。倒れた敵も薄れて消える
        float fade = Mth.clamp((float) (RANGE - Math.sqrt(e.distanceToSqr(mc.player))) / 4f, 0f, 1f);
        if (dying) {
            fade *= Mth.clamp(1.4f - (e.deathTime + partial) / DEATH_TICKS, 0f, 1f);
        }
        if (fade <= 0.05f) {
            return null;
        }
        Pen pen = new Pen(buf, pose, cam, left, up, c, s, Math.round((hurt || focused ? 0xFF : 0xC0) * fade));
        java.util.List<Label> labels = new java.util.ArrayList<>();
        int rgb = frac > 0.5f ? 0xD8404A : frac > 0.25f ? 0xE07A34 : 0xF0C040;
        int h = plate(pen, labels, mc, lv, frac, lag, rgb, hurt || focused, fade, flash,
                focused ? e.getDisplayName().getString() : null,
                focused ? String.format("%,d/%,d", jp.revati.skyabyss.Hp.whole(e.getHealth()), jp.revati.skyabyss.Hp.whole(max)) : null);
        pen.h = h;
        pen.flush();
        return new Plate(c, s, h, labels, FoeStatusClient.of(e, partial));
    }

    // 字の色 (Lv の差の色。傷を受けていない敵でも読める濃さ)
    private static int textArgb(int lv, boolean hurt, float fade) {
        return Math.max(8, Math.round((hurt ? 0xFF : 0xE8) * fade)) << 24 | FoeLevelClient.color(lv);
    }

    // 照準の先の敵 (目から RANGE までの線が体の箱に当たる、いちばん近い一体)
    private static void aim(Minecraft mc, long tick) {
        Vec3 eye = mc.player.getEyePosition();
        Vec3 to = eye.add(mc.player.getViewVector(1f).scale(RANGE));
        double best = Double.MAX_VALUE;
        for (LivingEntity e : near) {
            if (e.getHealth() <= 0) {
                continue;
            }
            var at = e.getBoundingBox().inflate(0.35).clip(eye, to);
            double d = at.isPresent() ? at.get().distanceToSqr(eye) : e.getBoundingBox().contains(eye) ? 0 : Double.MAX_VALUE;
            if (d < best) {
                best = d;
                focus = e.getId();
                focusTick = tick;
            }
        }
    }

    // ---------------------------------------------------------------- 銅の札 (12/05 のラフ A を選んだ): 左に Lv の四角い札、右に銅の縁の帯。帯に四分の一ごとの目盛り。
    // Lv を知らない体 (送られる前) は帯だけ
    // name・hp があれば (狙っている敵)、帯の上に名前、帯の下に体力の数の行を足す
    private static int plate(Pen p, java.util.List<Label> labels, Minecraft mc, int lv, float frac, float lag, int rgb, boolean hurt, float fade, float flash,
            String name, String hp) {
        int h = 11;
        String t = lv > 0 ? Integer.toString(lv) : null;
        int bw = t == null ? 0 : Math.max(13, mc.font.width(t) + 6);
        int total = bw + BAR_W - (bw > 0 ? 1 : 0);
        int x0 = -total / 2;
        int bx = x0 + (bw > 0 ? bw - 1 : 0);
        // 帯 (縁 1 + 銅 1 + 溝 5 + 銅 1 + 縁 1 = 高さ 9。札の真ん中にそろえる)
        int by = 1;
        // 落ちる影 (右下へ 1 画素)
        p.rect(bx + 1, by + 9, bx + BAR_W + 1, by + 10, 0, 0x60000000);
        bar(p, bx, by, BAR_W, 9, frac, lag, rgb, 4, flash);
        if (t != null) {
            p.rect(x0 + 1, h, x0 + bw, h + 1, 0, 0x60000000);
            // 札: 暗い縁・銅の縁 (明 → 暗)・石の地
            p.rect(x0, 0, x0 + bw, h, 0, OUTLINE);
            p.rect(x0 + 1, 1, x0 + bw - 1, 2, 1, BRONZE_HI);
            p.rect(x0 + 1, 2, x0 + 2, h - 1, 1, BRONZE_HI);
            p.rect(x0 + bw - 2, 2, x0 + bw - 1, h - 1, 1, BRONZE_LO);
            p.rect(x0 + 2, h - 2, x0 + bw - 1, h - 1, 1, BRONZE_LO);
            p.rect(x0 + 2, 2, x0 + bw - 2, h - 2, 1, SLAB);
            p.rect(x0 + 2, 2, x0 + bw - 2, 3, 2, SLAB_HI);
            labels.add(new Label(t, x0 + (bw - mc.font.width(t)) / 2f + 0.5f, 2f, textArgb(lv, hurt, fade), false));
        }
        if (name == null) {
            return h;
        }
        // 名前の行と数の行 (暗い縁取りの字)
        int white = Math.max(8, Math.round(0xFF * fade)) << 24;
        int nx = -mc.font.width(name) / 2;
        int hx = bx + BAR_W - mc.font.width(hp);
        labels.add(new Label(name, nx, -11, white | 0xF4EAD6, true));
        labels.add(new Label(hp, hx, h + 2, white | 0xF4EAD6, true));
        p.shift(11);
        labels.replaceAll(l -> new Label(l.text(), l.x(), l.y() + 11, l.argb(), l.outlined()));
        return h + 22;
    }

    // 銅の縁の帯 (Plate.bar と同じ作り): 暗い縁・銅の縁・溝・遅れ・塗り。ticks > 0 なら目盛り
    private static void bar(Pen p, int x, int y, int w, int h, float frac, float lag, int rgb, int ticks, float flash) {
        p.rect(x, y, x + w, y + h, 0, OUTLINE);
        p.rect(x + 1, y + 1, x + w - 1, y + 2, 1, BRONZE_HI);
        p.rect(x + 1, y + 2, x + 2, y + h - 1, 1, BRONZE);
        p.rect(x + w - 2, y + 2, x + w - 1, y + h - 1, 1, BRONZE_LO);
        p.rect(x + 2, y + h - 2, x + w - 1, y + h - 1, 1, BRONZE_LO);
        int ix = x + 2;
        int iy = y + 2;
        int iw = w - 4;
        int ih = h - 4;
        p.rect(ix, iy, ix + iw, iy + ih, 2, WELL);
        p.rect(ix, iy, ix + iw, iy + 1, 3, WELL_TL);
        if (lag > frac) {
            p.rect(ix + iw * frac, iy, ix + iw * lag, iy + ih, 4, mix(GHOST, 0xFFFFFF, flash));
        }
        if (frac > 0) {
            p.rect(ix, iy, ix + iw * frac, iy + ih, 5, rgb);
            p.rect(ix, iy, ix + iw * frac, iy + 1, 6, mix(rgb, 0xFFFFFF, 0.4f));
            // 塗りの先の 1 画素は明るく (残りの所が読みやすい)
            if (frac < 0.999f) {
                p.rect(Math.max(ix, ix + iw * frac - 1), iy, ix + iw * frac, iy + ih, 7, mix(rgb, 0xFFFFFF, 0.6f));
            }
            if (ih >= 3) {
                p.rect(ix, iy + ih - 1, ix + iw * frac, iy + ih, 6, mix(rgb, 0x000000, 0.38f));
            }
        }
        for (int i = 1; i < ticks; i++) {
            float tx = ix + iw * i / (float) ticks;
            p.rect(tx, iy, tx + 1, iy + ih, 7, mix(rgb, 0x000000, 0.55f) & 0xFFFFFF);
        }
    }

    static int mix(int a, int b, float t) {
        int r = Math.round(((a >> 16) & 0xFF) * (1 - t) + ((b >> 16) & 0xFF) * t);
        int g = Math.round(((a >> 8) & 0xFF) * (1 - t) + ((b >> 8) & 0xFF) * t);
        int bl = Math.round((a & 0xFF) * (1 - t) + (b & 0xFF) * t);
        return r << 16 | g << 8 | bl;
    }

    // 画素の升で四角を積む筆 (x は右向き、y は下向き。h は帯全体の画素の高さで、下の端が c)。layer は手前へのずらしの段
    private static final class Pen {
        final BufferBuilder buf;
        final Matrix4f pose;
        final Vec3 cam;
        final Vector3f left;
        final Vector3f up;
        final Vec3 c;
        final float s;
        final int alpha;
        final float ox;
        final float oy;
        final float oz;
        int h;
        // 高さ h は描き終えてから決まるので、積んだ四角は一度ためてから書く
        private final java.util.List<float[]> q = new java.util.ArrayList<>();
        private final java.util.List<Integer> col = new java.util.ArrayList<>();

        Pen(BufferBuilder buf, Matrix4f pose, Vec3 cam, Vector3f left, Vector3f up, Vec3 c, float s, int alpha) {
            this.buf = buf;
            this.pose = pose;
            this.cam = cam;
            this.left = left;
            this.up = up;
            this.c = c;
            this.s = s;
            this.alpha = alpha;
            double dx = cam.x - c.x, dy = cam.y - c.y, dz = cam.z - c.z;
            double len = Math.max(1e-4, Math.sqrt(dx * dx + dy * dy + dz * dz));
            ox = (float) (dx / len);
            oy = (float) (dy / len);
            oz = (float) (dz / len);
        }

        void rect(float x0, float y0, float x1, float y1, int layer, int rgb) {
            if (x1 <= x0 || y1 <= y0) {
                return;
            }
            quad(x0, y0, x1, y0, x1, y1, x0, y1, layer, rgb);
        }

        void quad(float ax, float ay, float bx, float by, float cx, float cy, float dx, float dy, int layer, int rgb) {
            q.add(new float[] {ax, ay, bx, by, cx, cy, dx, dy, layer});
            col.add(rgb);
        }

        // 積んだ四角を下へずらす (上に行を足すとき)
        void shift(int dy) {
            for (float[] v : q) {
                for (int i = 0; i < 4; i++) {
                    v[i * 2 + 1] += dy;
                }
            }
        }

        void flush() {
            for (int n = 0; n < q.size(); n++) {
                float[] v = q.get(n);
                float z = v[8] * 0.0015f;
                int c0 = col.get(n);
                // 色に透明度を書いた四角 (影) は、その透明度に体の濃さを掛ける
                int a = (c0 >>> 24) == 0 ? alpha : (c0 >>> 24) * alpha / 255;
                int argb = a << 24 | (c0 & 0xFFFFFF);
                for (int i = 0; i < 4; i++) {
                    vertex(v[i * 2], v[i * 2 + 1], z, argb);
                }
            }
        }

        private void vertex(float px, float py, float z, int argb) {
            float x = px * PX;
            float y = (h - py) * PX;
            float wx = (float) (c.x - cam.x) - left.x * x * s + up.x * y * s + ox * z;
            float wy = (float) (c.y - cam.y) - left.y * x * s + up.y * y * s + oy * z;
            float wz = (float) (c.z - cam.z) - left.z * x * s + up.z * y * s + oz * z;
            buf.addVertex(pose, wx, wy, wz).setColor(argb);
        }
    }

    // 状態のアイコンの大きさと、帯の上の端からの高さ (帯の大きさ s を掛ける前のブロック単位)
    static final float ICON_SIZE = 0.2f;
    static final float ICON_GAP = 0.03f;
    static final float ICON_LIFT = 0.05f;

    private static void iconQuad(BufferBuilder buf, Matrix4f pose, Vec3 cam, Vector3f left, Vector3f up, Vec3 c, float s,
            float x0, float y0, float x1, float y1, float z, float u0, float u1, int argb) {
        double dx = cam.x - c.x, dy = cam.y - c.y, dz = cam.z - c.z;
        double len = Math.max(1e-4, Math.sqrt(dx * dx + dy * dy + dz * dz));
        float ox = (float) (dx / len) * z, oy = (float) (dy / len) * z, oz = (float) (dz / len) * z;
        texCorner(buf, pose, cam, left, up, c, s, x0, y0, ox, oy, oz, u0, 1f, argb);
        texCorner(buf, pose, cam, left, up, c, s, x1, y0, ox, oy, oz, u1, 1f, argb);
        texCorner(buf, pose, cam, left, up, c, s, x1, y1, ox, oy, oz, u1, 0f, argb);
        texCorner(buf, pose, cam, left, up, c, s, x0, y1, ox, oy, oz, u0, 0f, argb);
    }

    private static void texCorner(BufferBuilder buf, Matrix4f pose, Vec3 cam, Vector3f left, Vector3f up, Vec3 c, float s,
            float x, float y, float ox, float oy, float oz, float u, float v, int argb) {
        float px = (float) (c.x - cam.x) - left.x * x * s + up.x * y * s + ox;
        float py = (float) (c.y - cam.y) - left.y * x * s + up.y * y * s + oy;
        float pz = (float) (c.z - cam.z) - left.z * x * s + up.z * y * s + oz;
        buf.addVertex(pose, px, py, pz).setUv(u, v).setColor(argb);
    }
}
