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
                        })))));
    }
}
