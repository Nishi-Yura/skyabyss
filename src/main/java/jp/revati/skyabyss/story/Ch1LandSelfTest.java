package jp.revati.skyabyss.story;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

import com.mojang.authlib.GameProfile;

import jp.revati.skyabyss.SkyAbyss;
import jp.revati.skyabyss.quest.QuestDef;
import jp.revati.skyabyss.quest.QuestLog;
import jp.revati.skyabyss.quest.QuestManager;
import jp.revati.skyabyss.quest.Quests;
import net.minecraft.server.MinecraftServer;
import net.neoforged.neoforge.common.util.FakePlayer;
import net.neoforged.neoforge.common.util.FakePlayerFactory;

// 一章の土地のメイン (docs/design/42 の 2 章、2026-12-17。tools/gen/story/gen_land_mains.py の「一章」)。SKYABYSS_SELFTEST_ONLY="ch1 land"
// 読み込めること、と開く順: 「雲の下の歌」がイサナを探す段に来たら鯨見の町 → 小石の野営 → 苔塚。北見の塔は支度の段から、鯨の鼻の洞は跡地に着いてから。
public final class Ch1LandSelfTest {
    static final String[] IDS = {"ch1/whale_town", "ch1/koishi_camp", "ch1/moss_barrow", "ch1/northwatch", "ch1/whale_nostril"};

    private Ch1LandSelfTest() {
    }

    public static void run(MinecraftServer server) {
        List<String> f = new ArrayList<>();
        for (String id : IDS) {
            QuestDef def = QuestManager.quest(id);
            check(f, def != null && def.main() && "titan_whale".equals(def.chapter()), id + " is not loaded as a chapter-1 main quest");
        }
        check(f, QuestManager.loadErrors().stream().noneMatch(s -> s.contains("ch1/")), "chapter-1 quests were flagged: " + QuestManager.loadErrors());
        // 足し書きの会話 (dialogue/ch1/land_*.json) が元の会話に混ざっていること
        String[][] nodes = {{"guest_town_guide_whale", "ch1m_g1", "ch1m_g3"}, {"whale_chaser", "ch1m_i1", "ch1m_i2"}, {"artisan", "ch1m_a1", "ch1m_a2"}};
        for (String[] n : nodes) {
            jp.revati.skyabyss.npc.Dialogue d = jp.revati.skyabyss.npc.DialogueManager.dialogue(SkyAbyss.MODID + ":" + n[0]);
            check(f, d != null && d.nodes().containsKey(n[1]) && d.nodes().containsKey(n[2]), n[0] + " is missing the chapter-1 land nodes " + n[1] + ".." + n[2]);
        }
        check(f, jp.revati.skyabyss.npc.DialogueManager.loadErrors().stream().noneMatch(s -> s.contains("ch1/land_")),
                "chapter-1 land dialogue was flagged: " + jp.revati.skyabyss.npc.DialogueManager.loadErrors());
        FakePlayer p = FakePlayerFactory.get(server.overworld(), new GameProfile(UUID.randomUUID(), "skyabyss_ch1land"));
        try {
            Quests.start(p, "main_song");
            Quests.poll(p, false);
            check(f, !has(p, "ch1/whale_town"), "ch1/whale_town opened before the storyteller sent you north");
            toStage(p, "main_song", "find_chaser");
            Quests.poll(p, false);
            check(f, has(p, "ch1/whale_town"), "ch1/whale_town did not open on the find-Isana stage");
            check(f, !has(p, "ch1/koishi_camp") && !has(p, "ch1/northwatch"), "camp or tower opened before the whale town quest was done");
            finish(p, "ch1/whale_town");
            Quests.poll(p, false);
            check(f, has(p, "ch1/koishi_camp"), "ch1/koishi_camp did not open after the whale town");
            check(f, !has(p, "ch1/northwatch"), "ch1/northwatch opened before the prepare stage");
            toStage(p, "main_song", "prepare");
            Quests.poll(p, false);
            check(f, has(p, "ch1/northwatch"), "ch1/northwatch did not open on the prepare stage");
            check(f, !has(p, "ch1/whale_nostril"), "ch1/whale_nostril opened before reaching the ruins");
            finish(p, "ch1/koishi_camp");
            Quests.poll(p, false);
            check(f, has(p, "ch1/moss_barrow"), "ch1/moss_barrow did not open after the camp");
            toStage(p, "main_song", "see_whale");
            Quests.poll(p, false);
            check(f, has(p, "ch1/whale_nostril"), "ch1/whale_nostril did not open once at the ruins");
        } finally {
            for (String id : IDS) {
                Quests.forget(p, id);
            }
            Quests.forget(p, "main_song");
        }
        if (f.isEmpty()) {
            SkyAbyss.LOGGER.info("SELFTEST ch1 land PASSED (5 land quests load and open in order: town, camp, barrow, tower at prepare, cave at the ruins)");
        } else {
            SkyAbyss.LOGGER.error("SELFTEST ch1 land FAILED: {}", f);
        }
    }

    private static boolean has(FakePlayer p, String id) {
        return QuestLog.of(p).entry(id) != null;
    }

    private static String stageId(FakePlayer p, String quest) {
        QuestLog.Entry e = QuestLog.of(p).entry(quest);
        QuestDef def = QuestManager.quest(quest);
        if (e == null || def == null || e.done || e.stage >= def.stages().size()) {
            return "";
        }
        return def.stages().get(e.stage).id();
    }

    private static void toStage(FakePlayer p, String quest, String stage) {
        for (int i = 0; i < 12 && !stage.equals(stageId(p, quest)) && has(p, quest) && !QuestLog.of(p).entry(quest).done; i++) {
            Quests.forceStage(p, quest);
        }
    }

    private static void finish(FakePlayer p, String id) {
        for (int i = 0; i < 12 && has(p, id) && !QuestLog.of(p).entry(id).done; i++) {
            Quests.forceStage(p, id);
        }
    }

    private static void check(List<String> f, boolean ok, String what) {
        if (!ok) {
            f.add(what);
        }
    }
}
