package jp.revati.skyabyss.music;

import java.util.List;

import jp.revati.skyabyss.SkyAbyss;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvent;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredRegister;

// BGM の曲の一覧 (docs/design/49)。曲はどれも 1 周で頭へつながるループ (tools/gen/music)。
// 音の名前は music.<id>、ファイルは sounds/music/<id>.ogg (sounds.json で stream)
public final class MusicTracks {
    public static final List<String> ALL = List.of(
            "title", "island", "capital", "meadow",
            "town_whale", "town_tide", "town_storm", "town_ember",
            "field_whale", "field_tide", "field_storm", "field_ember",
            "back", "boss", "heart", "abyss", "moon",
            "dungeon", "tower", "cloudsea", "finale", "slumber", "tale", "epilogue", "awe",
            // 夜の曲 (昼の曲の和音と旋律を借りる。tools/gen/music/night.py)
            "meadow_night", "capital_night", "island_night", "field_whale_night", "field_tide_night", "field_storm_night", "field_ember_night", "town_whale_night", "town_tide_night", "town_storm_night", "town_ember_night");
    // 曲の代わりに鳴る短い合図 (音楽の音量で鳴る): ボスを倒した、倒れた
    public static final List<String> STINGERS = List.of("boss_clear", "player_fall");

    // 地上の土地の番号 (ContinentMap。gen_continent.py の REGION_IDS: meadow, start, whale, tide, storm, ember) → 曲
    public static final String[] REGION_TRACKS = {"meadow", "island", "field_whale", "field_tide", "field_storm", "field_ember"};

    private static final DeferredRegister<SoundEvent> SOUNDS = DeferredRegister.create(Registries.SOUND_EVENT, SkyAbyss.MODID);

    static {
        for (String id : ALL) {
            SOUNDS.register("music." + id, () -> SoundEvent.createVariableRangeEvent(location(id)));
        }
        for (String id : STINGERS) {
            SOUNDS.register(id, () -> SoundEvent.createVariableRangeEvent(stinger(id)));
        }
    }

    private MusicTracks() {
    }

    public static ResourceLocation location(String id) {
        return ResourceLocation.fromNamespaceAndPath(SkyAbyss.MODID, "music." + id);
    }

    public static ResourceLocation stinger(String id) {
        return ResourceLocation.fromNamespaceAndPath(SkyAbyss.MODID, id);
    }

    // 地上の場所 (ContinentAreas の "capital"・"town:<町>"・"region:<番号>") → 曲。分からなければ null
    public static String forArea(String area) {
        if (area == null || area.isEmpty()) {
            return null;
        }
        if (area.equals("capital")) {
            return "capital";
        }
        if (area.startsWith("town:")) {
            String id = "town_" + area.substring(5);
            return ALL.contains(id) ? id : null;
        }
        // 外れの集落は、その土地の町の曲
        if (area.startsWith("hamlet:")) {
            try {
                jp.revati.skyabyss.world.continent.ContinentLayout.Frontier f = jp.revati.skyabyss.world.continent.FrontierHamlets.spot(Integer.parseInt(area.substring(7)));
                String id = f == null ? null : "town_" + f.region();
                return id != null && ALL.contains(id) ? id : null;
            } catch (NumberFormatException e) {
                return null;
            }
        }
        if (area.startsWith("region:")) {
            try {
                int r = Integer.parseInt(area.substring(7));
                return r >= 0 && r < REGION_TRACKS.length ? REGION_TRACKS[r] : null;
            } catch (NumberFormatException e) {
                return null;
            }
        }
        return null;
    }

    public static void register(IEventBus modEventBus) {
        SOUNDS.register(modEventBus);
    }
}
