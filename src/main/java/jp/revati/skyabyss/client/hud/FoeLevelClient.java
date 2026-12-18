package jp.revati.skyabyss.client.hud;

import jp.revati.skyabyss.combat.FoeLevel;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.world.entity.LivingEntity;

// 敵のレベルの受け取りと色 (combat/FoeLevel。docs/design/44 の 8 章)。体の番号 → Lv。世界が替わったら捨てる
public final class FoeLevelClient {
    private static final java.util.Map<Integer, Integer> LEVELS = new java.util.HashMap<>();
    private static ClientLevel of;

    // 色: 自分より 5 以上上は赤、3〜4 上は橙、自分より 4 以上下は灰、ほかは骨色
    public static final int RED = 0xFF6A50;
    public static final int ORANGE = 0xF2A548;
    public static final int GREY = 0x8C909E;
    public static final int BONE = 0xECE6D6;

    private FoeLevelClient() {
    }

    public static void receive(FoeLevel.Payload p) {
        check();
        if (LEVELS.size() > 4096) {
            // もういない体の行だけ捨てる (全部捨てると、見えている敵の Lv が見え直すまで消える)
            ClientLevel level = of;
            if (level == null) {
                LEVELS.clear();
            } else {
                LEVELS.keySet().removeIf(id -> level.getEntity(id) == null);
            }
        }
        LEVELS.put(p.entityId(), p.level());
    }

    private static void check() {
        ClientLevel now = Minecraft.getInstance().level;
        if (now != of) {
            of = now;
            LEVELS.clear();
        }
    }

    // 敵の Lv (知らなければ 0)
    public static int level(LivingEntity e) {
        check();
        Integer lv = LEVELS.get(e.getId());
        return lv == null ? 0 : lv;
    }

    public static int playerLevel() {
        Minecraft mc = Minecraft.getInstance();
        return mc.player == null ? 1 : jp.revati.skyabyss.rpg.Growth.get(mc.player).level;
    }

    // Lv の字の色 (RGB)
    public static int color(int foe) {
        int d = foe - playerLevel();
        if (d >= 5) {
            return RED;
        }
        if (d >= 3) {
            return ORANGE;
        }
        if (d <= -4) {
            return GREY;
        }
        return BONE;
    }
}
