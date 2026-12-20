package jp.revati.skyabyss.client.music;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

import jp.revati.skyabyss.SkyAbyss;
import jp.revati.skyabyss.cinematic.Scenes;
import jp.revati.skyabyss.client.cinematic.CinematicClient;
import jp.revati.skyabyss.client.prologue.WatcherClient;
import jp.revati.skyabyss.client.sky.CloudEyeClient;
import jp.revati.skyabyss.client.sky.SkyPassClient;
import jp.revati.skyabyss.mixin.BossHealthOverlayAccessor;
import jp.revati.skyabyss.music.MusicTracks;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.components.LerpingBossEvent;
import net.minecraft.client.gui.screens.DeathScreen;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.contents.TranslatableContents;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.SelectMusicEvent;

// BGM を選んで流す (docs/design/49)。マインクラフトの曲は流さない (SelectMusicEvent で止める)。
// 選び方 (上ほど強い):
//   1. タイトル画面 → title
//   2. 見る者・空の通過・雲の目の間は無音 (ホラーの引き算。01 の演出の原則)。倒れた画面と、合図 (boss_clear) の後しばらくも無音
//   2'. 巨神が眠る場面 (titan_end_*)・塔を上り切った場面 (tower_clear) → slumber。巨神をはじめて見る場面 (whale_first_sight・titan_first_*) → awe
//   2''. 語りの紙芝居 (StoryReelScreen) → tale。終章の結末 (finale_end_*) → epilogue
//   3. 曲を流すボスの帯 (setPlayBossMusic) が出ている → 心臓・心臓の番人なら heart、ほかは boss
//   3'. ラスボス「雲上の巡礼者」の帯 → finale
//   4. ディメンション: 深淵 → abyss、月 → moon、巨神の背 (4 つ) → back、地下のダンジョン → dungeon、あいだの塔 → tower、終章の雲海 → cloudsea
//   5. 地上: サーバーが知らせる場所 (MusicArea) → 都・町・土地の曲 (MusicTracks.forArea)。夜 (13000〜23000) は <曲>_night があればそれ
// 曲が替わるときは前の曲を消しながら次の曲を入れる。同じ曲のままなら続ける
@EventBusSubscriber(modid = SkyAbyss.MODID, value = Dist.CLIENT)
public final class MusicDirector {
    static final int FADE_IN = 50;
    static final int FADE_OUT = 40;
    static final int FADE_OUT_FAST = 15;
    static final int RETRY = 100;

    private static String area = "";
    private static LoopMusic current;
    private static final List<LoopMusic> FADING = new ArrayList<>();
    private static int retryAt;
    private static int ticks;
    private static String debugOverride;
    // 合図の後、曲を止めておく終わりの tick
    private static int hushUntil;
    // 曲を流すボスの帯 (心臓・終幕を除く) の最後の残りと名前
    private static final Map<UUID, Float> BOSS_LEFT = new HashMap<>();
    private static final Map<UUID, String> BOSS_NAME = new HashMap<>();
    // 帯が消えたボスの名前 → 確かめる終わりの tick (倒れかけの体が近くにあれば倒した)
    private static final Map<String, Integer> GONE = new HashMap<>();
    private static boolean wasDead;
    static final int STINGER_HUSH = 90;

    private MusicDirector() {
    }

    public static void receive(String a) {
        area = a == null ? "" : a;
    }

    // 開発用 (/skyabyss dev music 相当。撮影の台本からも): 曲を決め打ちにする。null で戻す
    public static void override(String id) {
        debugOverride = id;
    }

    // 確かめ用の一行 (撮影の台本の music で記録に出す)
    public static String debugLine() {
        Minecraft mc = Minecraft.getInstance();
        return String.format("playing=%s active=%s volume=%.2f fading=%d area=%s want=%s", playing(),
                current != null && mc.getSoundManager().isActive(current), current == null ? 0f : current.getVolume(), FADING.size(), area,
                desired(mc));
    }

    public static String playing() {
        return current == null ? "" : current.id;
    }

    // マインクラフトの曲は使わない
    @SubscribeEvent
    static void onSelectMusic(SelectMusicEvent event) {
        event.setMusic(null);
    }

    @SubscribeEvent
    static void onLogout(ClientPlayerNetworkEvent.LoggingOut event) {
        area = "";
    }

    @SubscribeEvent
    static void onTick(ClientTickEvent.Post event) {
        Minecraft mc = Minecraft.getInstance();
        ticks++;
        watchStingers(mc);
        String want = debugOverride != null ? (debugOverride.isEmpty() ? null : debugOverride) : desired(mc);
        if (current != null && !mc.getSoundManager().isActive(current) && !current.fadingOut()) {
            // 音の仕組みの読み直しや /stopsound で止まった: しばらくして入れ直す
            current = null;
            retryAt = ticks + RETRY;
        }
        FADING.removeIf(m -> !mc.getSoundManager().isActive(m));
        if (current != null && current.id.equals(want)) {
            return;
        }
        if (current != null) {
            boolean fast = "boss".equals(want) || "heart".equals(want) || "finale".equals(want) || ticks < hushUntil;
            current.fadeTo(0f, fast ? FADE_OUT_FAST : FADE_OUT);
            FADING.add(current);
            current = null;
        }
        if (want == null || ticks < retryAt) {
            return;
        }
        SoundEvent ev = BuiltInRegistries.SOUND_EVENT.get(MusicTracks.location(want));
        if (ev == null) {
            return;
        }
        LoopMusic m = new LoopMusic(want, ev);
        m.fadeTo(1f, FADE_IN);
        mc.getSoundManager().play(m);
        current = m;
    }

    static String desired(Minecraft mc) {
        if (mc.level == null || mc.player == null) {
            return mc.screen != null ? "title" : null;
        }
        if (WatcherClient.hushesMusic() || SkyPassClient.hushesMusic() || CloudEyeClient.hushesMusic()) {
            return null;
        }
        if (mc.screen instanceof DeathScreen || ticks < hushUntil) {
            return null;
        }
        String scene = CinematicClient.sceneId();
        if (scene != null && (scene.startsWith(Scenes.END_PREFIX) || scene.equals(Scenes.TOWER_CLEAR))) {
            return "slumber";
        }
        if (scene != null && (scene.startsWith(Scenes.FIRST_PREFIX) || scene.equals(Scenes.WHALE_FIRST_SIGHT))) {
            return "awe";
        }
        if (mc.screen instanceof jp.revati.skyabyss.client.story.StoryReelScreen reel) {
            return reel.reelId().startsWith(jp.revati.skyabyss.story.finale.FinaleEnding.REEL) ? "epilogue" : "tale";
        }
        String boss = bossTrack(mc);
        if (boss != null) {
            return boss;
        }
        ResourceLocation dim = mc.level.dimension().location();
        if (SkyAbyss.MODID.equals(dim.getNamespace())) {
            return switch (dim.getPath()) {
                case "abyss" -> "abyss";
                case "moon" -> "moon";
                case "titan_back", "tide_back", "storm_back", "ember_back" -> "back";
                case "dungeon" -> "dungeon";
                case "tower" -> "tower";
                case "cloudsea" -> "cloudsea";
                default -> null;
            };
        }
        if (mc.level.dimension() == net.minecraft.world.level.Level.OVERWORLD) {
            String day = MusicTracks.forArea(area);
            long t = Math.floorMod(mc.level.getDayTime(), 24000L);
            boolean night = t >= 13000L && t < 23000L;
            return day != null && night && MusicTracks.ALL.contains(day + "_night") ? day + "_night" : day;
        }
        return null;
    }

    // ボスの帯が残りほぼ 0 で消えた (倒した) → 勝ちの合図。倒れた画面が出た → 下りる合図。どちらも曲をしばらく止める
    static void watchStingers(Minecraft mc) {
        if (mc.level == null || mc.player == null) {
            BOSS_LEFT.clear();
            BOSS_NAME.clear();
            GONE.clear();
            wasDead = false;
            return;
        }
        Map<UUID, LerpingBossEvent> now = ((BossHealthOverlayAccessor) mc.gui.getBossOverlay()).skyabyss$events();
        boolean cleared = false;
        for (Map.Entry<UUID, Float> e : BOSS_LEFT.entrySet()) {
            if (now.containsKey(e.getKey())) {
                continue;
            }
            if (e.getValue() <= 0.05f) {
                cleared = true;
            } else if (BOSS_NAME.get(e.getKey()) != null) {
                GONE.put(BOSS_NAME.get(e.getKey()), ticks + 20);
            }
        }
        BOSS_LEFT.keySet().retainAll(now.keySet());
        BOSS_NAME.keySet().retainAll(now.keySet());
        GONE.values().removeIf(end -> end < ticks);
        if (!GONE.isEmpty()) {
            for (net.minecraft.world.entity.Entity en : mc.level.entitiesForRendering()) {
                if (en instanceof net.minecraft.world.entity.LivingEntity le && !(en instanceof net.minecraft.world.entity.player.Player)
                        && le.isDeadOrDying() && GONE.remove(le.getName().getString()) != null) {
                    cleared = true;
                }
            }
        }
        for (Map.Entry<UUID, LerpingBossEvent> e : now.entrySet()) {
            LerpingBossEvent b = e.getValue();
            if (!b.shouldPlayBossMusic() || b.getName().getContents() instanceof TranslatableContents t
                    && (isHeart(t.getKey()) || t.getKey().endsWith("pilgrim_eye"))) {
                continue;
            }
            BOSS_LEFT.put(e.getKey(), b.getProgress());
            BOSS_NAME.put(e.getKey(), b.getName().getString());
        }
        boolean dead = mc.screen instanceof DeathScreen;
        if (dead && !wasDead) {
            stinger(mc, "player_fall");
        } else if (cleared && !dead && mc.player.isAlive()) {
            stinger(mc, "boss_clear");
            hushUntil = ticks + STINGER_HUSH;
        }
        wasDead = dead;
    }

    static void stinger(Minecraft mc, String id) {
        mc.getSoundManager().play(new SimpleSoundInstance(MusicTracks.stinger(id), SoundSource.MUSIC, 1f, 1f,
                SoundInstance.createUnseededRandom(), false, 0, SoundInstance.Attenuation.NONE, 0, 0, 0, true));
    }

    static String bossTrack(Minecraft mc) {
        String out = null;
        for (LerpingBossEvent e : ((BossHealthOverlayAccessor) mc.gui.getBossOverlay()).skyabyss$events().values()) {
            if (!e.shouldPlayBossMusic()) {
                continue;
            }
            if (e.getName().getContents() instanceof TranslatableContents t && t.getKey().endsWith("pilgrim_eye")) {
                return "finale";
            }
            if (e.getName().getContents() instanceof TranslatableContents t && isHeart(t.getKey())) {
                return "heart";
            }
            out = "boss";
        }
        return out;
    }

    // 心臓 (か心臓の番人) のボスの帯が出ているか。順路の目的の帯が「心臓を止めよう」に変わる合図
    public static boolean heartBarShown(Minecraft mc) {
        return "heart".equals(bossTrack(mc));
    }

    // 巨神の心臓 4 つと、深淵の心臓の番人
    static boolean isHeart(String key) {
        return key.endsWith("_heart") || key.endsWith("heart_warden");
    }
}
