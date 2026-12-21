package jp.revati.skyabyss.trial.raid;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

import javax.annotation.Nullable;

import jp.revati.skyabyss.SkyAbyss;
import jp.revati.skyabyss.notice.Notice;
import jp.revati.skyabyss.party.Downed;
import jp.revati.skyabyss.progress.Titans;
import jp.revati.skyabyss.titan.group.BackGroupData;
import jp.revati.skyabyss.titan.group.Groups;
import jp.revati.skyabyss.trial.RouteCard;
import jp.revati.skyabyss.trial.Trial;
import jp.revati.skyabyss.trial.TrialData;
import jp.revati.skyabyss.trial.TrialDraw;
import jp.revati.skyabyss.trial.TrialFrame;
import jp.revati.skyabyss.trial.TrialRoute;
import jp.revati.skyabyss.trial.TrialSlot;
import jp.revati.skyabyss.util.PlayerMaps;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.AABB;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;
import net.neoforged.neoforge.event.tick.LevelTickEvent;
import net.neoforged.neoforge.network.PacketDistributor;

// レイドの部屋を動かす枠組み (docs/design/32 の 9 章)。順路 (TrialRoute) が段 1〜3 でレイドの部屋を運ぶとき、ここの enter が呼ばれる。
//  - enter: 区画 (TrialSlot) の遠い島に部屋を建て (RaidRoom.build)、参加者を入口の間の休み場へ運び、準備 (3 秒) のあと戸を開けて start
//  - 毎 tick: room.tick → 全員が倒れたら全滅: 順路の最初の部屋 (段 1) からやり直し (wipeAll。2026-11-09 の声「レイドは死んだら最初からスタート」)。
//    部屋の決まりで負けた (ctx.fail。苗が尽きた・時間切れ) ときは、その部屋だけやり直し (全員を起こして入口の間へ戻し、reset → 準備 → start)、
//    越えたら出口の戸を開け、順路の「越えた」(onCleared) を呼ぶ (4 秒後に次の段へ運ばれる)
//  - 目的の帯の中身 (RaidHudNet) を 10 tick ごとに部屋の人へ送る
//  - 順路が終わると (finish) 部屋を片付ける。サーバーを再起動したら、順路の段の部屋を建て直して最初から
@EventBusSubscriber(modid = SkyAbyss.MODID)
public final class RaidRun {
    private RaidRun() {
    }

    public enum Phase {
        COUNTDOWN, ACTIVE, COMPLETE
    }

    public static final int FLOOR_Y = 64;
    // 一つの区画の中の部屋の間隔 (段 1・2・3 を x 方向に並べる)
    public static final int STEP_SPACING = 96;
    public static final int READY_TICKS = 60;
    public static final int HUD_EVERY = 10;
    // 中ボスの部屋の段 (区画の中の場所は段 4。順路の記録では段 3 + keep.trial.mid)
    public static final int MID_STEP = 4;

    public static final class Run {
        public final RaidRoom room;
        public final RaidCtx ctx;
        public final int step;
        // 中ボスの部屋 (trial/raid/mid)
        public final boolean mid;
        public Phase phase = Phase.COUNTDOWN;
        public long until;
        public int wipes;
        // 部屋が始まった時刻と、最後に邪魔の敵を出した時刻 (RaidPace)
        public long activeSince;
        public long lastHarass;
        public RaidHudNet.Hud lastHud;
        public boolean hudOff;

        Run(RaidRoom room, RaidCtx ctx, int step, boolean mid) {
            this.room = room;
            this.ctx = ctx;
            this.step = step;
            this.mid = mid;
        }
    }

    private static final Map<UUID, Run> RUNS = new HashMap<>();
    // 建てた部屋の箱 (グループごと。順路が終わると空気に戻す)
    private static final Map<UUID, List<AABB>> BUILT = new HashMap<>();
    // その部屋を建てた背 (グループごと)。別の背の建て直し・リセットが、この順路を終わらせたり、別の世界の同じ座標を消したりしないため
    private static final Map<UUID, net.minecraft.resources.ResourceKey<net.minecraft.world.level.Level>> BUILT_IN = new HashMap<>();

    // そのグループの順路の部屋がある背 (部屋をまだ建てていなければ null)
    @Nullable
    public static net.minecraft.resources.ResourceKey<net.minecraft.world.level.Level> backOf(UUID group) {
        return BUILT_IN.get(group);
    }

    @Nullable
    public static Run of(UUID group) {
        return RUNS.get(group);
    }

    public static BlockPos originOf(int slot, int step) {
        TrialFrame f = TrialSlot.frame(slot);
        return new BlockPos(f.dx() + (step - 1) * STEP_SPACING, FLOOR_Y, f.dz());
    }

    // 段 step が、このグループの順路でレイドの部屋か
    public static boolean isRaidStep(ServerLevel back, UUID group, int step) {
        if (step < 1 || step >= TrialRoute.LAST_STEP) {
            return false;
        }
        Trial.Def d = TrialRoute.defOf(TrialData.current(back, group), step);
        return d != null && RaidRooms.isRaid(d.id());
    }

    // 段 step の部屋へ参加者を運ぶ (部屋を建てる)。レイドの段でなければ false (呼ぶ側は従来どおり運ぶ)
    public static boolean enter(ServerLevel back, UUID group, String titan, int step) {
        TrialDraw.Draw draw = TrialData.current(back, group);
        Trial.Def d = step >= 1 && step < TrialRoute.LAST_STEP ? TrialRoute.defOf(draw, step) : null;
        if (d == null || !RaidRooms.isRaid(d.id())) {
            return false;
        }
        BackGroupData.Record r = BackGroupData.get(back).peek(group);
        if (r == null) {
            return false;
        }
        int slot = TrialSlot.of(r);
        if (slot <= 0) {
            slot = TrialSlot.assign(back, r);
            r.changed();
        }
        Run prev = RUNS.remove(group);
        if (prev != null) {
            safeEnd(prev);
        }
        RaidRoom room = RaidRooms.create(d.id());
        long seed = group.getLeastSignificantBits() ^ (back.getGameTime() * 0x9E3779B97F4A7C15L) ^ (step * 0xC2B2AE3D27D4EB4FL);
        RaidCtx ctx = new RaidCtx(back, group, titan, d.id(), slot, step, originOf(slot, step), seed);
        room.build(ctx);
        if (ctx.cell() == null) {
            SkyAbyss.LOGGER.warn("Raid room {} did not build a cell (RaidKit.buildCell)", d.id());
            return false;
        }
        BUILT.computeIfAbsent(group, k -> new ArrayList<>()).add(ctx.cell().bounds());
        BUILT_IN.put(group, back.dimension());
        Run run = new Run(room, ctx, step, false);
        run.until = back.getGameTime() + READY_TICKS;
        RUNS.put(group, run);
        Component name = Component.translatable(d.nameKey());
        float yaw = 180f;
        int idx = 0;
        for (ServerPlayer p : TrialRoute.members(back, group)) {
            TrialRoute.move(back, p, restSpot(ctx, idx++), yaw);
            Notice.alert(p, "message.skyabyss.route.step" + step, name);
            RouteCard.show(p, back, group, titan, draw, step, false);
        }
        sendHud(run, false);
        SkyAbyss.LOGGER.info("Raid: group {} entered room {} (step {}, slot {}, origin {})", group, d.id(), step, slot, ctx.origin().toShortString());
        return true;
    }

    // 中ボスの段: 区画の段 4 の場所に中ボスの間を建て、参加者をそのまま間の中へ運ぶ (前室を歩かない)。
    // その巨神に中ボスの部屋がなければ false (呼ぶ側は従来どおり運ぶ)
    public static boolean enterMid(ServerLevel back, UUID group, String titan) {
        String id = jp.revati.skyabyss.trial.raid.mid.MidRooms.idOf(titan);
        BackGroupData.Record r = BackGroupData.get(back).peek(group);
        if (id == null || r == null) {
            return false;
        }
        int slot = TrialSlot.of(r);
        if (slot <= 0) {
            slot = TrialSlot.assign(back, r);
            r.changed();
        }
        if (slot <= 0) {
            return false;
        }
        Run prev = RUNS.remove(group);
        if (prev != null) {
            safeEnd(prev);
        }
        RaidRoom room = jp.revati.skyabyss.trial.raid.mid.MidRooms.create(titan);
        if (room == null) {
            return false;
        }
        long seed = group.getLeastSignificantBits() ^ (back.getGameTime() * 0x9E3779B97F4A7C15L) ^ (MID_STEP * 0xC2B2AE3D27D4EB4FL);
        RaidCtx ctx = new RaidCtx(back, group, titan, id, slot, MID_STEP, originOf(slot, MID_STEP), seed);
        long t0 = System.nanoTime();
        room.build(ctx);
        if (ctx.cell() == null) {
            SkyAbyss.LOGGER.warn("Raid mid room {} did not build a cell (RaidKit.buildCell)", id);
            return false;
        }
        BUILT.computeIfAbsent(group, k -> new ArrayList<>()).add(ctx.cell().bounds());
        BUILT_IN.put(group, back.dimension());
        Run run = new Run(room, ctx, MID_STEP, true);
        run.until = back.getGameTime() + READY_TICKS;
        RUNS.put(group, run);
        TrialDraw.Draw draw = TrialData.current(back, group);
        Component name = jp.revati.skyabyss.trial.TrialMidBoss.name(titan);
        int idx = 0;
        for (ServerPlayer p : TrialRoute.members(back, group)) {
            TrialRoute.move(back, p, restSpot(ctx, idx++), 180f);
            Notice.alert(p, "message.skyabyss.route.mid", name);
            RouteCard.show(p, back, group, titan, draw, 3, true);
        }
        sendHud(run, false);
        SkyAbyss.LOGGER.info("Raid: group {} entered mid-boss room {} (slot {}, origin {}, built in {} ms)", group, id, slot, ctx.origin().toShortString(),
                (System.nanoTime() - t0) / 1_000_000L);
        return true;
    }

    // 開発・撮影 (/skyroute pass): 今の部屋を越えたことにする。完了の処理と報いをそのまま通す。戸が開く前 (碑を読む前) でもよい。
    // 越えていない部屋がなければ false
    public static boolean devComplete(UUID group) {
        Run run = RUNS.get(group);
        if (run == null || run.phase == Phase.COMPLETE) {
            return false;
        }
        complete(run);
        return true;
    }

    // 部屋の段を離れる (心臓の段へ運ぶとき): 部屋の進みを止め、帯を消す。止めないと、越えていない部屋の見回り (gather) が、
    // 部屋の外 (心臓の前室) にいる人を部屋の休み場へ連れ戻す。建てた部屋は順路が終わるまで残す (onFinish が片付ける)
    public static void leave(ServerLevel back, UUID group) {
        Run run = RUNS.remove(group);
        if (run == null) {
            return;
        }
        if (run.phase != Phase.COMPLETE) {
            SkyAbyss.LOGGER.info("Raid: group {} left room {} before it was complete (phase {})", group, run.ctx.roomId(), run.phase);
        }
        safeEnd(run);
        for (ServerPlayer p : TrialRoute.present(back, group)) {
            STRAY.remove(p.getUUID());
            sendTo(p, RaidHudNet.Hud.OFF);
        }
    }

    // そのグループの中ボスの部屋を越えたか
    public static boolean midCleared(UUID group) {
        Run run = RUNS.get(group);
        return run != null && run.mid && run.phase == Phase.COMPLETE;
    }

    // ---------------------------------------------------------------- tick
    @SubscribeEvent
    static void onLevelTick(LevelTickEvent.Post event) {
        if (!(event.getLevel() instanceof ServerLevel level) || Titans.titanOfBack(level.dimension()) == null) {
            return;
        }
        long now = level.getGameTime();
        for (Run run : new ArrayList<>(RUNS.values())) {
            if (run.ctx.level() == level) {
                tickRun(run, now);
            }
        }
        if (now % 40 == 11) {
            resume(level);
        }
    }

    // 順路がレイドの段で動いているのに部屋が無い (サーバーの再起動のあと) とき、部屋を建て直す
    private static void resume(ServerLevel level) {
        String titan = Titans.titanOfBack(level.dimension());
        if (titan == null || !RaidRooms.active(titan)) {
            return;
        }
        BackGroupData groups = BackGroupData.get(level);
        for (UUID g : groups.ids()) {
            BackGroupData.Record r = groups.peek(g);
            if (r == null) {
                continue;
            }
            int step = TrialRoute.step(r);
            if (r.getInt(TrialRoute.MID) > 0 && !TrialRoute.pending(g)) {
                Run mr = RUNS.get(g);
                if ((mr == null || !mr.mid) && !TrialRoute.members(level, g).isEmpty()) {
                    enterMid(level, g, titan);
                }
                continue;
            }
            if (step < 1 || step >= TrialRoute.LAST_STEP || r.getInt(TrialRoute.MID) > 0 || TrialRoute.pending(g)) {
                continue;
            }
            Run run = RUNS.get(g);
            if ((run == null || run.step != step) && !TrialRoute.members(level, g).isEmpty() && isRaidStep(level, g, step)) {
                enter(level, g, titan, step);
            }
        }
    }

    static void tickRun(Run run, long now) {
        RaidCtx ctx = run.ctx;
        switch (run.phase) {
            case COUNTDOWN -> {
                // 戸は時が来れば開く (2026-11-08 の声「読まないと前の扉があかない仕様、いらない」。碑は読めば伝承に記されるだけ)
                if (now >= run.until) {
                    run.phase = Phase.ACTIVE;
                    run.activeSince = now;
                    run.lastHarass = now;
                    RaidKit.setGate(ctx, ctx.cell().entryGate(), true);
                    try {
                        run.room.start(ctx);
                    } catch (RuntimeException e) {
                        SkyAbyss.LOGGER.warn("Raid room {} start failed: {}", ctx.roomId(), e.toString());
                    }
                }
            }
            case ACTIVE -> {
                try {
                    run.room.tick(ctx);
                } catch (RuntimeException e) {
                    SkyAbyss.LOGGER.warn("Raid room {} tick failed: {}", ctx.roomId(), e.toString());
                }
                // 部屋をそろえる共通の決まり (時間切れ・邪魔の敵)
                RaidPace.tick(run, now);
                String fail = ctx.takeFail();
                if (fail != null) {
                    wipe(run, fail.isEmpty() ? null : fail);
                } else if (wiped(ctx)) {
                    wipeAll(run);
                } else if (run.room.isComplete()) {
                    complete(run);
                }
            }
            case COMPLETE -> {
                // 越えたあと数秒で帯から消す (次の段へ運ばれる)
                if (!run.hudOff && now >= run.until) {
                    run.hudOff = true;
                    run.lastHud = RaidHudNet.Hud.OFF;
                    for (ServerPlayer p : ctx.players()) {
                        sendTo(p, RaidHudNet.Hud.OFF);
                    }
                }
            }
        }
        if (now % HUD_EVERY == 0 && !run.hudOff) {
            sendHud(run, false);
        }
        if (run.phase == Phase.ACTIVE && now % GUIDE_EVERY == 0) {
            guidePillar(run);
        }
        if (run.phase != Phase.COMPLETE && now % GATHER_EVERY == 0) {
            gather(run, now);
        }
    }

    // 休み場の立つ所: i 番目の人は休み場から少しずらす (二人が同じ所に重なって、互いの体で前が見えなくならないように)。
    // 足と頭が空いていて床がある所だけ。空いていなければ休み場そのもの
    private static final int[][] SPREAD = {{0, 0}, {1, 0}, {-1, 0}, {0, 1}, {1, 1}, {-1, 1}, {2, 0}, {-2, 0}};

    public static BlockPos restSpot(RaidCtx ctx, int i) {
        BlockPos rest = ctx.cell().rest();
        int[] d = SPREAD[Math.floorMod(i, SPREAD.length)];
        BlockPos at = rest.offset(d[0], 0, d[1]);
        ServerLevel level = ctx.level();
        boolean free = level.getBlockState(at).getCollisionShape(level, at).isEmpty()
                && level.getBlockState(at.above()).getCollisionShape(level, at.above()).isEmpty()
                && level.getBlockState(at.below()).isFaceSturdy(level, at.below(), net.minecraft.core.Direction.UP)
                && ctx.cell().bounds().contains(at.getX() + 0.5, at.getY() + 0.5, at.getZ() + 0.5);
        return free ? at : rest;
    }

    // 部屋の外にいる参加者を部屋へ戻す間隔と、戻すまでの猶予 (tick)。
    // 途中で抜けて入り直した人・背中で倒れて休み場で目を覚ました人が、前の部屋や外に取り残されないように。
    // 外に立つ人は「立っている参加者」に数えられ、中の仲間が倒れても全滅にならないので、そのままにしない
    public static final int GATHER_EVERY = 20;
    public static final int STRAY_GRACE = 60;
    private static final Map<UUID, Long> STRAY = new HashMap<>();

    static void gather(Run run, long now) {
        RaidCtx ctx = run.ctx;
        AABB box = ctx.cell().bounds();
        for (ServerPlayer p : ctx.players()) {
            if (box.contains(p.position())) {
                STRAY.remove(p.getUUID());
                continue;
            }
            Long since = STRAY.get(p.getUUID());
            if (since == null || since > now) {
                STRAY.put(p.getUUID(), now);
                continue;
            }
            if (now - since < STRAY_GRACE) {
                continue;
            }
            STRAY.remove(p.getUUID());
            TrialRoute.move(ctx.level(), p, restSpot(ctx, ctx.players().indexOf(p)), 180f);
            Notice.hint(p, "message.skyabyss.raid.rejoin");
            sendTo(p, run.lastHud == null ? RaidHudNet.Hud.OFF : run.lastHud);
            SkyAbyss.LOGGER.info("Raid: {} was outside room {} and was carried back to its rest", p.getGameProfile().getName(), ctx.roomId());
        }
    }

    // 行き先の印の光の柱を立てる間隔 (tick)
    public static final int GUIDE_EVERY = 5;

    @Nullable
    private static BlockPos guideOf(Run run) {
        try {
            return run.phase == Phase.ACTIVE ? run.room.guideTarget(run.ctx) : null;
        } catch (RuntimeException e) {
            return null;
        }
    }

    // 行き先の印: 床から部屋の天井まで、細い光の柱 (ビーコンのような白い粒と、根元の輪)。部屋の人にだけ見える
    private static void guidePillar(Run run) {
        BlockPos g = guideOf(run);
        if (g == null) {
            return;
        }
        RaidCtx ctx = run.ctx;
        double top = ctx.cell().bounds().maxY - 1;
        double x = g.getX() + 0.5;
        double z = g.getZ() + 0.5;
        long t = ctx.now();
        for (ServerPlayer p : ctx.players()) {
            for (double y = g.getY() + 0.2; y < top; y += 0.7) {
                ctx.level().sendParticles(p, jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.MOON, jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), true, x, y, z, 1, 0.04, 0.1, 0.04, 0.0);
            }
            double a = (t % 40) / 40.0 * Math.PI * 2;
            for (int i = 0; i < 6; i++) {
                double b = a + i * Math.PI / 3;
                ctx.level().sendParticles(p, jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.MOON, jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), true, x + Math.cos(b) * 1.1, g.getY() + 0.15, z + Math.sin(b) * 1.1, 1, 0, 0, 0, 0);
            }
        }
    }

    // 部屋にいる参加者が全員倒れているか (一人でも立っていれば続く)
    private static boolean wiped(RaidCtx ctx) {
        List<ServerPlayer> ps = ctx.players();
        if (ps.isEmpty()) {
            return false;
        }
        for (ServerPlayer p : ps) {
            if (!Downed.isDowned(p)) {
                return false;
            }
        }
        return true;
    }

    // 全員が倒れた: 順路の最初の部屋 (段 1) から。段 1 の部屋ならその部屋のやり直しと同じ
    public static void wipeAll(Run run) {
        if (run.step <= 1 && !run.mid) {
            wipe(run, "message.skyabyss.raid.wipe");
            return;
        }
        RaidCtx ctx = run.ctx;
        int wipes = run.wipes + 1;
        RaidRewards.onWipe(ctx.level(), ctx.group());
        for (ServerPlayer p : ctx.players()) {
            Downed.reviveFull(p);
            p.setHealth(p.getMaxHealth());
            p.removeAllEffects();
            p.getFoodData().setFoodLevel(20);
            Notice.warn(p, "message.skyabyss.raid.wipe_restart");
        }
        ctx.clearMobs();
        SkyAbyss.LOGGER.info("Raid: everyone fell in room {} (group {}, wipe {}): the route starts over from step 1", ctx.roomId(), ctx.group(), wipes);
        TrialRoute.restartFromStart(ctx.level(), ctx.group(), ctx.titan());
        Run now = RUNS.get(ctx.group());
        if (now != null) {
            now.wipes = wipes;
            now.ctx.assistWipes = wipes;
        }
    }

    // 部屋のやり直し (部屋の決まりで負けた・段 1 で全滅): 全員を起こして入口の間へ戻し、部屋を戻して、準備のあと最初から
    public static void wipe(Run run, @Nullable String reasonKey) {
        RaidCtx ctx = run.ctx;
        run.wipes++;
        ctx.assistWipes = run.wipes;
        RaidRewards.onWipe(ctx.level(), ctx.group());
        int idx = 0;
        for (ServerPlayer p : ctx.players()) {
            Downed.reviveFull(p);
            p.setHealth(p.getMaxHealth());
            p.removeAllEffects();
            p.getFoodData().setFoodLevel(20);
            TrialRoute.move(ctx.level(), p, restSpot(ctx, idx++), 180f);
            if (reasonKey != null) {
                Notice.warn(p, reasonKey);
            }
        }
        ctx.clearMobs();
        try {
            run.room.reset(ctx);
        } catch (RuntimeException e) {
            SkyAbyss.LOGGER.warn("Raid room {} reset failed: {}", ctx.roomId(), e.toString());
        }
        RaidKit.setGate(ctx, ctx.cell().entryGate(), false);
        RaidKit.setGate(ctx, ctx.cell().exitGate(), false);
        run.phase = Phase.COUNTDOWN;
        run.until = ctx.now() + READY_TICKS;
        sendHud(run, false);
        SkyAbyss.LOGGER.info("Raid: room {} reset for group {} (wipe {})", ctx.roomId(), ctx.group(), run.wipes);
    }

    private static void complete(Run run) {
        RaidCtx ctx = run.ctx;
        run.phase = Phase.COMPLETE;
        run.until = ctx.now() + 100;
        ctx.clearMobs();
        // 越えた瞬間に倒れていた仲間は、その場で起こす (戦いは終わった。倒れの 15 秒は、加護を選ぶ待ちより短く、次の部屋へ運ばれる前に力尽きていた)
        for (ServerPlayer p : ctx.players()) {
            if (Downed.isDowned(p)) {
                Downed.reviveFull(p);
                p.setHealth(Math.max(p.getHealth(), p.getMaxHealth() * Downed.REVIVE_HEALTH));
            }
        }
        RaidKit.setGate(ctx, ctx.cell().exitGate(), true);
        sendHud(run, true);
        if (run.mid) {
            SkyAbyss.LOGGER.info("Raid: mid-boss room {} cleared by group {} (wipes {})", ctx.roomId(), ctx.group(), run.wipes);
            RaidRewards.onMidCleared(ctx.level(), ctx.group(), ctx.titan());
            TrialRoute.onMidBossDefeated(ctx.level(), ctx.group(), ctx.titan());
            return;
        }
        TrialDraw.Draw draw = TrialData.current(ctx.level(), ctx.group());
        String key = TrialRoute.keyOf(ctx.titan(), draw, run.step);
        Trial.Def def = TrialRoute.defOf(draw, run.step);
        if (def != null) {
            RaidRewards.onRoomCleared(ctx.level(), ctx.group(), ctx.titan(), ctx.roomId(), def.slot());
        }
        if (run.room instanceof jp.revati.skyabyss.trial.raid.mid.FightBossRoom) {
            // 闘の部屋の中で中ボスを倒した: 中ボスの間の報い (素材・共鳴の欠片・結晶) と順路の「中ボス」の印
            RaidRewards.onMidCleared(ctx.level(), ctx.group(), ctx.titan());
        }
        SkyAbyss.LOGGER.info("Raid: room {} cleared by group {} (wipes {})", ctx.roomId(), ctx.group(), run.wipes);
        if (key != null) {
            TrialRoute.onCleared(ctx.level(), ctx.group(), ctx.titan(), key, null, true);
        }
    }

    // 順路が終わった (TrialRoute.finish から): 部屋を片付ける
    public static void onFinish(ServerLevel back, UUID group) {
        net.minecraft.resources.ResourceKey<net.minecraft.world.level.Level> in = BUILT_IN.get(group);
        if (in != null && in != back.dimension()) {
            return; // このグループの順路は別の背にある
        }
        BUILT_IN.remove(group);
        Run run = RUNS.remove(group);
        if (run != null) {
            safeEnd(run);
            for (ServerPlayer p : TrialRoute.present(back, group)) {
                sendTo(p, RaidHudNet.Hud.OFF);
            }
        }
        List<AABB> built = BUILT.remove(group);
        if (built != null) {
            for (AABB box : built) {
                RaidKit.clear(back, box);
            }
        }
        RaidKit.release(back, group);
    }

    private static void safeEnd(Run run) {
        try {
            run.room.end(run.ctx);
        } catch (RuntimeException e) {
            SkyAbyss.LOGGER.warn("Raid room {} end failed: {}", run.ctx.roomId(), e.toString());
        }
        run.ctx.clearMobs();
    }

    // 倒れてよい場面か (Downed.mayDown から): 部屋の中なら、最後の一人も倒れる (死なない。全滅の処理が入口へ戻す)
    public static boolean inRoom(Player player) {
        if (RUNS.isEmpty() || !(player instanceof ServerPlayer sp)) {
            return false;
        }
        Run run = RUNS.get(Groups.keyOf(sp));
        return run != null && run.phase != Phase.COMPLETE && run.ctx.level() == sp.level() && run.ctx.cell().bounds().contains(sp.position());
    }

    // ---------------------------------------------------------------- 入力と保護
    @Nullable
    public static Run runAt(Player player, BlockPos pos) {
        if (RUNS.isEmpty() || !(player instanceof ServerPlayer sp)) {
            return null;
        }
        Run run = RUNS.get(Groups.keyOf(sp));
        return run != null && run.ctx.level() == sp.level() && run.ctx.cell().bounds().contains(pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5) ? run : null;
    }

    private static final Map<UUID, Long> LAST_USE = PlayerMaps.track(new HashMap<>());

    private static void handleUse(Player player, BlockPos pos, boolean attack, Runnable cancel) {
        if (!(player instanceof ServerPlayer sp)) {
            return;
        }
        Run run = runAt(sp, pos);
        if (run == null) {
            return;
        }
        // 部屋のブロックは壊せない
        if (attack) {
            cancel.run();
        }
        long now = sp.level().getGameTime();
        Long last = LAST_USE.get(sp.getUUID());
        if (last != null && last == now && !attack) {
            cancel.run();
            return;
        }
        if (run.phase == Phase.ACTIVE && run.room.onUse(run.ctx, sp, pos, attack)) {
            LAST_USE.put(sp.getUUID(), now);
            cancel.run();
        }
    }

    @SubscribeEvent
    static void onLeftClick(net.neoforged.neoforge.event.entity.player.PlayerInteractEvent.LeftClickBlock event) {
        handleUse(event.getEntity(), event.getPos(), true, () -> event.setCanceled(true));
    }

    @SubscribeEvent
    static void onRightClick(net.neoforged.neoforge.event.entity.player.PlayerInteractEvent.RightClickBlock event) {
        handleUse(event.getEntity(), event.getPos(), false, () -> event.setCanceled(true));
    }

    @SubscribeEvent
    static void onBreak(net.neoforged.neoforge.event.level.BlockEvent.BreakEvent event) {
        if (runAt(event.getPlayer(), event.getPos()) != null) {
            event.setCanceled(true);
        }
    }

    @SubscribeEvent
    static void onPlace(net.neoforged.neoforge.event.level.BlockEvent.EntityPlaceEvent event) {
        if (event.getEntity() instanceof Player p && runAt(p, event.getPos()) != null) {
            event.setCanceled(true);
        }
    }

    // ---------------------------------------------------------------- 目的の帯
    private static void sendHud(Run run, boolean done) {
        RaidRoom room = run.room;
        RaidHudNet.Hud hud;
        if (run.phase == Phase.COUNTDOWN) {
            hud = new RaidHudNet.Hud(run.ctx.roomId(), "raid.skyabyss.hud.ready", List.of(), 0, 0, "", 0, 0, (int) Math.max(0, run.until - run.ctx.now()), false);
        } else {
            List<String> args = new ArrayList<>();
            for (Object o : room.objectiveArgs()) {
                args.add(String.valueOf(o));
            }
            boolean fin = done || run.phase == Phase.COMPLETE;
            BlockPos g = fin ? null : guideOf(run);
            hud = new RaidHudNet.Hud(run.ctx.roomId(), room.objectiveKey(), args, room.counter(), room.counterMax(), room.secondaryKey(), room.secondary(),
                    room.secondaryMax(), RaidPace.timerTicks(run, run.ctx.now()), fin, g != null, g == null ? 0 : g.getX(), g == null ? 0 : g.getY(), g == null ? 0 : g.getZ(),
                    fin ? 0 : run.ctx.aliveMobs().size());
        }
        run.lastHud = hud;
        for (ServerPlayer p : run.ctx.players()) {
            sendTo(p, hud);
        }
    }

    private static void sendTo(ServerPlayer p, RaidHudNet.Hud hud) {
        if (!(p instanceof net.neoforged.neoforge.common.util.FakePlayer) && p.connection != null) {
            PacketDistributor.sendToPlayer(p, hud);
        }
    }


    @SubscribeEvent
    static void onServerStopped(ServerStoppedEvent event) {
        clearAll();
    }

    public static void clearAll() {
        RUNS.clear();
        BUILT.clear();
        BUILT_IN.clear();
        STRAY.clear();
        RaidKit.clearAll();
    }
}
