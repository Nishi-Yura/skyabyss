package jp.revati.skyabyss.facility;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.CopyOnWriteArrayList;

import org.jetbrains.annotations.Nullable;

import jp.revati.skyabyss.SkyAbyss;
import jp.revati.skyabyss.facility.guild.GuildService;
import jp.revati.skyabyss.notice.Notice;
import jp.revati.skyabyss.npc.NpcEntity;
import jp.revati.skyabyss.opening.OpeningSites;
import jp.revati.skyabyss.progress.Titans;
import jp.revati.skyabyss.titan.travel.TitanCalls;
import jp.revati.skyabyss.titan.young.YoungCarriers;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.BedBlock;

// 係の人の会話から開く施設の働き (会話の結果 {"type": "facility", "open": ...}。quest/Action が呼ぶ)。
//   shop     : 店 (shop を書けばその店、書かなければ係の人の役の店)
//   stash    : 預かり所 (StashMenu)
//   inn_rest : 宿で目覚める場所を、宿の寝台 (印 inn_bed) にする
//   rumor    : 宿の噂 (町のクエストの入口。InnRumors に足した出どころ → なければ章ごとの決まった噂)
//   perch    : 止まり木の番が巨神の子を呼ぶ (笛と同じ決まり。出会った巨神の子から)
//   map      : 旅の地図 (M) を開く
//   guild    : ギルドの画面
//   guild_storage : ギルドの倉庫 (GuildStorage)
//   respec_quote / respec_skills / respec_skills_coins : 訓練場の師範の振り直し (TrainingMaster)
//   job_room : 職の間 (職を替える画面。JobChoice.openRoom。docs/design/48 の 3 章)
//   key_offer / key_return : 社の祭司。鍵の間に欠片を納める / 返してもらう (KeyRoom)
//   records   : 砦の老兵の試練の記録 (KeepRecords → client RecordsScreen)
//   brew_lesson : 薬師が醸造を教える (四章。手ほどきの品を一度だけ)
//   mount_shop : 厩舎の番。乗り物の店の画面 (mount/MountService。docs/design/38)
//   trade     : 取引所の番。取引所の画面 (trade/TradeService。番の前なので出す・申請ができる)
//   boxes     : 封切り師。封の箱の画面 (loot/box/BoxService。docs/design/52)
//   buyback   : 封切り師の買い取り。装備を鐘銭に (Buyback。店の画面を売るだけで開く)
//   tower_desk / tower_shop / tower_records : 塔守。あいだの塔の受付の一覧・塔の店・記録の板 (tower/TowerDesk)
//   guide     : 都の案内人。施設の一覧の画面 → 選んだ施設の戸まで灯りの道 (TownGuide)
//   fish_order : 食べ物屋。今日と今週の魚の注文を見せ、持っていれば納める (fishing/FishOrders)
//   dungeon_mood : 土地の町の案内人。その土地のダンジョンの今日の様子を一行 (dungeon/DungeonMood)
//   powder    : 町の鍛冶師。粉を差す・外す・合わせるだけの炉の画面 (forge/ResonanceForgeMenu.openPowder。docs/design/41 の 3)
public final class FacilityActions {
    public static final java.util.Set<String> OPENS = java.util.Set.of("shop", "stash", "inn_rest", "rumor", "perch", "map", "guild",
            "guild_storage", "respec_quote", "respec_skills", "respec_skills_coins", "job_room",
            "key_offer", "key_return", "stash_2", "stash_3", "stash_4", "stash_buy", "forge_full", "records", "brew_lesson", "trade", "mount_shop", "guide", "boxes", "buyback", "tower_desk", "tower_shop", "tower_records", "secret_arts", "circuit", "circuit_start", "journal", "look", "fishing_board", "powder", "dungeon_mood", "fish_order", "shrine_go", "shrine_board", "shrine_vow");

    private FacilityActions() {
    }

    public static void run(ServerPlayer player, @Nullable NpcEntity npc, String open, @Nullable String shop) {
        switch (open) {
            case "shop" -> {
                String id = shop;
                if (id == null && npc instanceof AttendantEntity a && a.attendantRole() != null) {
                    id = a.attendantRole().shop;
                }
                if (id != null) {
                    ShopService.open(player, id, npc);
                }
            }
            case "stash" -> StashMenu.open(player, npc);
            // 買い足した頁 (StashData.PAGES)
            case "stash_2" -> StashMenu.open(player, npc, 2);
            case "stash_3" -> StashMenu.open(player, npc, 3);
            case "stash_4" -> StashMenu.open(player, npc, 4);
            case "stash_buy" -> StashMenu.buyPage(player);
            // 鍛冶師の「炉のこと」: どの町の鍛冶師からも、共鳴の炉の画面 (鍛える・粉・交換) をそのまま開く
            case "forge_full" -> {
                if (npc != null) {
                    player.openMenu(new net.minecraft.world.SimpleMenuProvider((id, inv, pl) -> new jp.revati.skyabyss.forge.ResonanceForgeMenu(id, inv,
                            net.minecraft.world.inventory.ContainerLevelAccess.create(player.level(), npc.blockPosition()), npc, false),
                            net.minecraft.network.chat.Component.translatable("block.skyabyss.resonance_forge")));
                }
            }
            case "inn_rest" -> innRest(player, npc);
            case "rumor" -> rumor(player);
            case "perch" -> perchCall(player);
            // 地上の巨神の祠の祭司 (titan/shrine/TitanShrine): 仲間と順路へ渡る・祠の記録・誓い
            case "shrine_go" -> jp.revati.skyabyss.titan.shrine.TitanShrine.ask(player);
            case "shrine_board" -> {
                String t = jp.revati.skyabyss.titan.shrine.TitanShrine.shrineNear(player, jp.revati.skyabyss.titan.shrine.TitanShrine.PRIEST_REACH);
                if (t != null) {
                    jp.revati.skyabyss.trial.TrialBoard.open(player, t);
                }
            }
            case "shrine_vow" -> {
                String t = jp.revati.skyabyss.titan.shrine.TitanShrine.shrineNear(player, jp.revati.skyabyss.titan.shrine.TitanShrine.PRIEST_REACH);
                if (t != null) {
                    jp.revati.skyabyss.titan.vow.VowCommands.show(player, t);
                }
            }
            case "map" -> ShopService.send(player, new FacilityNetwork.OpenMap());
            case "guild" -> GuildService.open(player, npc);
            case "guild_storage" -> jp.revati.skyabyss.facility.guild.GuildStorage.open(player, npc);
            case "respec_quote" -> TrainingMaster.quote(player);
            case "job_room" -> jp.revati.skyabyss.rpg.skill.JobChoice.openRoom(player);
            case "respec_skills" -> TrainingMaster.respec(player, false, false);
            case "respec_skills_coins" -> TrainingMaster.respec(player, false, true);
            case "key_offer" -> KeyRoom.offerAll(player);
            case "key_return" -> KeyRoom.giveBack(player);
            // 記録の間の老兵・塔守・食べ物屋・旅の番の板は、一つの記録の画面のその頁を開く (record/RecordsHub。2026-11-05 の ct_records)
            case "records" -> jp.revati.skyabyss.record.RecordsHub.open(player, jp.revati.skyabyss.record.RecordsHub.CLEAR);
            case "brew_lesson" -> brewLesson(player);
            case "trade" -> jp.revati.skyabyss.facility.trade.TradeService.open(player, npc);
            case "mount_shop" -> jp.revati.skyabyss.mount.MountService.open(player, npc);
            case "guide" -> TownGuide.openMenu(player);
            case "boxes" -> jp.revati.skyabyss.loot.box.BoxService.open(player, npc);
            case "buyback" -> ShopService.open(player, Buyback.ID, npc);
            case "tower_desk" -> jp.revati.skyabyss.tower.TowerDesk.menu(player);
            case "tower_shop" -> jp.revati.skyabyss.tower.TowerDesk.openShop(player);
            case "tower_records" -> jp.revati.skyabyss.record.RecordsHub.open(player, jp.revati.skyabyss.record.RecordsHub.TOWER);
            case "secret_arts" -> {
                jp.revati.skyabyss.rpg.skill.SecretArts.menu(player);
                jp.revati.skyabyss.endgame.ChatMenus.open(player);
            }
            case "circuit" -> jp.revati.skyabyss.endgame.Circuits.offer(player);
            case "circuit_start" -> jp.revati.skyabyss.endgame.Circuits.startFromGuide(player);
            case "journal" -> {
                jp.revati.skyabyss.endgame.RegionFame.show(player);
                jp.revati.skyabyss.endgame.ChatMenus.open(player);
            }
            case "fishing_board" -> jp.revati.skyabyss.record.RecordsHub.open(player, jp.revati.skyabyss.record.RecordsHub.FISHING);
            // 町の鍛冶師: 粉を差す・外す・合わせるだけの炉の画面 (2026-11-05 の粉と炉の頁 1-4)
            case "powder" -> {
                if (npc != null) {
                    jp.revati.skyabyss.forge.ResonanceForgeMenu.openPowder(player, npc);
                }
            }
            // 土地の町の案内人: その土地のダンジョンの今日の様子 (dungeon/DungeonMood)
            case "dungeon_mood" -> jp.revati.skyabyss.dungeon.DungeonMood.tell(player, npc);
            // 食べ物屋: 魚の注文を見る・納める (fishing/FishOrders)
            case "fish_order" -> jp.revati.skyabyss.fishing.FishOrders.talk(player, npc);
            case "look" -> {
                jp.revati.skyabyss.endgame.Looks.menu(player);
                jp.revati.skyabyss.endgame.ChatMenus.open(player);
            }
            default -> SkyAbyss.LOGGER.warn("[facility] unknown open {}", open);
        }
    }

    // ---------------------------------------------------------------- 宿
    // 宿の寝台の印 (いちばん近いもの。都と土地の町)。印がなければ宿の女将の足もと
    @Nullable
    public static BlockPos innBed(ServerPlayer player, @Nullable NpcEntity npc) {
        Map<String, BlockPos> beds = OpeningSites.shelterExtras(player.server, Attendants.INN_BED);
        BlockPos from = npc != null ? npc.blockPosition() : player.blockPosition();
        BlockPos best = null;
        // 都の宿と、天と淵の大陸の土地の町の宿 (話している宿の主人にいちばん近い寝台)
        List<BlockPos> all = new java.util.ArrayList<>(beds.values());
        all.addAll(jp.revati.skyabyss.world.continent.ContinentTowns.innBeds(player.server));
        for (BlockPos b : all) {
            if (best == null || b.distSqr(from) < best.distSqr(from)) {
                best = b;
            }
        }
        if (best == null && npc != null) {
            best = npc.home() != null ? npc.home() : npc.blockPosition();
        }
        return best;
    }

    // 宿を寝る場所に決めた人が起きる (復活する) とき、その町の真ん中に立たせる。宿の寝台に決めていなければ null。
    // 都は鐘のそば、土地の町と外れの集落は井戸の脇の休み場 ("rest")。2026-11-08 の声「全部の街、宿登録したら、その町の真ん中に出るようにして」
    // (前は都の宿だけで、土地の町の宿では宿の寝台で起きていた)
    @Nullable
    public static net.minecraft.world.phys.Vec3 plazaSpotFor(ServerPlayer player) {
        BlockPos home = player.getRespawnPosition();
        if (home == null || player.getRespawnDimension() != Level.OVERWORLD) {
            return null;
        }
        BlockPos centre = innCentre(player.server, home);
        if (centre == null) {
            return null;
        }
        net.minecraft.server.level.ServerLevel level = player.server.overworld();
        for (int r = 1; r <= 5; r++) {
            for (int dx = -r; dx <= r; dx++) {
                for (int dz = -r; dz <= r; dz++) {
                    if (Math.max(Math.abs(dx), Math.abs(dz)) != r) {
                        continue;
                    }
                    for (int dy = 2; dy >= -3; dy--) {
                        BlockPos at = centre.offset(dx, dy, dz);
                        if (level.getBlockState(at).isAir() && level.getBlockState(at.above()).isAir() && level.getBlockState(at.below()).isSolid()) {
                            return net.minecraft.world.phys.Vec3.atBottomCenterOf(at);
                        }
                    }
                }
            }
        }
        return net.minecraft.world.phys.Vec3.atBottomCenterOf(centre.above());
    }

    // 寝台 home がどこかの宿のものなら、その町の真ん中。宿のものでなければ null
    @Nullable
    public static BlockPos innCentre(net.minecraft.server.MinecraftServer server, BlockPos home) {
        for (BlockPos b : OpeningSites.shelterExtras(server, Attendants.INN_BED).values()) {
            if (b.distSqr(home) <= 9) {
                return OpeningSites.bell(server).orElse(OpeningSites.shelter(server).orElse(null));
            }
        }
        jp.revati.skyabyss.opening.site.SiteData data = jp.revati.skyabyss.opening.site.SiteData.get(server.overworld());
        for (String kind : new String[] {jp.revati.skyabyss.world.continent.ContinentTowns.KIND, jp.revati.skyabyss.world.continent.FrontierHamlets.KIND}) {
            for (jp.revati.skyabyss.opening.site.SiteData.Entry e : data.entries(kind)) {
                BlockPos b = e.extra(Attendants.INN_BED);
                if (e.built && b != null && b.distSqr(home) <= 9) {
                    BlockPos rest = e.extra("rest");
                    return rest != null ? rest : e.pos;
                }
            }
        }
        return null;
    }

    public static boolean innRest(ServerPlayer player, @Nullable NpcEntity npc) {
        BlockPos bed = innBed(player, npc);
        if (bed == null) {
            return false;
        }
        // 印が寝台の上なら寝台そのもの、そうでなければその場所に (forced = 寝台がなくても目覚める)
        boolean isBed = player.serverLevel().getBlockState(bed).getBlock() instanceof BedBlock;
        player.setRespawnPosition(Level.OVERWORLD, bed, player.getYRot(), !isBed, false);
        Notice.hint(player, "message.skyabyss.inn.rested");
        // 倒れたあとの弱りは宿で休むと消える (combat/DeathWeakness)
        jp.revati.skyabyss.combat.DeathWeakness.rest(player);
        player.level().playSound(null, player.getX(), player.getY(), player.getZ(), jp.revati.skyabyss.registry.SeSounds.BELL_RESONATE.get(), SoundSource.NEUTRAL, 0.3f, 1.6f);
        return true;
    }

    // ---------------------------------------------------------------- 噂 (町のクエストの入口)
    // 噂の出どころ。町のクエスト (35 の 3.5) が足す。その人に今出せる噂の文があれば返す (なければ null)
    public interface RumorSource {
        @Nullable
        Component rumor(ServerPlayer player);
    }

    private static final List<RumorSource> RUMORS = new CopyOnWriteArrayList<>();
    // 決まった噂の数 (章ごと。lang の message.skyabyss.inn.rumor.ch<章>.<1..N>)
    public static final int FIXED_RUMORS = 3;

    public static void addRumorSource(RumorSource source) {
        RUMORS.add(source);
    }

    public static Component rumorFor(ServerPlayer player) {
        for (RumorSource s : RUMORS) {
            Component c = s.rumor(player);
            if (c != null) {
                return c;
            }
        }
        int ch = Math.min(4, Coins.chapter(player));
        long day = ShopService.day(player);
        int n = (int) Math.floorMod(day + player.getUUID().getLeastSignificantBits(), FIXED_RUMORS) + 1;
        return Component.translatable("message.skyabyss.inn.rumor.ch" + ch + "." + n);
    }

    static void rumor(ServerPlayer player) {
        Notice.hint(player, "message.skyabyss.inn.rumor_head", rumorFor(player));
    }

    // ---------------------------------------------------------------- 止まり木
    // 出会った巨神の子を、笛と同じ決まりで呼ぶ (YoungCarriers.whistle)。どれにも会っていなければ一言
    public static boolean perchCall(ServerPlayer player) {
        List<String> met = new ArrayList<>();
        for (String t : Titans.all()) {
            if (TitanCalls.met(player, t)) {
                met.add(t);
            }
        }
        if (met.isEmpty()) {
            Notice.hint(player, "message.skyabyss.perch.no_titan");
            return false;
        }
        for (String t : met) {
            if (YoungCarriers.whistle(player, t)) {
                return true;
            }
        }
        return false;
    }

    // ---------------------------------------------------------------- 醸造の手ほどき (四章)
    public static final int BREW_CHAPTER_STAGE = 3;

    // 四章 (心臓を三つ止めた) から。火の地への差し入れ (火除けの薬と傷薬を一本ずつ) を一度だけ
    public static boolean brewLesson(ServerPlayer player) {
        if (jp.revati.skyabyss.progress.Progression.stage(player) < BREW_CHAPTER_STAGE && !player.isCreative()) {
            Notice.hint(player, "message.skyabyss.apothecary.not_yet");
            return false;
        }
        if (!FacilityMarks.add(player, FacilityMarks.BREW_LESSON)) {
            Notice.hint(player, "message.skyabyss.apothecary.lesson_again");
            return false;
        }
        for (ItemStack s : brewKit()) {
            jp.revati.skyabyss.quest.Quests.give(player, s);
        }
        Notice.gainLog(player, "message.skyabyss.apothecary.lesson_kit");
        return true;
    }

    // 火の地への差し入れ (2026-10-25: 醸造台は冒険の決まりで置けないので、手ほどきの品の代わりに薬を一本ずつ。00 の 278)
    public static List<ItemStack> brewKit() {
        return List.of(new ItemStack(jp.revati.skyabyss.item.outfit.ConsumableGear.FIRE_WARD.get()), new ItemStack(jp.revati.skyabyss.item.outfit.ConsumableGear.HEALING.get()));
    }
}
