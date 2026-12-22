package jp.revati.skyabyss.mount;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

import com.mojang.authlib.GameProfile;

import jp.revati.skyabyss.SelfTestRunner;
import jp.revati.skyabyss.SkyAbyss;
import jp.revati.skyabyss.facility.Coins;
import jp.revati.skyabyss.story.ch5.AbyssWorld;
import jp.revati.skyabyss.titan.TitanBacks;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.common.util.FakePlayer;

// 乗り物 (docs/design/38) の自己テスト。SKYABYSS_SELFTEST_ONLY="mount"。
// 見た目と段を鐘銭で買う (章の壁・払えない・二重買い・最大)・呼ぶ・帰す・性能が乗り物に当たる・背中や深淵では呼べない・
// 遠く離れると帰る・持ち主が乗れる・落下で傷つかない・保存して読み直す・厩舎の画面を開いている間だけ買える・笛を一本だけ渡す・絵と翻訳の部品がある
public final class MountSelfTest {
    private MountSelfTest() {
    }

    public static List<SelfTestRunner.Step> steps() {
        return List.of(SelfTestRunner.Step.once("mount (load)", MountSelfTest::load),
                SelfTestRunner.Step.once("mount", 40, MountSelfTest::run),
                SelfTestRunner.Step.once("mount (unload)", MountSelfTest::unload));
    }

    private static BlockPos base(ServerLevel level) {
        // 世界の真ん中の側へ 512 (大陸の世界は出現地点が南西の島なので、外へ向けると世界の縁の外に出る)
        BlockPos spawn = level.getSharedSpawnPos();
        return spawn.offset(spawn.getX() > 0 ? -512 : 512, 0, spawn.getZ() > 0 ? -512 : 512);
    }

    private static void load(MinecraftServer server) {
        ServerLevel level = server.overworld();
        BlockPos b = base(level);
        for (int dx = -1; dx <= 1; dx++) {
            for (int dz = -1; dz <= 1; dz++) {
                level.setChunkForced((b.getX() >> 4) + dx, (b.getZ() >> 4) + dz, true);
            }
        }
    }

    private static void unload(MinecraftServer server) {
        ServerLevel level = server.overworld();
        BlockPos b = base(level);
        for (int dx = -1; dx <= 1; dx++) {
            for (int dz = -1; dz <= 1; dz++) {
                SelfTestRunner.unforce(level, (b.getX() >> 4) + dx, (b.getZ() >> 4) + dz);
            }
        }
    }

    // 絆 (乗った距離で 3 段・名前は II から) と早駆けの道 (4 本・輪を順にくぐる・降りるとやめる・一番を覚える)
    static void bondAndSprint(List<String> f, ServerLevel level, FakePlayer p) {
        MountData d = MountService.data(p);
        d.ridden = 0;
        d.setName("");
        check(f, d.bond() == 0 && !MountService.rename(p, "シロ"), "a mount could be named before bond II");
        MountService.addRide(p, 5000);
        check(f, d.bond() == 1, "5 km did not reach bond I");
        MountService.addRide(p, 15000);
        check(f, d.bond() == 2 && MountService.rename(p, "シロ§aの子と長い長い長い長い名前") && d.name().length() <= MountData.NAME_MAX && !d.name().contains("§"),
                "bond II did not allow a clean name: " + d.name());
        MountService.addRide(p, 30000);
        check(f, d.bond() == 3, "50 km did not reach bond III");
        MountEntity m = MountService.summon(p);
        check(f, m != null && m.bond() == 3, "a summoned mount does not carry the bond");
        MountService.dismiss(p, false);
        d.ridden = 0;
        d.setName("");
    }

    private static void check(List<String> f, boolean ok, String what) {
        if (!ok) {
            f.add(what);
        }
    }

    private static boolean resource(String path) {
        try (java.io.InputStream in = MountSelfTest.class.getResourceAsStream(path)) {
            return in != null;
        } catch (java.io.IOException e) {
            return false;
        }
    }

    private static void run(MinecraftServer server) {
        List<String> f = new ArrayList<>();
        ServerLevel level = server.overworld();
        FakePlayer p = new RidingPlayer(level, new GameProfile(UUID.randomUUID(), "mount_p"));
        BlockPos b = base(level);
        p.setPos(b.getX() + 3.5, level.getMaxBuildHeight() - 20, b.getZ() + 3.5);
        try {
            assets(f);
            shop(f, p);
            summon(f, level, p);
            traits(f, level, p);
            refusal(f, server);
            save(f);
            bondAndSprint(f, level, p);
        } catch (RuntimeException e) {
            SkyAbyss.LOGGER.error("SELFTEST mount crashed", e);
            f.add("crashed: " + e);
        } finally {
            MountService.dismiss(p, false);
            MountService.setChapterOverride(0);
            p.getInventory().clearContent();
        }
        if (f.isEmpty()) {
            SkyAbyss.LOGGER.info("SELFTEST mount PASSED (assets, buy look/tier with coins, chapter wall, summon/dismiss, stats applied, refusal in backs/abyss, far dismiss, ride, tandem (party only, seats start at one and grow with the seats tier up to the look's maximum, the covered wagon's six seats, owner steers), fall immunity, one trait per look, save, shop session, whistle, bond stages and naming)");
        } else {
            f.forEach(m -> SkyAbyss.LOGGER.error("SELFTEST mount FAILED: {}", m));
        }
    }

    private static void assets(List<String> f) {
        String a = "/assets/skyabyss/";
        for (MountLook look : MountLook.values()) {
            check(f, resource(a + "textures/lowpoly/" + look.model() + ".png"), "lowpoly texture " + look.id);
            // 12/03 箱の模型になったので、網の lowpoly/<id>.json は無い (geo と絵だけ)
            check(f, resource(a + "geo/entity/" + look.model() + "_lowpoly.geo.json")
                    && resource(a + "textures/lowpoly/" + look.model() + ".png"), "box model " + look.id);
            check(f, resource(a + "animations/entity/" + look.model() + ".animation.json"), "animation " + look.id);
            check(f, look.seat > 0.8 && look.seat < 2.6 && look.legPitch <= 0 && look.legSpread >= 0, "seat and rider legs " + look.id);
        }
        check(f, resource(a + "textures/item/mount_whistle.png") && resource(a + "models/item/mount_whistle.json"), "whistle item");
        // 乗り物の店は旅の番 (止まり木の番。2026-11-01 に厩舎の番をまとめた)
        check(f, resource(a + "textures/gui/npc_marker/fac_perch_keeper.png"), "travel keeper icon");
        check(f, resource("/data/skyabyss/dialogue/attendant_perch_keeper.json"), "travel keeper dialogue");
        // 幌の荷車の六つの席: 重ならず (0.5 以上離れ)、荷車の中 (横 1、前後 2.5 の内)
        boolean apart = MountEntity.CARRIAGE_SEATS.length == 6;
        for (int i = 0; i < MountEntity.CARRIAGE_SEATS.length; i++) {
            double[] sa = MountEntity.CARRIAGE_SEATS[i];
            apart &= Math.abs(sa[0]) <= 1.0 && Math.abs(sa[2]) <= 2.5;
            for (int j = i + 1; j < MountEntity.CARRIAGE_SEATS.length; j++) {
                double[] sb = MountEntity.CARRIAGE_SEATS[j];
                apart &= Math.hypot(sa[0] - sb[0], sa[2] - sb[2]) >= 0.5;
            }
        }
        check(f, apart, "the wagon's six seats overlap or sit outside the wagon");
        check(f, MountLook.values().length == 11 && MountLook.CARRIAGE.maxSeats == 6 && MountLook.HORN_BEAST.price == 0 && MountLook.HORN_BEAST.chapter == 1, "roster: starter is free from the start");
        // 2026-11-02 の三つ: 五章・六章・終章のあと。飛ぶのは空鱏だけ
        check(f, MountLook.ABYSS_GECKO.chapter == 6 && MountLook.STAR_LYNX.chapter == 7 && MountLook.SKY_RAY.chapter == 8, "new looks unlock in chapters 5, 6 and after the finale");
        int flyers = 0;
        for (MountLook l : MountLook.values()) {
            flyers += l.flies() ? 1 : 0;
            check(f, resource(a + "geo/entity/mount_" + l.id + "_lowpoly.geo.json") && resource(a + "animations/entity/mount_" + l.id + ".animation.json"), "model and animations of " + l.id);
        }
        check(f, flyers == 1 && MountLook.SKY_RAY.flies(), "only the sky ray flies");
        check(f, MountLook.SKY_RAY.lockedKey("gui.skyabyss.mount.locked").equals("gui.skyabyss.mount.locked.ch8") && MountLook.EMBER_FOX.lockedKey("x").equals("x"), "locked labels per chapter");
        for (int k : MountStats.ROW_KIND) {
            for (int t = 2; t <= MountStats.tiers(k); t++) {
                check(f, MountStats.price(k, t) > MountStats.price(k, t - 1), "price rises per tier " + k + "/" + t);
            }
        }
        check(f, MountStats.speed(MountStats.tiers(MountStats.SPEED)) > MountStats.speed(5) && MountStats.speed(5) > MountStats.speed(0)
                && MountStats.jump(5) > MountStats.jump(0), "stats rise (speed beyond the old tier 5)");
        // 店の行は速さ・跳び・人数 (体力は無い)。人数ははじめ 1、段ごとに +1
        check(f, java.util.Arrays.asList(MountStats.KEYS).equals(List.of("speed", "jump", "seats")) && MountStats.seats(0) == 1 && MountStats.seats(MountStats.tiers(MountStats.SEATS)) == 6
                && MountStats.tiers(MountStats.SEATS) == 2 && MountStats.seats(2, MountLook.HORN_BEAST) == 2 && MountStats.seats(1, MountLook.CARRIAGE) == 2,
                "the shop rows are not speed / jump / seats, or seats do not start at one");
        check(f, MountStats.healthRefund(5) == 18 + 36 + 60 + 95 + 150 && MountStats.healthRefund(0) == 0, "no health tiers; refund of old ones");
    }

    private static void shop(List<String> f, FakePlayer p) {
        MountData d = MountService.data(p);
        check(f, d.owns(MountLook.HORN_BEAST) && d.chosen() == MountLook.HORN_BEAST, "starter owned and chosen");
        // 画面を開く前は押しても買えない
        Coins.give(p, 2000);
        MountService.act(p, MountNetwork.BUY_TIER, MountStats.SPEED);
        check(f, d.tier(MountStats.SPEED) == 0 && Coins.count(p) == 2000, "no buying without the shop open");
        MountService.open(p, null);
        check(f, MountService.isOpen(p), "shop opens");
        MountService.act(p, MountNetwork.BUY_TIER, MountStats.SPEED);
        check(f, d.tier(MountStats.SPEED) == 1 && Coins.count(p) == 2000 - MountStats.price(MountStats.SPEED, 1), "buy speed tier 1 with coins");
        // 章の壁
        MountService.setChapterOverride(1);
        check(f, MountService.buyLook(p, MountLook.WHALE_CALF) == MountService.Result.LOCKED && !d.owns(MountLook.WHALE_CALF), "look locked before its chapter");
        MountService.setChapterOverride(7);
        check(f, MountService.buyLook(p, MountLook.SKY_RAY) == MountService.Result.LOCKED && !d.owns(MountLook.SKY_RAY), "the sky ray waits for the finale");
        MountService.setChapterOverride(2);
        int before = Coins.count(p);
        check(f, MountService.buyLook(p, MountLook.WHALE_CALF) == MountService.Result.OK, "buy look after its chapter");
        check(f, d.owns(MountLook.WHALE_CALF) && d.chosen() == MountLook.WHALE_CALF && Coins.count(p) == before - MountLook.WHALE_CALF.price, "look paid, owned and chosen");
        check(f, MountService.buyLook(p, MountLook.WHALE_CALF) == MountService.Result.OWNED && Coins.count(p) == before - MountLook.WHALE_CALF.price, "no double buy");
        check(f, MountService.chooseLook(p, MountLook.SHELL_TORTOISE) == MountService.Result.NOT_OWNED, "cannot choose an unowned look");
        check(f, MountService.chooseLook(p, MountLook.HORN_BEAST) == MountService.Result.OK && d.chosen() == MountLook.HORN_BEAST, "choose owned look");
        // 段を最大まで。どの見た目でも同じ段
        for (int row = 0; row < MountStats.KEYS.length; row++) {
            int k = MountStats.ROW_KIND[row];
            for (int guard = 0; d.tier(k) < MountStats.tiers(k) && guard < 20; guard++) {
                Coins.give(p, 700);
                check(f, MountService.buyTier(p, row) == MountService.Result.OK, "buy tier " + k + "/" + (d.tier(k) + 1));
            }
            check(f, MountService.buyTier(p, row) == MountService.Result.MAXED, "tier " + k + " maxed");
        }
        Coins.take(p, Coins.count(p));
        MountData fresh = new MountData();
        MountService.setChapterOverride(2);
        check(f, fresh.tier(0) == 0, "fresh data has tier 0");
        // 払えない
        d.setTier(MountStats.SPEED, 0);
        check(f, MountService.buyTier(p, MountStats.SPEED) == MountService.Result.NO_COINS && d.tier(MountStats.SPEED) == 0, "cannot pay without coins");
        MountService.closed(p);
        check(f, !MountService.isOpen(p), "shop closes");
        // 笛
        check(f, MountService.giveWhistle(p) && MountService.hasWhistle(p) && !MountService.giveWhistle(p), "whistle given once");
        d.setTier(MountStats.SPEED, MountStats.tiers(MountStats.SPEED));
        // 前の版で買った体力の段は、入ったときに鐘銭で返す (upgrade/PlayerUpgrade の段 2)
        d.setTier(MountStats.HEALTH, 3);
        p.getPersistentData().putInt(jp.revati.skyabyss.upgrade.PlayerUpgrade.KEY, 1);
        int coins = Coins.count(p);
        jp.revati.skyabyss.upgrade.PlayerUpgrade.run(p);
        check(f, d.tier(MountStats.HEALTH) == 0 && Coins.count(p) == coins + MountStats.healthRefund(3), "old health tiers refunded once");
        jp.revati.skyabyss.upgrade.PlayerUpgrade.run(p);
        check(f, Coins.count(p) == coins + MountStats.healthRefund(3), "refund not paid twice");
        Coins.take(p, Coins.count(p));
    }

    // FakePlayer.startRiding は常に false。乗り物の欄を直接書いて本物の人と同じに乗れるようにする
    private static final class RidingPlayer extends FakePlayer {
        private static final java.lang.reflect.Field VEHICLE;

        static {
            try {
                VEHICLE = net.minecraft.world.entity.Entity.class.getDeclaredField("vehicle");
                VEHICLE.setAccessible(true);
            } catch (ReflectiveOperationException e) {
                throw new ExceptionInInitializerError(e);
            }
        }

        RidingPlayer(ServerLevel level, GameProfile profile) {
            super(level, profile);
        }

        @Override
        public boolean startRiding(net.minecraft.world.entity.Entity vehicle, boolean force) {
            if (!(vehicle instanceof MountEntity mount) || vehicle == getVehicle()) {
                return false;
            }
            try {
                if (isPassenger()) {
                    stopRiding();
                }
                VEHICLE.set(this, vehicle);
                mount.seatForTest(this);
                return true;
            } catch (IllegalAccessException e) {
                throw new IllegalStateException(e);
            }
        }
    }

    // 相乗り: 後ろに乗れるのは同じパーティの人だけ、席は二つ、操るのは持ち主、持ち主が降りると後ろも降りる
    private static void tandem(List<String> f, ServerLevel level, FakePlayer p, MountEntity m) {
        jp.revati.skyabyss.party.PartyData pd = jp.revati.skyabyss.party.PartyData.get(level.getServer());
        FakePlayer q = new RidingPlayer(level, new GameProfile(UUID.randomUUID(), "mount_q"));
        FakePlayer r = new RidingPlayer(level, new GameProfile(UUID.randomUUID(), "mount_r"));
        q.setPos(p.position());
        r.setPos(p.position());
        jp.revati.skyabyss.party.PartyData.Party party = null;
        try {
            m.mobInteract(q, InteractionHand.MAIN_HAND);
            check(f, q.getVehicle() == null, "tandem: a stranger climbed on behind");
            party = pd.create(p.getUUID(), "mount_p");
            pd.add(party, q.getUUID(), "mount_q");
            pd.add(party, r.getUUID(), "mount_r");
            // 人数の段 0 (はじめ): 席は持ち主だけ
            m.setSeats(MountStats.seats(0));
            m.mobInteract(q, InteractionHand.MAIN_HAND);
            check(f, q.getVehicle() == null, "tandem: someone climbed on with only one seat");
            // 人数の段 1: 二人
            m.setSeats(MountStats.seats(1));
            m.mobInteract(q, InteractionHand.MAIN_HAND);
            check(f, q.getVehicle() == m && m.getPassengers().size() == 2 && m.getControllingPassenger() == p, "tandem: a party member rides behind and the owner steers");
            check(f, m.getPassengerRidingPosition(p).distanceTo(m.getPassengerRidingPosition(q)) > 0.3, "tandem: the second seat is not behind the first");
            m.mobInteract(r, InteractionHand.MAIN_HAND);
            check(f, r.getVehicle() == null && m.getPassengers().size() == 2, "tandem: a third rider got on");
            // 段を上げても、見た目の最大より多くは乗れない
            m.setSeats(MountStats.seats(3));
            check(f, m.seats() == m.look().maxSeats, "tandem: seats went past the look's maximum (" + m.seats() + ")");
            if (m.look().maxSeats >= 3) {
                m.mobInteract(r, InteractionHand.MAIN_HAND);
                check(f, r.getVehicle() == m && m.getPassengers().size() == 3, "tandem: a third rider could not get on a three-seat mount");
            }
            p.stopRiding();
            m.tidyRiders();
            check(f, q.getVehicle() == null && !m.isVehicle(), "tandem: the passenger stayed on after the owner got off");
            p.startRiding(m);
        } finally {
            q.stopRiding();
            r.stopRiding();
            if (party != null) {
                pd.disband(party);
            }
        }
    }

    private static void summon(List<String> f, ServerLevel level, FakePlayer p) {
        MountData d = MountService.data(p);
        d.choose(MountLook.WHALE_CALF);
        MountEntity m = MountService.summon(p);
        if (m == null) {
            f.add("summon returned null");
            return;
        }
        check(f, m.isAlive() && MountService.active(p) == m && p.getUUID().equals(m.owner()), "summoned and tracked");
        check(f, m.look() == MountLook.WHALE_CALF, "look applied");
        check(f, Math.abs(m.getAttributeValue(Attributes.MOVEMENT_SPEED) - MountStats.speed(MountStats.tiers(MountStats.SPEED))) < 1e-6, "speed applied");
        check(f, Math.abs(m.getAttributeValue(Attributes.JUMP_STRENGTH) - MountStats.jump(MountStats.tiers(MountStats.JUMP))) < 1e-6, "jump applied");
        check(f, Math.abs(m.getMaxHealth() - MountStats.FIXED_HEALTH) < 1e-6 && m.getHealth() >= m.getMaxHealth() - 0.01, "fixed health and full");
        check(f, m.distanceToSqr(p) < 36, "called in front of the owner");
        check(f, !m.shouldBeSaved(), "mount is not saved in the world");
        check(f, m.isSaddled() && m.isTamed() && !m.causeFallDamage(30f, 1f, level.damageSources().fall()), "saddled, and no fall damage");
        check(f, m.isInvulnerableTo(level.damageSources().fall()), "immune to fall");
        // 買い足すと出ている乗り物にすぐ当たる (段は最大のまま、見た目を変える)
        d.setTier(MountStats.JUMP, 0);
        MountService.chooseLook(p, MountLook.HORN_BEAST);
        check(f, m.look() == MountLook.HORN_BEAST && Math.abs(m.getAttributeValue(Attributes.JUMP_STRENGTH) - MountStats.jump(0)) < 1e-6, "look and stats follow a change at once");
        d.setTier(MountStats.JUMP, MountStats.tiers(MountStats.JUMP));
        // 乗る (持ち主だけ)
        net.minecraft.world.InteractionResult ir = m.mobInteract(p, InteractionHand.MAIN_HAND);
        check(f, p.getVehicle() == m && m.getControllingPassenger() == p, "owner rides and steers");
        tandem(f, level, p, m);
        p.stopRiding();
        // 一人一頭
        MountEntity again = MountService.summon(p);
        check(f, again != null && again != m && m.isRemoved() && MountService.active(p) == again, "one mount per player: calling again replaces it");
        // 遠く離れると帰る
        again.teleportTo(p.getX() + 200, p.getY(), p.getZ());
        MountService.watch(p);
        check(f, MountService.active(p) == null && again.isRemoved(), "far mount is dismissed");
        // 笛で帰す
        MountEntity third = MountService.summon(p);
        MountService.toggle(p);
        check(f, third != null && third.isRemoved() && MountService.active(p) == null, "dismissed by the whistle");
        MountService.toggle(p);
        check(f, MountService.active(p) != null, "called again by the whistle");
        MountService.dismiss(p, false);
        // 傷つけられても持ち主の人からではない
        MountEntity hurt = MountService.summon(p);
        if (hurt != null) {
            float hp = hurt.getHealth();
            check(f, !hurt.hurt(level.damageSources().playerAttack(p), 5f) && hurt.getHealth() == hp, "other players cannot hurt it");
            MountService.dismiss(p, false);
        }
    }

    // 特性 (MountTraits): 見た目ごとに一つ。動きは手元と同じ travel を直に呼んで確かめる
    private static void traits(List<String> f, ServerLevel level, FakePlayer p) {
        try (java.io.InputStream in = MountSelfTest.class.getResourceAsStream("/assets/skyabyss_mount/lang/ja_jp.json")) {
            String lang = new String(in.readAllBytes(), java.nio.charset.StandardCharsets.UTF_8);
            for (MountLook l : MountLook.values()) {
                for (String kind : new String[] {"ambient", "hurt", "step"}) {
                    check(f, l.sound(kind) != null, "sound " + kind + " of " + l.id);
                }
                check(f, lang.contains("\"" + l.traitKey() + "\"") && lang.contains("\"" + l.traitKey() + ".desc\""), "trait text of " + l.id);
            }
        } catch (java.io.IOException e) {
            f.add("trait texts: " + e);
        }
        MountData d = MountService.data(p);
        MountLook before = d.chosen();
        BlockPos at = p.blockPosition();
        List<BlockPos> placed = new ArrayList<>();
        MountEntity m = null;
        try {
            for (MountLook l : MountLook.values()) {
                d.own(l);
            }
            d.choose(MountLook.ASH_DEER);
            m = MountService.summon(p);
            if (m == null) {
                f.add("traits: summon returned null");
                return;
            }
            double jump = MountStats.jump(d.tier(MountStats.JUMP));
            check(f, Math.abs(m.getAttributeValue(Attributes.JUMP_STRENGTH) - jump * MountTraits.DEER_JUMP) < 1e-6, "the deer does not leap higher");
            wear(m, d, MountLook.GREAT_LIZARD);
            check(f, m.getAttributeValue(Attributes.STEP_HEIGHT) > 2 && Math.abs(m.getAttributeValue(Attributes.JUMP_STRENGTH) - jump) < 1e-6, "the lizard does not climb two-block ledges");
            wear(m, d, MountLook.SHELL_TORTOISE);
            check(f, m.getAttributeValue(Attributes.STEP_HEIGHT) == 1.0, "the step height stayed after a change of look");
            var water = net.minecraft.world.level.material.Fluids.WATER.defaultFluidState();
            var lava = net.minecraft.world.level.material.Fluids.LAVA.defaultFluidState();
            check(f, m.canStandOnFluid(water) && !m.canStandOnFluid(lava), "the tortoise does not stand on water (only)");
            wear(m, d, MountLook.EMBER_FOX);
            check(f, m.canStandOnFluid(lava) && !m.canStandOnFluid(water) && m.isInvulnerableTo(level.damageSources().lava()), "the fox does not stand on lava (only) unhurt");
            wear(m, d, MountLook.HORN_BEAST);
            check(f, !m.canStandOnFluid(lava) && !m.canStandOnFluid(water), "the starter stands on fluids");
            // 夜目
            wear(m, d, MountLook.STAR_LYNX);
            p.startRiding(m, true);
            double day = m.getAttributeValue(Attributes.MOVEMENT_SPEED);
            MountTraits.night(m, true);
            check(f, Math.abs(m.getAttributeValue(Attributes.MOVEMENT_SPEED) / day - 1 - MountTraits.NIGHT_SPEED) < 1e-6
                    && p.hasEffect(net.minecraft.world.effect.MobEffects.NIGHT_VISION), "the lynx is not faster at night, or its rider sees nothing");
            MountTraits.night(m, false);
            check(f, m.getAttributeValue(Attributes.MOVEMENT_SPEED) == day && !p.hasEffect(net.minecraft.world.effect.MobEffects.NIGHT_VISION), "the night eyes stay by day");
            // 滑空: ゆっくり落ちて、前へ進む (サーバーは人の乗った乗り物をふつうの travel で動かさないので、特性の動きだけを見る)
            Vec3 high = new Vec3(at.getX() + 0.5, level.getMaxBuildHeight() + 20, at.getZ() + 0.5);
            Vec3 wing = fall(m, d, p, MountLook.STORM_CHICK, high);
            check(f, wing.y > -12 && wing.y < -3 && wing.horizontalDistance() > 4, "the chick does not glide: " + wing);
            wear(m, d, MountLook.HORN_BEAST);
            check(f, !MountTraits.travel(m, p, new Vec3(0, 0, 1)), "the starter has a way of moving of its own");
            // 壁登り: 4 段の壁の前で前へ押すと、上へ越える
            BlockPos wall = BlockPos.containing(high.x, level.getMaxBuildHeight() - 12, high.z);
            for (int x = -2; x <= 2; x++) {
                for (int z = -2; z <= 5; z++) {
                    put(level, placed, wall.offset(x, 0, z));
                    for (int y = 1; z >= 3 && y <= 4; y++) {
                        put(level, placed, wall.offset(x, y, z));
                    }
                }
            }
            Vec3 foot = Vec3.atBottomCenterOf(wall.above());
            wear(m, d, MountLook.ABYSS_GECKO);
            m.moveTo(foot.x, foot.y, wall.getZ() + 3 - m.getBbWidth() / 2 - 0.05, 0, 0);
            m.setDeltaMovement(Vec3.ZERO);
            p.setYRot(0);
            p.setXRot(0);
            double up = 0;
            for (int i = 0; i < 60 && MountTraits.travel(m, p, new Vec3(0, 0, 1)); i++) {
                up = Math.max(up, m.getY() - foot.y);
            }
            check(f, up >= 3.9 && m.getDeltaMovement().z > 0.2, "the gecko went " + up + " blocks up a four-block wall");
            // 泳ぎ: 水の中で見下ろして進むと潜る。息は減らない
            for (BlockPos q : placed) {
                level.setBlock(q, net.minecraft.world.level.block.Blocks.WATER.defaultBlockState(), 2 | 16);
            }
            for (int x = -2; x <= 2; x++) {
                for (int z = -2; z <= 2; z++) {
                    for (int y = 1; y <= 6; y++) {
                        BlockPos q = wall.offset(x, y, z);
                        level.setBlock(q, net.minecraft.world.level.block.Blocks.WATER.defaultBlockState(), 2 | 16);
                        placed.add(q);
                    }
                }
            }
            wear(m, d, MountLook.WHALE_CALF);
            m.moveTo(foot.x, foot.y + 3, foot.z, 0, 0);
            m.setDeltaMovement(Vec3.ZERO);
            m.baseTick();
            p.setXRot(80);
            check(f, MountTraits.swimming(m), "the calf does not swim in deep water");
            for (int i = 0; i < 10; i++) {
                m.travel(new Vec3(0, 0, 1));
            }
            p.setAirSupply(20);
            MountTraits.serverTick(m);
            check(f, m.getY() < foot.y + 2.4 && p.getAirSupply() == p.getMaxAirSupply(), "the calf did not dive, or its rider runs out of breath: " + (m.getY() - foot.y));
            // 押し通り: 小さな敵だけ・傷なし
            wear(m, d, MountLook.HORN_BEAST);
            m.moveTo(high.x, high.y, high.z, 0, 0);
            var foe = net.minecraft.world.entity.EntityType.ZOMBIE.create(level);
            foe.moveTo(high.x + 0.3, high.y, high.z + 1.2, 0, 0);
            level.addFreshEntity(foe);
            float hp = foe.getHealth();
            m.shoveFrom = high.add(0, 0, -0.4);
            MountTraits.serverTick(m);
            check(f, foe.getDeltaMovement().horizontalDistance() > 0.3 && foe.getHealth() == hp, "the hauler does not shove a small foe aside unhurt");
            foe.discard();
        } finally {
            for (BlockPos q : placed) {
                level.setBlock(q, net.minecraft.world.level.block.Blocks.AIR.defaultBlockState(), 2 | 16);
            }
            p.stopRiding();
            p.setXRot(0);
            p.setPos(at.getX() + 0.5, at.getY(), at.getZ() + 0.5);
            MountService.dismiss(p, false);
            d.choose(before);
        }
    }

    private static void put(ServerLevel level, List<BlockPos> placed, BlockPos q) {
        level.setBlock(q, net.minecraft.world.level.block.Blocks.STONE.defaultBlockState(), 2 | 16);
        placed.add(q);
    }

    private static void wear(MountEntity m, MountData d, MountLook look) {
        d.choose(look);
        m.apply(d, true);
    }

    // 1.5 秒ぶん前へ押しながら落ちて、動いた分を返す
    private static Vec3 fall(MountEntity m, MountData d, FakePlayer p, MountLook look, Vec3 from) {
        wear(m, d, look);
        m.moveTo(from.x, from.y, from.z, 0, 0);
        m.setOnGround(false);
        m.setDeltaMovement(new Vec3(0, -0.5, 0));
        p.setYRot(0);
        p.setXRot(0);
        for (int i = 0; i < 30; i++) {
            m.travel(new Vec3(0, 0, 1));
        }
        return m.position().subtract(from);
    }

    private static void refusal(List<String> f, MinecraftServer server) {
        for (var key : TitanBacks.all()) {
            ServerLevel back = server.getLevel(key);
            if (back == null) {
                f.add("back level missing " + key.location());
                continue;
            }
            FakePlayer q = new FakePlayer(back, new GameProfile(UUID.randomUUID(), "mount_q"));
            check(f, MountService.refusal(q) != null, "refused in " + key.location());
            check(f, MountService.summon(q) == null && MountService.active(q) == null, "no summon in " + key.location());
        }
        ServerLevel abyss = server.getLevel(AbyssWorld.LEVEL);
        if (abyss != null) {
            FakePlayer q = new FakePlayer(abyss, new GameProfile(UUID.randomUUID(), "mount_a"));
            check(f, MountService.refusal(q) != null && MountService.summon(q) == null, "refused in the abyss");
        } else {
            f.add("abyss level missing");
        }
        FakePlayer ow = new FakePlayer(server.overworld(), new GameProfile(UUID.randomUUID(), "mount_o"));
        check(f, MountService.refusal(ow) == null, "allowed in the overworld");
    }

    private static void save(List<String> f) {
        MountData d = new MountData();
        d.own(MountLook.STORM_CHICK);
        d.choose(MountLook.STORM_CHICK);
        d.setTier(MountStats.SPEED, 3);
        d.setTier(MountStats.JUMP, 2);
        d.setTier(MountStats.HEALTH, 5);
        CompoundTag tag = d.serializeNBT(net.minecraft.core.RegistryAccess.EMPTY);
        MountData back = new MountData();
        back.deserializeNBT(net.minecraft.core.RegistryAccess.EMPTY, tag);
        check(f, back.owns(MountLook.STORM_CHICK) && back.owns(MountLook.HORN_BEAST) && !back.owns(MountLook.EMBER_FOX), "owned looks survive a save");
        check(f, back.chosen() == MountLook.STORM_CHICK && back.tier(0) == 3 && back.tier(1) == 2 && back.tier(2) == 5, "choice and tiers survive a save");
        CompoundTag bad = new CompoundTag();
        bad.putInt("owned", 0);
        bad.putInt("chosen", 4);
        MountData fixed = new MountData();
        fixed.deserializeNBT(net.minecraft.core.RegistryAccess.EMPTY, bad);
        check(f, fixed.chosen() == MountLook.HORN_BEAST && fixed.owns(MountLook.HORN_BEAST), "an unowned choice falls back to the starter");
    }
}
