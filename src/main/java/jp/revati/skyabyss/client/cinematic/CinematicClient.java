package jp.revati.skyabyss.client.cinematic;

import javax.annotation.Nullable;

import com.mojang.blaze3d.platform.InputConstants;

import jp.revati.skyabyss.Config;
import jp.revati.skyabyss.SkyAbyss;
import jp.revati.skyabyss.cinematic.CameraMath;
import jp.revati.skyabyss.cinematic.CinematicNetwork.EndPayload;
import jp.revati.skyabyss.cinematic.CinematicNetwork.StartPayload;
import jp.revati.skyabyss.cinematic.CinematicNetwork.StopPayload;
import jp.revati.skyabyss.cinematic.Scene;
import jp.revati.skyabyss.cinematic.Scenes;
import net.minecraft.client.Minecraft;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.ViewportEvent;
import net.neoforged.neoforge.network.PacketDistributor;

// 場面 (シネマティック) のクライアント側 (docs/design/20_cinematics.md)。
// サーバーの Start を受けたら、見えないカメラ (CameraMarker) をカメラの持ち主にして、Scenes の道筋どおりに動かす。
// 入力と画面は CinematicScreen (HUD を隠し、帯・台詞・スキップの表示を描く)。スキップは Space か Esc を 1 秒押し続ける。
// どう終わっても (最後まで・スキップ・サーバーの打ち切り・退出)、カメラとHUDを元に戻す。End は本人が見ているときに一度だけサーバーへ送る
@EventBusSubscriber(modid = SkyAbyss.MODID, value = Dist.CLIENT)
public final class CinematicClient {
    // スキップに必要な長押し (tick)
    static final int SKIP_HOLD = 20;
    // 暗転 (スキップ・終わり) の出入りの長さ (tick)
    static final int DIP = 8;

    enum Phase {
        PLAY,
        FADE_OUT,
        FADE_IN
    }

    // 一つの場面の進み
    static final class Run {
        final Scene scene;
        final Vec3 origin;
        final float yaw;
        final int targetId;
        Vec3 targetPos;
        final CameraMarker marker;
        final CinematicScreen screen = new CinematicScreen();
        final boolean hudBefore;
        Phase phase = Phase.PLAY;
        // PLAY のあいだの tick、暗転の tick
        int ticks;
        int dipTicks;
        int skipHeld;
        boolean skipped;
        boolean sentEnd;
        boolean restored;
        // 次に声を鳴らす台詞の番号 (CinematicVoice)
        int voiceNext;
        // 今の視野の倍率の元 (度。0 = そのまま)
        float fov;
        float fovOld;
        float yaw0;
        float pitch0;
        Vec3 lastLook;
        // 地形を避けて持ち上げている高さ (clip)
        double lift;

        Run(Scene scene, StartPayload p, CameraMarker marker, boolean hudBefore) {
            this.scene = scene;
            this.origin = new Vec3(p.x(), p.y(), p.z());
            this.yaw = p.yaw();
            this.targetId = p.targetId();
            this.targetPos = new Vec3(p.tx(), p.ty(), p.tz());
            this.marker = marker;
            this.hudBefore = hudBefore;
        }
    }

    @Nullable
    private static StartPayload pending;
    @Nullable
    private static Run run;

    private CinematicClient() {
    }

    // ---------------------------------------------------------------- 状態
    // 場面の最中か (待っている間も含む)
    public static boolean active() {
        return run != null || pending != null;
    }

    // 今の場面の名前 (待っている間も)。無ければ null
    @Nullable
    public static String sceneId() {
        return run != null ? run.scene.id() : pending != null ? pending.scene() : null;
    }

    // 開幕の場面 (opening) が開幕の演出を受け持つか (OpeningOverlay は自分では描かない)
    public static boolean takesOverOpening() {
        if (!Config.CINEMATIC_SCENES.get()) {
            return false;
        }
        return (run != null && run.scene.intro()) || (pending != null && pending.scene().equals(Scenes.OPENING));
    }

    @Nullable
    static Run run() {
        return run;
    }

    // 人を描かないか (場面のカメラが動いている間。操作へ戻したら描く。mixin/CinematicHidePlayersMixin)
    public static boolean hidesPlayers() {
        Run r = run;
        return r != null && !r.restored;
    }

    // ---------------------------------------------------------------- 受信
    public static void receive(StartPayload payload) {
        Minecraft.getInstance().execute(() -> {
            if (Scenes.get(payload.scene()) == null) {
                return;
            }
            // 前の場面の終わり (暗転の戻り) の最中に次の場面が来たら、終わるのを待って始める (捨てるとサーバーが場面の最中のまま人を止め続ける)
            pending = payload;
        });
    }

    public static void receive(StopPayload payload) {
        Minecraft.getInstance().execute(() -> {
            if (pending != null && pending.scene().equals(payload.scene())) {
                pending = null;
            }
            if (run != null && run.scene.id().equals(payload.scene())) {
                // サーバーが打ち切った: すぐ戻す (End は送らない。サーバーはもう終えている)
                run.sentEnd = true;
                restore(run);
                close();
            }
        });
    }

    // ---------------------------------------------------------------- 始める・終える
    private static void begin(StartPayload p) {
        Minecraft mc = Minecraft.getInstance();
        Scene scene = Scenes.get(p.scene());
        if (scene == null || mc.level == null || mc.player == null) {
            return;
        }
        CameraMarker marker = new CameraMarker(mc.level);
        Run r = new Run(scene, p, marker, mc.options.hideGui);
        run = r;
        CameraMath.Pose pose = pose(r, 0f);
        Vec3 dir = pose.look().subtract(pose.pos());
        r.yaw0 = CameraMath.yawOf(dir);
        r.pitch0 = CameraMath.pitchOf(dir);
        marker.place(pose.pos().x, pose.pos().y, pose.pos().z, r.yaw0, r.pitch0);
        mc.options.hideGui = true;
        mc.setCameraEntity(marker);
        mc.setScreen(r.screen);
    }

    // カメラと HUD を元に戻し、操作する人の向きを合わせる (一度だけ)
    private static void restore(Run r) {
        if (r.restored) {
            return;
        }
        r.restored = true;
        Minecraft mc = Minecraft.getInstance();
        mc.options.hideGui = r.hudBefore;
        if (mc.player != null) {
            if (r.scene.handBack()) {
                CameraMath.Pose last = pose(r, r.scene.duration());
                Vec3 eye = r.origin.add(0, CameraMath.EYE, 0);
                Vec3 look = last.look();
                // 狙う物は動いているので、今の位置を見る。向きは本人の今の目から
                Vec3 dir = look.subtract(mc.player.getEyePosition());
                if (dir.lengthSqr() < 1.0e-4) {
                    dir = look.subtract(eye);
                }
                float yaw = CameraMath.yawOf(dir);
                float pitch = Mth.clamp(CameraMath.pitchOf(dir), -80f, 80f);
                mc.player.setYRot(yaw);
                mc.player.setXRot(pitch);
                mc.player.yRotO = yaw;
                mc.player.xRotO = pitch;
                mc.player.setYHeadRot(yaw);
                mc.player.yHeadRotO = yaw;
                mc.player.yBodyRot = yaw;
                mc.player.yBodyRotO = yaw;
            }
            mc.setCameraEntity(mc.player);
        } else {
            mc.setCameraEntity(null);
        }
    }

    // 画面を閉じて、場面を片づける
    private static void close() {
        Minecraft mc = Minecraft.getInstance();
        Run r = run;
        run = null;
        pending = null;
        CinematicVoice.stop();
        if (r != null && mc.screen == r.screen) {
            mc.setScreen(null);
        }
    }

    // 本人の見ている場面を終える: 最後まで見た (skipped = false) か、スキップ (true)。暗転を挟んでから戻す
    static void finish(Run r, boolean skipped) {
        if (r.phase != Phase.PLAY) {
            return;
        }
        r.skipped = skipped;
        CinematicVoice.stop();
        if (!skipped && r.scene.seamless()) {
            // 最後のカメラが本人の目と同じなので、そのまま操作へ
            send(r);
            restore(r);
            close();
            return;
        }
        r.phase = Phase.FADE_OUT;
        r.dipTicks = 0;
    }

    private static void send(Run r) {
        if (!r.sentEnd) {
            r.sentEnd = true;
            PacketDistributor.sendToServer(new EndPayload(r.scene.id(), r.skipped));
        }
    }

    // ---------------------------------------------------------------- カメラの位置
    // 場面の t 秒のカメラ (狙う物は今の位置)
    static CameraMath.Pose pose(Run r, float seconds) {
        Minecraft mc = Minecraft.getInstance();
        if (r.targetId >= 0 && mc.level != null) {
            Entity target = mc.level.getEntity(r.targetId);
            if (target != null && target.isAlive()) {
                r.targetPos = target.position();
            }
        }
        return CameraMath.sample(r.scene, seconds, new CameraMath.Ctx(r.origin, r.yaw, r.targetPos));
    }

    // カメラのまわりに空ける幅 (この内に地形が来ると、近くの面が切れて地面や木の中が見える)
    private static final double ROOM = 0.3;
    // 地形に埋まった撮り位置を持ち上げる上限 (ブロック)
    private static final double LIFT_MAX = 4.0;

    // 地面に埋まらないよう (2026-11-03 の声「カメラが地面に埋まるのやめて」)、三段で直す:
    //  1. 場面の道筋は原点からの相対なので、起伏のある所では撮り位置が丘や木の中に入る。まわり ROOM が空く高さまで持ち上げる
    //     (上がるのは速く、下がるのはゆっくり。段差でカメラが跳ねないように)
    //  2. 本人の目から見て壁があれば、その手前まで引く。バニラの三人称と同じく 8 隅をずらした線で測り、面からも ROOM 離す
    private static Vec3 clip(Run r, Vec3 want) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) {
            return want;
        }
        double need = 0.0;
        while (need < LIFT_MAX && !roomy(mc, want.add(0, need, 0))) {
            need += 0.125;
        }
        if (need >= LIFT_MAX) {
            need = 0.0; // 厚い地形の中 (洞の天井など): 持ち上げずに、目からの線で引く
        }
        r.lift = Math.max(need, r.lift - 0.08);
        Vec3 lifted = want.add(0, r.lift, 0);
        Vec3 from = r.origin.add(0, CameraMath.EYE, 0);
        Vec3 delta = lifted.subtract(from);
        double len = delta.length();
        if (len < 0.5) {
            return lifted;
        }
        double best = len;
        for (int i = 0; i < 8; i++) {
            Vec3 o = new Vec3(((i & 1) * 2 - 1) * 0.1, ((i >> 1 & 1) * 2 - 1) * 0.1, ((i >> 2 & 1) * 2 - 1) * 0.1);
            var hit = mc.level.clip(new ClipContext(from.add(o), lifted.add(o), ClipContext.Block.VISUAL, ClipContext.Fluid.NONE, r.marker));
            if (hit.getType() != HitResult.Type.MISS) {
                best = Math.min(best, hit.getLocation().distanceTo(from.add(o)) - ROOM);
            }
        }
        // 3. 斜めの面に沿った線では、面から ROOM 離しても地面すれすれに止まる (近くの面が地面を切って地中が見えた)。まわりが空くまで目の方へ寄せる
        double reach = Math.max(0.0, Math.min(best, len));
        while (reach > 0.0 && !roomy(mc, from.add(delta.scale(reach / len)))) {
            reach -= 0.1;
        }
        return from.add(delta.scale(Math.max(0.0, reach) / len));
    }

    // 点のまわり ROOM に、ぶつかる地形がないか
    private static boolean roomy(Minecraft mc, Vec3 p) {
        return mc.level.noCollision(new net.minecraft.world.phys.AABB(p.x - ROOM, p.y - ROOM, p.z - ROOM, p.x + ROOM, p.y + ROOM, p.z + ROOM));
    }

    private static void applyCamera(Run r) {
        CameraMath.Pose pose = pose(r, Math.min(r.ticks / 20f, r.scene.duration()));
        Vec3 pos = clip(r, pose.pos());
        Vec3 dir = pose.look().subtract(pos);
        if (dir.lengthSqr() < 1.0e-6) {
            dir = new Vec3(0, 0, 1);
        }
        float yaw = CameraMath.yawOf(dir);
        float pitch = Mth.clamp(CameraMath.pitchOf(dir), -89f, 89f);
        // 向きは一周しないように、前の向きにつなげる
        yaw = r.marker.getYRot() + Mth.wrapDegrees(yaw - r.marker.getYRot());
        r.marker.moveEye(pos.x, pos.y, pos.z, yaw, pitch);
        r.fovOld = r.fov;
        r.fov = pose.fov();
        r.lastLook = pose.look();
    }

    // ---------------------------------------------------------------- 毎 tick
    @SubscribeEvent
    static void onClientTick(ClientTickEvent.Post event) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null || mc.player == null) {
            if (run != null || pending != null) {
                abort();
            }
            return;
        }
        if (pending != null && run == null) {
            if (!Config.CINEMATIC_SCENES.get()) {
                // 見ない設定: 物語の効果だけ適用して、すぐ操作へ
                PacketDistributor.sendToServer(new EndPayload(pending.scene(), true));
                pending = null;
            } else if (mc.screen == null && !mc.isPaused() && !mc.player.isDeadOrDying()) {
                StartPayload p = pending;
                pending = null;
                begin(p);
            }
            return;
        }
        Run r = run;
        if (r == null) {
            return;
        }
        if (mc.screen != r.screen) {
            // ほかの画面 (一時停止など) が重なっている間は進めない。閉じたら戻す
            if (mc.screen == null) {
                mc.setScreen(r.screen);
            }
            return;
        }
        if (mc.isPaused()) {
            return;
        }
        switch (r.phase) {
            case PLAY -> {
                tickSkip(r, mc);
                if (r.phase == Phase.PLAY) {
                    r.ticks++;
                    CinematicVoice.tick(r);
                    applyCamera(r);
                    if (r.ticks >= r.scene.ticks()) {
                        finish(r, false);
                    }
                }
            }
            case FADE_OUT -> {
                r.dipTicks++;
                if (r.dipTicks >= DIP) {
                    send(r);
                    restore(r);
                    r.phase = Phase.FADE_IN;
                    r.dipTicks = 0;
                }
            }
            case FADE_IN -> {
                r.dipTicks++;
                if (r.dipTicks >= DIP) {
                    close();
                }
            }
        }
    }

    // Enter を押し続けるとスキップ。離すと戻る (2026-11-02 の声「ムービースキップ系、全部 Enter にして」。前は Space か Esc)
    private static void tickSkip(Run r, Minecraft mc) {
        long window = mc.getWindow().getWindow();
        boolean down = InputConstants.isKeyDown(window, org.lwjgl.glfw.GLFW.GLFW_KEY_ENTER) || InputConstants.isKeyDown(window, org.lwjgl.glfw.GLFW.GLFW_KEY_KP_ENTER);
        if (down && r.ticks >= 10) {
            r.skipHeld++;
            if (r.skipHeld >= SKIP_HOLD) {
                finish(r, true);
            }
        } else {
            r.skipHeld = Math.max(0, r.skipHeld - 2);
        }
    }

    // 状態を捨てて元に戻す (ワールドを抜けた・サーバーと切れた)
    private static void abort() {
        CinematicVoice.stop();
        Run r = run;
        pending = null;
        if (r != null) {
            r.sentEnd = true;
            restore(r);
        }
        run = null;
    }

    @SubscribeEvent
    static void onLoggedOut(ClientPlayerNetworkEvent.LoggingOut event) {
        Minecraft mc = Minecraft.getInstance();
        Run r = run;
        pending = null;
        run = null;
        CinematicVoice.stop();
        if (r != null) {
            mc.options.hideGui = r.hudBefore;
            r.restored = true;
        }
    }

    // 場面の視野 (撮影の fov は、設定の視野 70 との比で効かせる)
    @SubscribeEvent
    static void onComputeFov(ViewportEvent.ComputeFov event) {
        Run r = run;
        if (r == null || r.restored || r.fov <= 0f) {
            return;
        }
        float fov = Mth.lerp((float) event.getPartialTick(), r.fovOld > 0f ? r.fovOld : r.fov, r.fov);
        event.setFOV(event.getFOV() * fov / Scenes.BASE_FOV);
    }

    // ---------------------------------------------------------------- 描画の読み出し (CinematicScreen)
    static float seconds(Run r, float partial) {
        return Math.min(r.scene.duration(), (r.ticks + (r.phase == Phase.PLAY ? partial : 0f)) / 20f);
    }
}
