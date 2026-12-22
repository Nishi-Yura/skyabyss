package jp.revati.skyabyss.tower;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

import jp.revati.skyabyss.SkyAbyss;
import jp.revati.skyabyss.combat.BossCue;
import jp.revati.skyabyss.notice.Notice;
import jp.revati.skyabyss.party.Downed;
import jp.revati.skyabyss.rpg.skill.SkillManager;
import jp.revati.skyabyss.story.finale.LampIsle;
import jp.revati.skyabyss.story.finale.mob.CloudMobsSetup;
import jp.revati.skyabyss.tower.mob.TowerEye;
import jp.revati.skyabyss.tower.mob.TowerMaster;
import jp.revati.skyabyss.tower.mob.TowerMoon;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.BossEvent;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.neoforged.neoforge.event.entity.living.LivingHealEvent;
import org.joml.Vector3f;

// あいだの塔の主「あいだに座すもの」との一戦の進め方 (docs/design/54 の 2.5。手本は Wynncraft の Annihilation)。TowerArena が毎 tick 呼ぶ。
//   主       北の広場の床に座る (TowerMaster)。体力 = HP × (1 + 0.85 × (人数 − 1))。目覚め (INTRO) のあいだは傷が通らない
//   技       一度に一つ。予告 (地面の印) のあいだに外へ出れば当たらない。休みは引き合いの高まり (60%・30%) で短くなり、傷が 15% ずつ増える
//              右手の払い (天の手のまわり) / 左手の払い (淵の手のまわり、重い) / 淵の吐息 (広場・真ん中の筋・遠い人の三つ) /
//              三つの印の光 (橋の真ん中の印の上に順に光の柱) / 追う印 (赤い輪が一人を追う) / 退けの声 (近くの人を押し戻し、マナを吸う) /
//              星屑の雨 (80% から。3 回) / 合掌 (月 1 回目のあと。北の端を挟む) / 天の三矢 (40% から。一つ目は離れ、二つ目三つ目は皆で受ける) /
//              鎖の子 (4 手に 1 回。打たれると回復が 25% 落ちる)
//   群れ     70% で一度。橋に天と淵の群れ、左右の台に主を癒す繋ぎ手 2 体 (動かない)
//   落ちる月 50% と 20% で体力が止まり、主が月を呼ぶ。月は橋を南へ進んで大きくなる。月が生きているあいだ主は傷を受けない。
//            南の端に着いたら全滅 (failed)。繋ぎ手がいなければ 2 体立てる (月を癒す)
//   側の目   左右の台の目 (小 4・大 2) が狙った人へ光の糸 → 光線。間に壁があれば当たらない。壊せる
//   勝ち     主が倒れたら won。TowerArena / Towers が記録と帰り道を進める
@EventBusSubscriber(modid = SkyAbyss.MODID)
public final class TowerFight {
    public static final double PARTY_STEP = 0.85;
    // 目覚めまでの間 (20 秒)。2026-11-02 の声「急に始まりすぎ」「ギミックがよくわからない」: 主の名を出し、予告・落ちる月・側の目・癒しの輪を
    // 一つずつ知らせ、3・2・1 を数えてから動く (前は 5 秒で動き出した)
    public static final int INTRO = 400;
    // 登場の札と顔のアップを出す時 (目覚めの始まりから)
    static final int INTRO_CARD = 80;
    static final int REST = 50;
    // 落ちる月が北の広場から南の端まで渡りきる tick
    public static final int MOON_TICKS = 1800;
    static final double MOON_START_Z = -34;
    static final double MOON_HOVER = 1.5;
    static final String PHLEGM_TAG = "skyabyss_tower_phlegm";
    static final int PHLEGM_TICKS = 160;
    static final Map<UUID, Long> PHLEGM = jp.revati.skyabyss.util.PlayerMaps.track(new HashMap<>());
    static final DustParticleOptions GOLD = new DustParticleOptions(new Vector3f(1.0f, 0.82f, 0.4f), 1.6f);
    static final DustParticleOptions VIOLET = new DustParticleOptions(new Vector3f(0.6f, 0.35f, 1.0f), 1.6f);
    static final DustParticleOptions WHITE = new DustParticleOptions(new Vector3f(1.0f, 0.97f, 0.9f), 1.6f);
    static final DustParticleOptions RED = new DustParticleOptions(new Vector3f(1.0f, 0.2f, 0.15f), 1.5f);
    static final DustParticleOptions BIND = new DustParticleOptions(new Vector3f(0.55f, 1.0f, 0.75f), 1.0f);

    final TowerRun run;
    final int n;
    final RandomSource rng = RandomSource.create();
    final ServerBossEvent bar = jp.revati.skyabyss.music.MusicArea.bossBar(new ServerBossEvent(Component.translatable("entity.skyabyss.tower_master"),
            BossEvent.BossBarColor.RED, BossEvent.BossBarOverlay.NOTCHED_10));
    TowerMaster master;
    final List<Eye> eyes = new ArrayList<>();
    final List<Mob> binders = new ArrayList<>();
    final List<Mob> adds = new ArrayList<>();
    final List<Zone> zones = new ArrayList<>();
    final List<Chaser> chasers = new ArrayList<>();
    final List<Later> laters = new ArrayList<>();
    final Set<String> told = new HashSet<>();
    TowerMoon moon;
    long moonBorn;
    int moonsDone;
    int stoke;
    boolean swarmDone;
    String move = "";
    long moveEnd;
    long restUntil;
    int moves;
    String last = "";
    long start = -1;
    boolean woke;
    // 開発用: 主が自分から技を出さない (act hold で切り替え。撮影で動きだけを見るとき)
    boolean devHold;
    // 全滅の理由 (落ちる月が渡りきった)。null なら続く
    String failed;
    boolean won;
    long wonAt;

    TowerFight(TowerRun run) {
        this.run = run;
        this.n = Math.max(1, Math.min(Towers.MAX_SQUAD, run.members.size()));
    }

    // 主の体力 (人数で伸びる。心臓と同じ式を 12 人まで)
    public static double masterHp(int players) {
        return TowerMaster.HP * (1 + PARTY_STEP * (Math.max(1, Math.min(Towers.MAX_SQUAD, players)) - 1));
    }

    // 体力が止まる所 (落ちる月の前)。月を 2 回壊したら止まらない
    static float floorFrac(int moonsDone) {
        return moonsDone == 0 ? 0.5f : moonsDone == 1 ? 0.2f : 0f;
    }

    // 区画の橋の、印の座標系の点 (x・z は橋の真ん中から、y は橋の上面から)
    Vec3 rel(double x, double y, double z) {
        BlockPos o = TowerWorld.origin(run.slot);
        return new Vec3(o.getX() + 0.5 + x, o.getY() + y, o.getZ() + 0.5 + z);
    }

    double stokeMult() {
        return 1 + 0.15 * stoke;
    }

    double pace() {
        return stoke == 0 ? 1.0 : stoke == 1 ? 0.8 : 0.65;
    }

    // ---------------------------------------------------------------- 湧かせる
    void spawn(ServerLevel level) {
        start = level.getGameTime();
        TowerMaster m = CloudMobsSetup.TOWER_MASTER.get().create(level);
        if (m == null) {
            return;
        }
        Vec3 at = rel(0, 1, -52);
        m.moveTo(at.x, 300, at.z, 0f, 0f);
        m.tuneCloud(1, masterHp(n) * (TowerWagers.isOn(run, "thick_master") ? TowerWagers.THICK_MASTER : 1),
                TowerMaster.DMG * (TowerWagers.isOn(run, "heavy_hits") ? TowerWagers.HEAVY_HITS : 1));
        m.moveTo(at.x, at.y, at.z, 0f, 0f);
        m.addTag(TowerWorld.TAG);
        m.addTag(TowerWorld.TAG + "_" + run.id);
        m.setShielded(true);
        level.addFreshEntity(m);
        // 入る人のレベルに合わせた硬さ (combat/LevelScale): 想定の Lv は雲海の Lv。底 (setFloor) は掛けたあとの体力で決める
        jp.revati.skyabyss.combat.LevelScale.apply(m, jp.revati.skyabyss.story.finale.mob.CloudMob.CLOUD_LEVEL, run.present());
        m.setFloor(m.getMaxHealth() * floorFrac(0));
        // 登場: 裂け目の前に結晶のように育ち、名前の札と顔のアップ (combat/BossEmerge)
        jp.revati.skyabyss.combat.BossEmerge.stage(m, "grow", 56, "tower_master");
        // 硬さ 2.0: 四人で 15〜20 分 (54 の 2.3)。隙の決まりが入って 0.3 倍で削り切る形でなくなったぶん (47 の 2.6)
        jp.revati.skyabyss.combat.PartyScale.resist(m, 1.82);
        master = m;
        String[][] marks = {{"eye_l_1", "s"}, {"eye_r_1", "s"}, {"eye_l_2", "s"}, {"eye_r_2", "s"}, {"eye_big_l", "b"}, {"eye_big_r", "b"}};
        int i = 0;
        for (String[] mk : marks) {
            boolean big = mk[1].equals("b");
            Vec3 p = run.markCenter(mk[0]).add(0, TowerEye.HOVER, 0);
            Mob e = TowerWorld.foe(level, big ? CloudMobsSetup.TOWER_EYE_BIG.get() : CloudMobsSetup.TOWER_EYE.get(), p,
                    big ? TowerEye.HP_BIG : TowerEye.HP_SMALL, TowerEye.DMG, n, run.id);
            if (e instanceof TowerEye te) {
                te.setHome(p);
                te.setInvulnerable(TowerWagers.isOn(run, "hard_eyes"));
                eyes.add(new Eye(te, big, start + INTRO + 60 + i * 37L));
            }
            i++;
        }
    }

    // ---------------------------------------------------------------- 毎 tick
    void tick(ServerLevel level, long now) {
        if (master == null || start < 0) {
            return;
        }
        List<ServerPlayer> here = run.present();
        if (now % 20 == 0) {
            for (ServerPlayer p : run.online()) {
                if (p.level() == level && !won) {
                    bar.addPlayer(p);
                } else {
                    bar.removePlayer(p);
                }
            }
        }
        bar.setProgress(Math.max(0f, master.getHealth() / master.getMaxHealth()));
        for (Later l : List.copyOf(laters)) {
            if (now >= l.at) {
                laters.remove(l);
                l.run.run();
            }
        }
        if (won) {
            tickWin(level, now);
            return;
        }
        if (!master.isAlive()) {
            win(level, now);
            return;
        }
        long since = now - start;
        // 目覚め
        if (since < INTRO) {
            // 入ったときの所の題 (あいだの塔) が消え、主の体が人の画面に届いてから (入って 1 秒では体がまだ届かず、顔のアップがすぐ終わっていた)
            if (since == INTRO_CARD) {
                // ほかの主と同じ登場の札 (上下の黒い帯・名前・肩書き) と顔のアップ (2026-11-12 の声「最初のカメラやボスの名前」)
                jp.revati.skyabyss.combat.BossIntro.card(here, Component.translatable("entity.skyabyss.tower_master"),
                        Component.translatable("message.skyabyss.tower.intro_sub"), 110, master);
                for (ServerPlayer p : here) {
                    Notice.alert(p, "message.skyabyss.tower.intro");
                }
            }
            // 今週の構え (TowerStance)
            if (since == 60) {
                for (ServerPlayer p : here) {
                    Notice.hint(p, "message.skyabyss.tower.stance_now", Component.translatable(run.stance.nameKey()), Component.translatable(run.stance.descKey()));
                }
            }
            if (since == INTRO_CARD + 16) {
                master.playAction("roar");
                sound(level, master.chest(), CloudMobsSetup.PILGRIM_ROAR.get(), 6f, 0.6f);
            }
            // 側の目の知らせ (tip3) に合わせて、身を伏せて両腕を橋の左右の台へ広げる
            if (since == 250) {
                master.playAction("bow");
            }
            // 仕掛けの知らせ (一つずつ。顔のアップ (札の 80〜160) が終わってから)
            int tip = since == 170 ? 1 : since == 210 ? 2 : since == 250 ? 3 : since == 290 ? 4 : 0;
            if (tip > 0) {
                for (ServerPlayer p : here) {
                    Notice.hint(p, "message.skyabyss.tower.tip" + tip);
                }
            }
            // 3・2・1
            if (since == INTRO - 60 || since == INTRO - 40 || since == INTRO - 20) {
                int n = (int) ((INTRO - since) / 20);
                for (ServerPlayer p : here) {
                    p.connection.send(new net.minecraft.network.protocol.game.ClientboundSetTitlesAnimationPacket(0, 16, 4));
                    p.connection.send(new net.minecraft.network.protocol.game.ClientboundSetTitleTextPacket(Component.literal(String.valueOf(n)).withStyle(s -> s.withColor(0xF2D78A))));
                    p.playNotifySound(jp.revati.skyabyss.registry.SeSounds.NOTE_BLOCK_BELL.value(), net.minecraft.sounds.SoundSource.HOSTILE, 1f, 0.6f + 0.1f * (3 - n));
                }
            }
            return;
        }
        if (!woke) {
            woke = true;
            master.setShielded(false);
            restUntil = now + 40;
        }
        tickZones(level, now, here);
        tickChasers(level, now);
        tickEyes(level, now, here);
        tickBinders(level, now);
        tickMoon(level, now, here);
        if (failed != null) {
            return;
        }
        float f = master.getHealth() / master.getMaxHealth();
        if (!swarmDone && f <= 0.7f) {
            swarm(level, here);
        }
        float[] stokeAt = run.stance == TowerStance.BALANCE ? TowerStance.BALANCE_STOKE : TowerStance.STOKE;
        if (stoke < 1 && f <= stokeAt[0] || stoke < 2 && f <= stokeAt[1]) {
            stoke++;
            // 角の上に天秤の印が開く (Annihilation の Stoke the Blaze)
            master.playAction("stoke");
            sound(level, master.chest(), CloudMobsSetup.PILGRIM_ROAR.get(), 6f, 0.8f);
            Vec3 cr = master.crown();
            far(level, RED, cr.x, cr.y, cr.z + 1, 80, 7, 4, 1, 0);
            for (ServerPlayer p : here) {
                Notice.alert(p, "message.skyabyss.tower.stoke");
            }
        }
        if (moon == null && moonsDone < 2 && master.getHealth() <= master.getMaxHealth() * floorFrac(moonsDone) + 0.5f) {
            startMoon(level, now, here);
        }
        // 技
        if (!move.isEmpty() && now >= moveEnd) {
            move = "";
            // 技が終わった: 隙 (47 の 2.1。構えは ×0.3、隙は ×1.6)
            jp.revati.skyabyss.combat.BossOpenings.moveEnded(master);
            restUntil = now + (long) (REST * pace() * (moon != null ? 1.6 : 1.0));
        }
        if (move.isEmpty() && now >= restUntil && !devHold && !targets(here).isEmpty()) {
            begin(level, now, pick(f), here);
        }
    }

    // 立っている人 (倒れている人は狙わない)
    static List<ServerPlayer> targets(List<ServerPlayer> here) {
        List<ServerPlayer> out = new ArrayList<>();
        for (ServerPlayer p : here) {
            if (!Downed.isDowned(p) && !p.isCreative()) {
                out.add(p);
            }
        }
        return out;
    }

    String pick(float f) {
        if (moon != null) {
            return rng.nextBoolean() ? "stars" : "breath";
        }
        moves++;
        TowerStance st = run.stance;
        // 淵の週: 群れを 3 技ごとに
        if (moves % (st == TowerStance.ABYSS ? 3 : 4) == 0 && adds.stream().filter(LivingEntity::isAlive).count() < 2 + n) {
            return "kids";
        }
        List<String> pool = new ArrayList<>(List.of("rake", "flense", "breath", "beams", "sigil", "exhort"));
        if (st == TowerStance.ABYSS) {
            pool.add("breath");
        }
        // 星の週: 星屑をはじめから二倍、天の三矢は 6 割から
        if (st == TowerStance.STAR) {
            pool.add("stars");
            pool.add("stars");
        } else if (f <= 0.8f) {
            pool.add("stars");
        }
        if (moonsDone >= 1) {
            pool.add("clap");
        }
        if (f <= (st == TowerStance.STAR ? TowerStance.STAR_ARROWS : 0.4f)) {
            pool.add("arrows");
        }
        pool.remove(last);
        return pool.get(rng.nextInt(pool.size()));
    }

    void begin(ServerLevel level, long now, String m, List<ServerPlayer> here) {
        List<ServerPlayer> tg = targets(here);
        if (tg.isEmpty()) {
            return;
        }
        move = m;
        last = m;
        int len = 40;
        double k = stokeMult();
        BossCue.send(master, "tower_master", m, switch (m) {
            case "beams" -> 40;
            case "exhort" -> 20;
            case "clap" -> 30;
            default -> 30;
        });
        switch (m) {
            case "rake" -> {
                master.playAction("rake");
                sound(level, heavenHand(), CloudMobsSetup.KEEPER_SLAM_TELL.get(), 4f, 0.6f);
                zones.add(Zone.circle(heavenHand(), 13, now + 30, 1.0 * k, GOLD).push(1.2));
                len = 52;
            }
            case "flense" -> {
                master.playAction("flense");
                sound(level, abyssHand(), CloudMobsSetup.KEEPER_SLAM_TELL.get(), 4f, 0.45f);
                zones.add(Zone.circle(abyssHand(), 13, now + 36, 1.5 * k, VIOLET).push(1.4));
                len = 60;
            }
            case "clap" -> {
                master.playAction("clap");
                sound(level, rel(0, 1, -40), CloudMobsSetup.KEEPER_WAVE_TELL.get(), 5f, 0.6f);
                zones.add(Zone.box(rel(-24, 1, -50), rel(24, 1, -28), now + 50, 2.2 * k, WHITE).push(1.6));
                len = 72;
            }
            case "breath" -> {
                master.playAction("breath");
                sound(level, master.head(), CloudMobsSetup.EYE_RAIN_TELL.get(), 5f, 0.5f);
                int kind = rng.nextInt(3);
                if (kind == 0) {
                    zones.add(Zone.box(rel(-12, 1, -50), rel(12, 1, -24), now + 30, 1.3 * k, VIOLET).breath());
                } else if (kind == 1) {
                    zones.add(Zone.box(rel(-2.5, 1, -30), rel(2.5, 1, 50), now + 30, 1.6 * k, VIOLET).breath());
                } else {
                    ServerPlayer far = tg.get(0);
                    for (ServerPlayer p : tg) {
                        if (p.distanceToSqr(master) > far.distanceToSqr(master)) {
                            far = p;
                        }
                    }
                    zones.add(Zone.circle(far.position(), 4, now + 35, 1.4 * k, VIOLET).follow(far, now + 20).breath());
                }
                len = 60;
            }
            case "beams" -> {
                master.playAction("beams");
                for (int i = 0; i < 3; i++) {
                    Vec3 s = run.markCenter("sigil_" + (i + 1));
                    zones.add(Zone.circle(s, 3.5, now + 40 + i * 15L, 1.8 * k, GOLD).pillar());
                }
                sound(level, master.head(), CloudMobsSetup.PILGRIM_RAIN_TELL.get(), 5f, 0.7f);
                len = 80;
            }
            case "sigil" -> {
                master.playAction("sigil");
                int count = moonsDone >= 1 && tg.size() >= 3 ? 2 : 1;
                List<ServerPlayer> pool = new ArrayList<>(tg);
                for (int i = 0; i < count && !pool.isEmpty(); i++) {
                    ServerPlayer p = pool.remove(rng.nextInt(pool.size()));
                    Vec3 st = p.position().add((rng.nextDouble() - 0.5) * 8, 0, (rng.nextDouble() - 0.5) * 8);
                    chasers.add(new Chaser(p.getUUID(), st.x, p.getY(), st.z, now + 30, now + 190));
                    tell(p, "sigil");
                }
                sound(level, master.head(), CloudMobsSetup.EYE_STARE.get(), 5f, 0.6f);
                len = 50;
            }
            case "exhort" -> {
                master.playAction("roar");
                sound(level, master.chest(), CloudMobsSetup.KEEPER_SILENCE.get(), 5f, 0.6f);
                level.sendParticles(fx(jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), master.chest().x, master.chest().y, master.chest().z + 4, 24, 8, 6, 2, 0);
                laters.add(new Later(now + 30, () -> exhort(level)));
                len = 52;
            }
            case "stars" -> {
                master.playAction("stars");
                sound(level, master.head(), CloudMobsSetup.PILGRIM_RAIN_TELL.get(), 5f, 1.0f);
                int extra = Math.min(8, 2 + n / 2);
                for (int w = 0; w < 3; w++) {
                    long at = now + 25 + w * 30L;
                    for (ServerPlayer p : tg) {
                        zones.add(Zone.circle(p.position(), 2.5, at, 0.9 * k, GOLD).follow(p, at - 18).fall());
                    }
                    for (int i = 0; i < extra; i++) {
                        zones.add(Zone.circle(rel(-6 + rng.nextDouble() * 12, 1, -42 + rng.nextDouble() * 78), 2.5, at, 0.9 * k, GOLD).fall());
                    }
                }
                len = 100;
            }
            case "arrows" -> {
                master.playAction("arrows");
                ServerPlayer p = tg.get(rng.nextInt(tg.size()));
                for (ServerPlayer q : here) {
                    Notice.alert(q, "message.skyabyss.tower.arrows", p.getDisplayName());
                }
                double share = 1.2 * Math.min(tg.size(), 3) * k;
                zones.add(Zone.circle(p.position(), 5, now + 40, 1.6 * k, WHITE).follow(p, now + 25).fall());
                zones.add(Zone.circle(p.position(), 4, now + 80, share, GOLD).follow(p, now + 65).share().fall());
                zones.add(Zone.circle(p.position(), 4, now + 110, share, GOLD).follow(p, now + 95).share().fall());
                sound(level, master.head(), CloudMobsSetup.PILGRIM_BEAM.get(), 5f, 0.6f);
                len = 120;
            }
            case "kids" -> {
                master.playAction("sigil");
                sound(level, rel(0, 1, -40), CloudMobsSetup.KEEPER_CALL.get(), 5f, 0.7f);
                for (int i = 0; i < 1 + n / 3; i++) {
                    Mob a = add(level, CloudMobsSetup.ASH_STRIKER.get(), rel(-10 + rng.nextDouble() * 20, 1, -44 + rng.nextDouble() * 10), 160, 16);
                    if (a != null) {
                        a.addTag(PHLEGM_TAG);
                        adds.add(a);
                        level.sendParticles(fx(jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), a.getX(), a.getY() + 1, a.getZ(), 20, 0.4, 0.8, 0.4, 0);
                    }
                }
                len = 40;
            }
            default -> {
            }
        }
        moveEnd = now + len;
    }

    // 天の手 (金・東。橋から見て右) と淵の手 (黒い石・西) の置き場
    Vec3 heavenHand() {
        return run.markCenter("hand_r");
    }

    Vec3 abyssHand() {
        return run.markCenter("hand_l");
    }

    // 退けの声: 主から 34 ブロックの内の人を南へ押し戻し、マナを 3 割吸う
    void exhort(ServerLevel level) {
        if (master == null || !master.isAlive()) {
            return;
        }
        for (ServerPlayer p : run.present()) {
            if (p.position().subtract(master.position()).horizontalDistance() < 34) {
                p.push(0, 0.5, 1.6);
                p.hurtMarked = true;
                SkillManager.setMana(p, SkillManager.get(p).mana * 0.7);
                tell(p, "exhort");
            }
        }
        far(level, fx(jp.revati.skyabyss.fx.FxParticles.Kind.SMOKE), master.getX(), master.getY() + 2, master.getZ() + 16, 6, 8, 0.5, 2, 0);
    }

    // ---------------------------------------------------------------- 70%: 天と淵の群れと、主を癒す繋ぎ手
    void swarm(ServerLevel level, List<ServerPlayer> here) {
        swarmDone = true;
        BossCue.send(master, "tower_master", "swarm", 40);
        int count = Math.min(12, 3 + n);
        for (int i = 0; i < count; i++) {
            EntityType<? extends Mob> type = i % 2 == 0 ? CloudMobsSetup.FALLEN_PLUME.get() : CloudMobsSetup.BELL_MOURNER.get();
            Mob a = add(level, type, rel(-5 + rng.nextDouble() * 10, 1, -20 + rng.nextDouble() * 50), i % 2 == 0 ? 120 : 160, i % 2 == 0 ? 14 : 16);
            if (a != null) {
                adds.add(a);
                level.sendParticles(fx(jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), a.getX(), a.getY() + 1, a.getZ(), 20, 0.4, 0.8, 0.4, 0);
            }
        }
        raiseBinders(level);
        // 左の掌を橋へ向け、掌の印が開く (Annihilation の Blossoming Chaos)
        master.playAction("palm");
        sound(level, master.chest(), CloudMobsSetup.PILGRIM_ROAR.get(), 6f, 1.0f);
        for (ServerPlayer p : here) {
            Notice.alert(p, "message.skyabyss.tower.swarm");
        }
    }

    void raiseBinders(ServerLevel level) {
        binders.removeIf(b -> !b.isAlive());
        if (!binders.isEmpty()) {
            return;
        }
        for (String mk : List.of("healer_l", "healer_r")) {
            Mob b = TowerWorld.foe(level, CloudMobsSetup.NET_CASTER.get(), run.markCenter(mk), 300, 10, n, run.id);
            if (b != null) {
                b.setNoAi(true);
                // 動かず技も出さないので、構え (×0.3) は掛けない
                b.addTag(jp.revati.skyabyss.combat.BossOpenings.NO_GUARD_TAG);
                binders.add(b);
                level.sendParticles(fx(jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), b.getX(), b.getY() + 1, b.getZ(), 24, 0.5, 1.0, 0.5, 0);
            }
        }
    }

    // 繋ぎ手: 生きているあいだ、毎秒、月 (いれば) か主を癒す
    void tickBinders(ServerLevel level, long now) {
        binders.removeIf(b -> !b.isAlive());
        if (binders.isEmpty()) {
            return;
        }
        LivingEntity to = moon != null && moon.isAlive() ? moon : master;
        Vec3 dst = to == master ? master.chest() : to.position().add(0, to.getBbHeight() * 0.5, 0);
        for (Mob b : binders) {
            if (now % 20 == 0) {
                to.heal(to.getMaxHealth() * (to == master ? 0.004f : 0.003f));
            }
            if (now % 4 == 0) {
                Vec3 from = b.position().add(0, 1.4, 0);
                double d = from.distanceTo(dst);
                for (double s = 0; s < d; s += 1.5) {
                    Vec3 q = from.lerp(dst, s / d);
                    level.sendParticles(fx(jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), q.x, q.y, q.z, 1, 0, 0, 0, 0);
                }
            }
        }
    }

    // ---------------------------------------------------------------- 落ちる月
    void startMoon(ServerLevel level, long now, List<ServerPlayer> here) {
        master.setShielded(true);
        master.playAction("moon");
        BossCue.send(master, "tower_master", "moon", 80);
        move = "moon";
        moveEnd = now + 80;
        zones.clear();
        chasers.clear();
        sound(level, master.head(), CloudMobsSetup.MOON_FALL_TELL.get(), 6f, 0.6f);
        for (ServerPlayer p : here) {
            Notice.alert(p, "message.skyabyss.tower.moon");
        }
        Mob m = TowerWorld.foe(level, CloudMobsSetup.TOWER_MOON.get(), rel(0, MOON_HOVER, MOON_START_Z), TowerMoon.HP * (1 + PARTY_STEP * (n - 1)) / TowerWorld.foeScale(n),
                TowerMoon.DMG, n, run.id);
        if (m instanceof TowerMoon tm) {
            moon = tm;
            // 壊すのが目的の的。構え (×0.3) は掛けない
            tm.addTag(jp.revati.skyabyss.combat.BossOpenings.NO_GUARD_TAG);
            moonBorn = now;
            tm.setSize(1.0);
            tm.playAction("call");
        }
        raiseBinders(level);
    }

    // 月の進み (0 = 広場、1 = 南の端)。賭け fast_moon で速い
    double moonProgress(long now) {
        double ticks = MOON_TICKS * (TowerWagers.isOn(run, "fast_moon") ? TowerWagers.FAST_MOON : 1) * (run.stance == TowerStance.MOON ? TowerStance.MOON_SPEED : 1);
        return Math.min(1.0, (now - moonBorn) / ticks);
    }

    // 湧く敵 (賭け fast_adds で足が速い)
    Mob add(ServerLevel level, EntityType<? extends Mob> type, Vec3 at, double hp, double dmg) {
        Mob a = TowerWorld.foe(level, type, at, hp, dmg, n, run.id);
        if (a != null && TowerWagers.isOn(run, "fast_adds")) {
            var speed = a.getAttribute(net.minecraft.world.entity.ai.attributes.Attributes.MOVEMENT_SPEED);
            if (speed != null) {
                speed.setBaseValue(speed.getBaseValue() * TowerWagers.FAST_ADDS);
            }
        }
        return a;
    }

    void tickMoon(ServerLevel level, long now, List<ServerPlayer> here) {
        if (moon == null) {
            return;
        }
        if (!moon.isAlive()) {
            moon = null;
            moonsDone++;
            master.setShielded(false);
            master.setFloor(master.getMaxHealth() * floorFrac(moonsDone));
            sound(level, master.chest(), CloudMobsSetup.MOON_FALL.get(), 6f, 1.2f);
            for (ServerPlayer p : here) {
                Notice.alert(p, "message.skyabyss.tower.moon_gone");
            }
            restUntil = now + 60;
            return;
        }
        double prog = moonProgress(now);
        double south = run.markCenter("bridge_s").z;
        double z = rel(0, 0, MOON_START_Z).z + (south - rel(0, 0, MOON_START_Z).z) * prog;
        Vec3 at = rel(0, MOON_HOVER, 0);
        moon.setPos(at.x, at.y, z);
        moon.setSize(1.0 + prog * 1.2);
        if (now % 5 == 0) {
            level.sendParticles(fx(jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), at.x, at.y + 3 * (1 + prog), z - 2, 6, 2, 2, 0.5, 0);
            level.sendParticles(fx(jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), at.x, at.y + 0.2, z - 3, 3, 3, 0, 0.5, 0.01);
        }
        if (now % 20 == 0) {
            double r = 3 + 2.5 * prog;
            for (ServerPlayer p : targets(here)) {
                if (p.position().subtract(moon.position()).horizontalDistance() < r) {
                    p.hurt(moon.attackSource(), moon.hit(0.3));
                }
            }
        }
        // 大きくなった月は光の玉を撃つ (Annihilation の New Sun。半分を過ぎてから。進むほど間が詰まる)。狙った人の足もとに赤い予告、1 秒後に落ちる
        long volley = prog < 0.5 ? 0 : prog < 0.8 ? 40 : 26;
        if (volley > 0 && now % volley == 0) {
            List<ServerPlayer> tg = targets(here);
            if (!tg.isEmpty()) {
                ServerPlayer p = tg.get(rng.nextInt(tg.size()));
                Vec3 to = p.position();
                zones.add(Zone.circle(to, 2.2, now + 20, 0.6 * stokeMult(), GOLD).fall());
                Vec3 from = moon.position().add(0, 2 * (1 + prog), 0);
                Vec3 d = to.subtract(from);
                for (int i = 0; i < 12; i++) {
                    Vec3 q = from.add(d.scale(i / 12.0));
                    level.sendParticles(fx(jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), q.x, q.y, q.z, 1, 0.1, 0.1, 0.1, 0.01);
                }
                sound(level, from, jp.revati.skyabyss.registry.SeSounds.BLAZE_SHOOT.get(), 3f, 0.6f);
            }
        }
        if (prog >= 1.0) {
            failed = "moon_lost";
        }
    }

    // ---------------------------------------------------------------- 地面の印 (予告 → 当たり)
    void tickZones(ServerLevel level, long now, List<ServerPlayer> here) {
        if (zones.isEmpty()) {
            return;
        }
        List<ServerPlayer> tg = targets(here);
        for (Zone z : List.copyOf(zones)) {
            if (z.follow != null && now < z.lockAt) {
                ServerPlayer p = level.getServer().getPlayerList().getPlayer(z.follow);
                if (p != null && p.level() == level && p.isAlive()) {
                    z.cx = p.getX();
                    z.cz = p.getZ();
                    z.y = p.getY();
                }
            }
            if (now < z.at) {
                // 床の予告 (ほかの主と同じ赤い印。範囲が満ちていく)。人を追う印は、追うのをやめた (止まった) ときに置く。
                // 2026-11-02 の声「大規模レイドも攻撃予告の赤色出してほしい」。傷はこの仕組み (z.contains) が出すので、印は当たらない
                if (!z.decal && (z.follow == null || now >= z.lockAt) && z.at - now >= 4) {
                    z.decal = true;
                    jp.revati.skyabyss.combat.TelegraphShape shape = z.kind == Zone.CIRCLE ? jp.revati.skyabyss.combat.TelegraphShape.circle(z.cx, z.cz, z.r)
                            : jp.revati.skyabyss.combat.TelegraphShape.line(z.x0, z.cz, 0, z.x1 - z.x0, (z.z1 - z.z0) / 2);
                    var b = jp.revati.skyabyss.combat.Telegraph.in(level, shape).floor(z.y).warn((int) (z.at - now)).owner(master).victims(pl -> false)
                            // 技の形: 傷の円には床から晶の棘 (分け合う円・横切る帯には出さない)
                            .prop(z.kind == Zone.CIRCLE && !z.share ? jp.revati.skyabyss.combat.prop.PropFx.rise("crystal_spike") : null);
                    (z.share ? b.goal() : b.danger()).start();
                }
                if ((z.at - now) % (z.at - now <= 10 ? 2 : 4) == 0) {
                    z.draw(level, rng);
                }
                if (z.fall && z.at - now <= 8) {
                    double h = (z.at - now) / 8.0 * 24;
                    level.sendParticles(fx(jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), z.cx, z.y + h, z.cz, 3, 0.15, 0.6, 0.15, 0.01);
                    level.sendParticles(fx(jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), z.cx, z.y + h + 1.5, z.cz, 6, 0.3, 1.2, 0.3, 0);
                }
                continue;
            }
            zones.remove(z);
            List<ServerPlayer> in = new ArrayList<>();
            for (ServerPlayer p : tg) {
                if (z.contains(p.position())) {
                    in.add(p);
                }
            }
            float amount = master.hit(z.factor);
            if (z.share && !in.isEmpty()) {
                amount /= in.size();
            }
            for (ServerPlayer p : in) {
                p.hurt(master.attackSource(), amount);
                if (z.push > 0) {
                    Vec3 away = new Vec3(p.getX() - z.cx, 0, p.getZ() - z.cz);
                    away = away.lengthSqr() < 1e-4 ? new Vec3(0, 0, 1) : away.normalize();
                    if (z.kind == Zone.BOX) {
                        away = new Vec3(0, 0, 1);
                    }
                    p.push(away.x * z.push, 0.35, away.z * z.push);
                    p.hurtMarked = true;
                }
            }
            if (z.breath) {
                // 吐く間は顔を下ろしているので、口は休めの姿勢より 4 下・3 前
                Vec3 from = master.mouth().add(0, -4, 3);
                Vec3 to = z.center();
                for (int i = 0; i <= 18; i++) {
                    Vec3 q = from.add(to.subtract(from).scale(i / 18.0));
                    double spread = 0.4 + 2.0 * i / 18.0;
                    far(level, fx(jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), q.x, q.y, q.z, 4, spread, spread * 0.4, spread, 0.02);
                    far(level, VIOLET, q.x, q.y, q.z, 3, spread, spread * 0.4, spread, 0);
                }
            }
            z.burst(level);
            sound(level, z.center(), z.pillar ? CloudMobsSetup.PILGRIM_BEAM.get() : z.color == VIOLET ? CloudMobsSetup.EYE_RAIN.get() : CloudMobsSetup.KEEPER_SLAM.get(),
                    z.r > 8 || z.kind == Zone.BOX ? 4f : 2f, z.color == VIOLET ? 0.7f : 1.0f);
        }
    }

    // ---------------------------------------------------------------- 追う印
    void tickChasers(ServerLevel level, long now) {
        for (Chaser c : List.copyOf(chasers)) {
            ServerPlayer p = level.getServer().getPlayerList().getPlayer(c.target);
            if (p == null || p.level() != level || !p.isAlive() || now >= c.until) {
                chasers.remove(c);
                continue;
            }
            Vec3 d = new Vec3(p.getX() - c.x, 0, p.getZ() - c.z);
            double len = d.length();
            if (now >= c.from && len > 0.05) {
                double step = Math.min(len, 0.17);
                c.x += d.x / len * step;
                c.z += d.z / len * step;
            }
            c.y = p.getY();
            if (now % 3 == 0) {
                for (int i = 0; i < 14; i++) {
                    double a = i / 14.0 * Math.PI * 2 + now * 0.05;
                    level.sendParticles(fx(jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), c.x + Math.cos(a) * 2.2, c.y + 0.15, c.z + Math.sin(a) * 2.2, 1, 0, 0, 0, 0);
                }
            }
            if (now >= c.from && now % 10 == 0 && len < 2.2 && !Downed.isDowned(p)) {
                p.hurt(master.attackSource(), master.hit(0.3 * stokeMult()));
                Vec3 h = master.head();
                Vec3 to = p.position().add(0, 1, 0);
                double dist = h.distanceTo(to);
                for (double s = 0; s < dist; s += 1.0) {
                    Vec3 q = h.lerp(to, s / dist);
                    far(level, RED, q.x, q.y, q.z, 1, 0, 0, 0, 0);
                }
            }
        }
    }

    // ---------------------------------------------------------------- 側の目
    void tickEyes(ServerLevel level, long now, List<ServerPlayer> here) {
        List<ServerPlayer> tg = targets(here);
        for (Eye e : eyes) {
            if (!e.mob.isAlive()) {
                continue;
            }
            Vec3 from = e.mob.eye();
            if (e.target == null) {
                if (now < e.next) {
                    continue;
                }
                List<ServerPlayer> seen = new ArrayList<>();
                for (ServerPlayer p : tg) {
                    if (p.distanceToSqr(from) < 60 * 60 && LampIsle.visible(level, from, p.getEyePosition())) {
                        seen.add(p);
                    }
                }
                if (seen.isEmpty()) {
                    e.next = now + 40;
                    continue;
                }
                e.target = seen.get(rng.nextInt(seen.size())).getUUID();
                e.strikeAt = now + 30;
                e.mob.playAction("stare");
                sound(level, from, CloudMobsSetup.EYE_STARE.get(), 2.5f, e.big ? 0.7f : 1.0f);
                continue;
            }
            ServerPlayer p = level.getServer().getPlayerList().getPlayer(e.target);
            if (p == null || p.level() != level || !p.isAlive()) {
                e.target = null;
                e.next = now + 40;
                continue;
            }
            Vec3 to = p.getEyePosition();
            e.mob.face(to);
            if (now < e.strikeAt) {
                if (now % 2 == 0) {
                    int k = (int) Math.max(4, from.distanceTo(to) * (1.0 - (e.strikeAt - now) / 30.0) * 2 + 4);
                    for (int i = 0; i <= k; i++) {
                        Vec3 q = from.lerp(to, i / (double) k);
                        level.sendParticles(fx(jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), q.x, q.y, q.z, 1, 0, 0, 0, 0);
                    }
                }
                continue;
            }
            boolean seen = LampIsle.visible(level, from, to);
            Vec3 end = seen ? to : from.add(to.subtract(from).normalize().scale(3));
            double dist = from.distanceTo(end);
            for (double s = 0; s <= dist; s += 0.6) {
                Vec3 q = from.lerp(end, s / Math.max(0.01, dist));
                level.sendParticles(fx(jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), q.x, q.y, q.z, 1, 0.03, 0.03, 0.03, 0.005);
            }
            sound(level, from, CloudMobsSetup.EYE_BEAM.get(), 2.5f, e.big ? 0.7f : 1.1f);
            if (seen && !Downed.isDowned(p)) {
                p.hurt(e.mob.attackSource(), e.mob.hit((e.big ? 1.2 : 0.7) * stokeMult()));
            }
            e.target = null;
            jp.revati.skyabyss.combat.BossOpenings.moveEnded(e.mob);
            e.next = now + 140 + rng.nextInt(100) + (e.big ? 40 : 0);
        }
    }

    // ---------------------------------------------------------------- 勝ち
    // 越えた場面 (2026-11-02 の声「クリア演出ももっと豪華にして」。手本は Annihilation の終わり: 崩れ、腕を伸ばしたまま門へ引き戻される)。
    //   0〜3 秒 主が崩れ、割れ目から光が漏れる / 2.5 秒 背の門が開く / 3.5〜7.5 秒 光が門へ吸われる (主は門へ引き戻される)
    //   8 秒 門が閉じて閃光 (主が消える) / 9.5〜12.5 秒 橋の灯が北から南へ並び、鐘と花火 / 13.5 秒 報いと記録 (Towers.cleared)
    //   カメラは場面 tower_clear (Scenes.towerClear。原点は橋の北寄りの真ん中、前 = 主)。Enter で飛ばせる。場面の間は傷を受けない
    public static final int CLEAR_SCENE = 270;
    Vec3 fallAt;

    void win(ServerLevel level, long now) {
        won = true;
        wonAt = now;
        fallAt = master.position();
        bar.removeAllPlayers();
        zones.clear();
        chasers.clear();
        if (moon != null) {
            moon.discard();
            moon = null;
        }
        Vec3 frame = rel(0, 1, -20);
        for (ServerPlayer p : run.online()) {
            if (p.level() == level && p.isAlive()) {
                if (Downed.isDowned(p)) {
                    Downed.reviveFull(p);
                }
                jp.revati.skyabyss.cinematic.Cinematics.startAt(p, jp.revati.skyabyss.cinematic.Scenes.TOWER_CLEAR, master, master.position(), frame);
            }
        }
        sound(level, master.chest(), jp.revati.skyabyss.registry.SeSounds.ENDER_DRAGON_GROWL.get(), 8f, 0.5f);
        sound(level, master.chest(), CloudMobsSetup.PILGRIM_ROAR.get(), 8f, 0.45f);
        laters.add(new Later(now + 50, () -> sound(level, rift(), jp.revati.skyabyss.registry.SeSounds.END_PORTAL_SPAWN.get(), 8f, 0.6f)));
        laters.add(new Later(now + 80, () -> sound(level, rift(), jp.revati.skyabyss.registry.SeSounds.PORTAL_TRIGGER.get(), 8f, 0.5f)));
        laters.add(new Later(now + 160, () -> {
            Vec3 r = rift();
            far(level, fx(jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), r.x, r.y, r.z, 3, 2, 2, 2, 0);
            far(level, fx(jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), r.x, r.y, r.z, 24, 4, 4, 4, 0.6);
            far(level, WHITE, r.x, r.y, r.z, 120, 10, 10, 3, 0);
            sound(level, r, jp.revati.skyabyss.registry.SeSounds.BEACON_DEACTIVATE.get(), 8f, 0.5f);
            sound(level, r, jp.revati.skyabyss.registry.SeSounds.TOTEM_USE.get(), 6f, 0.7f);
        }));
        // 橋の灯 (北から南へ十対) と鐘
        for (int i = 0; i < 10; i++) {
            final int k = i;
            laters.add(new Later(now + 190 + i * 6L, () -> {
                double z = -40 + k * 9;
                for (int s = -1; s <= 1; s += 2) {
                    Vec3 b = rel(s * 7.5, 1, z);
                    for (int y = 0; y < 10; y++) {
                        far(level, fx(jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), b.x, b.y + y, b.z, 2, 0.08, 0.3, 0.08, 0.01);
                    }
                    far(level, GOLD, b.x, b.y + 5, b.z, 30, 0.4, 4, 0.4, 0);
                }
                sound(level, rel(0, 2, z), jp.revati.skyabyss.registry.SeSounds.BELL_BLOCK.get(), 3f, 0.7f + 0.06f * k);
            }));
        }
        // 花火 (三つ。金・白・紫)
        int[][] colors = {{0xF2D78A, 0xFFF4D6}, {0xFFFFFF, 0xCFE8FF}, {0xA070F0, 0xF2D78A}};
        for (int i = 0; i < 3; i++) {
            final int k = i;
            laters.add(new Later(now + 215 + i * 18L, () -> firework(level, rel(k == 1 ? 0 : (k == 0 ? -9 : 9), 2, -12 + k * 18), colors[k])));
        }
        laters.add(new Later(now + 40, () -> {
            for (Eye e : eyes) {
                e.mob.discard();
            }
            for (Mob m : adds) {
                m.discard();
            }
            for (Mob m : binders) {
                m.discard();
            }
        }));
    }

    // 越えた場面の毎 tick の光 (崩れる体の割れ目・開いて閉じる門・門へ吸われる光)
    void tickWin(ServerLevel level, long now) {
        long t = now - wonAt;
        if (fallAt == null || t > CLEAR_SCENE) {
            return;
        }
        Vec3 body = fallAt.add(0, 20, -8);
        if (t < 80 && t % 4 == 0) {
            for (int i = 0; i < 6; i++) {
                double x = body.x + (rng.nextDouble() - 0.5) * 26;
                double y = body.y + (rng.nextDouble() - 0.5) * 30;
                double z = body.z + (rng.nextDouble() - 0.5) * 14;
                far(level, i % 2 == 0 ? GOLD : VIOLET, x, y, z, 4, 0.4, 0.4, 0.4, 0);
                far(level, fx(jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), x, y, z, 1, 0.2, 0.2, 0.2, 0.05);
            }
        }
        // 門: 2.5 秒で開き始め、5.5 秒で最大 (半径 23。形の門の縁は 1.3 倍で 24)、8 秒で閉じる
        if (t >= 50 && t <= 160 && t % 2 == 0) {
            double r = t < 110 ? 4 + 19 * (t - 50) / 60.0 : 23 * (160 - t) / 50.0;
            Vec3 c = rift();
            int n = 36;
            for (int i = 0; i < n; i++) {
                double a = 2 * Math.PI * i / n + t * 0.05;
                far(level, VIOLET, c.x + Math.sin(a) * r, c.y + Math.cos(a) * r, c.z, 1, 0.1, 0.1, 0.1, 0);
            }
            far(level, fx(jp.revati.skyabyss.fx.FxParticles.Kind.SMOKE), c.x, c.y, c.z, 30, r * 0.4, r * 0.4, 0.5, 0.3);
        }
        // 光が門へ吸われる (体の点から門の真ん中へ向かう速さを持たせる)
        if (t >= 70 && t <= 155 && t % 3 == 0) {
            Vec3 c = rift();
            for (int i = 0; i < 8; i++) {
                Vec3 from = body.add((rng.nextDouble() - 0.5) * 24, (rng.nextDouble() - 0.5) * 26, (rng.nextDouble() - 0.5) * 10);
                Vec3 d = c.subtract(from).normalize();
                far(level, fx(jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), from.x, from.y, from.z, 0, d.x, d.y, d.z, 1.2);
                far(level, fx(jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), from.x, from.y, from.z, 0, d.x, d.y, d.z, 0.9);
            }
        }
    }

    // 背の「あいだの門」の真ん中 (主の原点から上 35.9・後ろ 30.1。形の rift の骨の支点、ラフの (0, 420, 300))
    Vec3 rift() {
        Vec3 o = fallAt != null ? fallAt : master.position();
        return o.add(0, 35.9, -30.1);
    }

    // 遠くの人にも見せる光。ふつうの sendParticles は 32 ブロックの内の人にしか届かないが、主の顔・門・吐息の筋は橋の上から 30〜130 ブロック先にある。
    // 越えた場面のあいだ、人の体は元の所にいてカメラだけが動くので、場面の光もこれで送る
    static void far(ServerLevel level, ParticleOptions type, double x, double y, double z, int count, double dx, double dy, double dz, double speed) {
        for (ServerPlayer p : level.players()) {
            level.sendParticles(p, fx(jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), true, x, y, z, count, dx, dy, dz, speed);
        }
    }

    static void firework(ServerLevel level, Vec3 at, int[] colors) {
        net.minecraft.world.item.ItemStack stack = new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.FIREWORK_ROCKET);
        stack.set(net.minecraft.core.component.DataComponents.FIREWORKS, new net.minecraft.world.item.component.Fireworks(1,
                List.of(new net.minecraft.world.item.component.FireworkExplosion(net.minecraft.world.item.component.FireworkExplosion.Shape.LARGE_BALL,
                        it.unimi.dsi.fastutil.ints.IntList.of(colors), it.unimi.dsi.fastutil.ints.IntList.of(colors[1]), true, true))));
        net.minecraft.world.entity.projectile.FireworkRocketEntity f = new net.minecraft.world.entity.projectile.FireworkRocketEntity(level, at.x, at.y, at.z, stack);
        level.addFreshEntity(f);
    }

    void close() {
        bar.removeAllPlayers();
    }

    void tell(ServerPlayer p, String what) {
        if (told.add(p.getUUID() + what)) {
            Notice.hint(p, "message.skyabyss.tower." + what);
        }
    }

    static void sound(ServerLevel level, Vec3 at, SoundEvent s, float vol, float pitch) {
        level.playSound(null, at.x, at.y, at.z, s, SoundSource.HOSTILE, vol, pitch);
    }

    // ---------------------------------------------------------------- 鎖の子: 打たれた人は回復が 25% 落ちる (8 秒)
    @SubscribeEvent
    static void onDamaged(LivingDamageEvent.Post event) {
        if (event.getEntity() instanceof ServerPlayer p && event.getSource().getEntity() instanceof Mob m && m.getTags().contains(PHLEGM_TAG)) {
            boolean fresh = PHLEGM.getOrDefault(p.getUUID(), 0L) < p.level().getGameTime();
            PHLEGM.put(p.getUUID(), p.level().getGameTime() + PHLEGM_TICKS);
            if (fresh) {
                Notice.hint(p, "message.skyabyss.tower.phlegm");
            }
        }
    }

    @SubscribeEvent
    static void onHeal(LivingHealEvent event) {
        if (event.getEntity() instanceof ServerPlayer p && PHLEGM.getOrDefault(p.getUUID(), 0L) >= p.level().getGameTime()) {
            event.setAmount(event.getAmount() * 0.75f);
        }
    }

    // ---------------------------------------------------------------- 部品
    static final class Eye {
        final TowerEye mob;
        final boolean big;
        long next;
        UUID target;
        long strikeAt;

        Eye(TowerEye mob, boolean big, long next) {
            this.mob = mob;
            this.big = big;
            this.next = next;
        }
    }

    static final class Chaser {
        final UUID target;
        double x;
        double y;
        double z;
        final long from;
        final long until;

        Chaser(UUID target, double x, double y, double z, long from, long until) {
            this.target = target;
            this.x = x;
            this.y = y;
            this.z = z;
            this.from = from;
            this.until = until;
        }
    }

    record Later(long at, Runnable run) {
    }

    // 予告の印。円 (cx, cz, r) か箱 (x0..x1, z0..z1)。at の tick に当たる。follow の人を lockAt まで追う。share は当たった人で傷を分ける
    static final class Zone {
        static final int CIRCLE = 0;
        static final int BOX = 1;
        final int kind;
        double cx;
        double cz;
        double y;
        final double r;
        final double x0;
        final double x1;
        final double z0;
        final double z1;
        final long at;
        final double factor;
        final DustParticleOptions color;
        double push;
        boolean share;
        boolean pillar;
        // 落ちる尾 (星屑・光の玉・三矢。当たる 8 tick 前から空から落ちてくる) / 吐息 (当たる瞬間、主の顔から筋が吹き出す)
        boolean fall;
        boolean breath;
        UUID follow;
        long lockAt;
        // 床の予告 (Telegraph) を置いたか
        boolean decal;

        private Zone(int kind, double cx, double y, double cz, double r, double x0, double x1, double z0, double z1, long at, double factor, DustParticleOptions color) {
            this.kind = kind;
            this.cx = cx;
            this.y = y;
            this.cz = cz;
            this.r = r;
            this.x0 = x0;
            this.x1 = x1;
            this.z0 = z0;
            this.z1 = z1;
            this.at = at;
            this.factor = factor;
            this.color = color;
        }

        Zone fall() {
            fall = true;
            return this;
        }

        Zone breath() {
            breath = true;
            return this;
        }

        static Zone circle(Vec3 c, double r, long at, double factor, DustParticleOptions color) {
            return new Zone(CIRCLE, c.x, c.y, c.z, r, 0, 0, 0, 0, at, factor, color);
        }

        static Zone box(Vec3 a, Vec3 b, long at, double factor, DustParticleOptions color) {
            return new Zone(BOX, (a.x + b.x) / 2, a.y, (a.z + b.z) / 2, 0, Math.min(a.x, b.x), Math.max(a.x, b.x), Math.min(a.z, b.z), Math.max(a.z, b.z),
                    at, factor, color);
        }

        Zone push(double p) {
            push = p;
            return this;
        }

        Zone share() {
            share = true;
            return this;
        }

        Zone pillar() {
            pillar = true;
            return this;
        }

        Zone follow(ServerPlayer p, long until) {
            follow = p.getUUID();
            lockAt = until;
            return this;
        }

        Vec3 center() {
            return new Vec3(cx, y, cz);
        }

        boolean contains(Vec3 p) {
            if (Math.abs(p.y - y) > 3.5) {
                return false;
            }
            if (kind == BOX) {
                return p.x >= x0 && p.x <= x1 && p.z >= z0 && p.z <= z1;
            }
            double dx = p.x - cx;
            double dz = p.z - cz;
            return dx * dx + dz * dz <= r * r;
        }

        // 星の傷 (塔の主の見せ方 A。2026-11-08): 当たる所へ空から星の筋が降り、青白い輪が走る
        void stars(ServerLevel level) {
            var ring = new net.minecraft.core.particles.DustParticleOptions(new org.joml.Vector3f(0.7f, 0.82f, 1f), 1.8f);
            double rr = kind == CIRCLE ? r : Math.max(x1 - x0, z1 - z0) * 0.5;
            int n = (int) Math.min(48, 12 + rr * 4);
            for (int k = 0; k < n; k++) {
                double a = Math.PI * 2 * k / n;
                level.sendParticles(fx(jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), cx + Math.cos(a) * rr, y + 0.2, cz + Math.sin(a) * rr, 1, 0, 0, 0, 0);
            }
            int fall = (int) Math.min(16, 4 + rr);
            for (int k = 0; k < fall; k++) {
                double a = level.random.nextDouble() * Math.PI * 2;
                double d = Math.sqrt(level.random.nextDouble()) * rr;
                // 数 0 で送ると、速さの向きにまっすぐ飛ぶ (上から下へ落ちる星の筋)
                level.sendParticles(fx(jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), cx + Math.cos(a) * d, y + 8 + level.random.nextDouble() * 4, cz + Math.sin(a) * d, 0, 0, -1.6, 0, 1.0);
            }
            level.playSound(null, cx, y, cz, jp.revati.skyabyss.registry.SeSounds.AMETHYST_BLOCK_RESONATE.get(), net.minecraft.sounds.SoundSource.HOSTILE, 1.4f, 0.6f);
        }

        void draw(ServerLevel level, RandomSource rng) {
            double yy = y + 0.15;
            if (kind == CIRCLE) {
                int k = (int) Math.max(14, r * 6);
                for (int i = 0; i < k; i++) {
                    double a = i / (double) k * Math.PI * 2;
                    level.sendParticles(fx(jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), cx + Math.cos(a) * r, yy, cz + Math.sin(a) * r, 1, 0, 0, 0, 0);
                }
                for (int i = 0; i < (int) (r * 1.5); i++) {
                    double a = rng.nextDouble() * Math.PI * 2;
                    double d = Math.sqrt(rng.nextDouble()) * r;
                    level.sendParticles(fx(jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), cx + Math.cos(a) * d, yy, cz + Math.sin(a) * d, 1, 0, 0, 0, 0);
                }
                if (pillar) {
                    level.sendParticles(fx(jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), cx, yy + 0.5, cz, 2, 0.3, 0.3, 0.3, 0.01);
                }
                return;
            }
            for (double x = x0; x <= x1; x += 1.2) {
                level.sendParticles(fx(jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), x, yy, z0, 1, 0, 0, 0, 0);
                level.sendParticles(fx(jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), x, yy, z1, 1, 0, 0, 0, 0);
            }
            for (double z = z0; z <= z1; z += 1.2) {
                level.sendParticles(fx(jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), x0, yy, z, 1, 0, 0, 0, 0);
                level.sendParticles(fx(jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), x1, yy, z, 1, 0, 0, 0, 0);
            }
            int fill = (int) Math.min(40, (x1 - x0) * (z1 - z0) / 12);
            for (int i = 0; i < fill; i++) {
                level.sendParticles(fx(jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), x0 + rng.nextDouble() * (x1 - x0), yy, z0 + rng.nextDouble() * (z1 - z0), 1, 0, 0, 0, 0);
            }
        }

        void burst(ServerLevel level) {
            ParticleOptions big = color == VIOLET ? fx(jp.revati.skyabyss.fx.FxParticles.Kind.SHARD) : fx(jp.revati.skyabyss.fx.FxParticles.Kind.GLOW);
            stars(level);
            if (kind == CIRCLE) {
                if (pillar) {
                    for (double h = 0; h < 14; h += 0.5) {
                        level.sendParticles(fx(jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), cx, y + h, cz, 2, 0.4, 0.1, 0.4, 0.01);
                    }
                }
                level.sendParticles(fx(jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), cx, y + 0.5, cz, (int) (r * 10), r * 0.5, 0.4, r * 0.5, 0.05);
                level.sendParticles(fx(jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), cx, y + 0.8, cz, (int) (r * 12), r * 0.5, 0.6, r * 0.5, 0);
                return;
            }
            level.sendParticles(fx(jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), cx, y + 0.5, cz, 24, (x1 - x0) * 0.35, 0.4, (z1 - z0) * 0.35, 0.05);
            level.sendParticles(fx(jp.revati.skyabyss.fx.FxParticles.Kind.GLOW), cx, y + 0.8, cz, 24, (x1 - x0) * 0.35, 0.6, (z1 - z0) * 0.35, 0);
        }
    }

    // 開発用・自己テスト: 主
    public TowerMaster master() {
        return master;
    }

    // 開発用: 技をすぐ出す (撮影・確かめ用。狙いは塔の中の隊の人みな。観戦の人も狙うが傷は入らない)
    public void devMove(ServerLevel level, String m) {
        long now = level.getGameTime();
        List<ServerPlayer> all = run.online().stream().filter(p -> p.level() == level).toList();
        if (master == null || all.isEmpty()) {
            return;
        }
        switch (m) {
            case "moon" -> {
                if (moon == null) {
                    startMoon(level, now, all);
                }
            }
            case "swarm" -> swarm(level, all);
            case "hold" -> devHold = !devHold;
            // 倒す (越えた場面の確かめ)
            case "win" -> {
                master.setShielded(false);
                master.setFloor(0);
                master.kill();
            }
            default -> {
                // pose_<動き>: 技は出さず、主の動きだけを見せる (pose_bow・pose_stoke など)
                if (m.startsWith("pose_")) {
                    master.playAction(m.substring(5));
                } else {
                    begin(level, now, m, all);
                }
            }
        }
    }

    // 攻撃の粒は mod の moon の粒だけ (docs/design/59 の 2 章)
    private static net.minecraft.core.particles.SimpleParticleType fx(jp.revati.skyabyss.fx.FxParticles.Kind kind) {
        return jp.revati.skyabyss.fx.FxParticles.type(jp.revati.skyabyss.fx.FxParticles.Element.MOON, kind);
    }
}
