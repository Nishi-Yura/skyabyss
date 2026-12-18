package jp.revati.skyabyss.world.continent;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

import com.mojang.authlib.GameProfile;

import jp.revati.skyabyss.SelfTestRunner;
import jp.revati.skyabyss.SkyAbyss;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.monster.Enemy;
import net.neoforged.neoforge.common.util.FakePlayer;

// 土地の湧き (RegionSpawner。docs/design/44) の自己テスト。段の名前は "region spawns":
// 表が六つの土地ぶん読める・敵の名前と地形の名前が実在する・敵だけ・昼と夜と地形で選び分ける・湧かせた敵に印が付く・町の中には湧かない
public final class RegionSpawnerSelfTest {
    private RegionSpawnerSelfTest() {
    }

    public static List<SelfTestRunner.Step> steps() {
        return List.of(SelfTestRunner.Step.once("region spawns", RegionSpawnerSelfTest::run));
    }

    private static void run(MinecraftServer server) {
        List<String> f = new ArrayList<>();
        List<List<RegionSpawner.Entry>> t = RegionSpawner.table();
        if (t.size() != RegionSpawner.REGIONS.length) {
            f.add("table has " + t.size() + " regions");
        }
        ServerLevel level = server.overworld();
        int entries = 0;
        for (int r = 0; r < t.size(); r++) {
            for (RegionSpawner.Entry e : t.get(r)) {
                entries++;
                var type = BuiltInRegistries.ENTITY_TYPE.getOptional(ResourceLocation.tryParse(e.entity()));
                if (type.isEmpty()) {
                    f.add(RegionSpawner.REGIONS[r] + ": unknown entity " + e.entity());
                    continue;
                }
                if (!e.entity().startsWith(SkyAbyss.MODID + ":")) {
                    f.add(RegionSpawner.REGIONS[r] + ": not a mod enemy " + e.entity());
                }
                var made = type.get().create(level);
                if (!(made instanceof Enemy)) {
                    f.add(RegionSpawner.REGIONS[r] + ": " + e.entity() + " is not an enemy");
                }
                if (made != null) {
                    made.discard();
                }
                if (e.weight() <= 0 || e.min() < 1 || e.max() > 5) {
                    f.add(RegionSpawner.REGIONS[r] + ": bad weight or group for " + e.entity());
                }
            }
        }
        // 選び分け: 岩鯨の昼の丘は骨鳥が候補、夜は骨棘の射手が候補になり得る / 灰の夜に昼だけの敵は出ない
        int hills = ContinentBiomes.WINDSWEPT_HILLS;
        boolean gull = false;
        boolean dayInNight = false;
        for (int i = 0; i < 1000; i++) {
            RegionSpawner.Entry d = RegionSpawner.pick(ContinentMap.WHALE, hills, false, i);
            gull |= d != null && d.entity().endsWith("bone_gull");
            RegionSpawner.Entry n = RegionSpawner.pick(ContinentMap.EMBER, ContinentBiomes.BADLANDS, true, i);
            dayInNight |= n != null && n.time() == RegionSpawner.Time.DAY;
        }
        if (!gull) {
            f.add("the whale hills by day never picked a bone gull");
        }
        if (dayInNight) {
            f.add("a day-only enemy was picked at night");
        }
        if (RegionSpawner.pick(ContinentMap.TIDE, ContinentBiomes.BEACH, false, 7) == null) {
            f.add("the tide beach by day has no candidates");
        }
        // 湧かせる: 印が付き、町の中ではない所
        FakePlayer p = new FakePlayer(level, new GameProfile(UUID.randomUUID(), "region_spawn"));
        BlockPos at = level.getSharedSpawnPos().offset(40, 0, 40);
        level.getChunk(at.getX() >> 4, at.getZ() >> 4);
        at = new BlockPos(at.getX(), level.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, at.getX(), at.getZ()), at.getZ());
        p.setPos(at.getX() + 0.5, at.getY(), at.getZ() + 0.5);
        Mob m = RegionSpawner.spawn(level, SkyAbyss.MODID + ":spine_hare", at, p);
        if (m == null || !m.getTags().contains(RegionSpawner.REGION_TAG) || !m.getTags().contains(RegionSpawner.TAG)) {
            f.add("a region spawn was not made or not marked at " + at.toShortString() + " (made " + (m != null) + ")");
        } else if (!m.isAlive() || level.getEntity(m.getUUID()) == null) {
            f.add("a region spawn was removed right after joining");
        }
        // 夜の群れの頭: 体力 ×1.5 と名札
        Mob lead = RegionSpawner.spawn(level, SkyAbyss.MODID + ":spine_hare", at.offset(3, 0, 0), p);
        if (lead != null) {
            float plain = lead.getMaxHealth();
            RegionSpawner.lead(lead);
            if (Math.abs(lead.getMaxHealth() - plain * RegionSpawner.PACK_LEAD_HEALTH) > 0.01f || lead.getHealth() < lead.getMaxHealth() - 0.01f
                    || !lead.isCustomNameVisible() || !lead.getTags().contains(RegionSpawner.PACK_LEAD_TAG)) {
                f.add("a pack leader should have x" + RegionSpawner.PACK_LEAD_HEALTH + " health and a visible name (" + plain + " -> " + lead.getMaxHealth() + ")");
            }
        }
        BlockPos center = jp.revati.skyabyss.facility.TownGuide.center(server);
        if (center != null && !jp.revati.skyabyss.opening.site.SiteGuard.inTown(level, center)) {
            f.add("the capital center is not counted as town (spawns would enter it)");
        }
        RegionSpawner.clearAll(level);
        String questNote = questFoes(level, f) + ", " + questPlaces(f);
        RegionSpawner.clearAll(level);
        if (f.isEmpty()) {
            SkyAbyss.LOGGER.info("SELFTEST region spawns PASSED ({} entries in {} regions, day/night/terrain picks, marked spawns, towns kept clear, night pack leader, quest foes: {})", entries, t.size(), questNote);
        } else {
            f.forEach(s -> SkyAbyss.LOGGER.error("SELFTEST region spawns FAILED: {}", s));
        }
    }

    // 頼みの敵 (RegionSpawner.questNeed / questSpawn): 岩鯨の野で、夜だけの骸 (moss_dead) を 3 体倒す頼みを持つと、
    // 時刻に関わらず近くに出て、3 体そろうと出すのをやめる。表に無い野盗は出る。頭だけの頼みは出さない
    private static String questFoes(ServerLevel level, List<String> f) {
        ContinentMap map = ContinentMap.get();
        BlockPos spot = null;
        int ground = RegionSpawner.biomeId("plains");
        for (int j = 4; j < map.size - 4 && spot == null; j += 3) {
            for (int i = 4; i < map.size - 4 && spot == null; i += 3) {
                int x = map.originX + i * map.scale;
                int z = map.originZ + j * map.scale;
                if (map.region(x, z) == ContinentMap.WHALE && map.biome(x, z) == ground && !ContinentRoads.flattened(x, z)) {
                    spot = new BlockPos(x, 0, z);
                }
            }
        }
        if (spot == null) {
            f.add("quest foes: no whale plains found on the map");
            return "-";
        }
        for (int dx = -4; dx <= 4; dx++) {
            for (int dz = -4; dz <= 4; dz++) {
                level.getChunk((spot.getX() >> 4) + dx, (spot.getZ() >> 4) + dz);
            }
        }
        spot = new BlockPos(spot.getX(), level.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, spot.getX(), spot.getZ()), spot.getZ());
        if (jp.revati.skyabyss.opening.site.SiteGuard.inTown(level, spot)) {
            return "skipped (the whale plains spot is in a town)";
        }
        FakePlayer p = new FakePlayer(level, new GameProfile(UUID.randomUUID(), "quest_foes"));
        p.setPos(spot.getX() + 0.5, spot.getY(), spot.getZ() + 0.5);
        List<String> errors = new ArrayList<>();
        List<jp.revati.skyabyss.quest.QuestDef> defs = new ArrayList<>();
        defs.add(probe("selftest/quest_foes_dead", "skyabyss:moss_dead", 3, errors));
        defs.add(probe("selftest/quest_foes_bandit", "skyabyss:bandit", 2, errors));
        defs.add(probe("selftest/quest_foes_chief", "skyabyss:bandit_chief", 1, errors));
        // 昼だけの種 (12/18「昼まで待とう」): 夜は出さず、昼は出す
        String dayKind = null;
        for (List<RegionSpawner.Entry> list : RegionSpawner.table()) {
            for (RegionSpawner.Entry e : list) {
                if (dayKind == null && RegionSpawner.dayOnlyKind(e.entity())) {
                    dayKind = e.entity();
                }
            }
        }
        if (dayKind != null) {
            defs.add(probe("selftest/quest_foes_day", dayKind, 3, errors));
        }
        if (!errors.isEmpty()) {
            f.add("quest foes: probe quests did not parse: " + errors);
            return "-";
        }
        Runnable restore = jp.revati.skyabyss.quest.QuestManager.addTemporary(defs);
        int dead = 0;
        int bandits = 0;
        boolean chiefNeeded;
        try {
            jp.revati.skyabyss.quest.Quests.start(p, "selftest/quest_foes_chief");
            chiefNeeded = !RegionSpawner.questNeed(level, p).isEmpty();
            // 夜を名に持つ頼み: 昼は出さず、夜は夜に湧く種だけ (時刻を回して両方見る)
            long keepTime = level.getDayTime();
            if (jp.revati.skyabyss.quest.Quests.start(p, "daily_night_watch")) {
                level.setDayTime(keepTime - keepTime % 24000L + 6000L);
                if (!RegionSpawner.questNeed(level, p).isEmpty()) {
                    f.add("quest foes: the night watch asked for foes by day: " + RegionSpawner.questNeed(level, p));
                }
                level.setDayTime(keepTime - keepTime % 24000L + 18000L);
                java.util.Set<String> nightNeed = RegionSpawner.questNeed(level, p);
                if (nightNeed.isEmpty() || !nightNeed.stream().allMatch(RegionSpawner::nightKind)) {
                    f.add("quest foes: the night watch at night asked for " + nightNeed);
                }
                level.setDayTime(keepTime);
                jp.revati.skyabyss.quest.Quests.forget(p, "daily_night_watch");
            } else {
                f.add("quest foes: could not start daily_night_watch");
            }
            if (dayKind != null && jp.revati.skyabyss.quest.Quests.start(p, "selftest/quest_foes_day")) {
                level.setDayTime(keepTime - keepTime % 24000L + 18000L);
                if (RegionSpawner.questNeed(level, p).contains(dayKind)) {
                    f.add("quest foes: the day-only " + dayKind + " was asked for at night");
                }
                level.setDayTime(keepTime - keepTime % 24000L + 6000L);
                if (!RegionSpawner.questNeed(level, p).contains(dayKind)) {
                    f.add("quest foes: the day-only " + dayKind + " was not asked for by day");
                }
                level.setDayTime(keepTime);
                jp.revati.skyabyss.quest.Quests.forget(p, "selftest/quest_foes_day");
            } else if (dayKind == null) {
                f.add("quest foes: no day-only kind in the region tables");
            } else {
                f.add("quest foes: could not start the day-only probe quest");
            }
            jp.revati.skyabyss.quest.Quests.start(p, "selftest/quest_foes_dead");
            java.util.Set<String> need = RegionSpawner.questNeed(level, p);
            if (!need.equals(java.util.Set.of("skyabyss:moss_dead"))) {
                f.add("quest foes: need should be just moss_dead, was " + need);
            }
            for (int k = 0; k < 40 && !RegionSpawner.questNeed(level, p).isEmpty(); k++) {
                dead += RegionSpawner.questSpawn(level, p, RegionSpawner.questNeed(level, p));
            }
            if (dead < 3) {
                f.add("quest foes: only " + dead + " moss_dead were placed around a quest holder (night " + RegionSpawner.night(level) + ")");
            } else if (!RegionSpawner.questNeed(level, p).isEmpty()) {
                f.add("quest foes: still asked for more after " + dead + " were placed");
            }
            // 上限: 足りないと言われ続けても、まわりの土地の湧きの敵は QUEST_HARD_CAP (+ 一組) を超えない
            for (int k = 0; k < 60; k++) {
                RegionSpawner.questSpawn(level, p, java.util.Set.of("skyabyss:moss_dead"));
            }
            int around = level.getEntitiesOfClass(Mob.class, p.getBoundingBox().inflate(RegionSpawner.KEEP), x -> x.getTags().contains(RegionSpawner.REGION_TAG) && x.isAlive()).size();
            if (around > RegionSpawner.QUEST_HARD_CAP + 5) {
                f.add("quest foes: " + around + " region foes piled up around a quest holder (hard cap " + RegionSpawner.QUEST_HARD_CAP + ")");
            }
            RegionSpawner.clearAll(level);
            jp.revati.skyabyss.quest.Quests.start(p, "selftest/quest_foes_bandit");
            for (int k = 0; k < 20 && bandits == 0; k++) {
                java.util.Set<String> n = RegionSpawner.questNeed(level, p);
                n.remove("skyabyss:moss_dead");
                bandits += n.isEmpty() ? 0 : RegionSpawner.questSpawn(level, p, n);
            }
            if (bandits == 0) {
                f.add("quest foes: bandits (not in the whale table) were never placed for a bandit quest");
            }
        } finally {
            restore.run();
        }
        if (chiefNeeded) {
            f.add("quest foes: a leader-only quest asked for spawns");
        }
        return dead + " dead, " + bandits + " bandits at " + spot.toShortString();
    }

    // 場所の分かる町の頼み (集落の人の頼み = 集落、同じ段に「poi:@名」の合図がある = その見どころ) の「倒そう」の敵が、
    // その場所の土地の表にある (または野盗)。浜の種しか無ければ、場所から 56 の中にその地形がある
    private static String questPlaces(List<String> f) {
        ContinentMap map = ContinentMap.get();
        List<List<RegionSpawner.Entry>> t = RegionSpawner.table();
        java.util.Map<String, BlockPos> hamlets = new java.util.HashMap<>();
        for (ContinentLayout.Frontier h : FrontierHamlets.spots()) {
            hamlets.put("hamlet_" + h.key(), h.pos());
        }
        java.util.Map<String, BlockPos> pois = new java.util.HashMap<>();
        for (ContinentPois.Poi poi : ContinentPois.all()) {
            pois.put(poi.name(), new BlockPos(poi.x(), 0, poi.z()));
        }
        int checked = 0;
        for (jp.revati.skyabyss.quest.QuestDef def : jp.revati.skyabyss.quest.QuestManager.all()) {
            if (!def.id().startsWith("town/")) {
                continue;
            }
            for (jp.revati.skyabyss.quest.QuestDef.Stage stage : def.stages()) {
                BlockPos place = null;
                String where = null;
                for (jp.revati.skyabyss.quest.QuestDef.Objective ob : stage.objectives()) {
                    for (String target : ob.targets()) {
                        if (ob.type().equals("signal") && target.startsWith("poi:@") && pois.containsKey(target.substring(5))) {
                            place = pois.get(target.substring(5));
                            where = target;
                        }
                    }
                }
                if (place == null && def.giver() != null) {
                    jp.revati.skyabyss.town.RegionFolk.Folk folk = jp.revati.skyabyss.town.RegionFolk.byId(def.giver().replace("skyabyss:guest_", ""));
                    if (folk != null && hamlets.containsKey(folk.town())) {
                        place = hamlets.get(folk.town());
                        where = folk.town();
                    }
                }
                if (place == null) {
                    continue;
                }
                for (jp.revati.skyabyss.quest.QuestDef.Objective ob : stage.objectives()) {
                    if (!ob.type().equals("kill")) {
                        continue;
                    }
                    checked++;
                    int region = map.region(place.getX(), place.getZ());
                    boolean ok = false;
                    for (String target : ob.targets()) {
                        if (RegionSpawner.QUEST_ROAMING.contains(target)) {
                            ok = true;
                        }
                        for (RegionSpawner.Entry e : region >= 0 && region < t.size() ? t.get(region) : List.<RegionSpawner.Entry>of()) {
                            if (!e.entity().equals(target)) {
                                continue;
                            }
                            if (!e.biomes().contains(RegionSpawner.biomeId("beach"))) {
                                ok = true;
                                continue;
                            }
                            for (int dx = -56; dx <= 56 && !ok; dx += 8) {
                                for (int dz = -56; dz <= 56 && !ok; dz += 8) {
                                    ok = e.biomes().contains(map.biome(place.getX() + dx, place.getZ() + dz));
                                }
                            }
                        }
                    }
                    if (!ok) {
                        f.add("quest foes: " + def.id() + " kill " + ob.targets() + " has no spawnable target near " + where + " " + place.toShortString()
                                + " (region " + (region >= 0 && region < RegionSpawner.REGIONS.length ? RegionSpawner.REGIONS[region] : region) + ")");
                    }
                }
            }
        }
        if (checked < 15) {
            f.add("quest foes: only " + checked + " placed town kill objectives were checked (expected the 9 hamlets and 6 side chains)");
        }
        return checked + " placed town kills";
    }

    private static jp.revati.skyabyss.quest.QuestDef probe(String id, String target, int count, List<String> errors) {
        String json = "{\"category\":\"sub\",\"order\":99,\"stages\":[{\"id\":\"k\",\"objectives\":[{\"id\":\"kill\",\"type\":\"kill\",\"count\":" + count
                + ",\"targets\":[\"" + target + "\"],\"party\":false}]}]}";
        return jp.revati.skyabyss.quest.QuestDef.parse(id, com.google.gson.JsonParser.parseString(json).getAsJsonObject(), errors);
    }
}
