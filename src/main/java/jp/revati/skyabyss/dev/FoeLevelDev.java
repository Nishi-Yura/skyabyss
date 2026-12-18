package jp.revati.skyabyss.dev;

import com.mojang.brigadier.arguments.IntegerArgumentType;
import jp.revati.skyabyss.SkyAbyss;
import net.minecraft.commands.Commands;
import net.minecraft.commands.arguments.EntityArgument;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.fml.loading.FMLEnvironment;
import net.neoforged.neoforge.event.RegisterCommandsEvent;

// 開発用: /skyabyss dev levelscale <対象> <想定の Lv>
// 入る人のレベルに合わせた硬さ (combat/LevelScale) を、対象のまわり 64 の人の平均のレベルでその場で掛ける (主の Lv の撮影・確かめ用)。
// /skyabyss dev foelevel <対象> : 敵の Lv と個体差・体力の倍率を返事に出す
// /skyabyss dev foeland <土地の番号 0〜5> <near|far> : その土地の、町から 150〜400 (near) か外れの帯 (far) の地面へ飛ぶ (土地の基準の Lv の撮影用)
@EventBusSubscriber(modid = SkyAbyss.MODID)
public final class FoeLevelDev {
    private FoeLevelDev() {
    }

    @SubscribeEvent
    static void onRegisterCommands(RegisterCommandsEvent event) {
        if (FMLEnvironment.production) {
            return;
        }
        event.getDispatcher().register(Commands.literal(SkyAbyss.MODID).requires(s -> s.hasPermission(2))
                .then(Commands.literal("dev")
                        .then(Commands.literal("levelscale").then(Commands.argument("targets", EntityArgument.entities())
                                .then(Commands.argument("design", IntegerArgumentType.integer(1, 99)).executes(ctx -> {
                                    int n = 0;
                                    for (Entity e : EntityArgument.getEntities(ctx, "targets")) {
                                        if (e instanceof LivingEntity le) {
                                            java.util.List<ServerPlayer> near = le.level().getEntitiesOfClass(ServerPlayer.class, le.getBoundingBox().inflate(64));
                                            double k = jp.revati.skyabyss.combat.LevelScale.apply(le, IntegerArgumentType.getInteger(ctx, "design"), near);
                                            int lv = jp.revati.skyabyss.combat.FoeLevel.level(le);
                                            ctx.getSource().sendSuccess(() -> Component.literal(String.format(java.util.Locale.ROOT, "level scale x%.2f -> Lv %d", k, lv)), false);
                                            n++;
                                        }
                                    }
                                    return n;
                                }))))
                        .then(Commands.literal("foeland").then(Commands.argument("region", IntegerArgumentType.integer(0, 5))
                                .then(Commands.argument("band", com.mojang.brigadier.arguments.StringArgumentType.word()).executes(ctx -> {
                                    ServerPlayer p = ctx.getSource().getPlayerOrException();
                                    int region = IntegerArgumentType.getInteger(ctx, "region");
                                    boolean far = com.mojang.brigadier.arguments.StringArgumentType.getString(ctx, "band").equals("far");
                                    var map = jp.revati.skyabyss.world.continent.ContinentMap.get();
                                    var level = p.server.overworld();
                                    for (int r = 0; r < 6000; r += 24) {
                                        for (int a = 0; a < 360; a += 9) {
                                            int x = (int) (r * Math.cos(Math.toRadians(a)));
                                            int z = (int) (r * Math.sin(Math.toRadians(a)));
                                            if (!map.inside(x, z) || map.region(x, z) != region) {
                                                continue;
                                            }
                                            double d = jp.revati.skyabyss.world.continent.FrontierBand.townDistance(x, z);
                                            if (far ? d < jp.revati.skyabyss.world.continent.FrontierBand.FAR + 80 : d < 150 || d > 400) {
                                                continue;
                                            }
                                            level.getChunk(x >> 4, z >> 4);
                                            int y = level.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z);
                                            // 水の上や海の底は避ける (乾いた地面だけ)
                                            if (y <= level.getSeaLevel() + 1 || !level.getFluidState(new net.minecraft.core.BlockPos(x, y - 1, z)).isEmpty()) {
                                                continue;
                                            }
                                            p.teleportTo(level, x + 0.5, y, z + 0.5, 0f, 10f);
                                            final int fx = x, fy = y, fz = z;
                                            ctx.getSource().sendSuccess(() -> Component.literal("foeland " + region + " " + (far ? "far" : "near") + " at " + fx + " " + fy + " " + fz
                                                    + " (town " + Math.round(d) + ")"), false);
                                            return 1;
                                        }
                                    }
                                    ctx.getSource().sendFailure(Component.literal("no place found"));
                                    return 0;
                                }))))
                        .then(Commands.literal("foelevel").then(Commands.argument("targets", EntityArgument.entities()).executes(ctx -> {
                            int n = 0;
                            for (Entity e : EntityArgument.getEntities(ctx, "targets")) {
                                if (e instanceof LivingEntity le) {
                                    int lv = jp.revati.skyabyss.combat.FoeLevel.level(le);
                                    int d = jp.revati.skyabyss.combat.FoeLevel.offset(le);
                                    String msg = String.format(java.util.Locale.ROOT, "%s Lv %d (offset %+d) hp %.1f attack x%.3f xp x%.2f",
                                            e.getType().toShortString(), lv, d, le.getMaxHealth(), jp.revati.skyabyss.combat.FoeLevel.attack(le),
                                            jp.revati.skyabyss.combat.FoeLevel.xp(le));
                                    ctx.getSource().sendSuccess(() -> Component.literal(msg), false);
                                    n++;
                                }
                            }
                            return n;
                        })))
                        // 群れの頭にする (RegionSpawner.lead と同じ: 体力 x1.5・金の名札・Lv は基準 +3)
                        .then(Commands.literal("foelead").then(Commands.argument("targets", EntityArgument.entities()).executes(ctx -> {
                            int n = 0;
                            for (Entity e : EntityArgument.getEntities(ctx, "targets")) {
                                if (e instanceof net.minecraft.world.entity.Mob m) {
                                    jp.revati.skyabyss.world.continent.RegionSpawner.lead(m);
                                    n++;
                                }
                            }
                            return n;
                        })))));
    }
}
