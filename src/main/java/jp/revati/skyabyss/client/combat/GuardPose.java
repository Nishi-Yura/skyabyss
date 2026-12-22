package jp.revati.skyabyss.client.combat;

import java.util.HashMap;
import java.util.Map;

import jp.revati.skyabyss.SkyAbyss;
import jp.revati.skyabyss.combat.Guard;
import net.minecraft.client.Minecraft;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent;

// 構えの姿 (docs/design/47 の 1.1)。サーバーの Guard.Shown を覚えて、構えへの混ぜ具合 (0..1) を IN tick で上げ、OUT tick で下げる。
//   三人称の腕は client/weapon/WeaponArmPoses、一人称の手元は client/weapon/WeaponClient がこれを読む。
//   自分の構えもサーバーの返事で見せる (構えの崩れ・構え直しの待ちで解けたら、姿も解ける)
@EventBusSubscriber(modid = SkyAbyss.MODID, value = Dist.CLIENT)
public final class GuardPose {
    public static final float IN = 3f;
    public static final float OUT = 4f;

    // entityId -> {構えているか (1/0), 変わった tick}
    private static final Map<Integer, long[]> SHOWN = new HashMap<>();

    private GuardPose() {
    }

    public static void receive(Guard.Shown p) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) {
            return;
        }
        if (mc.player != null && p.entityId() == mc.player.getId()) {
            SERVER_SELF = p.on();
        }
        put(p.entityId(), p.on(), mc.level.getGameTime());
    }

    // 自分の構えは押した・放した瞬間に姿へ出す (サーバーの返事を待つと遅れる)。受けなかったときは receive が解く
    public static void local(Entity self, boolean on) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level != null && self != null) {
            put(self.getId(), on, mc.level.getGameTime());
        }
    }

    static void put(int id, boolean on, long now) {
        long[] prev = SHOWN.get(id);
        if (prev != null && (prev[0] == 1) == on) {
            return;
        }
        int entityId = id;
        // 混ぜている途中で向きが変わったら、今の混ぜ具合から続ける
        float from = prev == null ? 0f : weightAt(prev, now, 0f);
        long start = on ? now - Math.round(from * IN) : now - Math.round((1f - from) * OUT);
        SHOWN.put(entityId, new long[] {on ? 1 : 0, start});
    }

    // 自分がサーバーで構えているか (サーバーの返事)
    private static boolean SERVER_SELF;

    public static boolean serverOn(Entity e) {
        return SERVER_SELF;
    }

    // 構えの混ぜ具合 (0 = 普段の構え、1 = 構えきった)
    public static float weight(Entity e, float partial) {
        Minecraft mc = Minecraft.getInstance();
        long[] s = e == null || mc.level == null ? null : SHOWN.get(e.getId());
        if (s == null) {
            return 0f;
        }
        float w = weightAt(s, mc.level.getGameTime(), partial);
        if (s[0] == 0 && w <= 0f) {
            SHOWN.remove(e.getId());
        }
        return w;
    }

    static float weightAt(long[] s, long now, float partial) {
        float t = now - s[1] + partial;
        float k = s[0] == 1 ? Mth.clamp(t / IN, 0f, 1f) : 1f - Mth.clamp(t / OUT, 0f, 1f);
        // ゆるく入ってゆるく止まる
        return k * k * (3f - 2f * k);
    }

    @SubscribeEvent
    static void onLogout(ClientPlayerNetworkEvent.LoggingOut event) {
        SHOWN.clear();
        SERVER_SELF = false;
    }
}
