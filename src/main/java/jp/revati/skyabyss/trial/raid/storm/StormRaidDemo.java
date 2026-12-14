package jp.revati.skyabyss.trial.raid.storm;

import java.lang.reflect.Constructor;
import java.util.List;
import java.util.UUID;

import com.mojang.brigadier.arguments.StringArgumentType;

import jp.revati.skyabyss.SkyAbyss;
import jp.revati.skyabyss.progress.Titans;
import jp.revati.skyabyss.trial.raid.RaidCtx;
import jp.revati.skyabyss.trial.raid.RaidRoom;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

// 開発・撮影 (OP): 雷翼のレイドの部屋 (SR1〜SR6) と中ボスの間 (SRM) を、順路なしで建てる。/skystormraid show SR1..SR6|SRM|off、/skystormraid exit (出口の戸を開ける)
// 部屋は自己テストと同じ場所 (x = -5000 / -4800 / -4600 / -4400 / -4200 / -4000、SRM は -5200。y 150、z 5000)。入口の戸は開けておく (撮影で広間が見えるように)。
// 動かすのは SR4・SR5・SR6 だけ (人は参加者にならないので、SR4 の柱は仮の目標 (広間を回る点) を追う)。SR1〜SR3・SRM は建てて置くだけ
@EventBusSubscriber(modid = SkyAbyss.MODID)
public final class StormRaidDemo {
    private StormRaidDemo() {
    }

    private static RaidCtx ctx;
    private static RaidRoom room;
    private static ServerLevel level;
    private static int ticks;

    @SubscribeEvent
    static void onRegisterCommands(RegisterCommandsEvent event) {
        event.getDispatcher().register(Commands.literal("skystormraid").requires(s -> s.hasPermission(2))
                .then(Commands.literal("off").executes(c -> {
                    stop();
                    return 1;
                }))
                .then(Commands.literal("exit").executes(c -> {
                    if (room != null && ctx != null) {
                        jp.revati.skyabyss.trial.raid.RaidKit.setGate(ctx, ctx.cell().exitGate(), true);
                        StormRoomDeco.exitLit(ctx, true);
                    }
                    return 1;
                }))
                .then(Commands.literal("show").then(Commands.argument("id", StringArgumentType.word()).executes(c -> {
                    show(c.getSource().getLevel(), StringArgumentType.getString(c, "id"));
                    return 1;
                }))));
    }

    private static void stop() {
        if (room != null && ctx != null) {
            room.end(ctx);
            ctx.clearMobs();
        }
        room = null;
        ctx = null;
        releaseForced();
    }

    // show で読み込んだままにした塊。次の show と off で外す (外し忘れると、その世界で読み込まれ続ける)
    private static final java.util.List<net.minecraft.world.level.ChunkPos> FORCED = new java.util.ArrayList<>();
    private static ServerLevel forcedIn;

    private static void force(ServerLevel lv, int cx, int cz) {
        if (lv.setChunkForced(cx, cz, true)) {
            forcedIn = lv;
            FORCED.add(new net.minecraft.world.level.ChunkPos(cx, cz));
        }
    }

    private static void releaseForced() {
        if (forcedIn != null) {
            for (net.minecraft.world.level.ChunkPos c : FORCED) {
                forcedIn.setChunkForced(c.x, c.z, false);
            }
        }
        FORCED.clear();
        forcedIn = null;
    }

    private static void show(ServerLevel lv, String id) {
        stop();
        level = lv;
        int x = switch (id) {
            case "SR1" -> -4600;
            case "SR2" -> -4800;
            case "SR3" -> -5000;
            case "SRM" -> -5200;
            case "SR4" -> -4400;
            case "SR5" -> -4200;
            default -> -4000;
        };
        for (int cx = (x - 24) >> 4; cx <= (x + 24) >> 4; cx++) {
            for (int cz = (5000 - 40) >> 4; cz <= (5000 + 40) >> 4; cz++) {
                force(lv, cx, cz);
            }
        }
        try {
            Constructor<?> k = RaidCtx.class.getDeclaredConstructors()[0];
            k.setAccessible(true);
            ctx = (RaidCtx) k.newInstance(lv, UUID.randomUUID(), Titans.THUNDER_WING, id, 1, 1, new BlockPos(x, 150, 5000), 20261023L);
        } catch (ReflectiveOperationException e) {
            throw new IllegalStateException(e);
        }
        room = switch (id) {
            case "SR1" -> new FeatherCarry();
            case "SR2" -> new CircuitRoom();
            case "SR3" -> new ChargeChain();
            case "SRM" -> new jp.revati.skyabyss.trial.raid.mid.StormMidRoom();
            case "SR4" -> new ColumnChase();
            case "SR5" -> new BeatTiles();
            default -> new EyeAdvance();
        };
        room.build(ctx);
        jp.revati.skyabyss.trial.raid.RaidKit.setGate(ctx, ctx.cell().entryGate(), true);
        if (!(jp.revati.skyabyss.trial.raid.mid.FightBossRoom.unwrap(room) instanceof ChargeChain) && !"SRM".equals(id)) {
            room.start(ctx);
        }
        ticks = 0;
    }

    @SubscribeEvent
    static void onTick(ServerTickEvent.Post event) {
        if (room == null || ctx == null) {
            return;
        }
        ticks++;
        if (room instanceof ColumnChase c) {
            double a = ticks * 0.012;
            c.update(ctx, List.of(new double[] {ctx.origin().getX() + 0.5 + Math.cos(a) * 9, ctx.origin().getZ() + 0.5 + Math.sin(a) * 6}));
        } else if (room instanceof BeatTiles b) {
            b.advance(ctx, new boolean[BeatTiles.N * BeatTiles.N]);
        } else if (jp.revati.skyabyss.trial.raid.mid.FightBossRoom.unwrap(room) instanceof EyeAdvance) {
            room.tick(ctx);
        }
    }
}
