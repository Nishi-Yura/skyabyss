package jp.revati.skyabyss.quest;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

import javax.annotation.Nullable;

import jp.revati.skyabyss.SkyAbyss;
import jp.revati.skyabyss.fx.FxParticles;
import jp.revati.skyabyss.notice.Notice;
import jp.revati.skyabyss.opening.site.Blueprint;
import jp.revati.skyabyss.opening.site.SiteData;
import jp.revati.skyabyss.opening.site.SiteFinder;
import jp.revati.skyabyss.util.PlayerMaps;
import jp.revati.skyabyss.world.continent.ContinentPois;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.level.levelgen.Heightmap;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

// 名のある場所でする事 (docs/design/42 の 2 節)。頼みの目的 signal の「deed:<場所の名>」× 数。
// その段にいる人にだけ、場所のまわりの決まった所に光の柱が立つ。そばに HOLD のあいだ立つと一つ済み、済んだ所には印 (灯・しぶき・風) が残る。
// 所の位置は部品の座標 (前 = +z)。大きな目印 (tools/gen/world/authored/scenes_small.py) に合わせてある
@EventBusSubscriber(modid = SkyAbyss.MODID)
public final class PlaceDeeds {
    public static final String PREFIX = "deed:";
    private static final String DONE = "skyabyss_deed_";
    static final int EVERY = 5;
    static final int HOLD = 25;
    static final double NEAR = 2.8;
    static final double SEE = 72;

    // spots = {x, z} (部品の座標)、rise = 光の色の元、mark = 済んだ所に残る粒、sound = 済んだときの音
    public record Deed(String place, int[][] spots, FxParticles.Element element, ParticleOptions mark, java.util.function.Supplier<SoundEvent> sound) {
    }

    public static final Map<String, Deed> ALL = Map.of(
            // 苔の立石の足もとの灯
            "moss_barrow", new Deed("moss_barrow", new int[][]{{5, 13}, {3, -14}, {-14, 0}}, FxParticles.Element.EMBER, ParticleTypes.FLAME, jp.revati.skyabyss.registry.SeSounds.FIRECHARGE_USE),
            // 鯨の頭の岩の左の目・右の目・うしろの背
            "whale_nostril", new Deed("whale_nostril", new int[][]{{-15, -7}, {15, -7}, {0, -37}}, FxParticles.Element.STONE, ParticleTypes.CLOUD, jp.revati.skyabyss.registry.SeSounds.BREEZE_IDLE_GROUND),
            // 小屋のまわりへ流された網
            "net_huts", new Deed("net_huts", new int[][]{{-13, 5}, {12, -8}, {3, 15}}, FxParticles.Element.WATER, ParticleTypes.SPLASH, jp.revati.skyabyss.registry.SeSounds.FISHING_BOBBER_RETRIEVE),
            // 風になびく岩の刃の根もと
            "windcut_barrow", new Deed("windcut_barrow", new int[][]{{-14, -8}, {14, -7}, {0, -15}}, FxParticles.Element.STORM, ParticleTypes.CLOUD, jp.revati.skyabyss.registry.SeSounds.BREEZE_WHIRL),
            // 灰の像の両の手の前と、正面
            "idol_mine", new Deed("idol_mine", new int[][]{{-10, 15}, {10, 15}, {0, 18}}, FxParticles.Element.EMBER, ParticleTypes.SMALL_FLAME, jp.revati.skyabyss.registry.SeSounds.FLINTANDSTEEL_USE));

    private static final Map<UUID, int[]> HELD = PlayerMaps.track(new HashMap<>()); // {所, 立っている刻}

    private PlaceDeeds() {
    }

    // いまの段の目的にある、する事 (無ければ null)
    @Nullable
    static Deed current(ServerPlayer p) {
        for (Deed d : ALL.values()) {
            for (Map.Entry<String, QuestLog.Entry> q : QuestLog.of(p).quests().entrySet()) {
                QuestLog.Entry e = q.getValue();
                QuestDef def = e.done ? null : QuestManager.quest(q.getKey());
                if (def == null || e.stage < 0 || e.stage >= def.stages().size()) {
                    continue;
                }
                for (QuestDef.Objective ob : def.stages().get(e.stage).objectives()) {
                    if (ob.type().equals("signal") && ob.targets().contains(PREFIX + d.place)) {
                        return d;
                    }
                }
            }
        }
        return null;
    }

    // k 番目の所の、立つ高さの位置 (場所がまだ建っていない・まわりが読み込まれていなければ null)
    @Nullable
    public static BlockPos spot(ServerLevel level, Deed d, int k) {
        List<ContinentPois.Poi> all = ContinentPois.all();
        for (SiteData.Entry e : SiteData.get(level).entries(ContinentPois.KIND)) {
            if (!e.built || e.index < 0 || e.index >= all.size() || !all.get(e.index).name().equals(d.place)) {
                continue;
            }
            BlockPos at = Blueprint.transform(d.spots[k][0], 0, d.spots[k][1], SiteFinder.rot(e.yaw), SiteFinder.mirror(e.yaw), e.pos);
            if (!level.hasChunkAt(at)) {
                return null;
            }
            return level.getHeightmapPos(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, at);
        }
        return null;
    }

    static int mask(ServerPlayer p, Deed d) {
        return p.getPersistentData().getInt(DONE + d.place);
    }

    // k 番目を済ませる (人ごとに一度)。新しく済んだら true
    public static boolean finish(ServerPlayer p, Deed d, int k) {
        int m = mask(p, d);
        if ((m & (1 << k)) != 0) {
            return false;
        }
        p.getPersistentData().putInt(DONE + d.place, m | (1 << k));
        Quests.signal(p, PREFIX + d.place);
        Notice.hint(p, "message.skyabyss.deed." + d.place + "." + Integer.bitCount(m | (1 << k)));
        return true;
    }

    @SubscribeEvent
    static void onServerTick(ServerTickEvent.Post event) {
        int tick = event.getServer().getTickCount();
        if (tick % EVERY != 2) {
            return;
        }
        ServerLevel level = event.getServer().overworld();
        for (ServerPlayer p : level.players()) {
            if (p.isSpectator() || !p.isAlive()) {
                continue;
            }
            Deed d = current(p);
            if (d == null) {
                HELD.remove(p.getUUID());
                continue;
            }
            tick(level, p, d, tick);
        }
    }

    private static void tick(ServerLevel level, ServerPlayer p, Deed d, int tick) {
        int m = mask(p, d);
        // 前に済ませた頼みをもう一度する人・仲間の分で済んだ人: 印が全部付いていて段が残っていれば付け直す
        if (Integer.bitCount(m) >= d.spots.length) {
            p.getPersistentData().remove(DONE + d.place);
            m = 0;
        }
        int on = -1;
        for (int k = 0; k < d.spots.length; k++) {
            BlockPos at = spot(level, d, k);
            if (at == null) {
                continue;
            }
            double x = at.getX() + 0.5;
            double z = at.getZ() + 0.5;
            double far = Math.sqrt(p.distanceToSqr(x, at.getY(), z));
            if (far > SEE) {
                continue;
            }
            if ((m & (1 << k)) != 0) {
                if (tick % (EVERY * 2) == 2) {
                    level.sendParticles(p, d.mark, true, x, at.getY() + 0.5, z, 2, 0.15, 0.1, 0.15, 0.005);
                }
                continue;
            }
            level.sendParticles(p, FxParticles.type(d.element, FxParticles.Kind.GLOW), true, x, at.getY() + 1.6, z, 5, 0.18, 1.3, 0.18, 0.0);
            if (Math.hypot(p.getX() - x, p.getZ() - z) <= NEAR && Math.abs(p.getY() - at.getY()) <= 3.5) {
                on = k;
            }
        }
        if (on < 0) {
            HELD.remove(p.getUUID());
            return;
        }
        int[] h = HELD.computeIfAbsent(p.getUUID(), u -> new int[]{-1, 0});
        if (h[0] != on) {
            h[0] = on;
            h[1] = 0;
        }
        h[1] += EVERY;
        BlockPos at = spot(level, d, on);
        if (at == null) {
            return;
        }
        // 立っているあいだ、粒の輪がせばまる
        double r = 1.6 * (1 - Math.min(1.0, h[1] / (double) HOLD)) + 0.3;
        for (int i = 0; i < 8; i++) {
            double a = i * Math.PI / 4 + tick * 0.12;
            level.sendParticles(p, FxParticles.type(d.element, FxParticles.Kind.GLOW), true, at.getX() + 0.5 + r * Math.cos(a), at.getY() + 0.3, at.getZ() + 0.5 + r * Math.sin(a), 1, 0, 0, 0, 0);
        }
        if (h[1] >= HOLD) {
            HELD.remove(p.getUUID());
            if (finish(p, d, on)) {
                level.sendParticles(p, d.mark, true, at.getX() + 0.5, at.getY() + 0.7, at.getZ() + 0.5, 18, 0.35, 0.4, 0.35, 0.03);
                level.playSound(null, at, d.sound.get(), SoundSource.PLAYERS, 0.8f, 1.0f);
            }
        }
    }
}
