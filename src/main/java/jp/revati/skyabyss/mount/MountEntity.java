package jp.revati.skyabyss.mount;

import java.util.UUID;

import org.jetbrains.annotations.Nullable;

import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.EntityDimensions;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.animal.horse.AbstractHorse;
import net.minecraft.world.entity.player.Player;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;
import software.bernie.geckolib.animatable.GeoEntity;
import software.bernie.geckolib.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.animation.AnimatableManager;
import software.bernie.geckolib.animation.AnimationController;
import software.bernie.geckolib.animation.RawAnimation;
import software.bernie.geckolib.util.GeckoLibUtil;

// 乗り笛で来る乗り物 (docs/design/38)。馬の操縦 (鞍つき・自分で歩かせる・跳びの溜め) をそのまま使い、
// 飼いならし・繁殖・持ち物は持たない。持ち主の人だけが乗れる。世界に保存しない (笛で帰す・持ち主が去る・遠く離れる・倒れると消える)。
// 見た目 (MountLook) と性能 (MountStats の段) は持ち主の MountData から MountService が与える。落下で傷つかない
public class MountEntity extends AbstractHorse implements GeoEntity {
    private static final EntityDataAccessor<Integer> LOOK = SynchedEntityData.defineId(MountEntity.class, EntityDataSerializers.INT);
    // 絆の段 (MountData.bond)。3 で鞍に飾りの房 (client/mount の描き手)
    private static final EntityDataAccessor<Integer> BOND = SynchedEntityData.defineId(MountEntity.class, EntityDataSerializers.INT);
    // 乗れる人数 (持ち主を入れて。MountStats.seats(人数の段) と見た目の最大の小さいほう。はじめ 1)
    private static final EntityDataAccessor<Integer> SEATS = SynchedEntityData.defineId(MountEntity.class, EntityDataSerializers.INT);
    private static final RawAnimation IDLE = RawAnimation.begin().thenLoop("animation.mount.idle");
    private static final RawAnimation WALK = RawAnimation.begin().thenLoop("animation.mount.walk");
    private static final RawAnimation RUN = RawAnimation.begin().thenLoop("animation.mount.run");
    private static final RawAnimation JUMP = RawAnimation.begin().thenPlayAndHold("animation.mount.jump");
    // 特性の姿: 雷の雛の滑空・岩の子鯨の泳ぎ (その見た目のアニメにだけある)
    private static final RawAnimation GLIDE = RawAnimation.begin().thenLoop("animation.mount.glide");
    private static final RawAnimation SWIM = RawAnimation.begin().thenLoop("animation.mount.swim");
    // 歩き・駆けの境 (ブロック/tick)。乗って前へ進むと 0.3〜0.55 になる
    private static final double WALK_FROM = 0.012;
    private static final double RUN_FROM = 0.2;
    // 飛ぶ乗り物 (38 の 6 章): 速さの段の値 × FLY_SCALE ブロック/tick (段 8 の 0.44 で 1 秒に 21 ブロックほど。地上の 1.2 倍)、
    // 地面 (動きを止める面) から FLY_CEILING ブロックより上へは上がらない。羽ばたき (跳びのキー) は上へ FLAP + 跳びの段の分
    static final double FLY_SCALE = 2.4;
    static final int FLY_CEILING = 40;
    static final double FLAP = 0.32;
    // 相乗り (2026-11-03 の案「相乗りの道」。38 の 7 章): 持ち主の後ろに同じパーティの人を、乗れる人数 (seats) まで。
    // 後ろの席は胴の幅 × TANDEM_BACK だけ後ろ。三人以上乗れるときは、二つめ・三つめの席を左右に並べ、四つめはその後ろ
    static final double TANDEM_BACK = 0.42;
    // 幌の荷車の席 (ブロック。x = 横、y = 座る高さ、z = 前が正)。前の御者台が持ち主、後ろの三列の腰掛けに五人
    // (tools/gen/mobs/mounts_lp/carriage.py の BENCHES: 御者台 z -0.5・上面 22.35、後ろ z 13 / 23 / 33・上面 19.85。1/16 ブロック、前 = -z)
    // 12/03 箱の荷車（tools/models/mob/mount_carriage_final.py）に合わせた: 御者台の上面 32・後ろの腰掛けの上面 21（画素）、z は geo の -z/16
    static final double[][] CARRIAGE_SEATS = {
            {0, 1.938, -0.59},
            {0.34, 1.25, -1.24}, {-0.34, 1.25, -1.24},
            {0.34, 1.25, -1.75}, {-0.34, 1.25, -1.75},
            {0, 1.25, -2.22}};

    private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);
    @Nullable
    private UUID owner;
    // 描画側だけで数える: 歩いた距離 (ブロック。脚の運びを地面の速さに合わせる molang の variable.mount_dist)・滑らかにした速さ・宙にいる tick 数
    private double travel;
    private double travelO;
    private double gaitSpeed;
    private int airTicks;
    // 特性 (MountTraits) の途中の状態。climbing・letGo は操る側、climbPose は両側 (壁に付いたときの体の傾き 0..1)
    boolean climbing;
    int letGo;
    private float climbPose;
    private float climbPoseO;
    @Nullable
    ServerPlayer nightEyes;
    @Nullable
    Vec3 shoveFrom;
    int glideTicks;
    final java.util.Map<Integer, Integer> shoved = new java.util.HashMap<>();

    public MountEntity(EntityType<? extends MountEntity> type, Level level) {
        super(type, level);
        setFlag(2, true); // 飼いならし済み
        setFlag(4, true); // 鞍つき
    }

    public static AttributeSupplier.Builder attributes() {
        return AbstractHorse.createBaseHorseAttributes()
                .add(Attributes.MAX_HEALTH, 20)
                .add(Attributes.MOVEMENT_SPEED, MountStats.speed(0))
                .add(Attributes.JUMP_STRENGTH, MountStats.jump(0))
                .add(Attributes.SAFE_FALL_DISTANCE, 1024)
                .add(Attributes.FALL_DAMAGE_MULTIPLIER, 0);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(LOOK, 0);
        builder.define(BOND, 0);
        builder.define(SEATS, 1);
    }

    @Override
    public void onSyncedDataUpdated(EntityDataAccessor<?> key) {
        super.onSyncedDataUpdated(key);
        if (LOOK.equals(key)) {
            refreshDimensions();
        }
    }

    public MountLook look() {
        return MountLook.byOrdinal(entityData.get(LOOK));
    }

    public void setLook(MountLook look) {
        entityData.set(LOOK, look.ordinal());
    }

    public int bond() {
        return entityData.get(BOND);
    }

    public void setBond(int b) {
        entityData.set(BOND, b);
    }

    public int seats() {
        return Math.max(1, entityData.get(SEATS));
    }

    public void setSeats(int n) {
        entityData.set(SEATS, Math.max(1, Math.min(look().maxSeats, n)));
    }

    @Nullable
    public UUID owner() {
        return owner;
    }

    public void setOwner(ServerPlayer player) {
        this.owner = player.getUUID();
    }

    // 持ち主の持ち物の見た目と段を当てる。healFull = 体力を満たす (呼んだとき)
    public void apply(MountData data, boolean healFull) {
        setLook(data.chosen());
        setBond(data.bond());
        setSeats(MountStats.seats(data.tier(MountStats.SEATS), data.chosen()));
        double oldMax = getMaxHealth();
        getAttribute(Attributes.MOVEMENT_SPEED).setBaseValue(MountStats.speed(data.tier(MountStats.SPEED)));
        getAttribute(Attributes.JUMP_STRENGTH).setBaseValue(MountStats.jump(data.tier(MountStats.JUMP)));
        getAttribute(Attributes.MAX_HEALTH).setBaseValue(MountStats.FIXED_HEALTH);
        MountTraits.apply(this);
        if (healFull) {
            setHealth(getMaxHealth());
        } else if (getMaxHealth() > oldMax) {
            setHealth((float) Math.min(getMaxHealth(), getHealth() + (getMaxHealth() - oldMax)));
        }
    }

    @Override
    public EntityDimensions getDefaultDimensions(Pose pose) {
        MountLook l = look();
        return EntityDimensions.scalable(l.width, l.height);
    }

    @Override
    protected Vec3 getPassengerAttachmentPoint(Entity passenger, EntityDimensions dimensions, float scale) {
        Vec3 seat = new Vec3(0, look().seat * scale, 0);
        int i = getPassengers().indexOf(passenger);
        if (look() == MountLook.CARRIAGE) {
            double[] c = CARRIAGE_SEATS[Math.max(0, Math.min(CARRIAGE_SEATS.length - 1, i))];
            return new Vec3(c[0] * scale, c[1] * scale, c[2] * scale).yRot(-yBodyRot * Mth.DEG_TO_RAD);
        }
        if (climbPose > 0) {
            // 壁に付いた大守宮: 席も体の傾きに合わせる
            Vec3 on = climbSeat(new Vec3(0, seat.y, i <= 0 ? 0 : -look().width * TANDEM_BACK * scale), climbPose);
            return on.yRot(-yBodyRot * Mth.DEG_TO_RAD);
        }
        if (i <= 0) {
            return seat;
        }
        double back = look().width * TANDEM_BACK * scale;
        Vec3 off;
        if (seats() <= 2) {
            off = new Vec3(0, 0.04, -back);
        } else if (i <= 2) {
            off = new Vec3(i == 1 ? 0.32 * scale : -0.32 * scale, 0.04, -back);
        } else {
            off = new Vec3(0, 0.06, -back * 2);
        }
        return seat.add(off.yRot(-yBodyRot * Mth.DEG_TO_RAD));
    }

    // 壁に付いたときの傾き (度) と、回す中心の高さ (= 体の半分の幅。足の面が壁に付く)
    public static final float CLIMB_TILT = 72f;

    public float climbPose(float partialTick) {
        return Mth.lerp(partialTick, climbPoseO, climbPose);
    }

    private Vec3 climbSeat(Vec3 at, float k) {
        double a = k * CLIMB_TILT * Mth.DEG_TO_RAD;
        double c = getBbWidth() / 2;
        double up = at.y - c;
        return new Vec3(0, c + up * Math.cos(a) + at.z * Math.sin(a), at.z * Math.cos(a) - up * Math.sin(a));
    }

    // 席は乗れる人数まで (持ち主と、後ろに seats - 1 人)
    @Override
    protected boolean canAddPassenger(Entity passenger) {
        return getPassengers().size() < seats();
    }

    // 操るのは前の席の持ち主だけ (持ち主はサーバーだけが知っている。手元では前の席の人)
    @Nullable
    @Override
    public LivingEntity getControllingPassenger() {
        LivingEntity driver = super.getControllingPassenger();
        if (driver != null && !level().isClientSide && owner != null && !owner.equals(driver.getUUID())) {
            return null;
        }
        return driver;
    }

    // 後ろに乗れるか: 持ち主が前に乗っていて、席が空いていて、同じパーティの人
    boolean canRideBehind(ServerPlayer rider) {
        return getPassengers().size() >= 1 && getPassengers().size() < seats() && getFirstPassenger() instanceof ServerPlayer driver && owner != null && owner.equals(driver.getUUID())
                && driver != rider && jp.revati.skyabyss.party.Parties.sameParty(driver, rider);
    }

    // 前の席に持ち主がいなければ、後ろの人も降ろす (持ち主が降りた・抜けた)
    void tidyRiders() {
        if (isVehicle() && owner != null && !(getFirstPassenger() instanceof Player first && owner.equals(first.getUUID()))) {
            ejectPassengers();
        }
    }

    @Override
    public void tick() {
        super.tick();
        if (!level().isClientSide) {
            tidyRiders();
            unstickStep();
            MountTraits.serverTick(this);
        }
        MountTraits.floatUp(this);
        boolean wall = MountTraits.onWall(this);
        climbPoseO = climbPose;
        climbPose = Mth.clamp(climbPose + (wall ? 0.2f : -0.25f), 0f, 1f);
        if (level().isClientSide) {
            double dx = getX() - xo;
            double dz = getZ() - zo;
            double dy = wall || MountTraits.swimming(this) ? getY() - yo : 0; // 壁登りと泳ぎは上下も脚の運びに入れる
            double v = Math.min(1.5, Math.sqrt(dx * dx + dy * dy + dz * dz));
            travelO = travel;
            travel += v;
            gaitSpeed = gaitSpeed * 0.6 + v * 0.4;
            airTicks = onGround() || isInWater() || isInLava() || wall ? 0 : airTicks + 1;
        }
        // 飛ぶ乗り物は、人が乗っているあいだ落ちない (降りると地面へ下りる。落下では傷つかない)
        boolean fly = flying();
        if (isNoGravity() != fly) {
            setNoGravity(fly);
        }
    }

    // ---------------------------------------------------------------- つっかえ直し (2026-11-08 の声「ペットたまに引っかかって動かなくなる」)
    // 乗って前へ押しているのに、壁や木に当たって STUCK_TICKS ほとんど進まないとき・体が地面や壁に埋まっているときは、
    // 進む向き (なければ上) の、体が収まる所 (前へ 1〜2・上へ 0〜2) へ少しずらす
    static final int STUCK_TICKS = 30;
    private int stuckTicks;
    private Vec3 stuckFrom;

    private void unstickStep() {
        boolean wedged = !level().noCollision(this, getBoundingBox().deflate(0.05));
        boolean pushing = getControllingPassenger() instanceof Player p && Math.abs(p.zza) > 0.01f && horizontalCollision;
        if (!wedged && !pushing) {
            stuckTicks = 0;
            stuckFrom = null;
            return;
        }
        if (stuckFrom == null || position().distanceToSqr(stuckFrom) > 0.36) {
            stuckFrom = position();
            stuckTicks = 0;
            return;
        }
        if (++stuckTicks < (wedged ? 4 : STUCK_TICKS)) {
            return;
        }
        stuckTicks = 0;
        float yaw = (getControllingPassenger() instanceof Player p ? p.getYRot() : getYRot()) * Mth.DEG_TO_RAD;
        Vec3 fwd = new Vec3(-Mth.sin(yaw), 0, Mth.cos(yaw));
        for (double up : new double[] {0, 1, 2}) {
            for (double ahead : new double[] {1.0, 2.0, 0.0}) {
                if (up == 0 && ahead == 0) {
                    continue;
                }
                Vec3 to = position().add(fwd.scale(ahead)).add(0, up, 0);
                if (level().noCollision(this, getBoundingBox().move(to.subtract(position())).deflate(0.05))) {
                    moveTo(to.x, to.y, to.z, getYRot(), getXRot());
                    setDeltaMovement(Vec3.ZERO);
                    stuckFrom = null;
                    return;
                }
            }
        }
    }

    // 飛んでいるか (飛ぶ見た目で、持ち主が乗っている)
    public boolean flying() {
        return look().flies() && getControllingPassenger() instanceof Player;
    }

    // 飛ぶ乗り物: 見ている向きへ飛ぶ (上を向けば上がる・下を向けば下がる)。前へ押さなければ宙に止まる。少しずつ速さを合わせる (惰性)
    @Override
    public void travel(Vec3 input) {
        if (!flying() || !(getControllingPassenger() instanceof Player p)) {
            if (!(getControllingPassenger() instanceof Player rider && MountTraits.travel(this, rider, input))) {
                super.travel(input);
            }
            return;
        }
        double speed = getAttributeValue(Attributes.MOVEMENT_SPEED) * FLY_SCALE;
        Vec3 look = Vec3.directionFromRotation(p.getXRot(), p.getYRot());
        float yaw = p.getYRot() * Mth.DEG_TO_RAD;
        Vec3 left = new Vec3(Mth.cos(yaw), 0, Mth.sin(yaw));
        Vec3 want = look.scale(input.z).add(left.scale(input.x));
        if (want.lengthSqr() > 1) {
            want = want.normalize();
        }
        Vec3 v = getDeltaMovement().scale(0.88).add(want.scale(speed * 0.12));
        // 高さの上限: 地面から FLY_CEILING より上へは上がらない (越えたら少しずつ下げる)
        int ground = level().getHeight(Heightmap.Types.MOTION_BLOCKING, getBlockX(), getBlockZ());
        double over = getY() - (ground + FLY_CEILING);
        if (over > 0 && v.y > 0) {
            v = new Vec3(v.x, 0, v.z);
        }
        if (over > 1) {
            v = new Vec3(v.x, -0.08, v.z);
        }
        setDeltaMovement(v);
        move(MoverType.SELF, v);
    }

    // 跳びのキー: 飛ぶ乗り物は宙でも羽ばたいて上がる (溜めの強さと跳びの段で大きく)
    @Override
    public void onPlayerJump(int power) {
        if (!look().flies() || !isVehicle()) {
            if (!MountTraits.jump(this, power)) {
                super.onPlayerJump(power);
            }
            return;
        }
        double k = Mth.clamp(power, 0, 100) / 100.0;
        int ground = level().getHeight(Heightmap.Types.MOTION_BLOCKING, getBlockX(), getBlockZ());
        if (getY() < ground + FLY_CEILING) {
            Vec3 v = getDeltaMovement();
            setDeltaMovement(v.x, Math.max(v.y, 0) + FLAP * (0.5 + 0.5 * k) * (0.6 + getAttributeValue(Attributes.JUMP_STRENGTH)), v.z);
        }
    }

    // ---------------------------------------------------------------- 特性 (MountTraits)

    @Override
    public boolean canStandOnFluid(net.minecraft.world.level.material.FluidState fluid) {
        return MountTraits.standsOn(look(), fluid) || super.canStandOnFluid(fluid);
    }

    @Override
    public boolean isPushedByFluid(net.neoforged.neoforge.fluids.FluidType type) {
        return look() != MountLook.SHELL_TORTOISE && look() != MountLook.EMBER_FOX && super.isPushedByFluid(type);
    }

    @Override
    protected void removePassenger(Entity passenger) {
        super.removePassenger(passenger);
        climbing = false;
        if (passenger == nightEyes) {
            MountTraits.endNight(this);
        }
    }

    @Override
    public void remove(RemovalReason reason) {
        MountTraits.endNight(this);
        super.remove(reason);
    }

    // 描画用: 歩いた距離 (部分 tick で補間)
    public double travel(float partialTick) {
        return travelO + (travel - travelO) * partialTick;
    }

    // ---------------------------------------------------------------- ふるまい

    @Override
    protected void registerGoals() {
        goalSelector.addGoal(0, new FloatGoal(this));
        goalSelector.addGoal(1, new LookAtPlayerGoal(this, Player.class, 6f));
    }

    @Override
    public InteractionResult mobInteract(Player player, InteractionHand hand) {
        if (player.isSecondaryUseActive() || player.getVehicle() == this) {
            return InteractionResult.PASS;
        }
        if (isVehicle()) {
            // 相乗り: 持ち主が乗っていれば、同じパーティの人が後ろに乗る
            if (level().isClientSide) {
                return getPassengers().size() < seats() ? InteractionResult.SUCCESS : InteractionResult.PASS;
            }
            if (player instanceof ServerPlayer sp && canRideBehind(sp)) {
                sp.startRiding(this);
                if (getFirstPassenger() instanceof ServerPlayer driver) {
                    jp.revati.skyabyss.notice.Notice.hint(driver, "message.skyabyss.mount.tandem_on", sp.getDisplayName());
                }
                return InteractionResult.CONSUME;
            }
            if (player instanceof ServerPlayer sp) {
                // 席が足りない (人数の段がまだ・見た目の最大) か、同じパーティでない
                jp.revati.skyabyss.notice.Notice.hint(sp, getPassengers().size() >= seats() ? "message.skyabyss.mount.tandem_full" : "message.skyabyss.mount.tandem_party");
            }
            return InteractionResult.PASS;
        }
        if (player.getUUID().equals(owner)) {
            if (!level().isClientSide) {
                doPlayerRide(player);
            }
            return InteractionResult.sidedSuccess(level().isClientSide);
        }
        return InteractionResult.PASS;
    }

    @Override
    public void openCustomInventoryScreen(Player player) {
    }

    @Override
    public boolean isSaddled() {
        return true;
    }

    @Override
    public boolean canParent() {
        return false;
    }

    @Override
    public boolean isFood(net.minecraft.world.item.ItemStack stack) {
        return false;
    }

    @Override
    public boolean causeFallDamage(float distance, float multiplier, DamageSource source) {
        return false;
    }

    @Override
    public boolean isInvulnerableTo(DamageSource source) {
        return source.is(DamageTypes.FALL) || source.is(DamageTypes.IN_WALL) || source.is(DamageTypes.CRAMMING) || super.isInvulnerableTo(source);
    }

    // 他の人は傷つけられない (持ち主は笛で帰せる)。敵・火・溶岩からは傷つく
    @Override
    public boolean hurt(DamageSource source, float amount) {
        if (source.getEntity() instanceof Player) {
            return false;
        }
        return super.hurt(source, amount);
    }

    @Override
    public boolean shouldBeSaved() {
        return false;
    }

    @Override
    public boolean removeWhenFarAway(double distance) {
        return false;
    }

    @Override
    public boolean canBeLeashed() {
        return false;
    }

    @Nullable
    @Override
    protected SoundEvent getAmbientSound() {
        return isVehicle() ? null : look().sound("ambient"); // 乗っているあいだは鳴かない
    }

    @Override
    public int getAmbientSoundInterval() {
        return 700;
    }

    // 跳び (サーバーが鳴らす): 飛ぶ乗り物は羽ばたき、ほかは踏み切る足音
    @Override
    protected void playJumpSound() {
        if (look().flies()) {
            playSound(jp.revati.skyabyss.registry.SeSounds.PHANTOM_FLAP.get(), 0.5f, 1.2f);
        } else {
            playSound(look().sound("step"), 0.4f, 0.85f);
        }
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return look().sound("hurt");
    }

    @Override
    protected SoundEvent getDeathSound() {
        return look().sound("hurt");
    }

    @Override
    protected void playStepSound(net.minecraft.core.BlockPos pos, net.minecraft.world.level.block.state.BlockState state) {
        playSound(look().sound("step"), 0.15f, 0.95f + random.nextFloat() * 0.1f);
    }

    // ---------------------------------------------------------------- GeckoLib

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        // 宙 (跳び・落ち) → 跳び、速い → 駆け、動いている → 歩き、止まる → 待機。脚の運びは歩いた距離で進む (アニメの式の variable.mount_dist)
        controllers.add(new AnimationController<>(this, "move", 4, state -> {
            // 飛ぶ乗り物は宙にいるのがふつうなので、跳びの姿にはしない (待機・歩き・駆け = ゆっくり・ふつう・強い羽ばたき)
            if (MountTraits.swimming(this)) {
                return state.setAndContinue(SWIM);
            }
            if (airTicks > 4 && look() == MountLook.STORM_CHICK && isVehicle() && getY() - yo < -0.02) {
                return state.setAndContinue(GLIDE);
            }
            if (airTicks > 2 && !look().flies()) {
                return state.setAndContinue(JUMP);
            }
            if (gaitSpeed > RUN_FROM) {
                return state.setAndContinue(RUN);
            }
            return state.setAndContinue(gaitSpeed > WALK_FROM ? WALK : IDLE);
        }));
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return cache;
    }

    // 自己テスト用: FakePlayer は startRiding できないので、席に直接座らせる
    void seatForTest(Entity rider) {
        addPassenger(rider);
    }
}
