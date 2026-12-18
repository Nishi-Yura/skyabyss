package jp.revati.skyabyss.facility;

import javax.annotation.Nullable;

import jp.revati.skyabyss.world.continent.ContinentMap;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;

// 店の画面の場所の皮 (client/ui/PlaceSkin のキー)。店主の立つ土地で決める (docs/review/ui_o3/O3.md の 2 章)。
// 巨神の背・深淵・月・雲海は次元で、大陸の上は土地 (ContinentMap の region) で。
public final class ShopPlace {
    private ShopPlace() {
    }

    public static String of(ServerPlayer player, @Nullable Entity npc) {
        Entity at = npc != null ? npc : player;
        return of(at.level().dimension().location().getPath(), at.getBlockX(), at.getBlockZ());
    }

    // 次元の名前 (path) と大陸の上の場所から。クライアントの画面 (頼みの帳など、話し相手のいない画面) も同じ決め方を使う
    public static String of(String dim, int x, int z) {
        switch (dim) {
            case "titan_back":
                return "whale_back";
            case "tide_back":
                return "tide_back";
            case "storm_back":
                return "storm_back";
            case "ember_back":
                return "ember_back";
            case "abyss":
            case "dungeon":
            case "tower":
                return "abyss";
            case "moon":
                return "moon";
            case "cloudsea":
                return "cloud_sea";
            default:
                break;
        }
        ContinentMap map = ContinentMap.get();
        int region = map.inside(x, z) ? map.region(x, z) : ContinentMap.MEADOW;
        return switch (region) {
            case ContinentMap.WHALE -> "whale_town";
            case ContinentMap.TIDE -> "tide_port";
            case ContinentMap.STORM -> "storm_village";
            case ContinentMap.EMBER -> "ember_village";
            default -> "capital";
        };
    }
}
