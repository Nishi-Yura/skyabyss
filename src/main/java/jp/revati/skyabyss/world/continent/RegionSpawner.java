package jp.revati.skyabyss.world.continent;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

import org.jetbrains.annotations.Nullable;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

import jp.revati.skyabyss.SkyAbyss;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.levelgen.Heightmap;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

// 大陸の地上の敵の湧き (docs/design/44。2026-10-26 の声「全敵 mod の敵。どこに何がスポーンするのか決めていって」)。
// 表は data/skyabyss/spawns/<土地>.json (土地 = island / meadow / whale / tide / storm / ember。ContinentMap の土地の番号の並び)。
//   entries: [{entity, weight, time: day|night|any, biomes: [地形の名前 …] (省くとどこでも), group: [少, 多]}]
// 決まり: 2 秒ごとに人ごとに一度、24〜56 ブロック先の地面に試す。人のまわり 64 の中に、ここで湧かせた敵が 10 体を超えない。
// 都と土地の町の中 (SiteGuard.inTown)・道の上 (ContinentRoads.flattened)・水の上には湧かない。人が 96 離れたら消す。保存しない (SiteSpawner の印)
// 外れの帯 (FrontierBand) では上限 14・群れが昼も・道に野盗の見回り (道の上に出すのは見回りだけ)
@EventBusSubscriber(modid = SkyAbyss.MODID)
public final class RegionSpawner {
    public static final String[] REGIONS = {"meadow", "island", "whale", "tide", "storm", "ember"};
    public static final int EVERY = 40;
    public static final int MIN_DIST = 24;
    public static final int MAX_DIST = 56;
    public static final int NEAR_CAP = 10;
    public static final double NEAR = 64;
    public static final double KEEP = 96;
    static final String TAG = jp.revati.skyabyss.guide.SiteSpawner.TAG;
    static final String REGION_TAG = "skyabyss_region_mob";
    // 夜の手ごわい群れ (docs/design/44 の 2 章。2026-11-04 の表 5-2「道中に少し緊張を」): 夜に湧かせるとき PACK_CHANCE / 1000 で、
    // ふつうの敵 (体力 PACK_MAX_HP 未満) を PACK_MIN〜PACK_MAX 体の群れにする。一体は頭 (体力 ×PACK_LEAD_HEALTH、名札「〇〇の群れの頭」が遠くからも見える)。
    // 見えたら避けるか戦うか選べる。初めて群れが湧いた人に一度だけ手がかり
    public static final int PACK_CHANCE = 120;
    public static final int PACK_MIN = 3;
    public static final int PACK_MAX = 5;
    public static final double PACK_LEAD_HEALTH = 1.5;
    public static final double PACK_MAX_HP = 100;
    public static final String PACK_TAG = "skyabyss_pack";
    public static final String PACK_LEAD_TAG = "skyabyss_pack_lead";
    static final String PACK_TIP = "skyabyss_pack_tip";
    static final ResourceLocation PACK_HEALTH = ResourceLocation.fromNamespaceAndPath(SkyAbyss.MODID, "pack_lead_health");

    public enum Time { DAY, NIGHT, ANY }

    // near: 決まった所のまわりだけに出す ([x, z, 半径] の並び。空ならどこでも)。表では "near": [["島の図の名前", 半径], …]
    // (はじまりの島は寄り道の場所のまわりだけ。2026-10-27 の声「最初の島に敵が出るのはおかしい。特定の場所以外」)
    public record Entry(String entity, int weight, Time time, List<Integer> biomes, int min, int max, List<int[]> near) {
        public Entry(String entity, int weight, Time time, List<Integer> biomes, int min, int max) {
            this(entity, weight, time, biomes, min, max, List.of());
        }

        public boolean fits(int biome, boolean night) {
            return (time == Time.ANY || (time == Time.NIGHT) == night) && (biomes.isEmpty() || biomes.contains(biome));
        }

        public boolean fitsAt(int biome, boolean night, int x, int z) {
            if (!fits(biome, night)) {
                return false;
            }
            if (near.isEmpty()) {
                return true;
            }
            for (int[] c : near) {
                if ((long) (x - c[0]) * (x - c[0]) + (long) (z - c[1]) * (z - c[1]) <= (long) c[2] * c[2]) {
                    return true;
                }
            }
            return false;
        }
    }

    private static volatile List<List<Entry>> table;
    private static final Map<UUID, UUID> LIVE = new ConcurrentHashMap<>();

    private RegionSpawner() {
    }

    // ---------------------------------------------------------------- 表
    public static List<List<Entry>> table() {
        if (table == null) {
            List<List<Entry>> t = new ArrayList<>();
            for (String r : REGIONS) {
                t.add(load(r));
            }
            table = t;
        }
        return table;
    }

    static List<Entry> load(String region) {
        List<Entry> out = new ArrayList<>();
        String path = "/data/skyabyss/spawns/" + region + ".json";
        try (InputStream in = RegionSpawner.class.getResourceAsStream(path)) {
            if (in == null) {
                return out;
            }
            JsonObject o = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
            for (JsonElement e : o.getAsJsonArray("entries")) {
                JsonObject j = e.getAsJsonObject();
                List<Integer> biomes = new ArrayList<>();
                if (j.has("biomes")) {
                    for (JsonElement b : j.getAsJsonArray("biomes")) {
                        int id = biomeId(b.getAsString());
                        if (id >= 0) {
                            biomes.add(id);
                        } else {
                            SkyAbyss.LOGGER.warn("[spawns] {}: unknown biome {}", region, b.getAsString());
                        }
                    }
                }
                int min = 1;
                int max = 1;
                if (j.has("group")) {
                    min = j.getAsJsonArray("group").get(0).getAsInt();
                    max = j.getAsJsonArray("group").get(1).getAsInt();
                }
                List<int[]> near = new ArrayList<>();
                if (j.has("near")) {
                    for (JsonElement n : j.getAsJsonArray("near")) {
                        var a = n.getAsJsonArray();
                        net.minecraft.core.BlockPos at = ContinentLayout.get().island(a.get(0).getAsString());
                        if (at != null) {
                            near.add(new int[] {at.getX(), at.getZ(), a.get(1).getAsInt()});
                        } else {
                            SkyAbyss.LOGGER.warn("[spawns] {}: unknown place {}", region, a.get(0).getAsString());
                        }
                    }
                }
                out.add(new Entry(j.get("entity").getAsString(), j.get("weight").getAsInt(),
                        Time.valueOf(j.has("time") ? j.get("time").getAsString().toUpperCase(java.util.Locale.ROOT) : "ANY"), List.copyOf(biomes), min, Math.max(min, max),
                        List.copyOf(near)));
            }
        } catch (Exception ex) {
            SkyAbyss.LOGGER.error("[spawns] could not read {}", path, ex);
        }
        return out;
    }

    // 地形の名前 (ContinentBiomes の定数の小文字) → 番号
    public static int biomeId(String name) {
        try {
            return ContinentBiomes.class.getField(name.toUpperCase(java.util.Locale.ROOT)).getInt(null);
        } catch (ReflectiveOperationException e) {
            return -1;
        }
    }

    // その場所・時刻の候補から重みで選ぶ (r は 0〜999)。候補がなければ null
    @Nullable
    public static Entry pick(int region, int biome, boolean night, int r) {
        return pick(region, biome, night, r, Integer.MIN_VALUE, Integer.MIN_VALUE);
    }

    // x, z = 試す所 (MIN_VALUE なら所を見ない)
    public static Entry pick(int region, int biome, boolean night, int r, int x, int z) {
        List<List<Entry>> t = table();
        if (region < 0 || region >= t.size()) {
            return null;
        }
        int total = 0;
        for (Entry e : t.get(region)) {
            if (x == Integer.MIN_VALUE ? e.fits(biome, night) : e.fitsAt(biome, night, x, z)) {
                total += e.weight();
            }
        }
        if (total <= 0) {
            return null;
        }
        int k = r % total;
        for (Entry e : t.get(region)) {
            if (x == Integer.MIN_VALUE ? e.fits(biome, night) : e.fitsAt(biome, night, x, z)) {
                k -= e.weight();
                if (k < 0) {
                    return e;
                }
            }
        }
        return null;
    }

    // ---------------------------------------------------------------- 湧かせる
    @SubscribeEvent
    static void onServerTick(ServerTickEvent.Post event) {
        MinecraftServer server = event.getServer();
        if (server.getTickCount() % EVERY != 23 || jp.revati.skyabyss.SelfTestRunner.enabled()) {
            return;
        }
        ServerLevel level = server.overworld();
        if (!jp.revati.skyabyss.rpg.rules.RpgRules.adventure(level)) {
            return;
        }
        sweep(level);
        for (ServerPlayer p : level.players()) {
            if (p.isAlive() && !p.isSpectator() && p.getY() > 30 && p.getY() < 260 && !jp.revati.skyabyss.story.reel.StoryReels.watching(p)) {
                trySpawn(level, p);
            }
        }
    }

    public static boolean night(Level level) {
        long t = level.getDayTime() % 24000L;
        return t >= 13000 && t < 23000;
    }

    // 一人のまわりに一度だけ試す。湧かせた数 (群れなら複数)
    public static int trySpawn(ServerLevel level, ServerPlayer player) {
        // 外れの帯 (FrontierBand) では近くの上限が多く、群れは昼も出て、道には野盗の見回りが来る
        boolean far = FrontierBand.far(player.getX(), player.getZ());
        // 頼みの「倒そう」の敵が近くに足りなければ、先にそれを出す (近くの上限より先に見る)
        java.util.Set<String> need = questNeed(level, player);
        if (!need.isEmpty()) {
            int q = questSpawn(level, player, need);
            if (q > 0) {
                return q;
            }
        }
        if (nearCount(level, player) >= (far ? FrontierBand.NEAR_CAP : NEAR_CAP)) {
            return 0;
        }
        if (far) {
            int p = patrol(level, player);
            if (p > 0) {
                return p;
            }
        }
        double angle = level.random.nextDouble() * Math.PI * 2;
        double dist = MIN_DIST + level.random.nextDouble() * (MAX_DIST - MIN_DIST);
        int x = (int) Math.floor(player.getX() + Math.cos(angle) * dist);
        int z = (int) Math.floor(player.getZ() + Math.sin(angle) * dist);
        BlockPos at = ground(level, x, z);
        if (at == null || jp.revati.skyabyss.opening.site.SiteGuard.inTown(level, at) || ContinentRoads.flattened(x + 0.5, z + 0.5)) {
            return 0;
        }
        // はじまりの島では時間で湧かせない (浜や沖の縁が野の土地に数えられて湧いていた。2026-10-29 の試遊「最初の島に敵自然スポーンするのやめて」)
        if (ContinentOutskirts.onIsland(level, at) || ContinentOutskirts.onIsland(level, player.blockPosition())) {
            return 0;
        }
        ContinentMap map = ContinentMap.get();
        Entry e = pick(map.region(x, z), map.biome(x, z), night(level), level.random.nextInt(1000), x, z);
        if (e == null) {
            return 0;
        }
        int n = e.min() + (e.max() > e.min() ? level.random.nextInt(e.max() - e.min() + 1) : 0);
        boolean pack = (night(level) || FrontierBand.far(x, z)) && level.random.nextInt(1000) < PACK_CHANCE;
        boolean packed = false;
        int made = 0;
        for (int i = 0; i < n; i++) {
            BlockPos p = i == 0 ? at : ground(level, x + level.random.nextInt(5) - 2, z + level.random.nextInt(5) - 2);
            Mob m = p == null ? null : spawn(level, e.entity(), p, player);
            if (m == null) {
                continue;
            }
            made++;
            // 一体目で群れにできるか決める (大物は群れにしない)。群れなら頭にして、数を群れの数にする
            if (i == 0 && pack && m.getMaxHealth() < PACK_MAX_HP) {
                lead(m);
                m.addTag(PACK_TAG);
                packed = true;
                n = PACK_MIN + level.random.nextInt(PACK_MAX - PACK_MIN + 1);
                if (!player.getPersistentData().getBoolean(PACK_TIP)) {
                    player.getPersistentData().putBoolean(PACK_TIP, true);
                    jp.revati.skyabyss.notice.Notice.hint(player, "message.skyabyss.pack.first");
                }
            } else if (packed) {
                m.addTag(PACK_TAG);
            }
        }
        return made;
    }

    // ---------------------------------------------------------------- 頼みの敵 (docs/design/44 の 1 章「頼みの敵」)
    // 2026-12-18 の声「クエストを進めるのに、待つことが無いようにして」。場所の決まっていない「〜を倒そう」の目的
    // (町・集落・サイドの頼み、大陸の日の見回り) は、自然の湧きを待っていた (昼だけ・地形だけの種、表の中の重みの小ささ、近くの上限)。
    // 進行中の目的の敵が人のまわり QUEST_NEAR (出す所 MAX_DIST より広く) に「残りの数 (QUEST_MAX_NEAR まで)」いなければ、表の重みより先にそれを出す。
    //   まわり KEEP に土地の湧きの敵が QUEST_HARD_CAP 体いれば出さない。
    //   時刻は見ない (夜の種も昼に出る)。ただし表で昼だけの種 (dayOnlyKind) は夜は出さず、昼まで待つ (12/18「昼まで待とう」)。地形は QUEST_TRIES か所試して合う所を選び、無ければ地形も見ない
    //   (浜の種 = 地形に beach を含む種は、地形を外さない)。near (はじまりの島) は外さない。
    //   土地の表に無い種のうち、野盗 (QUEST_ROAMING) だけはどの土地にも出す。頭 (ContinentPois.LEADER_KINDS) は出さない。
    //   背・深淵の敵は、それぞれの場所の仕組みが出すので、ここは大陸の地上だけ。出した敵はふつうの湧きと同じ印 (96 離れれば消える)
    public static final double QUEST_NEAR = 64;
    // 頼みの敵を出すのをやめる、まわり (KEEP) の土地の湧きの敵の数 (目的の敵が遠くへ歩いて数えられなくなっても、増え続けないように)
    public static final int QUEST_HARD_CAP = NEAR_CAP + 2 * 4;
    public static final int QUEST_MAX_NEAR = 4;
    public static final int QUEST_TRIES = 6;
    public static final java.util.Set<String> QUEST_ROAMING = java.util.Set.of("skyabyss:bandit", "skyabyss:bandit_archer");
    // 夜を名に持つ頼み (12/18 の声「夜だけにして」): 夜だけ出す。出す種も、表で夜に湧く行 (night か any) があるものだけ
    public static final java.util.Set<String> QUEST_NIGHT_ONLY = java.util.Set.of("town/ch1_apprentice", "daily_night_watch");

    // 進行中の「倒そう」の目的のうち、近くに敵が足りないものの種 (空 = 出さなくてよい)
    public static java.util.Set<String> questNeed(ServerLevel level, ServerPlayer player) {
        java.util.Set<String> need = new java.util.LinkedHashSet<>();
        var box = player.getBoundingBox().inflate(QUEST_NEAR);
        for (Map.Entry<String, jp.revati.skyabyss.quest.QuestLog.Entry> e : jp.revati.skyabyss.quest.QuestLog.of(player).quests().entrySet()) {
            jp.revati.skyabyss.quest.QuestDef def = jp.revati.skyabyss.quest.QuestManager.quest(e.getKey());
            jp.revati.skyabyss.quest.QuestLog.Entry entry = e.getValue();
            if (def == null || entry.done || entry.stage < 0 || entry.stage >= def.stages().size()) {
                continue;
            }
            List<jp.revati.skyabyss.quest.QuestDef.Objective> obs = def.stages().get(entry.stage).objectives();
            for (int i = 0; i < obs.size(); i++) {
                jp.revati.skyabyss.quest.QuestDef.Objective ob = obs.get(i);
                int left = ob.count() - entry.progress(i);
                if (!ob.type().equals("kill") || left <= 0) {
                    continue;
                }
                List<String> targets = ob.targets();
                int alive = level.getEntitiesOfClass(Mob.class, box, m -> m.isAlive() && targets.contains(EntityType.getKey(m.getType()).toString())).size();
                boolean nightOnly = QUEST_NIGHT_ONLY.contains(e.getKey());
                if (nightOnly && !night(level)) {
                    continue;
                }
                if (alive < Math.min(left, QUEST_MAX_NEAR)) {
                    for (String t : targets) {
                        // 昼だけの種 (12/18 の声「昼まで待とう」): 夜は出さない。昼になれば出す
                        if (night(level) && dayOnlyKind(t)) {
                            continue;
                        }
                        if (!ContinentPois.LEADER_KINDS.contains(t) && (!nightOnly || nightKind(t))) {
                            need.add(t);
                        }
                    }
                }
            }
        }
        return need;
    }

    // 表の行がすべて昼 (day) だけの種か (表に無い種は false)
    static boolean dayOnlyKind(String entity) {
        boolean seen = false;
        for (List<Entry> list : table()) {
            for (Entry e : list) {
                if (e.entity().equals(entity)) {
                    if (e.time() != Time.DAY) {
                        return false;
                    }
                    seen = true;
                }
            }
        }
        return seen;
    }

    // どこかの土地の表で、夜に湧く行 (night か any) がある種か (野盗はいつでもよい)
    static boolean nightKind(String entity) {
        if (QUEST_ROAMING.contains(entity)) {
            return true;
        }
        for (List<Entry> list : table()) {
            for (Entry e : list) {
                if (e.entity().equals(entity) && e.time() != Time.DAY) {
                    return true;
                }
            }
        }
        return false;
    }

    // need の種を、人から MIN_DIST〜MAX_DIST の地面に一組出す。出した数
    public static int questSpawn(ServerLevel level, ServerPlayer player, java.util.Set<String> need) {
        if (ContinentOutskirts.onIsland(level, player.blockPosition())
                || level.getEntitiesOfClass(Mob.class, player.getBoundingBox().inflate(KEEP), m -> m.getTags().contains(REGION_TAG) && m.isAlive()).size() >= QUEST_HARD_CAP) {
            return 0;
        }
        ContinentMap map = ContinentMap.get();
        List<List<Entry>> t = table();
        int beach = biomeId("beach");
        BlockPos loose = null;
        List<Entry> looseList = List.of();
        for (int k = 0; k < QUEST_TRIES; k++) {
            double angle = level.random.nextDouble() * Math.PI * 2;
            double dist = MIN_DIST + level.random.nextDouble() * (MAX_DIST - MIN_DIST);
            int x = (int) Math.floor(player.getX() + Math.cos(angle) * dist);
            int z = (int) Math.floor(player.getZ() + Math.sin(angle) * dist);
            BlockPos at = ground(level, x, z);
            if (at == null || jp.revati.skyabyss.opening.site.SiteGuard.inTown(level, at) || ContinentRoads.flattened(x + 0.5, z + 0.5)
                    || ContinentOutskirts.onIsland(level, at)) {
                continue;
            }
            int region = map.region(x, z);
            int biome = map.biome(x, z);
            List<Entry> fit = new ArrayList<>();
            List<Entry> relaxed = new ArrayList<>();
            if (region >= 0 && region < t.size()) {
                for (Entry e : t.get(region)) {
                    if (!need.contains(e.entity())) {
                        continue;
                    }
                    // 時刻は見ない: fitsAt に昼夜を合わせて渡す
                    boolean night = e.time() == Time.NIGHT;
                    if (e.fitsAt(biome, night, x, z)) {
                        fit.add(e);
                    } else if (!e.biomes().contains(beach) && new Entry(e.entity(), e.weight(), Time.ANY, List.of(), e.min(), e.max(), e.near()).fitsAt(biome, night, x, z)) {
                        relaxed.add(e);
                    }
                }
            }
            if (!fit.isEmpty()) {
                return questPlace(level, player, x, z, at, fit);
            }
            if (loose == null && !relaxed.isEmpty()) {
                loose = at;
                looseList = relaxed;
            }
            if (loose == null && relaxed.isEmpty() && fit.isEmpty()) {
                List<Entry> roam = new ArrayList<>();
                for (String n : need) {
                    if (QUEST_ROAMING.contains(n)) {
                        roam.add(new Entry(n, 1, Time.ANY, List.of(), 1, 2));
                    }
                }
                if (!roam.isEmpty() && !hasTableTarget(t, region, need)) {
                    loose = at;
                    looseList = roam;
                }
            }
        }
        return loose == null ? 0 : questPlace(level, player, loose.getX(), loose.getZ(), loose, looseList);
    }

    // その土地の表に need の種があるか (あれば野盗で代えない)
    static boolean hasTableTarget(List<List<Entry>> t, int region, java.util.Set<String> need) {
        if (region < 0 || region >= t.size()) {
            return false;
        }
        for (Entry e : t.get(region)) {
            if (need.contains(e.entity())) {
                return true;
            }
        }
        return false;
    }

    static int questPlace(ServerLevel level, ServerPlayer player, int x, int z, BlockPos at, List<Entry> list) {
        int total = 0;
        for (Entry e : list) {
            total += Math.max(1, e.weight());
        }
        int k = level.random.nextInt(total);
        Entry pick = list.get(0);
        for (Entry e : list) {
            k -= Math.max(1, e.weight());
            if (k < 0) {
                pick = e;
                break;
            }
        }
        int n = pick.min() + (pick.max() > pick.min() ? level.random.nextInt(pick.max() - pick.min() + 1) : 0);
        int made = 0;
        for (int i = 0; i < n; i++) {
            BlockPos p = i == 0 ? at : ground(level, x + level.random.nextInt(5) - 2, z + level.random.nextInt(5) - 2);
            if (p != null && spawn(level, pick.entity(), p, player) != null) {
                made++;
            }
        }
        if (made > 0) {
            SkyAbyss.LOGGER.debug("Region spawner: quest foe {} x{} at {}", pick.entity(), made, at.toShortString());
        }
        return made;
    }

    // ---------------------------------------------------------------- 外れの道の野盗の見回り (2〜3 体の組。人ごとに PATROL_EVERY に一度まで)
    public static final int PATROL_EVERY = 20 * 90;
    public static final int PATROL_ODDS = 6;
    public static final double PATROL_ROAD = 48;
    public static final String PATROL_TAG = "skyabyss_patrol";
    private static final Map<UUID, Long> PATROL_NEXT = jp.revati.skyabyss.util.PlayerMaps.track(new ConcurrentHashMap<>());

    static int patrol(ServerLevel level, ServerPlayer player) {
        long now = level.getGameTime();
        if (now < PATROL_NEXT.getOrDefault(player.getUUID(), 0L) || level.random.nextInt(PATROL_ODDS) != 0) {
            return 0;
        }
        BlockPos at = roadAhead(level, player);
        if (at == null || jp.revati.skyabyss.opening.site.SiteGuard.inTown(level, at)) {
            return 0;
        }
        PATROL_NEXT.put(player.getUUID(), now + PATROL_EVERY);
        String[] crew = level.random.nextBoolean() ? new String[] {"skyabyss:bandit", "skyabyss:bandit_archer"}
                : new String[] {"skyabyss:bandit", "skyabyss:bandit_archer", "skyabyss:bandit"};
        int made = 0;
        for (int i = 0; i < crew.length; i++) {
            BlockPos p = i == 0 ? at : ground(level, at.getX() + level.random.nextInt(5) - 2, at.getZ() + level.random.nextInt(5) - 2);
            Mob m = p == null ? null : spawn(level, crew[i], p, player);
            if (m != null) {
                m.addTag(PATROL_TAG);
                made++;
            }
        }
        return made;
    }

    // 人から MIN_DIST〜PATROL_ROAD の、道の上の地面 (近くに道が無ければ null)
    @Nullable
    static BlockPos roadAhead(ServerLevel level, ServerPlayer player) {
        double px = player.getX();
        double pz = player.getZ();
        for (List<BlockPos> line : ContinentLayout.get().roads()) {
            for (int i = 1; i < line.size(); i++) {
                BlockPos a = line.get(i - 1);
                BlockPos b = line.get(i);
                double len = Math.hypot(b.getX() - a.getX(), b.getZ() - a.getZ());
                int steps = Math.max(1, (int) (len / 4));
                for (int k = 0; k <= steps; k++) {
                    double t = k / (double) steps;
                    double x = a.getX() + (b.getX() - a.getX()) * t;
                    double z = a.getZ() + (b.getZ() - a.getZ()) * t;
                    double d = Math.hypot(x - px, z - pz);
                    if (d >= MIN_DIST + 6 && d <= PATROL_ROAD && level.random.nextInt(3) == 0) {
                        BlockPos g = ground(level, (int) Math.floor(x), (int) Math.floor(z));
                        if (g != null) {
                            return g;
                        }
                    }
                }
            }
        }
        return null;
    }

    // 群れの頭にする: 体力 ×PACK_LEAD_HEALTH と、遠くからも見える名札
    public static void lead(Mob m) {
        net.minecraft.world.entity.ai.attributes.AttributeInstance hp = m.getAttribute(net.minecraft.world.entity.ai.attributes.Attributes.MAX_HEALTH);
        if (hp != null && !hp.hasModifier(PACK_HEALTH)) {
            hp.addPermanentModifier(new net.minecraft.world.entity.ai.attributes.AttributeModifier(PACK_HEALTH, PACK_LEAD_HEALTH - 1,
                    net.minecraft.world.entity.ai.attributes.AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL));
        }
        m.setHealth(m.getMaxHealth());
        m.addTag(PACK_LEAD_TAG);
        m.setCustomName(net.minecraft.network.chat.Component.translatable("entity.skyabyss.pack_leader", m.getType().getDescription())
                .withStyle(net.minecraft.ChatFormatting.GOLD));
        m.setCustomNameVisible(true);
        // 頭の Lv は土地の基準 +3 (combat/FoeLevel)
        jp.revati.skyabyss.combat.FoeLevel.lead(m);
    }

    @Nullable
    static BlockPos ground(ServerLevel level, int x, int z) {
        if (!level.hasChunk(x >> 4, z >> 4)) {
            return null;
        }
        int y = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z);
        BlockPos at = new BlockPos(x, y, z);
        if (!level.getBlockState(at.below()).isSolid() || !level.getBlockState(at).isAir() || !level.getBlockState(at.above()).isAir()
                || !level.getFluidState(at.below()).isEmpty()) {
            return null;
        }
        return at;
    }

    @Nullable
    public static Mob spawn(ServerLevel level, String entity, BlockPos at, ServerPlayer owner) {
        ResourceLocation key = ResourceLocation.tryParse(entity);
        EntityType<?> type = key == null ? null : BuiltInRegistries.ENTITY_TYPE.getOptional(key).orElse(null);
        if (type == null) {
            return null;
        }
        Entity e = type.create(level);
        if (!(e instanceof Mob mob)) {
            if (e != null) {
                e.discard();
            }
            return null;
        }
        mob.moveTo(at.getX() + 0.5, at.getY(), at.getZ() + 0.5, level.random.nextFloat() * 360f, 0f);
        mob.finalizeSpawn(level, level.getCurrentDifficultyAt(at), MobSpawnType.EVENT, null);
        mob.addTag(TAG);
        mob.addTag(REGION_TAG);
        LIVE.put(mob.getUUID(), owner.getUUID());
        if (!level.addFreshEntity(mob)) {
            LIVE.remove(mob.getUUID());
            return null;
        }
        return mob;
    }

    public static boolean isLive(UUID id) {
        return LIVE.containsKey(id);
    }

    static int nearCount(ServerLevel level, ServerPlayer p) {
        return level.getEntitiesOfClass(Mob.class, p.getBoundingBox().inflate(NEAR), m -> m.getTags().contains(REGION_TAG) && m.isAlive()).size();
    }

    // 倒れた・消えた物の記録を落とし、どの人からも 96 より遠い物を消す
    static void sweep(ServerLevel level) {
        Map<UUID, Boolean> seen = new HashMap<>();
        for (var it = LIVE.entrySet().iterator(); it.hasNext(); ) {
            var en = it.next();
            Entity mob = level.getEntity(en.getKey());
            if (mob == null || !mob.isAlive()) {
                it.remove();
                continue;
            }
            boolean kept = false;
            for (ServerPlayer p : level.players()) {
                if (p.distanceToSqr(mob) <= KEEP * KEEP) {
                    kept = true;
                    break;
                }
            }
            seen.put(en.getKey(), kept);
            if (!kept) {
                mob.discard();
                it.remove();
            }
        }
    }

    // 自己テスト用
    public static void clearAll(ServerLevel level) {
        for (UUID id : List.copyOf(LIVE.keySet())) {
            Entity e = level.getEntity(id);
            if (e != null) {
                e.discard();
            }
        }
        LIVE.clear();
    }
}
