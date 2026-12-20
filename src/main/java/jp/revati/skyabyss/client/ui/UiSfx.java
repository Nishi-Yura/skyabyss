package jp.revati.skyabyss.client.ui;

import java.util.Set;

import jp.revati.skyabyss.SkyAbyss;
import jp.revati.skyabyss.registry.MobSounds;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvent;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ScreenEvent;
import net.neoforged.neoforge.client.event.sound.PlaySoundEvent;

// 画面の音 (tools/gen/lumina の ui_*)。自分で音を鳴らしていなかった画面に、開け閉め・押し・欄・輪の音をまとめて付ける。
// 画面ごとの音 (店・町の案内などが自分で鳴らす音) はそのまま。Mod の画面のバニラのボタンの「カチ」も Mod の音にする
@EventBusSubscriber(modid = SkyAbyss.MODID, value = Dist.CLIENT)
public final class UiSfx {
    // 音のなかった画面 (場面の画面・読み込みの画面は除く)
    static final Set<String> QUIET = Set.of("BoxPouchScreen", "CircuitCampScreen", "TradeScreen", "GlassChestScreen",
            "SkyInventoryScreen", "MountNameScreen", "MountShopScreen", "NoticeLogScreen", "PouchWheelScreen", "RebirthScreen",
            "SoulScreen", "RecordsHubScreen", "RouteBoonScreen", "WheelScreen");
    static final Set<String> WHEELS = Set.of("PouchWheelScreen", "WheelScreen");
    static final ResourceLocation VANILLA_CLICK = ResourceLocation.withDefaultNamespace("ui.button.click");

    private UiSfx() {
    }

    static boolean quiet(Screen s) {
        return s != null && QUIET.contains(s.getClass().getSimpleName());
    }

    public static void play(SoundEvent ev, float pitch, float volume) {
        Minecraft.getInstance().getSoundManager().play(SimpleSoundInstance.forUI(ev, pitch, volume));
    }

    @SubscribeEvent
    static void onOpen(ScreenEvent.Opening event) {
        Screen now = event.getNewScreen();
        if (quiet(now) && !quiet(event.getCurrentScreen())) {
            play(MobSounds.UI_OPEN.get(), WHEELS.contains(now.getClass().getSimpleName()) ? 1.25f : 1.0f, 0.7f);
        }
    }

    @SubscribeEvent
    static void onClose(ScreenEvent.Closing event) {
        if (quiet(event.getScreen())) {
            play(MobSounds.UI_CLOSE.get(), 1.0f, 0.6f);
        }
    }

    @SubscribeEvent
    static void onPress(ScreenEvent.MouseButtonPressed.Post event) {
        Screen s = event.getScreen();
        if (!quiet(s) || !event.wasClickHandled()) {
            return;
        }
        if (s instanceof AbstractContainerScreen<?>) {
            play(MobSounds.UI_SLOT.get(), 0.95f + 0.1f * java.util.concurrent.ThreadLocalRandom.current().nextFloat(), 0.45f);
        } else {
            play(MobSounds.UI_CLICK.get(), 1.0f, 0.5f);
        }
    }

    @SubscribeEvent
    static void onScroll(ScreenEvent.MouseScrolled.Post event) {
        if (quiet(event.getScreen()) && WHEELS.contains(event.getScreen().getClass().getSimpleName())) {
            play(MobSounds.UI_WHEEL.get(), 1.0f, 0.45f);
        }
    }

    // Mod の画面のバニラのボタンは Mod の押す音にする
    @SubscribeEvent
    static void onSound(PlaySoundEvent event) {
        if (event.getSound() == null || !VANILLA_CLICK.equals(event.getSound().getLocation())) {
            return;
        }
        Screen s = Minecraft.getInstance().screen;
        if (s != null && s.getClass().getName().startsWith("jp.revati.skyabyss.")) {
            event.setSound(SimpleSoundInstance.forUI(MobSounds.UI_CLICK.get(), 1.0f, 0.5f));
        }
    }
}
