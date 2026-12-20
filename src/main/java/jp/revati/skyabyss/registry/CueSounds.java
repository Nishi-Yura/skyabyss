package jp.revati.skyabyss.registry;

import jp.revati.skyabyss.SkyAbyss;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvent;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

// 場面ごとの短い合図 (docs/design/49 の 3 章の終わり)。音は tools/gen/lumina (se_map の cue_*) で作る。
// いままでレベルアップと「挑戦の達成」の音を使い回していた所を、場面ごとに別の動機に分ける。
public final class CueSounds {
    private static final DeferredRegister<SoundEvent> SOUNDS = DeferredRegister.create(Registries.SOUND_EVENT, SkyAbyss.MODID);

    // 見どころを初めて見つけた (ハープの上りとチェレスタ)
    public static final DeferredHolder<SoundEvent, SoundEvent> DISCOVER = register("cue_discover");
    // まれな魚が釣れた (水しぶきとグロッケン)
    public static final DeferredHolder<SoundEvent, SoundEvent> FISH_RARE = register("cue_fish_rare");
    // 叙事の装備を得た (ハープとホルンの五度)
    public static final DeferredHolder<SoundEvent, SoundEvent> LOOT_EPIC = register("cue_loot_epic");
    // 英雄・伝説・専用の装備を得た (合唱とトランペットの「上がる」)
    public static final DeferredHolder<SoundEvent, SoundEvent> LOOT_HEROIC = register("cue_loot_heroic");
    // ダンジョンを踏破した (ティンパニとホルン)
    public static final DeferredHolder<SoundEvent, SoundEvent> DUNGEON_CLEAR = register("cue_dungeon_clear");
    // ダンジョンから地上へ戻る (風とハープの下り)
    public static final DeferredHolder<SoundEvent, SoundEvent> DUNGEON_EXIT = register("cue_dungeon_exit");
    // 巡りの課題を一つ済ませた (ダルシマーの三つの音)
    public static final DeferredHolder<SoundEvent, SoundEvent> TASK_DONE = register("cue_task_done");
    // 町の案内の一歩 (口笛)
    public static final DeferredHolder<SoundEvent, SoundEvent> TOUR_STEP = register("cue_tour_step");
    // 試練へ発つ (和太鼓とホルンの呼び声)
    public static final DeferredHolder<SoundEvent, SoundEvent> TRIAL_GO = register("cue_trial_go");
    // 転生 (合唱と鐘)
    public static final DeferredHolder<SoundEvent, SoundEvent> REBIRTH = register("cue_rebirth");

    private CueSounds() {
    }

    private static DeferredHolder<SoundEvent, SoundEvent> register(String name) {
        return SOUNDS.register(name, () -> SoundEvent.createVariableRangeEvent(ResourceLocation.fromNamespaceAndPath(SkyAbyss.MODID, name)));
    }

    public static void register(IEventBus modEventBus) {
        SOUNDS.register(modEventBus);
    }
}
