package jp.revati.skyabyss.world.continent;

import java.util.ArrayList;
import java.util.List;

import jp.revati.skyabyss.SkyAbyss;
import jp.revati.skyabyss.opening.site.Blueprint;
import jp.revati.skyabyss.opening.site.SiteData;
import jp.revati.skyabyss.opening.site.SiteJob;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.BarrelBlockEntity;
import net.minecraft.world.level.block.entity.SignBlockEntity;
import net.minecraft.world.level.block.entity.SignText;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

// 外れの一本道の道ぞいの休み (docs/design/40 の 4 章「はじめの一時間」の 1)。野営地から都への道 (layout.json の最初の道) の、
// 4 割の所に焚き火の休み場 (食べ物の樽)、7 割の所に宿り木の祠 (そばにいると傷が癒える)。道の脇 (横へ OFFSET) に置く。
// 札は一行ずつ (場所の名前と、することを一つ)。大陸の世界でだけ、場所を決めるときに足して建てる
@EventBusSubscriber(modid = SkyAbyss.MODID)
public final class ContinentOutskirts {
    public static final String KIND = "outskirts";
    static final String[] BLUEPRINTS = {"outskirts_fire", "outskirts_shrine", "outskirts_dock"};
    // 番号 2 は船着き場 (道の割合ではなく、layout.json の dock)
    public static final int DOCK = 2;
    public static final String FERRIED = "skyabyss_ferried";
    static final double FERRY_RADIUS = 3.5;
    static final double[] AT = {0.4, 0.7};
    static final int OFFSET = 8;
    static final double HEAL_RADIUS = 4.5;
    static final int CHECK = 40;

    private ContinentOutskirts() {
    }

    // 道の上の割合 t の点と、そこでの道の向き (dx, dz の単位)
    static double[] along(List<BlockPos> line, double t) {
        double total = 0;
        for (int i = 0; i + 1 < line.size(); i++) {
            total += Math.sqrt(line.get(i).distSqr(line.get(i + 1)));
        }
        double want = total * t;
        for (int i = 0; i + 1 < line.size(); i++) {
            BlockPos a = line.get(i);
            BlockPos b = line.get(i + 1);
            double len = Math.sqrt(a.distSqr(b));
            if (want <= len || i + 2 == line.size()) {
                double u = len == 0 ? 0 : Math.min(1, want / len);
                double dx = (b.getX() - a.getX()) / Math.max(1e-6, len);
                double dz = (b.getZ() - a.getZ()) / Math.max(1e-6, len);
                return new double[] {a.getX() + (b.getX() - a.getX()) * u, a.getZ() + (b.getZ() - a.getZ()) * u, dx, dz};
            }
            want -= len;
        }
        BlockPos e = line.get(line.size() - 1);
        return new double[] {e.getX(), e.getZ(), 1, 0};
    }

    // 置き場 (x, z)。道の右手 (進む向きから見て) の脇。avoid (足跡など) から AVOID より近ければ、道の上を少しずつずらし、反対の脇も試す
    static final int AVOID = 40;
    static final double[] SHIFTS = {0, 0.04, -0.04, 0.08, -0.08, 0.12, -0.12};

    public static List<int[]> spots(List<BlockPos> avoid) {
        List<int[]> out = new ArrayList<>();
        // はじまりの島の谷 (2026-10-26): 休み場と祠は道の脇の開けた所の決まった所
        BlockPos fire = ContinentLayout.get().island("fire");
        BlockPos shrine = ContinentLayout.get().island("shrine");
        if (fire != null && shrine != null) {
            out.add(new int[] {fire.getX(), fire.getZ()});
            out.add(new int[] {shrine.getX(), shrine.getZ()});
            return out;
        }
        List<List<BlockPos>> roads = ContinentLayout.get().roads();
        if (roads.isEmpty()) {
            return out;
        }
        for (double t : AT) {
            int[] pick = null;
            search:
            for (double sh : SHIFTS) {
                double[] p = along(roads.get(0), t + sh);
                for (int side : new int[] {1, -1}) {
                    int x = (int) Math.round(p[0] - p[3] * OFFSET * side);
                    int z = (int) Math.round(p[1] + p[2] * OFFSET * side);
                    if (avoid.stream().noneMatch(a -> Math.hypot(a.getX() - x, a.getZ() - z) < AVOID)) {
                        pick = new int[] {x, z};
                        break search;
                    }
                }
            }
            if (pick == null) {
                double[] p = along(roads.get(0), t);
                pick = new int[] {(int) Math.round(p[0] - p[3] * OFFSET), (int) Math.round(p[1] + p[2] * OFFSET)};
            }
            out.add(pick);
        }
        return out;
    }

    public static SiteJob create(ServerLevel level, SiteData data, SiteData.Entry entry) {
        int i = Math.max(0, Math.min(BLUEPRINTS.length - 1, entry.index));
        return new SiteJob(level, data, entry, Blueprint.get(BLUEPRINTS[i]), BLUEPRINTS[i], job -> {
            BlockPos ferry = job.mark("ferry");
            if (ferry != null) {
                // 桟橋を水の上まで延ばし、その先を渡し船に乗る所にする
                BlockPos stand = job.mark("stand");
                job.entry.extra("ferry", stand == null ? ferry : ContinentPiers.extend(level, ferry, stand));
            }
            BlockPos heal = job.mark("heal");
            if (heal != null) {
                job.entry.extra("heal", heal);
            }
            BlockPos barrel = job.mark("barrel");
            if (barrel != null && level.getBlockEntity(barrel) instanceof BarrelBlockEntity be) {
                be.setItem(0, new ItemStack(jp.revati.skyabyss.item.outfit.ConsumableGear.TOWN_BREAD.get(), 16));
                be.setItem(1, new ItemStack(jp.revati.skyabyss.item.outfit.ConsumableGear.DRIED_FISH.get(), 8));
            }
            BlockPos sign = job.mark("sign");
            if (sign != null && level.getBlockEntity(sign) instanceof SignBlockEntity be) {
                String key = "sign.skyabyss.outskirts." + (i == 0 ? "fire" : i == 1 ? "shrine" : "dock");
                be.setText(new SignText().setMessage(1, Component.translatable(key + ".1")).setMessage(2, Component.translatable(key + ".2")), true);
                be.setWaxed(true);
                be.setChanged();
                level.sendBlockUpdated(sign, be.getBlockState(), be.getBlockState(), 3);
            }
        });
    }

    // 船着き場の桟橋の先 (建っていなければ図の船着き場)
    @org.jetbrains.annotations.Nullable
    public static BlockPos ferryPos(ServerLevel over) {
        for (SiteData.Entry e : SiteData.get(over).entries(KIND)) {
            if (e.index == DOCK) {
                BlockPos f = e.extra("ferry");
                return f != null ? f : e.pos;
            }
        }
        return null;
    }

    public static boolean ferried(ServerPlayer p) {
        return p.getPersistentData().getBoolean(FERRIED);
    }

    // はじまりの島の上か (島の谷の図のある世界だけ。島の野営地と船着き場の中ほどから 300 以内。大陸の岸はその外)
    public static boolean onIsland(ServerLevel level, BlockPos at) {
        if (!IslandTrail.active(level)) {
            return false;
        }
        ContinentLayout lay = ContinentLayout.get();
        double cx = (lay.start().getX() + lay.dock().getX()) / 2.0;
        double cz = (lay.start().getZ() + lay.dock().getZ()) / 2.0;
        return Math.hypot(at.getX() - cx, at.getZ() - cz) < ISLAND_R;
    }

    static final double ISLAND_R = 300;

    // 島の道を終えずに渡っていない人 (章は序章のまま。一章の頼みが始まっていても一章にしない)
    public static boolean onIslandTrail(ServerPlayer p) {
        return !ferried(p) && IslandTrail.active(p.serverLevel()) && !(p instanceof net.neoforged.neoforge.common.util.FakePlayer);
    }

    // 鐘の都の南の門の外 (渡った人の着く所)。都の設計図の印 stand があればそこ
    public static BlockPos arrival(ServerLevel over) {
        BlockPos stand = jp.revati.skyabyss.opening.OpeningSites.shelterExtras(over.getServer(), "stand").get("stand");
        if (stand != null) {
            return stand;
        }
        BlockPos c = jp.revati.skyabyss.opening.OpeningSites.shelter(over.getServer()).orElse(ContinentLayout.get().capital());
        int x = c.getX();
        int z = c.getZ() + 112;
        // 読み込まれていない区画の高さは世界の底になる (奈落へ落ちる)。先に読み込む
        over.getChunk(x >> 4, z >> 4);
        return new BlockPos(x, over.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z), z);
    }

    // 船着き場の桟橋の先に立つと、鐘の都の南の門の外へ渡る (一度きり。島へ戻る船は無い)
    public static void ferry(ServerPlayer p) {
        ServerLevel over = p.serverLevel();
        BlockPos at = arrival(over);
        p.getPersistentData().putBoolean(FERRIED, true);
        p.teleportTo(over, at.getX() + 0.5, at.getY(), at.getZ() + 0.5, 180f, 0f);
        jp.revati.skyabyss.notice.Notice.place(p, Component.translatable("message.skyabyss.ferry.title"), Component.translatable("message.skyabyss.ferry.sub"));
        over.playSound(null, at, jp.revati.skyabyss.registry.SeSounds.BELL_RESONATE.get(), net.minecraft.sounds.SoundSource.PLAYERS, 0.6f, 1.2f);
    }

    // 祠のそばにいる人の傷を癒やす (再生 I を 3 秒ずつ)。船着き場の先の人を渡す
    @SubscribeEvent
    static void onTick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer p) || p.isSpectator() || p.level().dimension() != Level.OVERWORLD
                || (p.tickCount + p.getId()) % 10 != 0) {
            return;
        }
        // 島の谷の図のある世界は、渡し守と話して渡る (IslandTrail)。古い図の世界だけ、桟橋の先に立つと渡る
        if (!ferried(p) && !IslandTrail.active(p.serverLevel())) {
            for (SiteData.Entry e : SiteData.get(p.serverLevel()).entries(KIND)) {
                BlockPos f = e.extra("ferry");
                if (e.built && f != null && Math.hypot(p.getX() - (f.getX() + 0.5), p.getZ() - (f.getZ() + 0.5)) <= FERRY_RADIUS && Math.abs(p.getY() - f.getY()) < 4) {
                    ferry(p);
                    return;
                }
            }
        }
        if ((p.tickCount + p.getId()) % CHECK != 0 || p.getHealth() >= p.getMaxHealth()) {
            return;
        }
        for (SiteData.Entry e : SiteData.get(p.serverLevel()).entries(KIND)) {
            BlockPos heal = e.extra("heal");
            if (e.built && heal != null && heal.distToCenterSqr(p.position()) <= HEAL_RADIUS * HEAL_RADIUS) {
                p.addEffect(new MobEffectInstance(MobEffects.REGENERATION, 60, 0, true, true));
                return;
            }
        }
    }
}
