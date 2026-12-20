package jp.revati.skyabyss.item.accessory;

import jp.revati.skyabyss.notice.Notice;
import java.util.ArrayList;
import java.util.List;

import jp.revati.skyabyss.ModText;
import jp.revati.skyabyss.SkyAbyss;
import jp.revati.skyabyss.item.GearLevel;
import jp.revati.skyabyss.titan.TitanTravel;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.GameRules;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.living.LivingDropsEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

// 装飾の枠の入口。ほかの担当 (装備の効果、巨神の装備) もここを通す。
//  - worn: 枠に付けていて、必要レベルに届いている品だけが効く (持ち物にあるだけでは効かない)
//  - 護符は B キー (UseCharmPayload) で使う。右クリックで手から枠へ付ける (装飾も同じ)
//  - 死んだとき: 落とさない (枠の中身は copyOnDeath で残る)
//  - 枠を作る前のセーブ: 持ち物にある装飾品を、一度だけ空いた枠へ移す
@EventBusSubscriber(modid = SkyAbyss.MODID)
public final class Accessories {
    private Accessories() {
    }

    public static AccessoryData get(Player player) {
        return player.getData(AccessorySetup.DATA);
    }

    public static void sync(Player player) {
        if (player instanceof ServerPlayer sp && sp.connection != null) {
            sp.syncData(AccessorySetup.DATA);
        }
    }

    public static ItemStack stack(Player player, int index) {
        return get(player).items.get(index);
    }

    // この品を枠に付けていて、力が出ているか
    public static boolean worn(Player player, Item item) {
        for (ItemStack s : get(player).items) {
            if (s.is(item) && GearLevel.meets(player, s)) {
                return true;
            }
        }
        return false;
    }

    // 枠 index にこの品を置けるか: 種類が合う、もう一つの枠に同じ品がない、必要レベルに届いている
    public static boolean canPlace(Player player, AccessoryData data, int index, ItemStack stack) {
        if (stack.isEmpty()) {
            return true;
        }
        if (!(stack.getItem() instanceof Accessory a) || a.accessoryKind() != AccessoryData.kindOf(index)) {
            return false;
        }
        for (int i = 0; i < AccessoryData.SIZE; i++) {
            if (i != index && data.items.get(i).is(stack.getItem())) {
                return false;
            }
        }
        return GearLevel.meets(player, stack);
    }

    // 品の種類に合う枠 (空いている所を先に。なければ同じ種類の最初の枠)。合う枠がなければ -1
    public static int slotFor(Player player, AccessoryData data, ItemStack stack) {
        if (!(stack.getItem() instanceof Accessory a)) {
            return -1;
        }
        int fallback = -1;
        for (int i = 0; i < AccessoryData.SIZE; i++) {
            if (AccessoryData.kindOf(i) != a.accessoryKind()) {
                continue;
            }
            if (data.items.get(i).is(stack.getItem())) {
                // 同じ品が付いている: その枠と入れ替える
                return i;
            }
            if (data.items.get(i).isEmpty()) {
                return i;
            }
            if (fallback < 0) {
                fallback = i;
            }
        }
        return fallback;
    }

    // ---------------------------------------------------------------- 手から枠へ (右クリック)
    // 合う枠へ付け、前に付いていた品を手に戻す。付けられなければ理由を知らせて false
    public static boolean equipFromHand(ServerPlayer player, ItemStack held) {
        AccessoryData data = get(player);
        if (!GearLevel.meets(player, held)) {
            GearLevel.denyMessage(player, held);
            return false;
        }
        int slot = slotFor(player, data, held);
        if (slot < 0) {
            return false;
        }
        ItemStack one = held.copyWithCount(1);
        ItemStack old = data.items.get(slot);
        data.items.set(slot, ItemStack.EMPTY);
        if (!canPlace(player, data, slot, one)) {
            data.items.set(slot, old);
            return false;
        }
        data.items.set(slot, one);
        held.shrink(1);
        if (!old.isEmpty() && !player.getInventory().add(old)) {
            player.drop(old, false);
        }
        sync(player);
        player.level().playSound(null, player.getX(), player.getY(), player.getZ(), jp.revati.skyabyss.registry.SeSounds.ARMOR_EQUIP_CHAIN.value(), SoundSource.PLAYERS, 0.8f, 1.2f);
        AccessoryKind kind = AccessoryData.kindOf(slot);
        Notice.bar(player, ModText.progress("skyabyss_gear.message.equipped." + kind.key, one.getHoverName()));
        return true;
    }

    // ---------------------------------------------------------------- 護符を使う
    public static void useCharm(ServerPlayer player) {
        ItemStack charm = stack(player, AccessoryData.CHARM);
        if (charm.isEmpty() || !(charm.getItem() instanceof Accessory a)) {
            Notice.bar(player, ModText.deny("skyabyss_gear.message.no_charm"));
            return;
        }
        if (!GearLevel.meets(player, charm)) {
            GearLevel.denyMessage(player, charm);
            return;
        }
        if (player.getCooldowns().isOnCooldown(charm.getItem())) {
            int seconds = Math.max(1, Math.round(player.getCooldowns().getCooldownPercent(charm.getItem(), 0) * cooldownTicks(charm) / 20f));
            Notice.bar(player, ModText.deny("skyabyss_gear.message.charm_resting", charm.getHoverName(), seconds));
            return;
        }
        a.activate(player, charm);
    }

    private static int cooldownTicks(ItemStack charm) {
        return charm.getItem() instanceof Accessory a ? a.cooldownTicks() : 20 * 60;
    }

    // ---------------------------------------------------------------- 前のセーブ: 持ち物の装飾品を一度だけ枠へ
    // 移した数を返す。必要レベルに届かない品と、枠が埋まっている品は持ち物に残す
    public static int migrate(ServerPlayer player) {
        AccessoryData data = get(player);
        if (data.migrated) {
            return 0;
        }
        data.migrated = true;
        Inventory inventory = player.getInventory();
        int moved = 0;
        for (int i = 0; i < inventory.getContainerSize(); i++) {
            ItemStack s = inventory.getItem(i);
            if (!(s.getItem() instanceof Accessory)) {
                continue;
            }
            int slot = slotFor(player, data, s);
            if (slot < 0 || !data.items.get(slot).isEmpty() || !canPlace(player, data, slot, s)) {
                continue;
            }
            data.items.set(slot, s.split(1));
            inventory.setItem(i, s);
            moved++;
        }
        if (moved > 0) {
            inventory.setChanged();
            Notice.hint(player, "skyabyss_gear.message.migrated", moved);
        }
        sync(player);
        return moved;
    }

    // ---------------------------------------------------------------- 死んだとき
    // 倒れても落とさない (大事な物は持ったまま。docs/design/40 の 2 章)。枠の中身は AccessorySetup の copyOnDeath でそのまま残る。
    // 足もとへ落とす道 (LivingDropsEvent) は持たない

    @SubscribeEvent
    static void onPlayerTick(PlayerTickEvent.Post event) {
        if (event.getEntity() instanceof ServerPlayer player && player.tickCount % 20 == 11 && !get(player).migrated) {
            migrate(player);
        }
    }

    @SubscribeEvent
    static void onLogin(PlayerEvent.PlayerLoggedInEvent event) {
        sync(event.getEntity());
    }

    @SubscribeEvent
    static void onRespawn(PlayerEvent.PlayerRespawnEvent event) {
        sync(event.getEntity());
    }

    @SubscribeEvent
    static void onChangeDimension(PlayerEvent.PlayerChangedDimensionEvent event) {
        sync(event.getEntity());
    }
}
