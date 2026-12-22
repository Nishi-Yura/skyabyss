package jp.revati.skyabyss.client.combat;

import com.mojang.blaze3d.platform.InputConstants;

import jp.revati.skyabyss.KeyDefaults;
import jp.revati.skyabyss.SkyAbyss;
import jp.revati.skyabyss.combat.Dodge;
import jp.revati.skyabyss.combat.Guard;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.util.Mth;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.world.phys.Vec3;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.InputEvent;
import net.neoforged.neoforge.client.event.RegisterKeyMappingsEvent;
import net.neoforged.neoforge.client.settings.KeyConflictContext;
import net.neoforged.neoforge.network.PacketDistributor;

// 人の動き (docs/design/47 の 1.1) のクライアント側。
//   回避: 回避のキーで、動かしている向き (動いていなければ後ろ) へ Dodge.PUSH_TICKS のあいだ Dodge.SPEED で跳ぶ。動きはクライアントが持つので、ここで動かし、
//         サーバーへ Dodge.Request を送る (無敵と見切りはサーバー)。回数はサーバーと同じに数え、帯の横に点で出す (CombatFxClient.drawMomentum)
//   構え: 構えられる武器 (Guard.canGuardWith) を持って使うキー (右クリック) を押している間、Guard.Hold(true)。放すと false。構えの間は攻撃のクリックを捨てる。
//         姿 (GuardPose) は押した瞬間に出す。サーバーが受けなかった (構え直しの待ち・構えの崩れ) ら、押している間は RESEND tick ごとに送り直す (弾きの間は開けない)
//   連撃と強攻撃 (連撃の武器): 攻撃のクリックは放したときに出す (attackKeys)。壊せるブロックへのクリックだけはそのまま (掘る)
@EventBusSubscriber(modid = SkyAbyss.MODID, value = Dist.CLIENT)
public final class MoveKeysClient {
    public static final KeyMapping DODGE_KEY = new KeyMapping("key.skyabyss.dodge", KeyConflictContext.IN_GAME, InputConstants.Type.KEYSYM, KeyDefaults.DODGE,
            "key.categories.skyabyss");

    private static int pushLeft;
    private static Vec3 pushDir = Vec3.ZERO;
    private static final long[] READY = new long[Dodge.CHARGES];
    private static boolean guarding;
    // 構えを送った tick (サーバーが受けなかったら RESEND tick ごとに送り直す)
    private static long guardSentAt = Long.MIN_VALUE / 2;
    static final int RESEND = 4;
    // 先に出した構えの姿を、サーバーの返事なしで保つ長さ
    static final int UNCONFIRMED = 20;
    // 自分が構えを放した tick (構え直しの待ちを手元でも見る)
    private static long releasedAt = Long.MIN_VALUE / 2;
    private static long guardPressAt = Long.MIN_VALUE / 2;
    // 攻撃のキー: 押し始めた tick (負 = 押していない)・預かった連撃のクリック
    private static long pressAt = -1;
    private static boolean buffered;
    // 自分の前の振りの始まり (連撃の武器)
    private static long lastSwing = Long.MIN_VALUE / 2;
    // 強攻撃を溜めている間の歩く速さ
    public static final float HEAVY_WALK = 0.6f;

    private MoveKeysClient() {
    }

    @EventBusSubscriber(modid = SkyAbyss.MODID, value = Dist.CLIENT)
    public static final class Setup {
        private Setup() {
        }

        @SubscribeEvent
        static void onKeys(RegisterKeyMappingsEvent event) {
            event.register(DODGE_KEY);
        }
    }

    // ワールドを出たら時刻を全部忘れる (別のワールドは時刻が小さいので、残すと「まだ振れない・まだ避けられない」のままになる)
    static void forget() {
        guarding = false;
        pushLeft = 0;
        java.util.Arrays.fill(READY, 0L);
        guardSentAt = Long.MIN_VALUE / 2;
        guardPressAt = Long.MIN_VALUE / 2;
        releasedAt = Long.MIN_VALUE / 2;
        lastSwing = Long.MIN_VALUE / 2;
        pressAt = -1;
        buffered = false;
    }

    @SubscribeEvent
    static void onLeave(net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent.LoggingOut event) {
        forget();
    }

    // 使える回避の回数 (帯の横の点)
    public static int charges() {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) {
            return Dodge.CHARGES;
        }
        long now = mc.level.getGameTime();
        int n = 0;
        for (long r : READY) {
            if (r <= now) {
                n++;
            }
        }
        return n;
    }

    public static boolean guarding() {
        return guarding;
    }

    // 押していて、サーバーでも構えている (構えの崩れの間は振れる)
    static boolean guardingNow(LocalPlayer p) {
        return guarding && GuardPose.serverOn(p);
    }

    // 前の振りから次の一撃までの間
    static int gap(LocalPlayer p) {
        jp.revati.skyabyss.weapon.MoveSet ms = jp.revati.skyabyss.weapon.WeaponStrikes.setOfAny(p.getMainHandItem());
        int d = ms == null ? 0 : ms.durationFor(p.getAttributeValue(net.minecraft.world.entity.ai.attributes.Attributes.ATTACK_SPEED));
        return jp.revati.skyabyss.weapon.WeaponStrikes.comboGap(p, d);
    }

    // 振りの間が明ける tick
    static long freeAt(LocalPlayer p) {
        return lastSwing + gap(p);
    }

    // 強攻撃の長押しを数え始める tick (押した時か、振りの間が明けた時の遅いほう)
    static long holdFrom(LocalPlayer p) {
        return Math.max(pressAt, freeAt(p));
    }

    // 強攻撃の溜め (0..1)。押していなければ負
    public static float heavyFill(float partial) {
        Minecraft mc = Minecraft.getInstance();
        if (pressAt < 0 || mc.level == null || mc.player == null) {
            return -1f;
        }
        float t = mc.level.getGameTime() - holdFrom(mc.player) + partial;
        return Mth.clamp(t / jp.revati.skyabyss.weapon.WeaponStrikes.heavyTicks(gap(mc.player)), 0f, 1f);
    }

    static boolean comboWeapon(LocalPlayer p) {
        return jp.revati.skyabyss.weapon.WeaponStrikes.combo(p.getMainHandItem());
    }

    // 一撃を出す: 照準の先の敵を叩く (いなければ空を振る)
    static void fire(Minecraft mc, LocalPlayer p) {
        lastSwing = mc.level.getGameTime();
        if (mc.hitResult instanceof net.minecraft.world.phys.EntityHitResult eh && mc.gameMode != null) {
            mc.gameMode.attack(p, eh.getEntity());
        } else {
            p.resetAttackStrengthTicker();
        }
        p.swing(net.minecraft.world.InteractionHand.MAIN_HAND);
    }

    static void heavy(Minecraft mc, LocalPlayer p) {
        jp.revati.skyabyss.weapon.MoveSet ms = jp.revati.skyabyss.weapon.WeaponStrikes.setOfAny(p.getMainHandItem());
        if (ms == null) {
            return;
        }
        lastSwing = mc.level.getGameTime();
        int target = mc.hitResult instanceof net.minecraft.world.phys.EntityHitResult eh ? eh.getEntity().getId() : -1;
        jp.revati.skyabyss.client.weapon.SwingClock.forceNextStep(ms.steps.size() - 1);
        PacketDistributor.sendToServer(new jp.revati.skyabyss.weapon.WeaponStrikes.Heavy(target));
        p.swing(net.minecraft.world.InteractionHand.MAIN_HAND);
    }

    // 攻撃のキー (連撃の武器): 放したとき、短ければ連撃の一撃 (振りの途中なら一つだけ預かる)、長ければ強攻撃
    static void attackKeys(Minecraft mc, LocalPlayer p) {
        if (!comboWeapon(p) || mc.screen != null || !p.isAlive() || jp.revati.skyabyss.party.client.DownedClient.selfDowned()) {
            pressAt = -1;
            buffered = false;
            return;
        }
        long now = mc.level.getGameTime();
        if (pressAt >= 0 && !mc.options.keyAttack.isDown()) {
            long held = now - holdFrom(p);
            pressAt = -1;
            if (guardingNow(p)) {
                return;
            }
            if (held >= jp.revati.skyabyss.weapon.WeaponStrikes.heavyTicks(gap(p))) {
                buffered = false;
                heavy(mc, p);
            } else if (now < freeAt(p)) {
                buffered = true;
            } else {
                fire(mc, p);
            }
        }
        if (buffered && pressAt < 0 && now >= freeAt(p)) {
            buffered = false;
            if (!guardingNow(p)) {
                fire(mc, p);
            }
        }
    }

    // 強攻撃を溜めている間は歩みが遅い
    @SubscribeEvent
    static void onInput(net.neoforged.neoforge.client.event.MovementInputUpdateEvent event) {
        Minecraft mc = Minecraft.getInstance();
        if (pressAt >= 0 && mc.level != null && mc.level.getGameTime() - pressAt >= 3) {
            event.getInput().forwardImpulse *= HEAVY_WALK;
            event.getInput().leftImpulse *= HEAVY_WALK;
        }
    }

    @SubscribeEvent
    static void onTick(ClientTickEvent.Post event) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = mc.player;
        if (p == null || mc.level == null) {
            forget();
            return;
        }
        while (DODGE_KEY.consumeClick()) {
            tryDodge(mc, p);
        }
        attackKeys(mc, p);
        if (pushLeft > 0) {
            pushLeft--;
            Vec3 v = p.getDeltaMovement();
            p.setDeltaMovement(pushDir.x * Dodge.SPEED, Math.min(v.y, 0.0), pushDir.z * Dodge.SPEED);
        }
        boolean want = mc.screen == null && mc.options.keyUse.isDown() && pushLeft == 0 && Guard.canGuardWith(p.getMainHandItem()) && p.isAlive();
        long now = mc.level.getGameTime();
        if (want != guarding) {
            guarding = want;
            guardSentAt = now;
            guardPressAt = now;
            PacketDistributor.sendToServer(new Guard.Hold(want, true));
            // 姿はすぐ出す。構え直しの待ちの中ならサーバーは受けないので、返事 (GuardPose.receive) を待つ
            if (!want) {
                releasedAt = now;
                GuardPose.local(p, false);
            } else if (now - releasedAt >= Guard.REGUARD) {
                GuardPose.local(p, true);
            }
        } else if (guarding && !GuardPose.serverOn(p) && now - guardSentAt >= RESEND) {
            // 構え直しの待ち・構えの崩れで受けられなかった: 押している間は送り直す。返事のないまま長く経ったら、先に出した姿も下ろす
            if (now - guardPressAt >= UNCONFIRMED) {
                GuardPose.local(p, false);
            }
            guardSentAt = now;
            PacketDistributor.sendToServer(new Guard.Hold(true, false));
        }
    }

    static void tryDodge(Minecraft mc, LocalPlayer p) {
        if (mc.screen != null || pushLeft > 0 || !Dodge.allowedHere(p)) {
            return;
        }
        long now = mc.level.getGameTime();
        int slot = -1;
        long latest = now;
        for (int i = 0; i < READY.length; i++) {
            if (slot < 0 && READY[i] <= now) {
                slot = i;
            }
            latest = Math.max(latest, READY[i]);
        }
        if (slot < 0) {
            return;
        }
        READY[slot] = latest + Dodge.RECHARGE;
        float f = p.input.forwardImpulse;
        float l = p.input.leftImpulse;
        if (Math.abs(f) < 0.1f && Math.abs(l) < 0.1f) {
            f = -1f;
        }
        double yaw = Math.toRadians(p.getYRot());
        double sin = Math.sin(yaw);
        double cos = Math.cos(yaw);
        Vec3 dir = new Vec3(l * cos - f * sin, 0, f * cos + l * sin);
        pushDir = dir.lengthSqr() < 1.0E-4 ? Vec3.ZERO : dir.normalize();
        pushLeft = Dodge.PUSH_TICKS;
        if (guarding) {
            guarding = false;
            releasedAt = now;
            GuardPose.local(p, false);
            PacketDistributor.sendToServer(new Guard.Hold(false, true));
        }
        PacketDistributor.sendToServer(new Dodge.Request());
    }

    // 照準のブロックを壊せる (サバイバル・クリエイティブ)。冒険では壊せない
    static boolean canBreak(Minecraft mc) {
        return mc.hitResult instanceof net.minecraft.world.phys.BlockHitResult bh && bh.getType() == net.minecraft.world.phys.HitResult.Type.BLOCK
                && mc.gameMode != null && mc.gameMode.getPlayerMode() != net.minecraft.world.level.GameType.ADVENTURE
                && mc.gameMode.getPlayerMode() != net.minecraft.world.level.GameType.SPECTATOR;
    }

    // 構えの間は攻撃のクリックを捨てる (サーバーでも止める)。使うキーは構えに使うので、構えられる武器ではバニラの使う動きをさせない
    @SubscribeEvent(priority = EventPriority.HIGH)
    static void onInteract(InputEvent.InteractionKeyMappingTriggered event) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null) {
            return;
        }
        if (event.isAttack() && guardingNow(mc.player)) {
            event.setCanceled(true);
            event.setSwingHand(false);
        } else if (event.isAttack() && comboWeapon(mc.player) && mc.level != null && !canBreak(mc)) {
            // 連撃の武器: 押した瞬間には振らない (放したときに連撃か強攻撃。attackKeys)。壊せるブロックへのクリックはそのまま (掘る)。
            // 冒険ではブロックを狙っても振る (地面へ外しても預かり・強攻撃が効く)。仕掛けを叩く合図はここで送る (client/rules/AdventureClickClient の代わり)
            event.setCanceled(true);
            event.setSwingHand(false);
            // 押し続けている間はバニラが毎 tick ここへ来る (continueAttack)。合図は押した最初の一度だけ
            if (pressAt < 0 && mc.hitResult instanceof net.minecraft.world.phys.BlockHitResult bh && bh.getType() == net.minecraft.world.phys.HitResult.Type.BLOCK) {
                PacketDistributor.sendToServer(new jp.revati.skyabyss.rpg.rules.RpgRules.AdventureClick(bh.getBlockPos(), bh.getDirection()));
            }
            if (pressAt < 0) {
                pressAt = mc.level.getGameTime();
            }
        } else if (event.isUseItem() && Guard.canGuardWith(mc.player.getMainHandItem()) && (mc.hitResult == null
                || mc.hitResult.getType() == net.minecraft.world.phys.HitResult.Type.MISS)) {
            event.setCanceled(true);
            event.setSwingHand(false);
        }
    }
}
