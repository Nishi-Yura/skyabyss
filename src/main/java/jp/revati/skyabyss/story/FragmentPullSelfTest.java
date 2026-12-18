package jp.revati.skyabyss.story;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

import jp.revati.skyabyss.SkyAbyss;
import jp.revati.skyabyss.loot.TitanMemoryData;
import jp.revati.skyabyss.progress.Titans;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.neoforge.common.util.FakePlayerFactory;

// 二つ目の欠片の引き合う演出 (FragmentPull)。SKYABYSS_SELFTEST_ONLY="fragment pull"
// 数え方 (巨神の記録の欠片)・一つ目と三つ目では始まらない・二つ目で始まる、を確かめる。粒と音は画面の台本で見る。
public final class FragmentPullSelfTest {
    private FragmentPullSelfTest() {
    }

    public static void run(MinecraftServer server) {
        List<String> f = new ArrayList<>();
        ServerPlayer p = FakePlayerFactory.get(server.overworld(), new com.mojang.authlib.GameProfile(UUID.randomUUID(), "pull_t"));
        TitanMemoryData memory = TitanMemoryData.get(server);
        UUID id = p.getUUID();
        check(f, FragmentPull.received(server, id) == 0, "a new player already counts fragments");
        memory.record(id, Titans.STONE_WHALE).fragment = true;
        FragmentPull.received(p);
        check(f, !FragmentPull.running(id), "the pull started on the first fragment");
        memory.record(id, Titans.THUNDER_WING).fragment = true;
        check(f, FragmentPull.received(server, id) == 2, "two titan records did not count as two fragments");
        FragmentPull.received(p);
        check(f, FragmentPull.running(id), "the pull did not start on the second fragment");
        memory.record(id, Titans.EMBER).fragment = true;
        check(f, FragmentPull.received(server, id) == 3, "three titan records did not count as three fragments");
        if (f.isEmpty()) {
            SkyAbyss.LOGGER.info("SELFTEST fragment pull PASSED (counts the titans' fragments, starts only on the second)");
        } else {
            SkyAbyss.LOGGER.error("SELFTEST fragment pull FAILED: {}", f);
        }
    }

    private static void check(List<String> f, boolean ok, String what) {
        if (!ok) {
            f.add(what);
        }
    }
}
