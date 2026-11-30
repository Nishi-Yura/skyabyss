package jp.revati.skyabyss.map;

import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.UUID;

import org.jetbrains.annotations.Nullable;

import jp.revati.skyabyss.opening.OpeningBeat;
import jp.revati.skyabyss.opening.OpeningDirector;
import jp.revati.skyabyss.opening.OpeningState;
import jp.revati.skyabyss.opening.site.ChapterSites;
import jp.revati.skyabyss.opening.site.SiteData;
import jp.revati.skyabyss.progress.Titans;
import jp.revati.skyabyss.story.Chapters;
import jp.revati.skyabyss.titan.end.TitanDormancy;
import jp.revati.skyabyss.titan.travel.TitanCalls;
import jp.revati.skyabyss.titan.travel.TravelDest;
import jp.revati.skyabyss.titan.travel.TravelState;
import jp.revati.skyabyss.titan.travel.TravelWorldData;
import jp.revati.skyabyss.titan.travel.Voyages;
import jp.revati.skyabyss.titan.young.YoungReach;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.phys.Vec3;

// 旅の地図 (M キー) に載せる印を、サーバーで一人ぶん集める。**印の出どころはここ一か所**。
// 地図の画面 (client/map/TravelMapScreen) はこの一覧と、クライアントがもともと持っている自分・仲間・墓・目的の標だけを描く。
//
//   町 (鐘の宿り)   序盤の場所 shelter。語り部に会った (STORYTELLER) か近くに来たら「見た」、それまでは野営地からの方角だけの「噂」
//   野営地          camp。いつも見た (目覚めの場所)
//   巨大な足跡      footprint。足跡の拍子 (FOOTPRINTS) のあと
//   巨神の骨        ribs。骨の拍子 (BONES) のあと見た。イサナ (ISANA) のあとは町からの方角の噂
//   章の跡地        ChapterGrounds の四つの跡地。その章が開いた人に、都からの方角だけの「噂」。跡地の近く (96) に来たら「見た」
//                   (SiteData.Ground.seen に残る)。その章を終えた人にはいつも「見た」
//   章の場所        ChapterSites の小要素。その人が使う拠点 (跡地を含む) の分で、近くに着いた (arrived) ものだけ。
//   碑              覚えた碑 (TravelState.waymarks)。壊された碑は出さない
//   巨神            出会った巨神の今の場所 (読み込まれていなければ最後に見た場所)。眠った巨神・まだ姿を見せない巨神は出さない
// すでに遊んでいた人 (OpeningState.legacy) には序盤の場所を全部「見た」で出す。新しい保存は足さない (記録はどれも既存のものを読む)。
//
// 32 の祠は kind = SHRINE (建っている祠を、その巨神の心臓を止めた人にだけ。extra = 巨神の名前)。
// 言伝ての板の依頼の目印も同じ。画面の側は kind を知っていれば描ける (MapSprites)。
// 名のある強敵の棲み家は kind = FOE (いつも出す。name = 名札の鍵、extra = 今いれば "alive"。world.continent.NamedFoes)
public final class MapMarks {
    // 印の種類 (画面の絵の番号と同じ順。MapSprites)
    public enum Kind {
        // 足すときは末尾に (パケットは順番の番号で送る)。TERRITORY = 土地の旗を持つ組合 (endgame/GuildWeek)、LOOTCAMP = 巡り路の野営地 (endgame/CircuitCamps)
        // FISHING = 見つけた釣り場 (fishing/FishingSpots)
        TOWN, CAMP, FOOTPRINT, RIBS, WAYMARK, SITE, TITAN, SHRINE, SPAWN, FOE, TERRITORY, LOOTCAMP, FISHING
    }

    // 一つの印。name は文の鍵の材料 (種類ごと。画面の MapText が文にする)、extra は付け足し (碑の土地の名・章の ID)。
    // rumor = 噂 (x, z はおおよその位置。画面は距離を出さず方角だけ)。color は縁取りの色 (0xRRGGBB。0 なら種類の既定)
    public record Mark(Kind kind, String id, String name, String extra, int x, int z, boolean rumor, int color) {
    }

    // 地図の中心 (町。まだ決まっていなければ世界のスポーン地点) と印
    public record Sheet(int centerX, int centerZ, boolean townKnown, List<Mark> marks) {
    }

    // 送る印の上限 (仲間・墓・目的はクライアントの分で、ここには入らない)
    // 印の数の上限 (見どころ 100 と町・跡地・巨神などが入る数)
    public static final int MAX = 256;
    // 「近くに来た」とみなす距離 (町を見た)
    static final int SEEN_NEAR = 64;

    private MapMarks() {
    }

    // ---------------------------------------------------------------- 一人ぶん
    public static Sheet collect(ServerPlayer player) {
        ServerLevel over = player.server.overworld();
        SiteData data = SiteData.get(over);
        OpeningState opening = OpeningDirector.state(player);
        BlockPos here = player.level() == over ? player.blockPosition() : null;
        Knowledge k = Knowledge.of(opening, here);
        List<Mark> out = new ArrayList<>();
        List<Spot> spots = new ArrayList<>();
        if (data.planned()) {
            for (SiteData.Entry e : data.entries()) {
                spots.add(new Spot(e.kind, e.index, e.pos));
            }
        }
        BlockPos town = openingMarks(spots, k, out);
        groundMarks(data.grounds(), player.getUUID(), Chapters.of(player), here, town, out);
        townRumors(player, data.grounds(), out);
        chapterMarks(data, player.getUUID(), out);
        waymarkMarks(Voyages.state(player), TravelWorldData.get(player.server), out);
        titanMarks(player, over, out);
        shrineMarks(player, out);
        foeMarks(out);
        territoryMarks(player.server, out);
        for (jp.revati.skyabyss.endgame.CircuitCamps.Camp c : jp.revati.skyabyss.endgame.CircuitCamps.all()) {
            out.add(new Mark(Kind.LOOTCAMP, "lootcamp:" + c.id(), "", c.id(), c.x(), c.z(), false, 0xF2C14E));
        }
        // 見つけた釣り場
        for (jp.revati.skyabyss.fishing.FishingSpots.Spot s : jp.revati.skyabyss.fishing.FishingSpots.ready()) {
            if (jp.revati.skyabyss.fishing.FishingSpots.found(player, s)) {
                out.add(new Mark(Kind.FISHING, s.id(), "", String.valueOf(s.land()), s.x(), s.z(), false, 0x5FC8F0));
            }
        }
        // 祠と開いた章の跡地のありか (前は書庫番の「地図の写し」で載った。書庫番を消したので最初から)
        archiveMarks(player.server, data.grounds(), Chapters.of(player), out);
        if (data.first("camp") == null) {
            BlockPos s = over.getSharedSpawnPos();
            out.add(new Mark(Kind.SPAWN, "spawn", "spawn", "", s.getX(), s.getZ(), false, 0));
        }
        // 天と淵の大陸の見どころは最後に (多いので、上限で切れるならここから切れる)
        poiMarks(player, spots, out);
        BlockPos center = town != null ? town : over.getSharedSpawnPos();
        boolean townKnown = out.stream().anyMatch(m -> m.kind() == Kind.TOWN && !m.rumor());
        return new Sheet(center.getX(), center.getZ(), townKnown, out.size() > MAX ? List.copyOf(out.subList(0, MAX)) : List.copyOf(out));
    }

    // 土地の旗を持つ組合 (2026-11-03 の声「まっぷでどこのギルドが領地占領しているかわかる様にしてほしい」)。町の東に、組合の色の旗と名前。
    // name = 組合の名前、extra = 土地 (RegionSpawner.REGIONS の名前)、id = "territory:" + 組合の略号、color = 組合の色
    static void territoryMarks(net.minecraft.server.MinecraftServer server, List<Mark> out) {
        jp.revati.skyabyss.endgame.GuildWeek week = jp.revati.skyabyss.endgame.GuildWeek.get(server);
        jp.revati.skyabyss.facility.guild.GuildData guilds = jp.revati.skyabyss.facility.guild.GuildData.get(server);
        jp.revati.skyabyss.world.continent.ContinentLayout lay = jp.revati.skyabyss.world.continent.ContinentLayout.get();
        for (int r : jp.revati.skyabyss.endgame.RegionFame.LANDS) {
            String land = jp.revati.skyabyss.world.continent.RegionSpawner.REGIONS[r];
            String gid = week.flag(r);
            BlockPos at = r == jp.revati.skyabyss.world.continent.ContinentMap.MEADOW ? lay.capital() : lay.town(land);
            if (gid == null || at == null) {
                continue;
            }
            jp.revati.skyabyss.facility.guild.GuildData.Guild g = guilds.byId(gid);
            String name = g != null ? g.name : week.name(gid);
            String tag = g != null && g.tag != null ? g.tag : "";
            int color = g != null ? g.color & 0xFFFFFF : 0xF2C14E;
            out.add(new Mark(Kind.TERRITORY, "territory:" + tag, name, land, at.getX() + TERRITORY_EAST, at.getZ(), false, color));
        }
    }

    // 旗の印を町の印から東へ離す (町と、町の北の野営地の札に重ねない)
    static final int TERRITORY_EAST = 80;

    // 名のある強敵の棲み家 (土地ごとに一つ。生きていれば赤く縁取る)
    static void foeMarks(List<Mark> out) {
        for (int r = 0; r < jp.revati.skyabyss.world.continent.RegionSpawner.REGIONS.length; r++) {
            var d = jp.revati.skyabyss.world.continent.NamedFoes.def(r);
            BlockPos lair = jp.revati.skyabyss.world.continent.NamedFoes.lair(r);
            if (d == null || lair == null) {
                continue;
            }
            boolean alive = jp.revati.skyabyss.world.continent.NamedFoes.alive(r);
            out.add(new Mark(Kind.FOE, "foe_" + r, d.name(), alive ? "alive" : "", lair.getX(), lair.getZ(), false, alive ? 0xE8443A : 0x9A7A70));
        }
        // 大陸の大事件 (endgame/WorldEvents): 大いなるものが来ている所 (いつも赤く、大きく)
        var ev = jp.revati.skyabyss.endgame.WorldEvents.current();
        var evDef = ev == null ? null : jp.revati.skyabyss.world.continent.NamedFoes.def(ev.region());
        if (evDef != null) {
            out.add(0, new Mark(Kind.FOE, "world_event", evDef.name(), "alive", ev.spot().getX(), ev.spot().getZ(), false, 0xFF2A1A));
        }
    }

    // 天と淵の大陸の見どころ。見つけた所だけ出す (建ったものは建った位置)。碑などの印で、指すと名前。
    // 前は行く前から全部出していたが、地図が印で埋まって見にくかった (2026-11-03 の声「見どころをマップに全部書いてるけど、そのせいでみにくい」)。
    // 見つけていない所へは、頼みの目的の標 (ObjectiveMarker) が案内する
    static void poiMarks(ServerPlayer player, List<Spot> entries, List<Mark> out) {
        if (entries.stream().noneMatch(e -> e.kind().equals(jp.revati.skyabyss.world.continent.ContinentTowns.KIND))) {
            return;
        }
        List<jp.revati.skyabyss.world.continent.ContinentPois.Poi> all = jp.revati.skyabyss.world.continent.ContinentPois.all();
        java.util.Map<Integer, BlockPos> built = new java.util.HashMap<>();
        for (Spot e : entries) {
            if (e.kind().equals(jp.revati.skyabyss.world.continent.ContinentPois.KIND)) {
                built.put(e.index(), e.pos());
            }
        }
        java.util.Set<Integer> found = jp.revati.skyabyss.world.continent.ContinentPois.discovered(player);
        for (int i = 0; i < all.size(); i++) {
            jp.revati.skyabyss.world.continent.ContinentPois.Poi poi = all.get(i);
            if (!poi.site()) {
                continue;
            }
            if (!found.contains(i)) {
                continue;
            }
            BlockPos at = built.getOrDefault(i, new BlockPos(poi.x(), 0, poi.z()));
            // 名のある場所は名 (MapText が map.skyabyss.poi_name.<名> にする)
            out.add(new Mark(Kind.WAYMARK, "poi" + i, poi.name(), "poi:" + poi.kind(), at.getX(), at.getZ(), false, 0));
        }
    }

    // 序盤の拍子から読む「知っていること」(純粋。自己テスト向けに分けてある)
    public record Knowledge(boolean legacy, Set<OpeningBeat> done, @Nullable BlockPos here) {
        static Knowledge of(OpeningState s, @Nullable BlockPos here) {
            return new Knowledge(s.legacy(), s.doneBeats(), here);
        }

        boolean did(OpeningBeat beat) {
            return legacy || done.contains(beat);
        }

        boolean near(BlockPos p) {
            return here != null && horizontal(here, p) <= SEEN_NEAR;
        }
    }

    // 序盤の場所の一つ (SiteData.Entry の読むところだけ)
    public record Spot(String kind, int index, BlockPos pos) {
    }

    // 序盤の場所の印を out に足し、町の位置 (なければ null) を返す
    @Nullable
    public static BlockPos openingMarks(List<Spot> entries, Knowledge k, List<Mark> out) {
        Spot shelter = first(entries, "shelter");
        Spot camp = first(entries, "camp");
        BlockPos town = shelter == null ? null : shelter.pos();
        boolean townSeen = town != null && (k.did(OpeningBeat.STORYTELLER) || k.near(town));
        if (camp != null) {
            out.add(new Mark(Kind.CAMP, "camp", "camp", "", camp.pos().getX(), camp.pos().getZ(), false, 0));
        }
        if (town != null) {
            if (townSeen) {
                out.add(new Mark(Kind.TOWN, "town", "town", "", town.getX(), town.getZ(), false, 0));
            } else {
                // 野営地から見た煙の方角だけ (野営地がなければ出さない)
                if (camp != null) {
                    BlockPos r = rumor(camp.pos(), town, "town".hashCode());
                    out.add(new Mark(Kind.TOWN, "town", "town", "", r.getX(), r.getZ(), true, 0));
                }
            }
        }
        if (k.did(OpeningBeat.FOOTPRINTS)) {
            for (Spot e : entries) {
                if (e.kind().equals("footprint")) {
                    out.add(new Mark(Kind.FOOTPRINT, "footprint" + e.index(), "footprint", "", e.pos().getX(), e.pos().getZ(), false, 0));
                }
            }
        }
        // 天と淵の大陸の土地の町 (いつも出す。名前は map.skyabyss.town.<土地>)
        for (Spot e : entries) {
            if (e.kind().equals(jp.revati.skyabyss.world.continent.ContinentTowns.KIND)) {
                String region = jp.revati.skyabyss.world.continent.ContinentTowns.region(e.index());
                out.add(new Mark(Kind.TOWN, "town_" + region, "town", region, e.pos().getX(), e.pos().getZ(), false, 0));
            }
        }
        // 外れの集落 (いつも出す。まだ建っていない所も図の置き場に。外れの行き先が地図から見える。名前は map.skyabyss.town.hamlet_<鍵>)
        if (entries.stream().anyMatch(e -> e.kind().equals(jp.revati.skyabyss.world.continent.ContinentTowns.KIND))) {
            java.util.List<jp.revati.skyabyss.world.continent.ContinentLayout.Frontier> hs = jp.revati.skyabyss.world.continent.FrontierHamlets.spots();
            for (int i = 0; i < hs.size(); i++) {
                BlockPos at = hs.get(i).pos();
                for (Spot e : entries) {
                    if (e.kind().equals(jp.revati.skyabyss.world.continent.FrontierHamlets.KIND) && e.index() == i) {
                        at = e.pos();
                    }
                }
                String id = jp.revati.skyabyss.world.continent.FrontierHamlets.townId(i);
                out.add(new Mark(Kind.TOWN, id, "town", id, at.getX(), at.getZ(), false, 0));
            }
        }
        Spot ribsSpot = first(entries, "ribs");
        BlockPos ribs = ribsSpot == null ? null : ribsSpot.pos();
        if (ribs != null) {
            int whale = TravelDest.titanColor(Titans.STONE_WHALE);
            if (k.did(OpeningBeat.BONES) || k.near(ribs)) {
                out.add(new Mark(Kind.RIBS, "ribs", "ribs", "", ribs.getX(), ribs.getZ(), false, whale));
            } else if (k.did(OpeningBeat.ISANA) && town != null) {
                BlockPos r = rumor(town, ribs, "ribs".hashCode());
                out.add(new Mark(Kind.RIBS, "ribs", "ribs", "", r.getX(), r.getZ(), true, whale));
            }
        }
        return town;
    }

    // 章の跡地: その章が開いた人に噂 (都からの方角)、近くに来た人・その章を終えた人に見た
    public static void groundMarks(List<SiteData.Ground> grounds, UUID player, Chapters now, @Nullable BlockPos here, @Nullable BlockPos town, List<Mark> out) {
        for (SiteData.Ground g : grounds) {
            Chapters ch = Chapters.byId(g.chapter);
            if (ch == null || now.ordinal() < ch.ordinal()) {
                continue;
            }
            int color = ch.titan() == null ? 0 : TravelDest.titanColor(ch.titan());
            boolean seen = g.seen.contains(player) || now.ordinal() > ch.ordinal()
                    || (here != null && horizontal(here, g.center) <= jp.revati.skyabyss.opening.site.ChapterGrounds.SEEN_NEAR);
            String name = groundName(ch);
            if (seen) {
                out.add(new Mark(Kind.SITE, "ground:" + ch.id(), name, ch.id(), g.center.getX(), g.center.getZ(), false, color));
            } else if (town != null) {
                BlockPos r = rumor(town, g.center, name.hashCode());
                out.add(new Mark(Kind.SITE, "ground:" + ch.id(), name, ch.id(), r.getX(), r.getZ(), true, color));
            }
        }
    }

    // 天と淵の大陸: 章の土地の町に着いたら、その章の跡地の噂を本当の位置に (00 の 278 = A: 町が章の入口。42 の 1.4)
    static void townRumors(ServerPlayer player, List<SiteData.Ground> grounds, List<Mark> out) {
        if (!jp.revati.skyabyss.world.continent.ContinentPois.in(player.serverLevel())) {
            return;
        }
        for (SiteData.Ground g : grounds) {
            Chapters ch = Chapters.byId(g.chapter);
            String town = ch == null || ch.titan() == null ? null : switch (ch.titan()) {
                case Titans.STONE_WHALE -> "whale";
                case Titans.TIDE_SHELL -> "tide";
                case Titans.THUNDER_WING -> "storm";
                case Titans.EMBER -> "ember";
                default -> null;
            };
            if (town == null || !jp.revati.skyabyss.world.continent.ContinentAreas.visited(player, town)) {
                continue;
            }
            String id = "ground:" + ch.id();
            for (int i = 0; i < out.size(); i++) {
                Mark m = out.get(i);
                if (m.id().equals(id) && m.rumor()) {
                    out.set(i, new Mark(m.kind(), m.id(), m.name(), m.extra(), g.center.getX(), g.center.getZ(), false, m.color()));
                }
            }
        }
    }

    // 書庫番の地図の写し (35 の 3.2): 開いた章の跡地の噂を本当の位置に、建った祠 (32 の 3.1) を見た印で足す
    public static void archiveMarks(net.minecraft.server.MinecraftServer server, List<SiteData.Ground> grounds, Chapters now, List<Mark> out) {
        for (SiteData.Ground g : grounds) {
            Chapters ch = Chapters.byId(g.chapter);
            if (ch == null || now.ordinal() < ch.ordinal()) {
                continue;
            }
            String id = "ground:" + ch.id();
            for (int i = 0; i < out.size(); i++) {
                Mark m = out.get(i);
                if (m.id().equals(id) && m.rumor()) {
                    out.set(i, new Mark(m.kind(), m.id(), m.name(), m.extra(), g.center.getX(), g.center.getZ(), false, m.color()));
                }
            }
        }
        // 祠は建つ前から決まった場所に出す (2026-11-09 の声「マップから祠きえた？」: 建った記録だけを見ていたので、
        // 新しい世界や作り直したあとは、祠が建つまで地図に出なかった)
        for (String titan : Titans.all()) {
            BlockPos at = jp.revati.skyabyss.titan.shrine.TitanShrine.posOf(server, titan);
            if (at == null) {
                int[] fixed = jp.revati.skyabyss.world.continent.ContinentLairs.shrine(server.overworld(), titan);
                at = fixed == null ? null : new BlockPos(fixed[0], 0, fixed[1]);
            }
            if (at != null) {
                out.add(new Mark(Kind.SHRINE, "shrine:" + titan, titan, "", at.getX(), at.getZ(), false, TravelDest.titanColor(titan)));
            }
        }
    }

    // 跡地の名前の材料 (map.skyabyss.site.ground_<章の ID>)
    public static String groundName(Chapters ch) {
        return "ground_" + ch.id();
    }

    // 章の小要素: その人の拠点の分で、着いたものだけ。章の道しるべの石は出さない
    static void chapterMarks(SiteData data, UUID player, List<Mark> out) {
        for (SiteData.ChapterPlan plan : data.plans()) {
            if (!plan.players.contains(player)) {
                continue;
            }
            Chapters ch = Chapters.byId(plan.chapter);
            int color = ch == null || ch.titan() == null ? 0 : TravelDest.titanColor(ch.titan());
            for (SiteData.Entry e : plan.sites) {
                if (!e.built || !e.arrived.contains(player)) {
                    continue;
                }
                if (e.blueprint.equals("ch1_road_cairn")) {
                    continue; // 章の道しるべの石 (地図には出さない)
                }
                out.add(new Mark(Kind.SITE, e.siteId + "#" + e.index + "@" + plan.anchor.asLong(), e.siteId, plan.chapter,
                        e.pos.getX(), e.pos.getZ(), false, color));
            }
        }
    }

    static void waymarkMarks(TravelState state, TravelWorldData world, List<Mark> out) {
        for (BlockPos pos : state.waymarks) {
            TravelWorldData.Waymark mark = world.waymark(pos);
            if (mark == null) {
                continue;
            }
            out.add(new Mark(Kind.WAYMARK, "w" + pos.asLong(), mark.name(), mark.biome(), pos.getX(), pos.getZ(), false, 0));
        }
    }

    static void titanMarks(ServerPlayer player, ServerLevel over, List<Mark> out) {
        for (String titan : Titans.all()) {
            // 巨神そのものが見える人だけ (TitanVisibility。心臓を止めた人は、地図でも祠の印で見る)
            if (!TitanCalls.known(titan) || !TitanCalls.met(player, titan) || TitanDormancy.isResting(player.server, titan)
                    || !jp.revati.skyabyss.titan.TitanVisibility.sees(player, titan)) {
                continue;
            }
            Vec3 at = YoungReach.adultPos(over, titan);
            if (at == null) {
                continue;
            }
            out.add(new Mark(Kind.TITAN, "t:" + titan, titan, "", (int) Math.floor(at.x), (int) Math.floor(at.z), false, TravelDest.titanColor(titan)));
        }
    }

    // 巨神の祠 (32 の 3.1): 建っている祠のうち、その巨神の心臓を止めた人 (祠を使える人) にだけ、見たで出す。名前の材料は巨神の名前
    static void shrineMarks(ServerPlayer player, List<Mark> out) {
        shrineMarks(t -> jp.revati.skyabyss.titan.shrine.TitanShrine.posOf(player.server, t),
                t -> jp.revati.skyabyss.titan.shrine.TitanShrine.STOPPED.test(player.server, player.getUUID(), t), out);
    }

    // 純粋な部分 (自己テスト向け): built = 巨神 → 祠の位置 (なければ null)、stopped = その巨神の心臓を止めたか
    public static void shrineMarks(java.util.function.Function<String, BlockPos> built, java.util.function.Predicate<String> stopped, List<Mark> out) {
        for (String titan : Titans.all()) {
            BlockPos at = built.apply(titan);
            if (at == null || !stopped.test(titan)) {
                continue;
            }
            out.add(new Mark(Kind.SHRINE, "s:" + titan, "shrine", titan, at.getX(), at.getZ(), false, TravelDest.titanColor(titan)));
        }
    }

    // ---------------------------------------------------------------- 噂の位置
    // from から見た to の方角を 16 方位に丸め、距離を 100 ブロックに丸めた点 (本当の位置は送らない)。salt で印ごとに少しだけずらす
    public static BlockPos rumor(BlockPos from, BlockPos to, int salt) {
        double dx = to.getX() - from.getX();
        double dz = to.getZ() - from.getZ();
        double dist = Math.max(100, Math.round(Math.hypot(dx, dz) / 100.0) * 100.0);
        double step = Math.PI / 8;
        double a = Math.round(Math.atan2(dz, dx) / step) * step;
        // 同じ方角の噂が重ならないよう、丸めた方角の中で ±1/4 だけ (印ごとに決まった量)
        a += ((Math.floorMod(salt, 7) - 3) / 12.0) * step;
        return new BlockPos(from.getX() + (int) Math.round(Math.cos(a) * dist), 0, from.getZ() + (int) Math.round(Math.sin(a) * dist));
    }

    static double horizontal(BlockPos a, BlockPos b) {
        return Math.hypot(a.getX() - b.getX(), a.getZ() - b.getZ());
    }

    @Nullable
    private static Spot first(List<Spot> entries, String kind) {
        for (Spot e : entries) {
            if (e.kind().equals(kind)) {
                return e;
            }
        }
        return null;
    }

    // ChapterSites の要素の名前の鍵 (無ければ画面は章の名前で呼ぶ)
    public static String siteKey(String elementId) {
        return "map.skyabyss.site." + elementId.replace(ChapterSites.KIND_PREFIX, "");
    }
}
