package jp.revati.skyabyss.story;

import java.util.HashMap;
import java.util.Iterator;
import java.util.Map;
import java.util.UUID;

import org.joml.Vector3f;

import jp.revati.skyabyss.SkyAbyss;
import jp.revati.skyabyss.loot.TitanMemoryData;
import jp.revati.skyabyss.notice.Notice;
import jp.revati.skyabyss.progress.Titans;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

// 二つ目の天の鍵の欠片を受け取ったときの「引き合う」演出 (docs/design/14_beta.md の 3.8、00 の 56)。
// 心臓が欠片を渡した所 (TitanLoot・TideLoot・StormLoot・EmberLoot) から received を呼ぶ。受け取った欠片が
// ちょうど 2 つのときだけ、報酬の知らせが落ち着く 3 秒後に: 左右から二つの光が胸の前へ寄り、合わさる所で
// 鍵の音と遠い鼓動が鳴り、余韻の札に説明が出る (始まりの一行は知らせの記録にだけ残る語り)。音と粒はその人にだけ届く。欠片の記録は戻らないので一人一回。
@EventBusSubscriber(modid = SkyAbyss.MODID)
public final class FragmentPull {
    static final int DELAY = 60;          // 報酬の知らせのあと
    static final int DRAW = 30;           // 光が寄るあいだ
    static final int SECOND_LINE = 50;    // 合わさってから 2 行目まで
    private static final String[] TITANS = {Titans.STONE_WHALE, Titans.TIDE_SHELL, Titans.THUNDER_WING, Titans.EMBER};
    private static final ResourceLocation KEY_FORM = ResourceLocation.fromNamespaceAndPath("skyabyss_story", "key_form");
    private static final ResourceLocation DEEP_BEAT = ResourceLocation.fromNamespaceAndPath("skyabyss_story", "deep_beat");
    private static final DustParticleOptions WARM = new DustParticleOptions(new Vector3f(1.0f, 0.86f, 0.56f), 0.7f);
    // 人 → 演出の始まりの tick
    private static final Map<UUID, Integer> RUNNING = new HashMap<>();

    private FragmentPull() {
    }

    // 今までに心臓から受け取った欠片の数 (巨神ごとの記録。天の鍵にしたあとも数は変わらない)
    public static int received(MinecraftServer server, UUID player) {
        TitanMemoryData memory = TitanMemoryData.get(server);
        int n = 0;
        for (String t : TITANS) {
            if (memory.record(player, t).fragment) {
                n++;
            }
        }
        return n;
    }

    // 心臓が欠片を渡した直後に呼ぶ。二つ目のときだけ演出を始める
    public static void received(ServerPlayer player) {
        if (received(player.server, player.getUUID()) == 2) {
            start(player);
        }
    }

    // コマンドと自己テストから: 数えずに始める
    public static void start(ServerPlayer player) {
        RUNNING.put(player.getUUID(), player.server.getTickCount() + DELAY);
    }

    static boolean running(UUID player) {
        return RUNNING.containsKey(player);
    }

    @SubscribeEvent
    static void onTick(ServerTickEvent.Post event) {
        if (RUNNING.isEmpty()) {
            return;
        }
        MinecraftServer server = event.getServer();
        int now = server.getTickCount();
        Iterator<Map.Entry<UUID, Integer>> it = RUNNING.entrySet().iterator();
        while (it.hasNext()) {
            Map.Entry<UUID, Integer> e = it.next();
            int t = now - e.getValue();
            if (t < 0) {
                continue;
            }
            ServerPlayer p = server.getPlayerList().getPlayer(e.getKey());
            if (p == null || t > DRAW + SECOND_LINE) {
                it.remove();
                continue;
            }
            step(p, t);
        }
    }

    private static void step(ServerPlayer p, int t) {
        ServerLevel level = p.serverLevel();
        Vec3 look = p.getLookAngle().multiply(1, 0, 1);
        look = look.lengthSqr() < 1.0e-4 ? new Vec3(0, 0, 1) : look.normalize();
        Vec3 side = new Vec3(-look.z, 0, look.x);
        Vec3 heart = p.getEyePosition().add(0, -0.35, 0).add(look.scale(2.2));   // 一人称で画面の真ん中より少し下
        if (t == 0) {
            Notice.narrate(p, "message.skyabyss.fragment_pull.stir");
        }
        if (t <= DRAW) {
            // 二つの光: 外から胸の前へ、終わりほど速く寄り、少し上下に揺れる
            float k = (float) t / DRAW;
            double off = 1.1 * (1.0 - k * k);
            double bob = 0.08 * Math.sin(t * 0.7);
            for (int s = -1; s <= 1; s += 2) {
                Vec3 at = heart.add(side.scale(s * off)).add(0, s * bob, 0);
                level.sendParticles(p, WARM, true, at.x, at.y, at.z, 1, 0.01, 0.01, 0.01, 0.0);
                if (t % 2 == 0) {
                    level.sendParticles(p, ParticleTypes.END_ROD, true, at.x, at.y, at.z, 1, 0.0, 0.0, 0.0, 0.0);
                }
            }
            if (t == 0) {
                p.playNotifySound(SoundEvent.createVariableRangeEvent(KEY_FORM), SoundSource.PLAYERS, 0.5f, 0.6f);
            }
        }
        if (t == DRAW) {
            // 合わさる: 小さな光の輪と鍵の音、遅れて遠い鼓動
            level.sendParticles(p, ParticleTypes.END_ROD, true, heart.x, heart.y, heart.z, 8, 0.0, 0.0, 0.0, 0.03);
            level.sendParticles(p, WARM, true, heart.x, heart.y, heart.z, 6, 0.08, 0.08, 0.08, 0.0);
            p.playNotifySound(SoundEvent.createVariableRangeEvent(KEY_FORM), SoundSource.PLAYERS, 0.9f, 0.85f);
        }
        if (t == DRAW + 12) {
            p.playNotifySound(SoundEvent.createVariableRangeEvent(DEEP_BEAT), SoundSource.PLAYERS, 0.8f, 0.9f);
        }
        if (t == DRAW + SECOND_LINE) {
            // 語り (NARRATE) は画面に出ない決まりなので、説明は余韻の札 (章の終わりと同じ帯) で出す
            Notice.aftermath(p, Component.translatable("message.skyabyss.fragment_pull.head"), Component.translatable("message.skyabyss.fragment_pull.whole"));
        }
    }

    @SubscribeEvent
    static void onStopped(ServerStoppedEvent event) {
        RUNNING.clear();
    }
}
