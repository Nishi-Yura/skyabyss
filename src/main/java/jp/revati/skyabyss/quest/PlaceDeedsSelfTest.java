package jp.revati.skyabyss.quest;

import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.UUID;

import com.google.gson.JsonParser;
import com.mojang.authlib.GameProfile;

import jp.revati.skyabyss.SkyAbyss;
import jp.revati.skyabyss.world.continent.ContinentPois;
import net.minecraft.server.MinecraftServer;
import net.neoforged.neoforge.common.util.FakePlayer;
import net.neoforged.neoforge.common.util.FakePlayerFactory;

// 名のある場所でする事 (PlaceDeeds、docs/design/42 の 2 節)。SKYABYSS_SELFTEST_ONLY="place deeds"
// 場所が大陸にあること、頼みの数と所の数がそろうこと、日英の文があること、全部済ませると段が進み、同じ所は二度数えないこと
public final class PlaceDeedsSelfTest {
    private PlaceDeedsSelfTest() {
    }

    public static void run(MinecraftServer server) {
        List<String> f = new ArrayList<>();
        Set<String> places = new HashSet<>();
        ContinentPois.all().forEach(p -> places.add(p.name()));
        Set<String> lang = new HashSet<>();
        for (String code : List.of("ja_jp", "en_us")) {
            for (String ns : List.of("skyabyss", "skyabyss_ch1", "skyabyss_ch2", "skyabyss_ch3", "skyabyss_ch4", "skyabyss_story")) {
                try (var in = SkyAbyss.class.getResourceAsStream("/assets/" + ns + "/lang/" + code + ".json")) {
                    if (in != null) {
                        JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject().keySet().forEach(k -> lang.add(code + ":" + k));
                    }
                } catch (java.io.IOException e) {
                    f.add("cannot read " + ns + "/" + code);
                }
            }
        }
        Set<String> used = new HashSet<>();
        for (QuestDef q : QuestManager.all()) {
            for (int st = 0; st < q.stages().size(); st++) {
                for (QuestDef.Objective ob : q.stages().get(st).objectives()) {
                    for (String t : ob.targets()) {
                        if (ob.type().equals("signal") && t.startsWith(PlaceDeeds.PREFIX)) {
                            used.add(t.substring(PlaceDeeds.PREFIX.length()));
                            walk(server, f, q.id(), st, ob, t.substring(PlaceDeeds.PREFIX.length()));
                        }
                    }
                }
            }
        }
        for (PlaceDeeds.Deed d : PlaceDeeds.ALL.values()) {
            check(f, places.contains(d.place()), d.place() + " is not a place of the continent");
            check(f, used.contains(d.place()), d.place() + " is asked by no quest");
            for (int k = 1; k <= d.spots().length; k++) {
                for (String code : List.of("ja_jp", "en_us")) {
                    check(f, lang.contains(code + ":message.skyabyss.deed." + d.place() + "." + k), code + " has no text for " + d.place() + " " + k);
                }
            }
        }
        if (f.isEmpty()) {
            SkyAbyss.LOGGER.info("SELFTEST place deeds PASSED ({} places with things to do: on the map, asked by a quest, texts in both languages, all spots move the quest on, no spot counts twice)",
                    PlaceDeeds.ALL.size());
        } else {
            SkyAbyss.LOGGER.error("SELFTEST place deeds FAILED: {}", f);
        }
    }

    // その段まで進めた人が、所を全部済ませると次の段へ進む
    private static void walk(MinecraftServer server, List<String> f, String quest, int stage, QuestDef.Objective ob, String place) {
        PlaceDeeds.Deed d = PlaceDeeds.ALL.get(place);
        if (d == null) {
            f.add(quest + " asks for an unknown place " + place);
            return;
        }
        check(f, ob.count() == d.spots().length, quest + " asks " + ob.count() + " but " + place + " has " + d.spots().length + " spots");
        FakePlayer p = FakePlayerFactory.get(server.overworld(), new GameProfile(UUID.randomUUID(), "skyabyss_deeds"));
        try {
            Quests.start(p, quest);
            for (int i = 0; i < 12 && QuestLog.of(p).entry(quest) != null && QuestLog.of(p).entry(quest).stage < stage; i++) {
                Quests.forceStage(p, quest);
            }
            QuestLog.Entry e = QuestLog.of(p).entry(quest);
            if (e == null || e.stage != stage) {
                f.add(quest + " does not reach the stage of " + place);
                return;
            }
            check(f, PlaceDeeds.current(p) == d, place + " is not offered on the stage of " + quest);
            for (int k = 0; k < d.spots().length; k++) {
                check(f, !e.done && e.stage == stage, quest + " moved on after only " + k + " spots");
                check(f, PlaceDeeds.finish(p, d, k), place + " spot " + k + " could not be done");
                check(f, !PlaceDeeds.finish(p, d, k), place + " spot " + k + " counted twice");
            }
            e = QuestLog.of(p).entry(quest);
            check(f, e != null && (e.done || e.stage > stage), quest + " did not move on after every spot of " + place);
        } finally {
            Quests.forget(p, quest);
        }
    }

    private static void check(List<String> f, boolean ok, String what) {
        if (!ok) {
            f.add(what);
        }
    }
}
