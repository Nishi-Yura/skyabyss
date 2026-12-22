package jp.revati.skyabyss.client.dev;

import java.io.IOException;
import java.io.PrintWriter;
import java.lang.reflect.Field;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.time.LocalTime;
import java.util.Locale;
import java.util.concurrent.CompletableFuture;
import java.util.function.Supplier;

import org.lwjgl.glfw.GLFW;

import com.mojang.blaze3d.platform.NativeImage;

import jp.revati.skyabyss.SkyAbyss;
import jp.revati.skyabyss.dev.StructureDump;
import net.minecraft.Util;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.screens.PauseScreen;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.client.gui.screens.inventory.InventoryScreen;
import net.minecraft.commands.CommandSource;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.Difficulty;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelSettings;
import net.minecraft.world.level.WorldDataConfiguration;
import net.minecraft.world.level.levelgen.WorldOptions;
import net.minecraft.world.level.levelgen.presets.WorldPresets;
import net.minecraft.world.phys.Vec2;
import net.minecraft.world.phys.Vec3;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.fml.loading.FMLEnvironment;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RenderFrameEvent;
import net.neoforged.neoforge.client.event.ScreenEvent;

// 台本で撮るスクショ (開発時だけ)。環境変数 SKYABYSS_SHOTS=<台本ファイル> があるとき、ワールドに入ってから台本の手順を順に動かし、
// 最後にゲームを閉じる。キーやマウスの OS の入力は使わない (ほかの担当のウィンドウに入力が入る事故を起こさないため)。
// ウィンドウが前面になくても動く: 焦点が外れても止めない (pauseOnLostFocus を切り、勝手に開く一時停止の画面は開かせない)。
// 描画は Minecraft の中の描画先 (main render target) から読むので、ほかのウィンドウに隠れていても撮れる。最小化だけはしないこと。
// 出力先: 環境変数 SKYABYSS_SHOTS_OUT、無ければ <ゲームのフォルダ>/shots/<台本の名前>/ (png と shots.log)
// 起動: ./gradlew runShots -Pscript=tools/shots/<台本>.txt (ゲームのフォルダは run/shots/<台本の名前>/)。手順の一覧は tools/README.md
@EventBusSubscriber(modid = SkyAbyss.MODID, value = Dist.CLIENT)
public final class ShotRunner {
    private static final String ENV = "SKYABYSS_SHOTS";
    private static ShotScript script;
    private static Path out;
    private static PrintWriter log;
    private static boolean worldRequested;
    private static boolean finished;
    private static int index;
    private static int stepTicks;
    private static long deadline;
    // 今の手順の状態
    private static CompletableFuture<Void> pending;
    private static String shotName;
    private static boolean shotDone;
    private static boolean perfOn;
    private static long perfFrames;
    private static long perfStartNanos;
    private static long perfLastFrame;
    private static long[] perfFrameNanos = new long[1 << 14];
    private static long perfTileReads;
    private static long perfTileNanos;
    private static jdk.jfr.Recording perfJfr;
    private static final Object PERF_LOCK = new Object();
    private static volatile boolean perfServer;
    private static long perfTickSum;
    private static long perfTickMax;
    private static int perfTickN;
    // 世界を作り始めた時刻 (入るまでの ms を記録に書く。0 = 書いた)
    private static long worldStartNanos;
    private static int lastSections = -1;
    private static int stableTicks;
    private static Vec3 cameraTarget;
    private static ResourceKey<Level> cameraDim;
    private static int shots;
    private static int failures;
    private static Screen confirmed;
    // 開発用の監視 (台本の watch on): 目的の帯の文・画面・知らせが変わるたびに、ゲーム内の時刻つきで記録に書く (first_hour.txt)
    private static boolean watching;
    private static String watchBand = null;
    private static String watchScreen = "";
    private static boolean watchAwake;
    private static boolean watchHorror;
    private static int watchNotices;
    private static final java.util.List<String> seenNotices = new java.util.ArrayList<>();
    private static int noticeMark;
    // 録画 (record <名前> <tick> [fps])。手順は止めず、録っている間ずっと描いた絵を論理時刻の決まった間隔で PNG に書く
    private static boolean recording;
    private static Path recDir;
    private static int recTotal;
    private static int recFps;
    private static int recTicks;
    private static double recNext;
    private static int recFrames;

    private ShotRunner() {
    }

    public static boolean active() {
        return script != null && !finished;
    }

    // 最初の画面の手前で台本を読む (FMLEnvironment で開発時だけ)
    private static boolean init() {
        if (script != null || finished) {
            return script != null;
        }
        String file = System.getenv(ENV);
        if (file == null || file.isBlank()) {
            return false;
        }
        // 本番の jar では動かない。配る前の起動確認 (tools/dev/prod_client.py) だけは、起動の印 -Dskyabyss.prodcheck=true を付けて動かす
        if (FMLEnvironment.production && !Boolean.getBoolean("skyabyss.prodcheck")) {
            SkyAbyss.LOGGER.warn("[shots] {} is ignored outside the development environment", ENV);
            finished = true;
            return false;
        }
        Minecraft mc = Minecraft.getInstance();
        try {
            Path path = Path.of(file).toAbsolutePath();
            script = ShotScript.load(path);
            String o = System.getenv("SKYABYSS_SHOTS_OUT");
            out = o != null && !o.isBlank() ? Path.of(o) : mc.gameDirectory.toPath().resolve("shots").resolve(script.name);
            out = out.toAbsolutePath().normalize();
            Files.createDirectories(out);
            log = new PrintWriter(Files.newBufferedWriter(out.resolve("shots.log"), StandardCharsets.UTF_8,
                    StandardOpenOption.CREATE, StandardOpenOption.TRUNCATE_EXISTING), true);
            say("script " + path + " (" + script.steps.size() + " steps) -> " + out);
        } catch (Exception e) {
            SkyAbyss.LOGGER.error("[shots] cannot read the script {}", file, e);
            finished = true;
            script = null;
            mc.stop();
            return false;
        }
        deadline = Util.getMillis() + script.timeoutSeconds * 1000L;
        // 焦点が外れても止めない。最初の案内の画面も出さない
        mc.options.pauseOnLostFocus = false;
        mc.options.onboardAccessibility = false;
        // 台本の撮影は音を鳴らさない (主音量 0。台本の options.txt に残っても、撮影のフォルダだけのこと)
        mc.options.getSoundSourceOptionInstance(net.minecraft.sounds.SoundSource.MASTER).set(0.0);
        // 撮影は日本語で (TestMute.japanese。SKYABYSS_LANG で変えられる)
        TestMute.japanese(mc);
        if (script.width > 0 && script.height > 0) {
            GLFW.glfwSetWindowSize(mc.getWindow().getWindow(), script.width, script.height);
        }
        mc.getWindow().setTitle("skyabyss shots: " + script.name);
        return true;
    }

    private static void say(String line) {
        SkyAbyss.LOGGER.info("[shots] {}", line);
        if (log != null) {
            log.println(LocalTime.now().withNano(0) + " " + line);
        }
    }

    // ---------------------------------------------------------------- ワールドに入る
    @SubscribeEvent
    static void onScreenInit(ScreenEvent.Init.Post event) {
        if (!init() || finished) {
            return;
        }
        Minecraft mc = Minecraft.getInstance();
        Screen screen = event.getScreen();
        if (worldRequested) {
            // 入ろうとしたのにタイトル画面へ戻った: 世界を開けなかった (同じ台本のゲームが別に動いていて、世界が使われている など)
            if (screen instanceof TitleScreen && mc.level == null && mc.getSingleplayerServer() == null) {
                fail("could not enter the world '" + script.world + "' (is another game using the same folder? use -PshotsName=<other>)");
            } else if (mc.level == null) {
                say("screen while entering the world: " + screen.getClass().getName() + " \"" + screen.getTitle().getString() + "\"");
                // 「実験的な設定の世界」の確認 (巨神の背の次元がデータパックなので出る)。台本の世界なので、控えを取らずに進む
                if (screen instanceof net.minecraft.client.gui.screens.BackupConfirmScreen confirm && confirmed != screen) {
                    confirmed = screen;
                    try {
                        Field f = net.minecraft.client.gui.screens.BackupConfirmScreen.class.getDeclaredField("onProceed");
                        f.setAccessible(true);
                        var listener = (net.minecraft.client.gui.screens.BackupConfirmScreen.Listener) f.get(confirm);
                        mc.execute(() -> listener.proceed(false, false));
                        say("  proceeding without a backup");
                    } catch (ReflectiveOperationException e) {
                        fail("cannot get past " + screen.getTitle().getString() + ": " + e);
                    }
                }
            }
            return;
        }
        if (mc.level != null || mc.getSingleplayerServer() != null) {
            return;
        }
        // タイトル画面か、初回の案内の画面が出たら入る。ただし読み込みの幕 (LoadingOverlay) がまだ上がっている間は入らない
        // (幕の終わりの呼び出しの中で世界を作ると、世界の読み込みが幕の消えるのを待って止まる。onClientTick が幕が消えてから入る)
        if (screen instanceof TitleScreen || screen.getClass().getSimpleName().contains("Onboarding")) {
            if (mc.getOverlay() != null) {
                say("title screen while the loading overlay is still up; entering the world once it is gone");
                // 読み込みの幕 (NeoForgeLoadingOverlay) の描画の最中に世界へ入ると、世界の読み込みの待ちが幕の消えるのを待ったまま止まることがある
                // (幕の描き直しが入れ子になる)。幕が消えてから、毎 tick の側で入る
                enterWhenOverlayGone = true;
                return;
            }
            worldRequested = true;
            mc.execute(ShotRunner::enterWorld);
        } else {
            say("screen before the world: " + screen.getClass().getName());
        }
    }

    // 幕が消えてから世界へ入る (onScreenInit で幕が残っていたとき)
    private static boolean enterWhenOverlayGone;

    private static void enterWorld() {
        Minecraft mc = Minecraft.getInstance();
        worldStartNanos = System.nanoTime();
        perfJfrStart();
        if (script.server != null) {
            // 専用サーバーへ入る (マルチの確かめ)。権限・コマンドはサーバー側 (rcon) から
            say("connecting to " + script.server);
            net.minecraft.client.multiplayer.resolver.ServerAddress address = net.minecraft.client.multiplayer.resolver.ServerAddress.parseString(script.server);
            net.minecraft.client.gui.screens.ConnectScreen.startConnecting(new TitleScreen(), mc, address,
                    new net.minecraft.client.multiplayer.ServerData("shots", script.server, net.minecraft.client.multiplayer.ServerData.Type.OTHER), false, null);
            return;
        }
        String name = script.world;
        boolean exists = mc.getLevelSource().levelExists(name);
        say((exists ? "opening world " : "creating world ") + name + (exists ? "" : " (" + script.worldType + ")"));
        if (exists) {
            mc.createWorldOpenFlows().openWorld(name, () -> fail("could not open the world " + name));
            return;
        }
        GameRules rules = new GameRules();
        rules.getRule(GameRules.RULE_DAYLIGHT).set(false, null);
        rules.getRule(GameRules.RULE_WEATHER_CYCLE).set(false, null);
        rules.getRule(GameRules.RULE_DOMOBSPAWNING).set(false, null);
        LevelSettings settings = new LevelSettings(name, GameType.CREATIVE, false, Difficulty.NORMAL, true, rules, WorldDataConfiguration.DEFAULT);
        // 世界の種は既定 20261016。環境変数 SKYABYSS_SHOTS_SEED で変えられる (別の地形で撮るとき)
        long seed = 20261016L;
        try {
            String fromEnv = System.getenv("SKYABYSS_SHOTS_SEED");
            if (fromEnv != null && !fromEnv.isBlank()) {
                seed = Long.parseLong(fromEnv.trim());
            }
        } catch (NumberFormatException ignored) {
            // 数でなければ既定のまま
        }
        WorldOptions options = new WorldOptions(seed, false, false);
        String type = script.worldType;
        mc.createWorldOpenFlows().createFreshLevel(name, settings, options, registries -> switch (type) {
            case "normal" -> WorldPresets.createNormalWorldDimensions(registries);
            // 天と淵の大陸 (docs/design/40 の 3 章)
            case "continent" -> registries.registryOrThrow(Registries.WORLD_PRESET)
                    .getHolderOrThrow(net.minecraft.resources.ResourceKey.create(Registries.WORLD_PRESET,
                            net.minecraft.resources.ResourceLocation.fromNamespaceAndPath(jp.revati.skyabyss.SkyAbyss.MODID, "continent")))
                    .value().createWorldDimensions();
            default -> registries.registryOrThrow(Registries.WORLD_PRESET)
                    .getHolderOrThrow(WorldPresets.FLAT)
                    .value().createWorldDimensions();
        }, new TitleScreen());
    }

    // 台本の途中で勝手に開く一時停止の画面は開かせない (ウィンドウの焦点が外れたときなど)
    @SubscribeEvent
    static void onScreenOpening(ScreenEvent.Opening event) {
        if (active() && event.getNewScreen() instanceof PauseScreen && Minecraft.getInstance().level != null) {
            event.setCanceled(true);
        }
    }

    // ---------------------------------------------------------------- 毎 tick: 手順を進める
    @SubscribeEvent
    static void onClientTick(ClientTickEvent.Post event) {
        if (!active()) {
            return;
        }
        Minecraft mc = Minecraft.getInstance();
        if (enterWhenOverlayGone && !worldRequested && mc.getOverlay() == null && mc.level == null) {
            enterWhenOverlayGone = false;
            worldRequested = true;
            enterWorld();
            return;
        }
        if (Util.getMillis() > deadline) {
            fail("timed out after " + script.timeoutSeconds + " s at step " + (index + 1));
            return;
        }
        if (!worldRequested && mc.level == null && mc.getSingleplayerServer() == null && mc.getOverlay() == null
                && (mc.screen instanceof TitleScreen || (mc.screen != null && mc.screen.getClass().getSimpleName().contains("Onboarding")))) {
            worldRequested = true;
            mc.execute(ShotRunner::enterWorld);
            return;
        }
        if (mc.level == null || mc.player == null) {
            return;
        }
        if (worldStartNanos != 0) {
            // 世界を作る (開く) のにかかった時間と、作り込んだ地形の区画を読んだ数 (起動から通算)
            say(String.format("  PERF world_create: %.0f ms to join | tiles %d (%.0f ms)", (System.nanoTime() - worldStartNanos) / 1.0e6,
                    jp.revati.skyabyss.world.continent.ContinentAuthored.TILE_READS.get(),
                    jp.revati.skyabyss.world.continent.ContinentAuthored.TILE_READ_NANOS.get() / 1.0e6));
            worldStartNanos = 0;
            perfJfrSave("world_create");
        }
        if (mc.screen != null && index == 0 && stepTicks == 0 && !(mc.screen instanceof PauseScreen)) {
            // 読み込みの画面が消えるまで待つ
            if (mc.screen.getClass().getSimpleName().contains("Receiving") || mc.screen.getClass().getSimpleName().contains("Progress")) {
                return;
            }
        }
        if (mc.options.pauseOnLostFocus) {
            mc.options.pauseOnLostFocus = false;
        }
        if (mc.screen instanceof PauseScreen) {
            mc.setScreen(null);
        }
        if (recording) {
            recTicks++;
            if (recTicks >= recTotal) {
                recording = false;
                say("  recorded " + recFrames + " frames (" + recTotal + " ticks at " + recFps + " fps) -> " + recDir);
            }
        }
        if (watching) {
            watchTick(mc);
        }
        if (index >= script.steps.size()) {
            finish("SHOTS OK " + shots + " shots");
            return;
        }
        ShotScript.Line line = script.steps.get(index);
        boolean done;
        try {
            done = step(mc, line);
        } catch (Exception e) {
            SkyAbyss.LOGGER.error("[shots] step failed", e);
            fail("line " + line.number() + " (" + line.op() + " " + line.rest() + "): " + e);
            return;
        }
        stepTicks++;
        if (done) {
            index++;
            stepTicks = 0;
            pending = null;
            shotName = null;
            shotDone = false;
            lastSections = -1;
            stableTicks = 0;
            cameraTarget = null;
            cameraDim = null;
        }
    }

    private static boolean step(Minecraft mc, ShotScript.Line line) {
        boolean first = stepTicks == 0;
        if (first) {
            say("line " + line.number() + ": " + line.op() + (line.rest().isEmpty() ? "" : " " + line.rest()));
        }
        switch (line.op()) {
            case "marker" -> {
                // marker board|return <current|a|b|c> : 乗り込み口の目印 / 戻る光の見せ方を切り替える (選定用)
                // marker titan <id> : 戻る光の巨神の色・紋様 (背中の外で見るとき)
                // marker fake board <titan> x y z yaw : 偽の乗り込み口の目印を置く / marker fake return x y z : 偽の戻る光 / marker clear
                jp.revati.skyabyss.client.titan.MarkerArt.shotCommand(line.rest());
                return true;
            }
            case "rift" -> {
                // rift pass <theme> / rift world <theme> x y z [高さ] [宣言 tick] / rift clear / rift freeze <tick|off> (client/fx/RiftFx)
                jp.revati.skyabyss.client.fx.RiftFx.shotCommand(line.rest());
                return true;
            }
            case "lightring" -> {
                // lightring x y z <半径> <色 16 進> : 当たりの光の輪を一つ (client/combat/AttackLightFx)
                jp.revati.skyabyss.client.combat.AttackLightFx.testRing(Double.parseDouble(line.arg(0)), Double.parseDouble(line.arg(1)),
                        Double.parseDouble(line.arg(2)), Double.parseDouble(line.arg(3)), Integer.parseInt(line.arg(4), 16));
                return true;
            }
            case "stareffect" -> {
                // stareffect <current|a|b|c>: 星が欠ける見せ方を、設定を書き換えずに切り替える (選定用)
                jp.revati.skyabyss.client.opening.StarEffect.override =
                        jp.revati.skyabyss.Config.StarEffectVariant.valueOf(line.arg(0).toUpperCase(java.util.Locale.ROOT));
                return true;
            }
            case "wait" -> {
                return stepTicks + 1 >= line.intArg(0);
            }
            case "echo" -> {
                return true;
            }
            case "wikidump" -> {
                // wikidump : この mod の品と生き物を、説明の行ごと wiki.json (出力先) に書く (公式サイトの wiki の元。WikiDump)
                try {
                    say("  " + WikiDump.write(out.resolve("wiki.json")));
                } catch (IOException e) {
                    say("  wikidump failed: " + e);
                }
                return true;
            }
            case "music" -> {
                // music : 流れている BGM を記録に出す。music master <音量> : 全体の音量。music set <id> : 曲を決め打ち (空の名前 "-" で無音)。music auto : 決め打ちをやめる
                if (first) {
                    if (line.args().length > 0 && line.arg(0).equals("master")) {
                        // 撮影では全体の音量が 0 (本体は 0 だと音を鳴らさない)。聞こえないほど小さくして鳴らす
                        mc.options.getSoundSourceOptionInstance(net.minecraft.sounds.SoundSource.MASTER).set(line.doubleArg(1));
                    } else if (line.args().length > 0 && line.arg(0).equals("set")) {
                        jp.revati.skyabyss.client.music.MusicDirector.override(line.arg(1).equals("-") ? "" : line.arg(1));
                    } else if (line.args().length > 0 && line.arg(0).equals("auto")) {
                        jp.revati.skyabyss.client.music.MusicDirector.override(null);
                    } else {
                        jp.revati.skyabyss.SkyAbyss.LOGGER.info("[shots] music {}", jp.revati.skyabyss.client.music.MusicDirector.debugLine());
                    }
                }
                return true;
            }
            case "prof" -> {
                // prof <場面> : 計測器 (dev/Prof、SKYABYSS_PROF=1) の溜めた数字を [prof] <場面> で書き出して 0 に戻す。垂直同期は切る
                mc.options.enableVsync().set(false);
                mc.options.framerateLimit().set(260);
                jp.revati.skyabyss.dev.Prof.flush(line.arg(0));
                return true;
            }
            case "watch" -> {
                watching = line.arg(0).equals("on");
                if (watching) {
                    watchBand = null;
                    watchScreen = "";
                    watchAwake = false;
                    watchNotices = jp.revati.skyabyss.client.notice.NoticeLog.total();
                }
                return true;
            }
            case "waitgame" -> {
                // 総 tick (ゲーム内の通算。time set に左右されない) がその値になるまで待つ
                return mc.level.getGameTime() >= Long.parseLong(line.arg(0));
            }
            case "waitband" -> {
                // waitband <最大の待ち tick> <帯の文に含まれる語>: 帯がその語を出すまで待つ。来なければ記録に [gap] を残して先へ
                String want = line.rest().substring(line.rest().indexOf(' ') + 1);
                if (jp.revati.skyabyss.client.quest.ObjectiveStrip.shownNow().contains(want)) {
                    say("  [waited] band shows \"" + want + "\" after " + stepTicks + " client ticks, " + watchStamp(mc));
                    return true;
                }
                if (stepTicks >= line.intArg(0)) {
                    say("  [gap] band never showed \"" + want + "\" within " + stepTicks + " client ticks, " + watchStamp(mc)
                            + " (band: \"" + jp.revati.skyabyss.client.quest.ObjectiveStrip.shownNow() + "\")");
                    return true;
                }
                return false;
            }
            case "waitnotice" -> {
                if (first) {
                    noticeMark = seenNotices.size();
                }
                String want = line.rest().substring(line.rest().indexOf(' ') + 1);
                for (int i = noticeMark; i < seenNotices.size(); i++) {
                    if (seenNotices.get(i).contains(want)) {
                        say("  [waited] notice \"" + want + "\" after " + stepTicks + " client ticks, " + watchStamp(mc));
                        return true;
                    }
                }
                if (stepTicks >= line.intArg(0)) {
                    say("  [gap] notice \"" + want + "\" never came within " + stepTicks + " client ticks, " + watchStamp(mc));
                    return true;
                }
                return false;
            }
            case "waitscreen" -> {
                // waitscreen <最大の待ち tick> <none|画面のクラス名>
                String want = line.arg(1);
                boolean ok = want.equals("none") ? mc.screen == null : mc.screen != null && mc.screen.getClass().getSimpleName().equals(want);
                if (ok) {
                    say("  [waited] screen " + want + " after " + stepTicks + " client ticks, " + watchStamp(mc));
                    return true;
                }
                if (stepTicks >= line.intArg(0)) {
                    say("  [gap] screen " + want + " never came within " + stepTicks + " client ticks, " + watchStamp(mc));
                    return true;
                }
                return false;
            }
            case "band" -> {
                // いまの帯の文を一行記録する (変わっていなくても)
                say("  [band] " + watchStamp(mc) + " \"" + jp.revati.skyabyss.client.quest.ObjectiveStrip.shownNow() + "\"");
                return true;
            }
            case "waitfile" -> {
                // 外から (マルチの確かめの台本が) ファイルを置くまで待つ。同期用
                return Files.exists(Path.of(line.rest()));
            }
            case "signal" -> {
                try {
                    Path f = Path.of(line.rest());
                    Files.createDirectories(f.toAbsolutePath().getParent());
                    Files.writeString(f, "1");
                } catch (IOException e) {
                    throw new IllegalStateException(e);
                }
                return true;
            }
            case "cmd" -> {
                if (first) {
                    String command = line.rest().startsWith("/") ? line.rest().substring(1) : line.rest();
                    pending = onServer(mc, (server, player) -> {
                        // 本番の形で重さを測るとき (-Dskyabyss.perfcheck) は、隠した開発用のコマンドもこの台本の中からだけ通す (CommandGate.inside)
                        int r = Boolean.getBoolean("skyabyss.perfcheck")
                                ? jp.revati.skyabyss.dev.CommandGate.inside(() -> {
                                    try {
                                        return server.getCommands().getDispatcher().execute(command, source(server, player));
                                    } catch (com.mojang.brigadier.exceptions.CommandSyntaxException e) {
                                        throw new IllegalStateException(e.getMessage(), e);
                                    }
                                })
                                : server.getCommands().getDispatcher().execute(command, source(server, player));
                        say("  -> result " + r);
                    }, command);
                }
                return pending.isDone();
            }
            case "camera", "camerahead" -> {
                // camera [次元] x y z yaw pitch : 体ごと置く (観戦の姿にしておくと壁を抜ける。cmd gamemode spectator)
                // camerahead [距離] [高さの割合] : いちばん近い敵 (人とゾンビを除く) の頭の前へ置く。場所はゲームの中の当たりの箱から決める
                //   (模型の倍率や骨の位置を当てずに済む)。距離の既定は背丈 × 1.2 (2.5 以上)、高さの割合の既定は 0.85 (足もと 0 〜 頭の上 1)
                if (first) {
                    double x, y, z;
                    float yaw, pitch;
                    ResourceKey<Level> dim = null;
                    if (line.op().equals("camerahead")) {
                        net.minecraft.world.entity.LivingEntity foe = null;
                        double best = Double.MAX_VALUE;
                        for (net.minecraft.world.entity.Entity e : mc.level.entitiesForRendering()) {
                            if (e instanceof net.minecraft.world.entity.LivingEntity le && !(e instanceof net.minecraft.world.entity.player.Player)
                                    && e.getType() != net.minecraft.world.entity.EntityType.ZOMBIE && e.distanceToSqr(mc.player) < best) {
                                best = e.distanceToSqr(mc.player);
                                foe = le;
                            }
                        }
                        if (foe == null) {
                            throw new IllegalStateException("camerahead: no mob near the camera");
                        }
                        double h = foe.getBbHeight();
                        double dist = line.args().length > 0 ? line.doubleArg(0) : Math.max(2.5, h * 1.2);
                        double up = line.args().length > 1 ? line.doubleArg(1) : 0.85;
                        float face = foe.yBodyRot;
                        double rad = Math.toRadians(face);
                        x = foe.getX() - Math.sin(rad) * dist;
                        z = foe.getZ() + Math.cos(rad) * dist;
                        y = foe.getY() + h * up - 1.62;
                        yaw = face + 180f;
                        pitch = 2f;
                    } else {
                        int o = line.args().length >= 6 ? 1 : 0;
                        dim = o == 1 ? ResourceKey.create(Registries.DIMENSION, ResourceLocation.parse(line.arg(0))) : null;
                        x = line.doubleArg(o);
                        y = line.doubleArg(o + 1);
                        z = line.doubleArg(o + 2);
                        yaw = (float) line.doubleArg(o + 3);
                        pitch = (float) line.doubleArg(o + 4);
                    }
                    cameraTarget = new Vec3(x, y, z);
                    cameraDim = dim != null ? dim : mc.level.dimension();
                    ResourceKey<Level> target = cameraDim;
                    pending = onServer(mc, (server, player) -> {
                        ServerLevel level = server.getLevel(target);
                        if (level == null) {
                            throw new IllegalArgumentException("no dimension " + target.location());
                        }
                        player.teleportTo(level, x, y, z, yaw, pitch);
                    }, "camera");
                }
                // 自分の側に届くまで待つ (次元を移るときは読み込みも)。着いた直後に重力で y がずれても着いたと見る (水平 0.6・縦 2)。
                // 初回は次元の読み込みと背の建設の最中で teleportTo が遅れるので、待ちは 1200 tick。100 tick 着かなければ置き直す
                double dx = mc.player.getX() - cameraTarget.x;
                double dz = mc.player.getZ() - cameraTarget.z;
                boolean there = pending.isDone() && mc.level.dimension() == cameraDim && dx * dx + dz * dz < 0.36
                        && Math.abs(mc.player.getY() - cameraTarget.y) < 2.0;
                if (!there && pending.isDone() && stepTicks > 0 && stepTicks % 100 == 0) {
                    double rx = cameraTarget.x, ry = cameraTarget.y, rz = cameraTarget.z;
                    float ryaw = mc.player.getYRot(), rpitch = mc.player.getXRot();
                    ResourceKey<Level> rd = cameraDim;
                    pending = onServer(mc, (server, player) -> {
                        ServerLevel lv = server.getLevel(rd);
                        if (lv != null) {
                            player.teleportTo(lv, rx, ry, rz, ryaw, rpitch);
                        }
                    }, "camera (retry)");
                }
                if (there) {
                    // 体の向きも視線に合わせる (そのままだと体が視線から最大 50 度ずれて、三人称の絵で武器や腕が斜めを向く)
                    mc.player.yBodyRot = mc.player.yBodyRotO = mc.player.yHeadRot = mc.player.yHeadRotO = mc.player.getYRot();
                }
                if (stepTicks > 1200) {
                    throw new IllegalStateException("the camera did not arrive at " + cameraTarget + " in " + cameraDim.location() + " (now at "
                            + mc.player.position() + " in " + mc.level.dimension().location() + "; spectator or a short wait for chunks usually fixes it)");
                }
                return there;
            }
            case "look" -> {
                mc.player.setYRot((float) line.doubleArg(0));
                mc.player.setXRot((float) line.doubleArg(1));
                mc.player.yRotO = mc.player.getYRot();
                mc.player.xRotO = mc.player.getXRot();
                mc.player.yBodyRot = mc.player.yBodyRotO = mc.player.yHeadRot = mc.player.yHeadRotO = mc.player.getYRot();
                return true;
            }
            case "waitchunks" -> {
                // 描く区画の数が 20 tick 変わらず、組み立ての列が空になるまで (最大 n tick、既定 600)
                int max = line.args().length > 0 ? line.intArg(0) : 600;
                int sections = mc.levelRenderer.countRenderedSections();
                if (sections == lastSections && mc.levelRenderer.hasRenderedAllSections()) {
                    stableTicks++;
                } else {
                    stableTicks = 0;
                }
                lastSections = sections;
                if (stepTicks >= max) {
                    say("  waitchunks gave up after " + max + " ticks (" + sections + " sections)");
                    return true;
                }
                // 移った直後は区画が 0 のまま落ち着いて見えるので、描く区画が出てから数える
                if (stableTicks >= 20 && stepTicks >= 30 && sections > 0) {
                    say("  " + sections + " sections after " + stepTicks + " ticks");
                    return true;
                }
                return false;
            }
            case "perf" -> {
                // perf <tick> [名前] : その間に描いた枚数から平均のフレーム時間を記録に書く (垂直同期を切り、上限を外す)。モデルの重さの比較用
                // p99・最悪のフレーム、サーバーの tick の重さ (mspt)、作り込んだ地形の区画を読んだ数と ms も書く
                if (first) {
                    perfBegin(mc);
                }
                if (stepTicks + 1 >= line.intArg(0)) {
                    perfEnd(mc, line.args().length > 1 ? line.arg(1) : "run");
                    return true;
                }
                return false;
            }
            case "perfstart" -> {
                // perfstart : perf と同じ計測を始めて、すぐ次の手順へ進む (技を撃ちながら測るとき)。perfend <名前> で書く
                perfBegin(mc);
                return true;
            }
            case "perfend" -> {
                perfEnd(mc, line.args().length > 0 ? line.arg(0) : "run");
                return true;
            }
            case "skycircle" -> {
                // skycircle <x> <z> <半径> | off : 空の影の形を、決まった円 (縁は 10 ブロックでぼやける) にする。skypass で影を置いたあとに使う
                jp.revati.skyabyss.client.sky.SkyPassRenderer.testCircle = line.arg(0).equalsIgnoreCase("off") ? null
                        : new double[] {line.doubleArg(0), line.doubleArg(1), line.doubleArg(2)};
                return true;
            }
            case "skypass" -> {
                // skypass <x> <z> <dirX> <dirZ> | off : 動かない空の影 (サーバーなし。速さ 0) をこのクライアントにだけ置く。影の縁を決まった場所に置いて撮る用
                if (line.arg(0).equalsIgnoreCase("off")) {
                    jp.revati.skyabyss.client.sky.SkyPassClient.clear();
                } else {
                    jp.revati.skyabyss.client.sky.SkyPassClient.receive(new jp.revati.skyabyss.sky.SkyPass(mc.level.getGameTime(),
                            line.doubleArg(0), line.doubleArg(1), (float) line.doubleArg(2), (float) line.doubleArg(3), 0f, 1000000));
                }
                return true;
            }
            case "overheadshadow" -> {
                // overheadshadow on|off : 上から落ちる影 (空の影・巨神の影) を画素ごとの影 (OverheadShadow) にする / 昔の地面の板と屋内の弱めに戻す (前後の比べ用)
                jp.revati.skyabyss.client.sky.OverheadShadow.enabled = !line.arg(0).equalsIgnoreCase("off");
                return true;
            }
            case "titanweight" -> {
                // titanweight on|off : 巨神の重さの見せ方 (下ほど暗い陰・穴の蓋・地面や海面の影・雲や水しぶき) を入れる / 外す (前後の比べ用)
                jp.revati.skyabyss.client.lowpoly.LowPoly.titanWeight = !line.arg(0).equalsIgnoreCase("off");
                return true;
            }
            case "armortier" -> {
                // armortier common|rare|legend|auto : 低ポリ防具の階級を決め打つ (品は全部レア。auto = 品の階級)
                String t = line.arg(0).toLowerCase(java.util.Locale.ROOT);
                jp.revati.skyabyss.client.lowpoly.LowPolyArmor.forcedTier = t.equals("auto") ? null : t;
                return true;
            }
            case "otherplayer" -> {
                // otherplayer <dx> <dz> <名前> [<向きのずれ 度>] : 手元だけの別の人 (自分と同じ見た目・転生とスキンと防具の写し) を前に置く (名札の称号・スキンの確認用。サーバーには居ない)。
                //   既定はこちらを向く。90 = 体の右をこちらへ、180 = 背中
                if (mc.level != null && mc.player != null) {
                    var rp = new net.minecraft.client.player.RemotePlayer(mc.level,
                            new com.mojang.authlib.GameProfile(java.util.UUID.nameUUIDFromBytes(("shot:" + line.arg(2)).getBytes()), line.arg(2)));
                    float face = mc.player.getYRot() + 180f + (line.args().length > 3 ? (float) line.doubleArg(3) : 0f);
                    rp.moveTo(mc.player.getX() + Double.parseDouble(line.arg(0)), mc.player.getY(), mc.player.getZ() + Double.parseDouble(line.arg(1)),
                            face, 0f);
                    rp.setYHeadRot(face);
                    rp.yHeadRotO = face;
                    rp.yBodyRot = face;
                    rp.yBodyRotO = face;
                    rp.setData(jp.revati.skyabyss.rebirth.RebirthSetup.DATA.get(), jp.revati.skyabyss.rebirth.RebirthView.data(mc.player));
                    for (net.minecraft.world.entity.EquipmentSlot slot : new net.minecraft.world.entity.EquipmentSlot[] {net.minecraft.world.entity.EquipmentSlot.HEAD,
                            net.minecraft.world.entity.EquipmentSlot.CHEST, net.minecraft.world.entity.EquipmentSlot.LEGS, net.minecraft.world.entity.EquipmentSlot.FEET}) {
                        rp.setItemSlot(slot, mc.player.getItemBySlot(slot).copy());
                    }
                    mc.level.addEntity(rp);
                }
                return true;
            }
            case "sneak" -> {
                // sneak on|off : しゃがむキーを押し続ける / 放す (防具の姿勢の確認用。KeyMapping だけ。OS の入力ではない)
                mc.options.keyShift.setDown(line.arg(0).equalsIgnoreCase("on"));
                return true;
            }
            case "walk" -> {
                // walk on|off : 前進キーを押し続ける / 放す (歩く姿の確認用)
                mc.options.keyUp.setDown(line.arg(0).equalsIgnoreCase("on"));
                return true;
            }
            case "armorlevel" -> {
                // armorlevel <0..10|auto> : 低ポリ防具の強化段階を決め打つ (auto = 品の強化段階)
                jp.revati.skyabyss.client.lowpoly.LowPolyArmor.forcedLevel = line.arg(0).equalsIgnoreCase("auto") ? -1 : line.intArg(0);
                return true;
            }
            case "gearlook" -> {
                // gearlook weapon|armor|skill|all 0|a|b|c : 自分の武器・防具・技の見せ方の試作 (client/look/GearLook)
                if (!jp.revati.skyabyss.client.look.GearLook.set(line.arg(0), line.arg(1))) {
                    throw new IllegalArgumentException("gearlook: " + line.arg(0) + " " + line.arg(1));
                }
                return true;
            }
            case "weapontier" -> {
                // weapontier common|rare|legend|off : 武器のメッシュの階級を固定する (品の階級を使うのは off)
                jp.revati.skyabyss.client.weapon.WeaponItemRenderer.setTier(line.arg(0));
                return true;
            }
            case "acctier" -> {
                // acctier common|rare|legend|off : 装飾品のメッシュの階級を固定する (品の階級を使うのは off)
                String t = line.arg(0).toLowerCase(java.util.Locale.ROOT);
                jp.revati.skyabyss.client.lowpoly.LowPoly.accessoryTier = t.equals("off") ? null : t;
                return true;
            }
            case "accequip" -> {
                // accequip <装飾の id> [<装飾の id>] : 自分のクライアントの装飾の枠 (1・2 番) に品を入れる (見た目の確認用。サーバーには送らない)。引数なし = 空にする
                jp.revati.skyabyss.item.accessory.AccessoryData data = mc.player.getData(jp.revati.skyabyss.item.accessory.AccessorySetup.DATA);
                for (int i = 1; i < jp.revati.skyabyss.item.accessory.AccessoryData.SIZE; i++) {
                    data.items.set(i, net.minecraft.world.item.ItemStack.EMPTY);
                }
                for (int i = 0; i < Math.min(2, line.args().length); i++) {
                    net.minecraft.world.item.Item item = net.minecraft.core.registries.BuiltInRegistries.ITEM.get(
                            ResourceLocation.fromNamespaceAndPath("skyabyss", line.arg(i)));
                    data.items.set(1 + i, new net.minecraft.world.item.ItemStack(item));
                }
                return true;
            }
            case "acccharm" -> {
                // acccharm <護符の id> : 自分のクライアントの護符の枠 (0 番) に品を入れる (画面の護符の枠の確認用)。引数なし = 空にする
                jp.revati.skyabyss.item.accessory.AccessoryData data = mc.player.getData(jp.revati.skyabyss.item.accessory.AccessorySetup.DATA);
                data.items.set(0, line.args().length == 0 ? net.minecraft.world.item.ItemStack.EMPTY
                        : new net.minecraft.world.item.ItemStack(net.minecraft.core.registries.BuiltInRegistries.ITEM.get(
                                ResourceLocation.fromNamespaceAndPath("skyabyss", line.arg(0)))));
                return true;
            }
            case "watcher" -> {
                // watcher x y z yaw : 見る者 (クライアントだけの人影) を足元 (x, y, z)・体の向き yaw に置く。消えずに立つ (確かめ用)
                if (first) {
                    jp.revati.skyabyss.client.prologue.WatcherClient.placeForShot(line.doubleArg(0), line.doubleArg(1), line.doubleArg(2),
                            (float) line.doubleArg(3));
                }
                return true;
            }
            case "hud" -> {
                mc.options.hideGui = line.arg(0).equalsIgnoreCase("off");
                return true;
            }
            case "huddemo" -> {
                // huddemo <all|opening|back|boss|midboss|cooldown|lesson|off> : 画面の部品をいっぺんに出す (client/hud/HudDemo)
                jp.revati.skyabyss.client.hud.HudDemo.set(line.arg(0));
                return true;
            }
            case "perspective" -> {
                // perspective first|back|front : 視点 (一人称 / 三人称の背中側 / 三人称の正面)。正面は肩越しの F5 の飛ばしに戻されない
                jp.revati.skyabyss.client.camera.ShoulderCam.keepFront = "front".equalsIgnoreCase(line.arg(0));
                mc.options.setCameraType(switch (line.arg(0).toLowerCase(java.util.Locale.ROOT)) {
                    case "first" -> net.minecraft.client.CameraType.FIRST_PERSON;
                    case "front" -> net.minecraft.client.CameraType.THIRD_PERSON_FRONT;
                    default -> net.minecraft.client.CameraType.THIRD_PERSON_BACK;
                });
                return true;
            }
            case "bodyyaw" -> {
                // bodyyaw <度> : 体の向きを視線から何度ずらすか (斜めから見た絵用。人は視線と体が 50 度までしかずれない)
                float body = mc.player.getYRot() + (float) line.doubleArg(0);
                mc.player.yBodyRot = body;
                mc.player.yBodyRotO = body;
                mc.player.yHeadRot = mc.player.getYRot();
                mc.player.yHeadRotO = mc.player.getYRot();
                return true;
            }
            case "swingpose" -> {
                // swingpose <0..1|off> : 武器を振る途中の姿で止める (一人称・三人称とも)。武器の動きの確認用
                jp.revati.skyabyss.client.weapon.WeaponClient.forcedSwing = line.arg(0).equalsIgnoreCase("off") ? -1f : (float) line.doubleArg(0);
                return true;
            }
            case "swingstep" -> {
                // swingstep <段 0..> : swingpose で止める連撃の段
                jp.revati.skyabyss.client.weapon.SwingClock.forcedStep = (int) line.doubleArg(0);
                return true;
            }
            case "inspectpose" -> {
                // inspectpose <0..1|off> : 武器の点検 (かざして回す) の途中の姿で止める
                jp.revati.skyabyss.client.weapon.SwingClock.forcedInspect = line.arg(0).equalsIgnoreCase("off") ? -1f : (float) line.doubleArg(0);
                return true;
            }
            case "swingclock" -> {
                // swingclock on|off : 武器の振りの長さ (攻撃速度で決まる) の入り切り。off = 昔のバニラの 6 tick (変更前後の比べ用)
                jp.revati.skyabyss.client.weapon.SwingClock.legacy = line.arg(0).equalsIgnoreCase("off");
                return true;
            }
            case "swing" -> {
                // swing : 利き手を一振りする (止めずに動かす)
                mc.player.swing(net.minecraft.world.InteractionHand.MAIN_HAND);
                return true;
            }
            case "attack" -> {
                // attack : 照準の先の生き物を一度殴る (左クリックと同じ経路。gameMode.attack と振り)。連打と溜めの確かめ用
                if (mc.hitResult instanceof net.minecraft.world.phys.EntityHitResult eh && mc.gameMode != null) {
                    mc.gameMode.attack(mc.player, eh.getEntity());
                }
                mc.player.swing(net.minecraft.world.InteractionHand.MAIN_HAND);
                return true;
            }
            case "attackdown" -> {
                // attackdown : 攻撃のキーを押す (左クリックの押し始め。連撃・強攻撃の確かめ用。OS の入力ではない)
                press(mc, mc.options.keyAttack.getName());
                mc.options.keyAttack.setDown(true);
                return true;
            }
            case "attackup" -> {
                // attackup : 攻撃のキーを放す (連撃の武器はここで一撃か強攻撃が出る)
                mc.options.keyAttack.setDown(false);
                return true;
            }
            case "mainhand" -> {
                // mainhand left|right : 利き手の設定 (左利きの鏡写しの確認用)
                mc.options.mainHand().set(line.arg(0).equalsIgnoreCase("left") ? net.minecraft.world.entity.HumanoidArm.LEFT : net.minecraft.world.entity.HumanoidArm.RIGHT);
                mc.options.broadcastOptions();
                return true;
            }
            case "use" -> {
                // use : 右クリックを押し続ける (弓を引く姿の確認用。KeyMapping を押したことにするだけで、OS の入力ではない)
                mc.options.keyUse.setDown(true);
                return true;
            }
            case "stopuse" -> {
                // stopuse : 右クリックを放す (引いていた弓は矢を放つ)
                mc.options.keyUse.setDown(false);
                return true;
            }
            case "fov" -> {
                mc.options.fov().set(line.intArg(0));
                return true;
            }
            case "clouds" -> {
                // clouds on|off : 雲 (上から撮るとき邪魔になる)
                mc.options.cloudStatus().set(line.arg(0).equalsIgnoreCase("off") ? net.minecraft.client.CloudStatus.OFF : net.minecraft.client.CloudStatus.FANCY);
                return true;
            }
            case "render" -> {
                // render <チャンク> : 描く距離 (統合サーバーの見える距離もこれに合わせて変わる)
                mc.options.renderDistance().set(line.intArg(0));
                // 統合サーバーが各プレイヤーに送る範囲 (エンティティの追跡) は、プレイヤーの申告 (ClientInformation) で決まる。設定を変えただけでは
                // 申告が古い (既定の 12) ままで、約 190 ブロックより遠い巨神が消えるので、ここで申告し直す
                mc.options.broadcastOptions();
                return true;
            }
            case "uislow" -> {
                // uislow <n> : 職を選ぶ画面の動きを n 倍ゆっくりにする (動きの途中を撮るため。1 で戻す)
                jp.revati.skyabyss.rpg.client.skill.JobChoiceScreen.slow = Math.max(1, line.intArg(0));
                return true;
            }
            case "guiscale" -> {
                mc.options.guiScale().set(line.intArg(0));
                mc.resizeDisplay();
                return true;
            }
            case "pin" -> {
                // pin <x> <z> : 旅の地図のピンを置く (pin clear で全部外す)
                String[] args = line.args();
                if (args.length > 0 && args[0].equals("clear")) {
                    for (var p : new java.util.ArrayList<>(jp.revati.skyabyss.client.map.MapPrefs.pins())) {
                        jp.revati.skyabyss.client.map.MapPrefs.remove(p);
                    }
                } else {
                    jp.revati.skyabyss.client.map.MapPrefs.add(Integer.parseInt(args[0]), Integer.parseInt(args[1]));
                }
                return true;
            }
            case "chat" -> {
                // chat clear : チャットの欄と右上の通知 (トースト) を消す
                mc.gui.getChat().clearMessages(false);
                mc.getToasts().clear();
                jp.revati.skyabyss.client.notice.NoticeClient.clear();
                return true;
            }
            case "wheel" -> {
                // wheel <GUI 座標 x> <GUI 座標 y> <dy> : 開いている画面にホイールを回したことにする (正の数で上へ)。2026-10-22 の部屋の確認用
                if (mc.screen != null) {
                    mc.screen.mouseScrolled(line.doubleArg(0), line.doubleArg(1), 0, line.doubleArg(2));
                }
                return true;
            }
            case "click" -> {
                // click <GUI 座標 x> <GUI 座標 y> [ボタン] : 開いている画面を押す (押して離す)
                if (mc.screen != null) {
                    int b = line.args().length > 2 ? line.intArg(2) : 0;
                    mc.screen.mouseClicked(line.doubleArg(0), line.doubleArg(1), b);
                    // 押した拍子に画面が閉じることがある (選ぶ画面など)
                    if (mc.screen != null) {
                        mc.screen.mouseReleased(line.doubleArg(0), line.doubleArg(1), b);
                    }
                }
                return true;
            }
            case "drag" -> {
                // drag <x0> <y0> <x1> <y1> [段] : 左のボタンを押して、(x0,y0) から (x1,y1) へ引く (段ごとに動かす。既定 8)。盤や一覧を動かす確認用
                if (mc.screen != null) {
                    double x0 = line.doubleArg(0);
                    double y0 = line.doubleArg(1);
                    double x1 = line.doubleArg(2);
                    double y1 = line.doubleArg(3);
                    int steps = line.args().length > 4 ? line.intArg(4) : 8;
                    mc.screen.mouseClicked(x0, y0, 0);
                    double px = x0;
                    double py = y0;
                    for (int i = 1; i <= steps; i++) {
                        double nx = x0 + (x1 - x0) * i / steps;
                        double ny = y0 + (y1 - y0) * i / steps;
                        mc.screen.mouseDragged(nx, ny, 0, nx - px, ny - py);
                        px = nx;
                        py = ny;
                    }
                    mc.screen.mouseReleased(x1, y1, 0);
                }
                return true;
            }
            case "hover" -> {
                // hover slot <メニューの枠の番号> | hover <GUI 座標 x> <GUI 座標 y> : 画面の中のマウスの位置を決める (ツールチップの確認用。OS のカーソルは動かさない)
                int gx;
                int gy;
                if (line.arg(0).equalsIgnoreCase("slot") && mc.screen instanceof net.minecraft.client.gui.screens.inventory.AbstractContainerScreen<?> cs) {
                    net.minecraft.world.inventory.Slot sl = cs.getMenu().getSlot((int) line.doubleArg(1));
                    gx = cs.getGuiLeft() + sl.x + 8;
                    gy = cs.getGuiTop() + sl.y + 8;
                } else {
                    gx = (int) line.doubleArg(0);
                    gy = (int) line.doubleArg(1);
                }
                try {
                    Field fx = net.minecraft.client.MouseHandler.class.getDeclaredField("xpos");
                    Field fy = net.minecraft.client.MouseHandler.class.getDeclaredField("ypos");
                    fx.setAccessible(true);
                    fy.setAccessible(true);
                    fx.setDouble(mc.mouseHandler, gx * (double) mc.getWindow().getScreenWidth() / mc.getWindow().getGuiScaledWidth());
                    fy.setDouble(mc.mouseHandler, gy * (double) mc.getWindow().getScreenHeight() / mc.getWindow().getGuiScaledHeight());
                } catch (ReflectiveOperationException e) {
                    say("hover failed: " + e);
                }
                return true;
            }
            case "openacc" -> {
                // openacc : 持ち物の画面を開く (装飾の枠は持ち物の画面の中。前の装飾の画面はなくなった)
                mc.setScreen(new net.minecraft.client.gui.screens.inventory.InventoryScreen(mc.player));
                return true;
            }
            case "trail" -> {
                // trail main|side <前へ ブロック> <横のうねり ブロック> | trail off : 床の道しるべを、いまの位置から向いている方へ、うねる道で出す (地面の高さにそう)
                jp.revati.skyabyss.client.guide.GuideClient.debugTrail(mc, line.arg(0), line.args().length > 1 ? line.doubleArg(1) : 40, line.args().length > 2 ? line.doubleArg(2) : 6);
                return true;
            }
            case "open" -> {
                Screen screen = screen(mc, line.arg(0));
                mc.setScreen(screen);
                return true;
            }
            case "shoptab" -> {
                // shoptab buy|sell|back : 開いている店の画面のつまみを替える (撮影用)
                if (mc.screen instanceof jp.revati.skyabyss.client.facility.ShopScreen shop) {
                    switch (line.arg(0)) {
                        case "back" -> shop.showBack();
                        case "sell" -> shop.showSell(true);
                        default -> shop.showSell(false);
                    }
                }
                return true;
            }
            case "shopskin" -> {
                // shopskin <場所> : 開いている店・会話の画面の皮を替える (撮影用。client/ui/PlaceSkin のキー)。
                // あとで開く画面 (PlaceSkin.here() を使う地図・技・選ぶ画面) もこの皮にする。- = 立つ場所に戻す
                jp.revati.skyabyss.client.ui.PlaceSkin.shotOverride = line.arg(0).equals("-") ? null : jp.revati.skyabyss.client.ui.PlaceSkin.of(line.arg(0));
                if (line.arg(0).equals("-")) {
                    return true;
                }
                if (mc.screen instanceof jp.revati.skyabyss.client.facility.ShopScreen shop) {
                    shop.showSkin(line.arg(0));
                }
                if (mc.screen instanceof jp.revati.skyabyss.client.npc.DialogueScreen talk) {
                    talk.showSkin(line.arg(0));
                }
                if (mc.screen instanceof jp.revati.skyabyss.client.quest.QuestLogScreen log) {
                    log.showSkin(line.arg(0));
                }
                if (mc.screen instanceof jp.revati.skyabyss.client.inventory.SkyInventoryScreen inv) {
                    inv.showSkin(line.arg(0));
                }
                if (mc.screen instanceof jp.revati.skyabyss.client.pouch.PouchScreen pouch) {
                    pouch.showSkin(line.arg(0));
                }
                if (mc.screen instanceof jp.revati.skyabyss.client.box.BoxPouchScreen boxes) {
                    boxes.showSkin(line.arg(0));
                }
                return true;
            }
            case "uitab" -> {
                // uitab <番号> : 開いている画面のつまみを開く (撮影用。頼みの帳 = 0 メイン 1 サブ 2 済み 3 日と週)
                if (mc.screen instanceof jp.revati.skyabyss.client.quest.QuestLogScreen log) {
                    log.showTab(Integer.parseInt(line.arg(0)));
                }
                return true;
            }
            case "mapstyle" -> {
                // mapstyle slate|parchment|ink : 旅の地図の見た目 (設定 mapStyle) を替える。開いている地図にもすぐ効く
                jp.revati.skyabyss.Config.MapStyle st = jp.revati.skyabyss.Config.MapStyle.valueOf(line.arg(0).toUpperCase(Locale.ROOT));
                jp.revati.skyabyss.Config.MAP_STYLE.set(st);
                if (mc.screen instanceof jp.revati.skyabyss.client.map.TravelMapScreen map) {
                    map.styleOverride(st);
                }
                return true;
            }
            case "mapscale" -> {
                // mapscale near|far|<半径> : 開いている旅の地図の縮尺 (町のまわり 600 / 世界 2,400 / 半径のブロック 96〜4,800)
                if (mc.screen instanceof jp.revati.skyabyss.client.map.TravelMapScreen map) {
                    String a = line.arg(0);
                    if (a.equals("far") || a.equals("near")) {
                        map.scale(a.equals("far") ? 1 : 0);
                    } else {
                        map.zoomTo(Double.parseDouble(a));
                    }
                }
                return true;
            }
            case "key" -> {
                // key <キーの名前> : そのキーを押したことにする (mod のキーの KeyMapping。OS の入力ではない)。例 key key.skyabyss.record
                press(mc, line.arg(0));
                return true;
            }
            case "close" -> {
                mc.setScreen(null);
                return true;
            }
            case "hitboxaudit" -> {
                // hitboxaudit <ファイル名> : mod の生き物の当たり判定と描く体の大きさを比べて、撮影のフォルダに書く (client/dev/HitboxAudit)
                say("  " + HitboxAudit.write(out.resolve(line.arg(0))));
                return true;
            }
            case "overlap" -> {
                // overlap <名前> : 今の画面の文字と部品の重なりを調べ、撮影のフォルダの overlap.txt に書く (client/dev/OverlapAudit)
                if (first) {
                    OverlapAudit.arm(line.arg(0), out.resolve("overlap.txt"));
                }
                return OverlapAudit.done() || mc.screen == null;
            }
            case "window" -> {
                // window <幅> <高さ> : 窓の大きさを変える (GUI の倍率ごとの重なりの検査)
                GLFW.glfwSetWindowSize(mc.getWindow().getWindow(), line.intArg(0), line.intArg(1));
                return true;
            }
            case "respawn" -> {
                // respawn : 死んだ画面なら起き上がる (前の回で倒れたまま入った人)。生きていれば何もしない
                if (mc.player != null && !mc.player.isAlive()) {
                    mc.player.respawn();
                    mc.setScreen(null);
                }
                return true;
            }
            case "shot" -> {
                if (first) {
                    shotName = line.arg(0).replaceAll("[^A-Za-z0-9_.-]", "_");
                    shotDone = false;
                }
                // 撮るのは描き終えたとき (onRenderFrame)。1 枚描いてから撮る
                return shotDone;
            }
            case "record" -> {
                // record <名前> <tick> [fps] : いまから <tick> 分 (ゲームの論理時刻) の絵を、fps (既定 30) で <名前>/0000.png … に書く。
                // 手順は止めない (録っている間に cmd・wait を進める)。終わるのを待つのは recwait。
                // 論理時刻 = 録り始めてからの tick + 次の tick までの割合 (描画の補間と同じ)。tick を遅くしていれば、その分だけ細かく撮れる
                if (recording) {
                    throw new IllegalStateException("a recording is already running");
                }
                recTotal = line.intArg(1);
                recFps = line.args().length > 2 ? line.intArg(2) : 30;
                recDir = out.resolve(line.arg(0).replaceAll("[^A-Za-z0-9_.-]", "_"));
                try {
                    Files.createDirectories(recDir);
                    try (var old = Files.list(recDir)) {
                        for (Path p : old.filter(p -> p.getFileName().toString().endsWith(".png")).toList()) {
                            Files.delete(p);
                        }
                    }
                } catch (IOException e) {
                    throw new IllegalStateException("cannot prepare " + recDir, e);
                }
                recTicks = 0;
                recNext = 0;
                recFrames = 0;
                recording = true;
                return true;
            }
            case "recwait" -> {
                return !recording;
            }
            case "waitdump" -> {
                if (stepTicks > 20 * 600) {
                    throw new IllegalStateException("the structure dump did not finish");
                }
                return stepTicks > 2 && !StructureDump.busy() && !jp.revati.skyabyss.dev.MapDump.busy();
            }
            case "quit" -> {
                finish("SHOTS OK " + shots + " shots (quit)");
                return false;
            }
            default -> throw new IllegalArgumentException("unknown step " + line.op());
        }
    }

    // ゲーム内の時刻 (総 tick・日・一日の時刻)。時刻を飛ばした (time set) 台本でも、どの日のいつかが分かる
    private static String watchStamp(Minecraft mc) {
        long game = mc.level.getGameTime();
        long dayTime = mc.level.getDayTime();
        return "game=" + game + " (" + (game / 1200) + "m" + String.format("%02d", (game / 20) % 60) + "s) day=" + (dayTime / 24000L) + " tod=" + (dayTime % 24000L);
    }

    private static void watchTick(Minecraft mc) {
        String band = jp.revati.skyabyss.client.quest.ObjectiveStrip.shownNow();
        if (!band.equals(watchBand)) {
            say("[watch] " + watchStamp(mc) + " band " + (band.isEmpty() ? "(none)" : "\"" + band + "\""));
            watchBand = band;
        }
        boolean awake = jp.revati.skyabyss.client.opening.OpeningClient.awakeActive();
        if (awake != watchAwake) {
            say("[watch] " + watchStamp(mc) + " awake-scene " + (awake ? "start" : "end"));
            watchAwake = awake;
        }
        boolean horror = jp.revati.skyabyss.client.opening.OpeningClient.horrorCueActive();
        if (horror != watchHorror) {
            say("[watch] " + watchStamp(mc) + " horror-cue (footsteps / song) " + (horror ? "start" : "end"));
            watchHorror = horror;
        }
        String screen = mc.screen == null ? "" : mc.screen.getClass().getSimpleName();
        if (!screen.equals(watchScreen)) {
            say("[watch] " + watchStamp(mc) + " screen " + (screen.isEmpty() ? "closed" : screen));
            watchScreen = screen;
        }
        int total = jp.revati.skyabyss.client.notice.NoticeLog.total();
        if (total > watchNotices) {
            var entries = jp.revati.skyabyss.client.notice.NoticeLog.entries();
            for (int i = Math.min(total - watchNotices, entries.size()) - 1; i >= 0; i--) {
                var e = entries.get(i);
                seenNotices.add(e.text().getString());
                say("[watch] " + watchStamp(mc) + " notice " + e.kind() + " \"" + e.text().getString().replace('\n', '/') + "\"");
            }
            watchNotices = total;
        }
    }

    // ---------------------------------------------------------------- 重さを測る (perf / perfstart / perfend)
    private static void perfBegin(Minecraft mc) {
        mc.options.enableVsync().set(false);
        mc.options.framerateLimit().set(260);
        perfFrames = 0;
        perfStartNanos = System.nanoTime();
        perfLastFrame = perfStartNanos;
        synchronized (PERF_LOCK) {
            perfTickSum = 0;
            perfTickMax = 0;
            perfTickN = 0;
        }
        perfServer = true;
        perfTileReads = jp.revati.skyabyss.world.continent.ContinentAuthored.TILE_READS.get();
        perfTileNanos = jp.revati.skyabyss.world.continent.ContinentAuthored.TILE_READ_NANOS.get();
        perfOn = true;
        // 本番の形で測るとき (-Dskyabyss.perfcheck) は、この間だけ Flight Recorder で記録する (perf_<名前>.jfr。tools/dev/jfr_top.py で読む)
        perfJfrStart();
    }

    private static void perfJfrStart() {
        if (Boolean.getBoolean("skyabyss.perfcheck") && perfJfr == null) {
            try {
                perfJfr = new jdk.jfr.Recording(jdk.jfr.Configuration.getConfiguration("profile"));
                perfJfr.start();
            } catch (Throwable e) {
                say("  jfr could not start: " + e);
                perfJfr = null;
            }
        }
    }

    private static void perfJfrSave(String name) {
        if (perfJfr != null) {
            try {
                perfJfr.stop();
                perfJfr.dump(out.resolve("perf_" + name + ".jfr"));
            } catch (Throwable e) {
                say("  jfr could not save: " + e);
            }
            perfJfr.close();
            perfJfr = null;
        }
    }

    // サーバーの 1 tick の重さは、tick の頭 (Pre の最初) から尻 (Post の最後) まで自分で測る。
    // バニラの tick の時間 (getTickTimesNanos) は Post の処理 (mod の毎 tick の仕事の多く) を数えないので使わない
    private static long perfTickStart;

    @SubscribeEvent(priority = net.neoforged.bus.api.EventPriority.HIGHEST)
    static void onServerTickPre(net.neoforged.neoforge.event.tick.ServerTickEvent.Pre event) {
        perfTickStart = perfServer ? System.nanoTime() : 0;
    }

    @SubscribeEvent(priority = net.neoforged.bus.api.EventPriority.LOWEST)
    static void onServerTick(net.neoforged.neoforge.event.tick.ServerTickEvent.Post event) {
        if (!perfServer || perfTickStart == 0) {
            return;
        }
        long v = System.nanoTime() - perfTickStart;
        synchronized (PERF_LOCK) {
            perfTickSum += v;
            perfTickMax = Math.max(perfTickMax, v);
            perfTickN++;
        }
    }

    private static void perfEnd(Minecraft mc, String name) {
        double ms = (System.nanoTime() - perfStartNanos) / 1.0e6 / Math.max(1, perfFrames);
        // フレーム時間の 99 パーセンタイルと最悪 (引っかかりの目安)
        int n = (int) Math.min(perfFrames, perfFrameNanos.length);
        long[] f = java.util.Arrays.copyOf(perfFrameNanos, n);
        java.util.Arrays.sort(f);
        double p99 = n == 0 ? 0 : f[Math.min(n - 1, (int) (n * 0.99))] / 1.0e6;
        double worst = n == 0 ? 0 : f[n - 1] / 1.0e6;
        // サーバーの 1 tick の重さ (この間の全 tick。onServerTick が足す)
        String mspt = "";
        perfServer = false;
        synchronized (PERF_LOCK) {
            if (perfTickN > 0) {
                mspt = String.format(" | mspt avg %.2f max %.2f over %d ticks", perfTickSum / (double) perfTickN / 1.0e6, perfTickMax / 1.0e6, perfTickN);
            }
        }
        long reads = jp.revati.skyabyss.world.continent.ContinentAuthored.TILE_READS.get() - perfTileReads;
        double readMs = (jp.revati.skyabyss.world.continent.ContinentAuthored.TILE_READ_NANOS.get() - perfTileNanos) / 1.0e6;
        say(String.format("  PERF %s: %.2f ms/frame (%.0f fps) p99 %.2f worst %.2f over %d frames%s | tiles %d (%.0f ms) | entities %d",
                name, ms, 1000.0 / ms, p99, worst, perfFrames, mspt, reads, readMs, mc.level != null ? mc.level.getEntityCount() : 0));
        perfOn = false;
        perfJfrSave(name);
    }

    // ---------------------------------------------------------------- 撮る (描き終えたあと、画面へ出す前)
    @SubscribeEvent
    static void onRenderFrame(RenderFrameEvent.Post event) {
        if (perfOn) {
            long now = System.nanoTime();
            perfFrameNanos[(int) (perfFrames % perfFrameNanos.length)] = now - perfLastFrame;
            perfLastFrame = now;
            perfFrames++;
        }
        if (recording && active()) {
            recordFrame(Minecraft.getInstance());
        }
        if (!active() || shotName == null || shotDone || stepTicks < 2) {
            return;
        }
        Minecraft mc = Minecraft.getInstance();
        Path file = out.resolve(shotName + ".png");
        try (NativeImage image = Screenshot.takeScreenshot(mc.getMainRenderTarget())) {
            image.writeToFile(file);
            shots++;
            say("  saved " + file.getFileName() + " (" + image.getWidth() + "x" + image.getHeight() + ")");
        } catch (IOException e) {
            failures++;
            say("  could not save " + file + ": " + e);
        }
        shotDone = true;
    }

    // 録画の一枚。描き終えた絵を、目標の論理時刻 (recNext) を過ぎたときに一枚だけ書く
    private static void recordFrame(Minecraft mc) {
        double now = recTicks + mc.getTimer().getGameTimeDeltaPartialTick(false);
        if (now < recNext) {
            return;
        }
        Path file = recDir.resolve(String.format(Locale.ROOT, "%04d.png", recFrames));
        try (NativeImage image = Screenshot.takeScreenshot(mc.getMainRenderTarget())) {
            image.writeToFile(file);
            recFrames++;
        } catch (IOException e) {
            failures++;
            say("  could not save " + file + ": " + e);
        }
        recNext += 20.0 / recFps;
    }

    // ---------------------------------------------------------------- 部品
    private interface ServerAction {
        void run(MinecraftServer server, ServerPlayer player) throws Exception;
    }

    // 統合サーバーで動かす。終わったら完了になる
    private static CompletableFuture<Void> onServer(Minecraft mc, ServerAction action, String what) {
        MinecraftServer server = mc.getSingleplayerServer();
        if (server == null) {
            throw new IllegalStateException("no integrated server");
        }
        java.util.UUID id = mc.player.getUUID();
        CompletableFuture<Void> f = new CompletableFuture<>();
        server.execute(() -> {
            try {
                ServerPlayer player = server.getPlayerList().getPlayer(id);
                if (player == null) {
                    throw new IllegalStateException("the player is not on the server yet");
                }
                action.run(server, player);
            } catch (Exception e) {
                failures++;
                say("  " + what + " failed: " + e.getMessage());
            }
            f.complete(null);
        });
        return f;
    }

    // コマンドの出元: プレイヤーの位置と向き、権限 4。返事はチャットではなく shots.log へ (撮る絵に字が入らないように)
    private static CommandSourceStack source(MinecraftServer server, ServerPlayer player) {
        CommandSource sink = new CommandSource() {
            @Override
            public void sendSystemMessage(Component message) {
                say("  > " + message.getString());
            }

            @Override
            public boolean acceptsSuccess() {
                return true;
            }

            @Override
            public boolean acceptsFailure() {
                return true;
            }

            @Override
            public boolean shouldInformAdmins() {
                return false;
            }
        };
        return new CommandSourceStack(sink, player.position(), new Vec2(player.getXRot(), player.getYRot()), player.serverLevel(), 4,
                player.getName().getString(), player.getDisplayName(), server, player);
    }

    // 開ける画面の名前。足りなければ、画面のクラスの完全な名前 (引数なしで作れるもの) でもよい
    // 祠の画面・試練の板の見本 (岩鯨。札は図鑑の試練から 3 枚、一枚は深淵の印つき。誓いは登録の全部)
    private static jp.revati.skyabyss.trial.TrialBoardNet.Open trialDemo(boolean shrine) {
        String titan = jp.revati.skyabyss.progress.Titans.STONE_WHALE;
        java.util.List<jp.revati.skyabyss.trial.TrialBoardNet.Card> cards = new java.util.ArrayList<>();
        java.util.List<jp.revati.skyabyss.trial.TrialBoardNet.Row> rows = new java.util.ArrayList<>();
        int i = 0;
        for (jp.revati.skyabyss.trial.Trial.Def d : jp.revati.skyabyss.trial.TrialCatalog.of(titan)) {
            java.util.List<jp.revati.skyabyss.trial.TrialBoardNet.Chip> chips = i == 2
                    ? java.util.List.of(new jp.revati.skyabyss.trial.TrialBoardNet.Chip("abyss", "", false, jp.revati.skyabyss.trial.Trial.Rarity.ABYSS.ordinal()))
                    : java.util.List.of();
            cards.add(new jp.revati.skyabyss.trial.TrialBoardNet.Card(d.id(), Math.min(i, 3), false, chips, i == 0, i % 4));
            rows.add(new jp.revati.skyabyss.trial.TrialBoardNet.Row(d.id(), true, i, i, i, 3));
            i++;
        }
        java.util.List<jp.revati.skyabyss.trial.TrialBoardNet.VowLine> vows = new java.util.ArrayList<>();
        for (jp.revati.skyabyss.titan.vow.Vow v : jp.revati.skyabyss.titan.vow.Vows.all()) {
            vows.add(new jp.revati.skyabyss.trial.TrialBoardNet.VowLine(v.id(), v.points(), vows.size() % 2 == 0));
        }
        return new jp.revati.skyabyss.trial.TrialBoardNet.Open(titan, 2, cards, 7, 4, 1_234_000L, rows, java.util.List.of(), true, false, shrine, "", vows, 12);
    }

    private static Screen screen(Minecraft mc, String name) {
        // creative_<つまみの名前>: クリエイティブの欄をその Mod のつまみで開く (main / weapons / gear / eggs / blocks)
        if (name.toLowerCase(Locale.ROOT).startsWith("creative_")) {
            String tab = name.substring("creative_".length());
            var key = net.minecraft.resources.ResourceKey.create(net.minecraft.core.registries.Registries.CREATIVE_MODE_TAB,
                    net.minecraft.resources.ResourceLocation.fromNamespaceAndPath(jp.revati.skyabyss.SkyAbyss.MODID, tab));
            var t = net.minecraft.core.registries.BuiltInRegistries.CREATIVE_MODE_TAB.get(key);
            try {
                var f = net.minecraft.client.gui.screens.inventory.CreativeModeInventoryScreen.class.getDeclaredField("selectedTab");
                f.setAccessible(true);
                f.set(null, t);
            } catch (ReflectiveOperationException e) {
                jp.revati.skyabyss.SkyAbyss.LOGGER.warn("could not select the creative tab {}", tab, e);
            }
            return new net.minecraft.client.gui.screens.inventory.CreativeModeInventoryScreen(mc.player, mc.player.connection.enabledFeatures(), true);
        }
        // hunt:<型> : 狩人の手帳を、その敵を選んだ状態で開く
        if (name.startsWith("hunt:")) {
            return new jp.revati.skyabyss.endgame.client.HunterNotesScreen().select(name.substring("hunt:".length()));
        }
        // skills_node:<節の id> : 技の木 v2 で、その節を選んだ状態で開く
        // skills_hover:<節の id> : その節にマウスを乗せた見た目で開く (浮きと影。ツールチップは出ない)
        if (name.startsWith("skills_hover:")) {
            String id = name.substring("skills_hover:".length());
            return new jp.revati.skyabyss.rpg.client.skill.SkillScreen().demoHover(id);
        }
        if (name.startsWith("skills_node:")) {
            String id = name.substring("skills_node:".length());
            return new jp.revati.skyabyss.rpg.client.skill.SkillScreen().selectNode(id);
        }
        Supplier<Screen> s = switch (name.toLowerCase(Locale.ROOT)) {
            case "inventory" -> () -> new InventoryScreen(mc.player);
            // バニラの進捗の画面 (ポーズ画面の「進捗・実績」・L キーと同じ。控え帳の「記し」へ差し替わるか)
            case "advancements" -> () -> new net.minecraft.client.gui.screens.advancements.AdvancementsScreen(mc.player.connection.getAdvancements());
            case "pause" -> () -> new PauseScreen(true);
            case "options" -> () -> new net.minecraft.client.gui.screens.options.OptionsScreen(null, mc.options);
            case "video_options" -> () -> new net.minecraft.client.gui.screens.options.VideoSettingsScreen(null, mc, mc.options);
            case "travel_map_demo" -> () -> jp.revati.skyabyss.client.map.TravelMapScreen.demo(false);
            case "travel_map" -> () -> { jp.revati.skyabyss.client.map.MapClient.open(); return mc.screen; };
            case "travel_map_voyage_demo" -> () -> jp.revati.skyabyss.client.map.TravelMapScreen.demo(true);
            case "lore", "lorebook" -> jp.revati.skyabyss.lore.client.LoreBookScreen::new;
            case "quests", "questlog" -> jp.revati.skyabyss.client.quest.QuestLogScreen::new;
            case "growth" -> jp.revati.skyabyss.rpg.client.GrowthScreen::new;
            case "journey" -> jp.revati.skyabyss.endgame.client.JourneyScreen::new;
            case "hunt" -> jp.revati.skyabyss.endgame.client.HunterNotesScreen::new;
            case "hunt_demo" -> jp.revati.skyabyss.endgame.client.HunterNotesScreen::demo;
            // K の転生の頁の二頁目 (残るもの・戻るもの・魂盤の力)
            case "soul_terms" -> () -> new jp.revati.skyabyss.client.rebirth.SoulScreen().termsPage();
            case "profile" -> () -> new jp.revati.skyabyss.endgame.client.ProfileScreen().page(0);
            case "profile_titles" -> () -> new jp.revati.skyabyss.endgame.client.ProfileScreen().page(1);
            case "profile_looks" -> () -> new jp.revati.skyabyss.endgame.client.ProfileScreen().page(2);
            // K の転生の頁 (魂盤)。Lv 50 にしておくと恩恵の札と釦が出る
            case "soul" -> jp.revati.skyabyss.client.rebirth.SoulScreen::new;
            case "chat" -> () -> new net.minecraft.client.gui.screens.ChatScreen("");
            case "skills" -> jp.revati.skyabyss.rpg.client.skill.SkillScreen::new;
            case "tower_desk" -> jp.revati.skyabyss.tower.client.TowerDeskScreen::sample;
            case "tower_desk_join" -> jp.revati.skyabyss.tower.client.TowerDeskScreen::sampleJoin;
            case "tower_desk_many" -> jp.revati.skyabyss.tower.client.TowerDeskScreen::sampleMany;
            // 言伝ての板を、今の人の行で (状態は見本のためにばらす)
            // 厩舎の画面を見本の中身で (ふだんはサーバーが送る)
            case "mount_demo" -> () -> new jp.revati.skyabyss.client.mount.MountShopScreen(new jp.revati.skyabyss.mount.MountNetwork.View(5000, 3, 0b1011, 1, 2, 1, 0, true, 2, 12_000, ""));
            case "board_demo" -> () -> {
                net.minecraft.server.level.ServerPlayer sp = mc.getSingleplayerServer().getPlayerList().getPlayer(mc.player.getUUID());
                java.util.List<jp.revati.skyabyss.quest.free.Board.Line> lines = new java.util.ArrayList<>();
                int i = 0;
                for (jp.revati.skyabyss.quest.free.Board.Line l : jp.revati.skyabyss.quest.free.Board.lines(sp)) {
                    lines.add(new jp.revati.skyabyss.quest.free.Board.Line(l.quest(), (byte) new int[] {0, 0, 1, 2, 4, 0, 5, 3}[i % 8], i == 1 ? 2 : 0));
                    i++;
                }
                return new jp.revati.skyabyss.client.quest.BoardScreen(new jp.revati.skyabyss.quest.free.BoardNetwork.Open(false, 1, 3, 36_000, lines));
            };
            // 巡り路の野営地を見本の景品で (ふだんはサーバーが送る)
            case "circuit_camp_demo" -> () -> {
                jp.revati.skyabyss.endgame.CircuitCamps.Camp c = jp.revati.skyabyss.endgame.CircuitCamps.byRegion(3);
                java.util.List<net.minecraft.world.item.ItemStack> pool = new java.util.ArrayList<>();
                for (net.minecraft.world.item.Item i : jp.revati.skyabyss.endgame.CircuitCamps.pool(c, 0)) {
                    pool.add(new net.minecraft.world.item.ItemStack(i));
                }
                return new jp.revati.skyabyss.client.endgame.CircuitCampScreen(new jp.revati.skyabyss.endgame.CircuitCamps.View(c.id(), pool, 93_000, 2, false));
            };
            // 巡りの報いの幕を見本の品で (reward_demo = 出している途中、reward_done = 全部出したあと)
            case "reward_demo", "reward_done" -> () -> {
                jp.revati.skyabyss.endgame.CircuitCamps.Camp c = jp.revati.skyabyss.endgame.CircuitCamps.byRegion(3);
                java.util.List<net.minecraft.world.item.ItemStack> items = new java.util.ArrayList<>();
                for (net.minecraft.world.item.Item i : jp.revati.skyabyss.endgame.CircuitCamps.pool(c, 0)) {
                    items.add(new net.minecraft.world.item.ItemStack(i));
                }
                jp.revati.skyabyss.client.endgame.CircuitRewardScreen rs = new jp.revati.skyabyss.client.endgame.CircuitRewardScreen(
                        new jp.revati.skyabyss.endgame.CircuitCamps.Reward(c.id(), 12, 340, items));
                return name.equals("reward_done") ? rs.revealed() : rs;
            };
            // 取引所を見本の中身で (trade_demo_<つまみ 0..4>。ふだんはサーバーが送る)
            case "trade_demo_0", "trade_demo_1", "trade_demo_2", "trade_demo_3", "trade_demo_4" -> () -> {
                net.minecraft.world.item.ItemStack coin = new net.minecraft.world.item.ItemStack(jp.revati.skyabyss.facility.FacilitySetup.BELL_COIN.get(), 1200);
                java.util.function.IntFunction<java.util.List<net.minecraft.world.item.ItemStack>> give = k -> java.util.List.of(
                        new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.IRON_INGOT, 8 + k),
                        new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.AMETHYST_SHARD, 3));
                java.util.List<jp.revati.skyabyss.facility.trade.TradeNetwork.Row> market = new java.util.ArrayList<>();
                String[] who = {"Minato", "Nagi", "Isana", "Sora", "Kai", "Umi", "Hana"};
                for (int k = 0; k < who.length; k++) {
                    market.add(new jp.revati.skyabyss.facility.trade.TradeNetwork.Row(k + 1, who[k], give.apply(k), java.util.List.of(coin.copyWithCount(300 + 150 * k)),
                            3_600_000L * (5 + 13 * k), k % 3, k == 2, k % 4 != 3));
                }
                java.util.List<jp.revati.skyabyss.facility.trade.TradeNetwork.AppRow> apps = java.util.List.of(
                        new jp.revati.skyabyss.facility.trade.TradeNetwork.AppRow(new java.util.UUID(1, 7), "Minato", true, java.util.List.of(coin.copyWithCount(500)), true),
                        new jp.revati.skyabyss.facility.trade.TradeNetwork.AppRow(new java.util.UUID(3, 9), "Nagi", false, java.util.List.of(coin.copyWithCount(420)), true),
                        new jp.revati.skyabyss.facility.trade.TradeNetwork.AppRow(new java.util.UUID(5, 2), "Isana", true, java.util.List.of(coin.copyWithCount(900)), false));
                java.util.List<jp.revati.skyabyss.facility.trade.TradeNetwork.MineRow> mine = java.util.List.of(
                        new jp.revati.skyabyss.facility.trade.TradeNetwork.MineRow(market.get(0), apps),
                        new jp.revati.skyabyss.facility.trade.TradeNetwork.MineRow(market.get(1), java.util.List.of()));
                int t = name.charAt(name.length() - 1) - '0';
                return new jp.revati.skyabyss.client.facility.TradeScreen(new jp.revati.skyabyss.facility.trade.TradeNetwork.View(5000, true, market, mine,
                        market.subList(2, 5), java.util.List.of(coin.copyWithCount(250), new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.IRON_INGOT, 12)), 5, t));
            };
            // ギルドの画面を見本の中身で (guild_demo_<つまみ 0..3> = 入っている、guild_demo_list = 入っていない)
            case "guild_demo_0", "guild_demo_1", "guild_demo_2", "guild_demo_3", "guild_demo_list" -> () -> {
                boolean in = !name.endsWith("list");
                java.util.List<jp.revati.skyabyss.facility.FacilityNetwork.GuildRow> guilds = new java.util.ArrayList<>();
                String[] gn = {"鯨見の灯", "汐守の網", "風待の羽", "灰炉の鎚", "空見の会"};
                for (int k = 0; k < gn.length; k++) {
                    guilds.add(new jp.revati.skyabyss.facility.FacilityNetwork.GuildRow("g" + k, gn[k], "T" + k, k * 3 % 16, 0, 3 + k * 4, k % 2 == 0, k == 1, "Minato", ""));
                }
                java.util.List<jp.revati.skyabyss.facility.FacilityNetwork.MemberRow> members = new java.util.ArrayList<>();
                members.add(new jp.revati.skyabyss.facility.FacilityNetwork.MemberRow(mc.player.getUUID(), mc.player.getName().getString(), true, true, 2));
                String[] mn = {"Minato", "Nagi", "Isana", "Sora", "Kai"};
                for (int k = 0; k < mn.length; k++) {
                    members.add(new jp.revati.skyabyss.facility.FacilityNetwork.MemberRow(new java.util.UUID(k + 1, 3), mn[k], false, k % 2 == 0, k == 0 ? 1 : 0));
                }
                java.util.List<jp.revati.skyabyss.facility.FacilityNetwork.MemberRow> apps = java.util.List.of(
                        new jp.revati.skyabyss.facility.FacilityNetwork.MemberRow(new java.util.UUID(9, 9), "Umi", false, true, 0));
                jp.revati.skyabyss.facility.FacilityNetwork.ReqView req = new jp.revati.skyabyss.facility.FacilityNetwork.ReqView("bones",
                        new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.IRON_INGOT), 200, 120, false, false, 34,
                        java.util.List.of("Minato", "Dev", "Nagi"), java.util.List.of(50, 34, 20));
                int t = in ? name.charAt(name.length() - 1) - '0' : 0;
                return new jp.revati.skyabyss.client.facility.GuildScreen(new jp.revati.skyabyss.facility.FacilityNetwork.GuildView(in ? "g0" : "", in, true, guilds,
                        in ? members : java.util.List.of(), in ? apps : java.util.List.of(), 20, in ? 2 : 0, 1, req, "", "", java.util.List.of(), java.util.List.of(3, 1, 0), 0, t));
            };
            // 封切り師の画面を見本の箱で (box_demo_list / spin / card / summary)
            case "box_demo_list", "box_demo_spin", "box_demo_card", "box_demo_summary" -> () -> jp.revati.skyabyss.client.box.BoxScreen.demo(name.substring("box_demo_".length()));
            // 演出の見本: 作り直しの読み込み (regen_demo_<割合>)・空の鍵の場 (skykey_demo)・報いの祭壇 (reveal_demo。札 3 枚と添えの品)
            case "regen_demo_0", "regen_demo_42", "regen_demo_100" -> () -> {
                int pct = Integer.parseInt(name.substring("regen_demo_".length()));
                jp.revati.skyabyss.client.upgrade.RegenLoadingScreen.receive(new jp.revati.skyabyss.upgrade.RegenLoading.State(true, false, 3, pct));
                return mc.screen;
            };
            case "skykey_demo" -> () -> {
                jp.revati.skyabyss.client.story.SkyKeyScene.open(new jp.revati.skyabyss.story.SkyKeyScenePayload(3, true));
                return mc.screen;
            };
            case "reveal_demo" -> () -> {
                java.util.List<jp.revati.skyabyss.rpg.aspect.AspectNet.Got> got = java.util.List.of(
                        new jp.revati.skyabyss.rpg.aspect.AspectNet.Got("warrior_m_stone_whale1", 0, 1),
                        new jp.revati.skyabyss.rpg.aspect.AspectNet.Got("warrior_e_stone_whale2", 1, 2),
                        new jp.revati.skyabyss.rpg.aspect.AspectNet.Got("warrior_r_tide_shell1", 0, 1));
                jp.revati.skyabyss.client.aspect.AspectRevealScreen.open(new jp.revati.skyabyss.rpg.aspect.AspectNet.Reveal("stone_whale", got,
                        java.util.List.of(new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.IRON_INGOT, 12),
                                new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.AMETHYST_SHARD, 3))));
                return null;
            };
            // パーティー募集を見本の一覧で (6 件: 自分の募集・満員を含む。4 件より多いのでめくりが出る)
            case "party_finder_demo" -> () -> {
                java.util.List<jp.revati.skyabyss.party.PartyFinder.Row> rows = java.util.List.of(
                        new jp.revati.skyabyss.party.PartyFinder.Row(mc.player.getName().getString(), "route", 2, 48, true),
                        new jp.revati.skyabyss.party.PartyFinder.Row("Minato", "dungeon", 3, 51, false),
                        new jp.revati.skyabyss.party.PartyFinder.Row("Nagi", "story", 4, 22, false),
                        new jp.revati.skyabyss.party.PartyFinder.Row("Isana", "tower", 1, 60, false),
                        new jp.revati.skyabyss.party.PartyFinder.Row("Sora", "fishing", 2, 30, false),
                        new jp.revati.skyabyss.party.PartyFinder.Row("Kai", "lootrun", 3, 44, false));
                return jp.revati.skyabyss.party.client.PartyFinderScreen.demo(new jp.revati.skyabyss.party.PartyNetwork.Finder(rows, "route", true, true));
            };
            case "skills_build" -> () -> new jp.revati.skyabyss.rpg.client.skill.SkillScreen().buildPage();
            case "job_choice" -> jp.revati.skyabyss.rpg.client.skill.JobChoiceScreen::new;
            case "job_choice_shaman" -> () -> new jp.revati.skyabyss.rpg.client.skill.JobChoiceScreen().pick(jp.revati.skyabyss.rpg.skill.Job.SHAMAN);
            case "job_choice_archer" -> () -> new jp.revati.skyabyss.rpg.client.skill.JobChoiceScreen().pick(jp.revati.skyabyss.rpg.skill.Job.ARCHER);
            case "job_choice_warrior" -> () -> new jp.revati.skyabyss.rpg.client.skill.JobChoiceScreen().pick(jp.revati.skyabyss.rpg.skill.Job.WARRIOR);
            case "job_choice_hover" -> () -> new jp.revati.skyabyss.rpg.client.skill.JobChoiceScreen().pick(jp.revati.skyabyss.rpg.skill.Job.ARCHER).demoHover(1);
            case "job_room_archer" -> () -> new jp.revati.skyabyss.rpg.client.skill.JobChoiceScreen(true).pick(jp.revati.skyabyss.rpg.skill.Job.ARCHER);
            case "job_room_mage" -> () -> new jp.revati.skyabyss.rpg.client.skill.JobChoiceScreen(true).pick(jp.revati.skyabyss.rpg.skill.Job.MAGE);
            case "job_choice_decide" -> () -> new jp.revati.skyabyss.rpg.client.skill.JobChoiceScreen().pick(jp.revati.skyabyss.rpg.skill.Job.ARCHER).demoDecide();
            case "skills_tryon" -> () -> new jp.revati.skyabyss.rpg.client.skill.SkillScreen().select(jp.revati.skyabyss.rpg.skill.Skill.WHALE_SWEEP)
                    .tryOn(jp.revati.skyabyss.rpg.skill.Skill.ROCK_CALL, jp.revati.skyabyss.rpg.skill.Skill.WHALE_SWEEP);
            case "skills_cleave" -> () -> new jp.revati.skyabyss.rpg.client.skill.SkillScreen().select(jp.revati.skyabyss.rpg.skill.Skill.TITAN_CLEAVE);
            // 淵・前世の技・変異と紋のページ (docs/design/31)
            case "skills_deep" -> () -> new jp.revati.skyabyss.rpg.client.skill.SkillScreen().showTree(jp.revati.skyabyss.rpg.skill.SkillTree.DEEP)
                    .select(jp.revati.skyabyss.rpg.skill.Skill.DEEP_MIRROR);
            case "skills_past" -> () -> new jp.revati.skyabyss.rpg.client.skill.SkillScreen().showTree(jp.revati.skyabyss.rpg.skill.SkillTree.PAST)
                    .select(jp.revati.skyabyss.rpg.skill.Skill.ECHO_STRIKE);
            case "skills_ext" -> () -> new jp.revati.skyabyss.rpg.client.skill.SkillScreen().extPage(0, jp.revati.skyabyss.rpg.skill.Skill.TITAN_CLEAVE);
            case "skills_rockcall" -> () -> new jp.revati.skyabyss.rpg.client.skill.SkillScreen().select(jp.revati.skyabyss.rpg.skill.Skill.ROCK_CALL);
            case "party" -> jp.revati.skyabyss.party.client.PartyScreen::new;
            // パーティー募集の画面 (開いてから 2 秒ほどで一覧が届く)
            case "party_finder" -> () -> new jp.revati.skyabyss.party.client.PartyFinderScreen(null);
            // 見本の中身で開く (切り絵の 3 周目の確かめ。ふだんはサーバーが送る)
            case "party_demo_6" -> () -> {
                // 6 人そろったパーティー (上限。札が細くなり、招待の一覧は出ない)
                String self = mc.player.getUUID().toString();
                jp.revati.skyabyss.party.client.PartyClient.receive(new jp.revati.skyabyss.party.PartyNetwork.Sync(2, 30, 2, "?unseen", 50, java.util.List.of(
                        new jp.revati.skyabyss.party.PartyNetwork.Member(self, mc.player.getName().getString(), 50, 180, 225, true, true, true),
                        new jp.revati.skyabyss.party.PartyNetwork.Member(new java.util.UUID(1, 7).toString(), "Minato", 48, 200, 240, true, true, false),
                        new jp.revati.skyabyss.party.PartyNetwork.Member(new java.util.UUID(3, 9).toString(), "Nagi", 47, 90, 180, true, false, false),
                        new jp.revati.skyabyss.party.PartyNetwork.Member(new java.util.UUID(5, 2).toString(), "Isana", 45, 0, 200, false, false, false),
                        new jp.revati.skyabyss.party.PartyNetwork.Member(new java.util.UUID(7, 4).toString(), "Sora", 44, 210, 2400, true, true, false),
                        new jp.revati.skyabyss.party.PartyNetwork.Member(new java.util.UUID(9, 6).toString(), "カイ", 41, 150, 190, true, true, false)), ""));
                return new jp.revati.skyabyss.party.client.PartyScreen();
            };
            case "party_demo" -> () -> {
                String self = mc.player.getUUID().toString();
                jp.revati.skyabyss.party.client.PartyClient.receive(new jp.revati.skyabyss.party.PartyNetwork.Sync(2, 30, 2, "?unseen", 70, java.util.List.of(
                        new jp.revati.skyabyss.party.PartyNetwork.Member(self, mc.player.getName().getString(), 50, 180, 225, true, true, true),
                        new jp.revati.skyabyss.party.PartyNetwork.Member(new java.util.UUID(1, 7).toString(), "Minato", 48, 200, 240, true, true, false),
                        new jp.revati.skyabyss.party.PartyNetwork.Member(new java.util.UUID(3, 9).toString(), "Nagi", 47, 90, 180, true, false, false),
                        new jp.revati.skyabyss.party.PartyNetwork.Member(new java.util.UUID(5, 2).toString(), "Isana", 45, 0, 200, false, false, false)), "Sora"));
                return new jp.revati.skyabyss.party.client.PartyScreen();
            };
            case "records_demo" -> () -> {
                java.util.List<jp.revati.skyabyss.facility.KeepRecords.TitanPage> pages = new java.util.ArrayList<>();
                for (String t : new String[] {jp.revati.skyabyss.progress.Titans.STONE_WHALE, jp.revati.skyabyss.progress.Titans.TIDE_SHELL,
                        jp.revati.skyabyss.progress.Titans.THUNDER_WING, jp.revati.skyabyss.progress.Titans.EMBER}) {
                    java.util.List<jp.revati.skyabyss.facility.KeepRecords.Row> rows = new java.util.ArrayList<>();
                    int i = 0;
                    for (jp.revati.skyabyss.trial.Trial.Def d : jp.revati.skyabyss.trial.TrialCatalog.of(t)) {
                        rows.add(new jp.revati.skyabyss.facility.KeepRecords.Row(d.id(), i % 3 != 2, i, i % 2, i % 4, 3));
                        i++;
                    }
                    pages.add(new jp.revati.skyabyss.facility.KeepRecords.TitanPage(t, pages.size() < 2, pages.isEmpty(), 4, 21_000L, rows));
                }
                return new jp.revati.skyabyss.client.facility.RecordsScreen(new jp.revati.skyabyss.facility.KeepRecords.View(pages, 2, 9));
            };
            case "records_hub_demo" -> () -> new jp.revati.skyabyss.client.record.RecordsHubScreen(0, false, java.util.List.of(net.minecraft.network.chat.Component.literal("1. Dev  12:34"), net.minecraft.network.chat.Component.literal("2. Alex  15:02"), net.minecraft.network.chat.Component.literal("3. Steve  18:40")));
            case "town_guide_demo" -> () -> {
                java.util.List<jp.revati.skyabyss.facility.TownGuideNetwork.Entry> es = new java.util.ArrayList<>();
                int i = 0;
                for (jp.revati.skyabyss.facility.TownGuide.Place p : jp.revati.skyabyss.facility.TownGuide.PLACES) {
                    es.add(new jp.revati.skyabyss.facility.TownGuideNetwork.Entry(p.id(), p.group().ordinal(), mc.player.blockPosition().offset(10 + i * 7, 0, i * 3)));
                    i++;
                }
                return new jp.revati.skyabyss.client.facility.TownGuideScreen(new jp.revati.skyabyss.facility.TownGuideNetwork.Menu(es));
            };
            case "route_boon_demo" -> () -> new jp.revati.skyabyss.client.trial.RouteBoonScreen(new jp.revati.skyabyss.trial.RouteBoons.Offer(true, 0, 1, 30));
            // 祠の画面・背の試練の板を見本の中身で (ふだんはサーバーが大陸の世界で送る。重なり検査のため)
            case "shrine_demo" -> () -> new jp.revati.skyabyss.client.trial.TrialBoardScreen(trialDemo(true));
            case "shrine_demo_codex", "shrine_demo_vow", "shrine_demo_rewards", "shrine_demo_how" -> () -> new jp.revati.skyabyss.client.trial.TrialBoardScreen(trialDemo(true))
                    .page(java.util.List.of("codex", "vow", "rewards", "how").indexOf(name.substring("shrine_demo_".length())) + 1);
            case "trial_board_demo" -> () -> new jp.revati.skyabyss.client.trial.TrialBoardScreen(trialDemo(false));
            case "shrine_demo_hover" -> () -> new jp.revati.skyabyss.client.trial.TrialBoardScreen(trialDemo(true)).demoHover(1);
            case "shrine_demo_armed" -> () -> new jp.revati.skyabyss.client.trial.TrialBoardScreen(trialDemo(true)).demoArmed();
            case "deep_choice" -> () -> new jp.revati.skyabyss.client.dungeon.DeepChoiceScreen(new jp.revati.skyabyss.dungeon.DeepChoice.Open("deep_fort",
                    jp.revati.skyabyss.dungeon.DungeonMood.values()[0].nameKey(), jp.revati.skyabyss.dungeon.DungeonMood.values()[0].descKey()));
            // 転生の画面 (魂盤・ビルドを組み直す)。開くまえに cmd skyabyss dev rebirth <n> で転生の数を入れておく
            case "rebirth" -> () -> new jp.revati.skyabyss.client.rebirth.RebirthScreen(null);
            case "wheel" -> () -> jp.revati.skyabyss.client.wheel.WheelScreen.forShots(2);
            case "notices", "noticelog" -> jp.revati.skyabyss.client.notice.NoticeLogScreen::new;
            // 旅袋の輪 (札 2 / 5 / 9 枚。窓の大きさで半径と札の大きさが変わるかを見る)
            case "pouchwheel_2" -> () -> jp.revati.skyabyss.client.pouch.PouchWheelScreen.demo(2);
            case "pouchwheel_5" -> () -> jp.revati.skyabyss.client.pouch.PouchWheelScreen.demo(5);
            case "pouchwheel_9" -> () -> jp.revati.skyabyss.client.pouch.PouchWheelScreen.demo(9);
            default -> null;
        };
        if (s != null) {
            return s.get();
        }
        try {
            return (Screen) Class.forName(name).getDeclaredConstructor().newInstance();
        } catch (ReflectiveOperationException | ClassCastException e) {
            throw new IllegalArgumentException("unknown screen '" + name + "' (use an alias or a screen class with a no-arg constructor; "
                    + "screens that need server data open with 'key <key name>' or 'cmd ...')");
        }
    }

    private static void press(Minecraft mc, String name) {
        for (KeyMapping k : mc.options.keyMappings) {
            if (k.getName().equals(name)) {
                try {
                    Field f = KeyMapping.class.getDeclaredField("clickCount");
                    f.setAccessible(true);
                    f.setInt(k, f.getInt(k) + 1);
                } catch (ReflectiveOperationException e) {
                    KeyMapping.click(k.getKey());
                }
                return;
            }
        }
        throw new IllegalArgumentException("no key mapping named " + name);
    }

    private static void fail(String why) {
        failures++;
        finish("SHOTS FAILED: " + why);
    }

    // 終わる: 結果を書いて、ゲームを閉じる (ワールドは閉じるときに保存される)。閉じきらなければ 90 秒後に強制終了
    private static void finish(String result) {
        if (finished) {
            return;
        }
        finished = true;
        if (failures > 0 && result.startsWith("SHOTS OK")) {
            result = "SHOTS FAILED: " + failures + " step(s) failed, " + shots + " shots";
        }
        say(result);
        if (log != null) {
            log.close();
        }
        Thread guard = new Thread(() -> {
            try {
                Thread.sleep(90_000);
            } catch (InterruptedException ignored) {
            }
            Runtime.getRuntime().halt(0);
        }, "skyabyss-shots-exit");
        guard.setDaemon(true);
        guard.start();
        Minecraft.getInstance().stop();
    }
}
