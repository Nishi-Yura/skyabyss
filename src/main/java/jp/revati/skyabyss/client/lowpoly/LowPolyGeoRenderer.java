package jp.revati.skyabyss.client.lowpoly;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import java.util.HashMap;
import java.util.Map;
import javax.annotation.Nullable;
import jp.revati.skyabyss.SkyAbyss;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.Entity;
import org.joml.Matrix4f;
import software.bernie.geckolib.animatable.GeoAnimatable;
import software.bernie.geckolib.cache.object.BakedGeoModel;
import software.bernie.geckolib.cache.object.GeoBone;
import software.bernie.geckolib.model.DefaultedEntityGeoModel;
import software.bernie.geckolib.model.GeoModel;
import software.bernie.geckolib.renderer.GeoEntityRenderer;
import software.bernie.geckolib.renderer.GeoRenderer;
import software.bernie.geckolib.renderer.layer.AutoGlowingGeoLayer;

// GeckoLib の骨とアニメーションをそのまま使い、各骨の cube の代わりに低ポリメッシュを流す GeoEntityRenderer。
// geo は cube の無い骨だけの版 (geo/entity/<name>_lowpoly.geo.json、tools/install/install_lowpoly.py が書く)。
// 骨のポーズは GeckoLib がかけ終えた poseStack をそのまま使うので、向き・アニメ・被弾の赤・死に方・明るさは cube のモデルと同じ。
// LowPoly.enabled が false のときは元の geo / テクスチャに戻り、普通の GeckoLib の描画になる。
public class LowPolyGeoRenderer<T extends Entity & GeoAnimatable> extends GeoEntityRenderer<T> {
    private static final ResourceLocation DEBUG_TEXTURE = ResourceLocation.fromNamespaceAndPath(SkyAbyss.MODID, "textures/lowpoly/debug.png");
    private final java.util.function.Function<T, String> meshName;
    private MultiBufferSource currentSource;

    public LowPolyGeoRenderer(EntityRendererProvider.Context ctx, String name, float scale) {
        this(ctx, new Model<T>(name), e -> name, scale);
    }

    // 自前の GeoModel (段階ごとに geo が変わる心臓など)。model は LowPoly.enabled のとき lowPolyGeo / lowPolyAtlas を返す。
    // meshName は今のモブのメッシュ (lowpoly/<meshName>.json) の名前
    public LowPolyGeoRenderer(EntityRendererProvider.Context ctx, GeoModel<T> model, java.util.function.Function<T, String> meshName, float scale) {
        super(ctx, model);
        this.meshName = meshName;
        withScale(scale);
        // 光る所があるときだけ (発光マスクの画像があるときだけ) 光らせる。LowPoly.enabled の切り替えにも付いていく
        addRenderLayer(new GlowLayer<>(this, this::autoGlow));
        // 体から分けた武器 (lowpoly/<メッシュ名>__<受け口の骨>.json) を受け口に描く
        addRenderLayer(new OwnWeaponLayer<>(this, meshName));
    }

    // false のときは発光層 (AutoGlowingGeoLayer) を描かない。潮殻の心臓のように、元のキューブ版が自前の発光層を持つモブが上書きする
    // 倒れるアニメを持つ番兵の仲間は、バニラの横倒し (90 度) を重ねない (アニメの倒れ方だけにする)
    @Override
    protected float getDeathMaxRotation(T animatable) {
        if (animatable instanceof jp.revati.skyabyss.entity.GuardMob g && g.hasAction("death")) {
            return 0f;
        }
        return super.getDeathMaxRotation(animatable);
    }

    protected boolean autoGlow() {
        return true;
    }

    // 描く大きさ (withScale の高さの倍率)。ボスの顔のアップ (client/titan/BossCloseUp) が見た目の顔の高さを求めるのに使う
    public float visualScale() {
        return scaleHeight;
    }

    // 今の主の低ポリのメッシュ (無ければ null)
    @Nullable
    public LowPolyMesh meshOf(T entity) {
        return LowPolyMeshes.get(meshName.apply(entity));
    }

    private static final java.util.Map<LowPolyMesh, Float> TOPS = new java.util.WeakHashMap<>();

    // 模型のいちばん高い点 (ブロック単位、足もとから)
    static float meshTop(LowPolyMesh mesh) {
        return TOPS.computeIfAbsent(mesh, m -> {
            float top = 0f;
            for (LowPolyMesh.Bone b : m.bones.values()) {
                for (int i = 1; i < b.pos.length; i += 3) {
                    top = Math.max(top, b.pos[i]);
                }
            }
            return top;
        });
    }

    // 体の大きさの属性 (Attributes.SCALE。深みの王など) を、模型にもかける
    @Override
    public void render(T entity, float entityYaw, float partialTick, PoseStack poseStack, MultiBufferSource bufferSource, int packedLight) {
        float s = entity instanceof net.minecraft.world.entity.LivingEntity le ? le.getScale() : 1f;
        // 地の中から這い出る間 (combat/BossEmerge): 床の下へ沈め、主ごとに回す・前のめりにする
        // 呼ぶ側が先に縮めていることがある (層の主・王の作りの大きさを戻す BossRender.undoAuthorScale)。沈める深さは世界のブロックで、
        // 描く模型の高さ (当たりの箱より大きく描く主が多い) と当たりの箱の高い方
        float outer = poseStack.last().pose().getScale(new org.joml.Vector3f()).y;
        float[] em = null;
        if (jp.revati.skyabyss.client.titan.BossEmergeClient.active(entity)) {
            LowPolyMesh mesh = meshOf(entity);
            float h = Math.max(entity.getBbHeight(), mesh == null ? 0f : meshTop(mesh) * scaleHeight * s * outer);
            em = jp.revati.skyabyss.client.titan.BossEmergeClient.pose(entity, h);
        }
        if (em != null) {
            float yaw = entity instanceof net.minecraft.world.entity.LivingEntity l2 ? net.minecraft.util.Mth.rotLerp(partialTick, l2.yBodyRotO, l2.yBodyRot) : entity.getYRot();
            poseStack.pushPose();
            poseStack.translate(0, -em[0] / Math.max(1e-3f, outer), 0);
            poseStack.mulPose(com.mojang.math.Axis.YP.rotationDegrees(-yaw + em[1]));
            poseStack.mulPose(com.mojang.math.Axis.XP.rotationDegrees(-em[2]));
            poseStack.mulPose(com.mojang.math.Axis.YP.rotationDegrees(yaw));
            poseStack.scale(s * em[3], s * em[4], s * em[3]);
            super.render(entity, entityYaw, partialTick, poseStack, bufferSource, packedLight);
            poseStack.popPose();
            return;
        }
        if (s == 1f) {
            super.render(entity, entityYaw, partialTick, poseStack, bufferSource, packedLight);
            return;
        }
        poseStack.pushPose();
        poseStack.scale(s, s, s);
        super.render(entity, entityYaw, partialTick, poseStack, bufferSource, packedLight);
        poseStack.popPose();
    }

    @Override
    public void preRender(PoseStack poseStack, T animatable, BakedGeoModel model, @Nullable MultiBufferSource bufferSource, @Nullable VertexConsumer buffer,
                          boolean isReRender, float partialTick, int packedLight, int packedOverlay, int colour) {
        if (bufferSource != null) {
            currentSource = bufferSource;
        }
        super.preRender(poseStack, animatable, model, bufferSource, buffer, isReRender, partialTick, packedLight, packedOverlay, colour);
    }

    @Override
    public void renderCubesOfBone(PoseStack poseStack, GeoBone bone, VertexConsumer buffer, int packedLight, int packedOverlay, int colour) {
        LowPolyMesh mesh = LowPoly.enabled && animatable != null ? LowPolyMeshes.get(meshName.apply(animatable)) : null;
        LowPolyMesh.Bone meshBone = mesh == null ? null : mesh.bones.get(bone.getName());
        if (meshBone == null) {
            super.renderCubesOfBone(poseStack, bone, buffer, packedLight, packedOverlay, colour);
            return;
        }
        if (bone.isHidden()) {
            return;
        }
        if (LowPoly.debug && currentSource != null) {
            // メッシュを本来のテクスチャで先に描き、そのあと GeckoLib の箱 (半透明の赤) を重ねる
            LowPoly.drawBone(poseStack, currentSource.getBuffer(RenderType.entityCutoutNoCull(mesh.texture)), meshBone, packedLight, packedOverlay, colour);
            // バッファを切り替えると渡された buffer は閉じるので、箱の側は取り直す
            super.renderCubesOfBone(poseStack, bone, currentSource.getBuffer(RenderType.entityTranslucent(DEBUG_TEXTURE)), packedLight, packedOverlay, colour);
            return;
        }
        // 巨神の焼き込みの陰 (下ほど暗い) は、光る層の重ね描きでは掛けない
        boolean[] only = GLOW_SKIP && glowPass && glowMask != null && !LowPoly.debug ? LowPolyGlow.quads(meshBone, glowMask) : null;
        LowPoly.drawBone(poseStack, buffer, meshBone, packedLight, packedOverlay, colour, 0f, !glowPass, only);
    }

    // 重ね描き中の発光マスクの画像 (その骨の quad のうち光る画素に掛かる所だけを流す。LowPolyGlow)
    private ResourceLocation glowMask;
    // 開発用: 環境変数 SKYABYSS_NOGLOWSKIP=1 で quad の飛ばしを切る (出る絵が同じかを比べる用)
    private static final boolean GLOW_SKIP = !"1".equals(System.getenv("SKYABYSS_NOGLOWSKIP"));

    // 心臓のボスの光る層の強さ (2026-12-09 の声「心臓のボスのめっちゃ光エフェクトやめて、目が痛い」。作り直した心臓は光る面が旧の 3〜4 倍あるため)
    // 12/09 夜: 0.4 でも強いので 0 (光る層を描かない)。戻すときはこの値だけ上げる
    public static final float HEART_GLOW = 0f;

    // 心臓の光る層の色 (足し合わせの光なので、色を暗くすると光が弱まる)
    public static int heartGlow(int argb) {
        int r = Math.round(((argb >> 16) & 0xFF) * HEART_GLOW);
        int g = Math.round(((argb >> 8) & 0xFF) * HEART_GLOW);
        int b = Math.round((argb & 0xFF) * HEART_GLOW);
        return (argb & 0xFF000000) | (r << 16) | (g << 8) | b;
    }

    // 光る層 (GlowLayer) の重ね描きの最中か
    private boolean glowPass;

    // 深淵の心臓は暗い紫に染める (docs/design/31 の B04。心臓四体はどれもこの描画を通る)
    @Override
    public software.bernie.geckolib.util.Color getRenderColor(T animatable, float partialTick, int packedLight) {
        software.bernie.geckolib.util.Color base = animatable instanceof jp.revati.skyabyss.entity.HeartBoss heart && heart.isAbyss()
                ? software.bernie.geckolib.util.Color.ofRGB(112, 88, 148) : super.getRenderColor(animatable, partialTick, packedLight);
        return heated(animatable, partialTick, base);
    }

    // 燃えている敵は体が熱で橙に脈打つ (バニラの炎の板の代わり。client/hud/FoeStatusClient)。ほかの色の掛け算に重ねる
    public static software.bernie.geckolib.util.Color heated(Entity e, float partialTick, software.bernie.geckolib.util.Color base) {
        if (!(e instanceof net.minecraft.world.entity.LivingEntity le) || !jp.revati.skyabyss.client.hud.FoeStatusClient.isFoe(e)) {
            return base;
        }
        int h = jp.revati.skyabyss.client.hud.FoeStatusClient.heat(le, partialTick);
        if (h == 0xFFFFFFFF) {
            return base;
        }
        int c = base.argbInt();
        int r = ((c >> 16) & 255) * ((h >> 16) & 255) / 255;
        int g = ((c >> 8) & 255) * ((h >> 8) & 255) / 255;
        int b = (c & 255) * (h & 255) / 255;
        return software.bernie.geckolib.util.Color.ofARGB((c >>> 24) & 255, r, g, b);
    }

    @Override
    public RenderType getRenderType(T animatable, ResourceLocation texture, @Nullable MultiBufferSource bufferSource, float partialTick) {
        if (LowPoly.enabled && LowPoly.debug && !animatable.isInvisible()) {
            return RenderType.entityTranslucent(DEBUG_TEXTURE);
        }
        return super.getRenderType(animatable, texture, bufferSource, partialTick);
    }

    // 段の姿の形 (geo/entity/<name><suffix>_lowpoly.geo.json。suffix は _s1・_s2)。読み込まれていればそれ、無ければ fallback。
    // 段を色違いだけにしないため (2026-12-02)。骨の名前は同じなのでアニメは共通。雲・月・深淵 B の描き手が使う
    private static final Map<String, ResourceLocation> STAGE_GEO = new java.util.concurrent.ConcurrentHashMap<>();

    public static ResourceLocation stageGeo(String name, String suffix, ResourceLocation fallback) {
        if (suffix.isEmpty() || !LowPoly.enabled || LowPoly.debug) {
            return fallback;
        }
        ResourceLocation rl = STAGE_GEO.computeIfAbsent(name + suffix,
                k -> ResourceLocation.fromNamespaceAndPath(SkyAbyss.MODID, "geo/entity/" + k + "_lowpoly.geo.json"));
        return software.bernie.geckolib.cache.GeckoLibCache.getBakedModels().containsKey(rl) ? rl : fallback;
    }

    // 低ポリのときは geo/entity/<name>_lowpoly(.debug).geo.json と textures/lowpoly/<name>.png、そうでなければ元の素材
    public static class Model<T extends GeoAnimatable> extends DefaultedEntityGeoModel<T> {
        private final ResourceLocation lowGeo;
        private final ResourceLocation debugGeo;
        private final ResourceLocation atlas;

        public Model(String name) {
            this(name, true);
        }

        public Model(String name, boolean turnsHead) {
            super(ResourceLocation.fromNamespaceAndPath(SkyAbyss.MODID, name), turnsHead);
            this.lowGeo = ResourceLocation.fromNamespaceAndPath(SkyAbyss.MODID, "geo/entity/" + name + "_lowpoly.geo.json");
            this.debugGeo = ResourceLocation.fromNamespaceAndPath(SkyAbyss.MODID, "geo/entity/" + name + "_lowpoly_debug.geo.json");
            this.atlas = ResourceLocation.fromNamespaceAndPath(SkyAbyss.MODID, "textures/lowpoly/" + name + ".png");
        }

        @Override
        public ResourceLocation getModelResource(T animatable) {
            return LowPoly.enabled ? (LowPoly.debug ? debugGeo : lowGeo) : LowPoly.cubeOr(super.getModelResource(animatable), lowGeo);
        }

        @Override
        public ResourceLocation getTextureResource(T animatable) {
            return LowPoly.enabled ? (LowPoly.debug ? DEBUG_TEXTURE : atlas) : LowPoly.cubeOr(super.getTextureResource(animatable), atlas);
        }
    }

    // 発光マスク (<テクスチャ>_glowmask.png) があるテクスチャのときだけ AutoGlowingGeoLayer の描画をする
    private static final class GlowLayer<T extends Entity & GeoAnimatable> extends AutoGlowingGeoLayer<T> {
        private static final Map<ResourceLocation, Boolean> HAS_MASK = new HashMap<>();
        private static final Map<ResourceLocation, ResourceLocation> MASK_OF = new HashMap<>();

        private final java.util.function.BooleanSupplier enabled;

        GlowLayer(GeoRenderer<T> renderer, java.util.function.BooleanSupplier enabled) {
            super(renderer);
            this.enabled = enabled;
        }

        // GeckoLib の AutoGlowingTexture は使わない (元の絵の光る画素を透明にするため)。光る画素だけの別の絵を、光る描き方で重ねる (LowPolyGlowTexture)
        @Override
        protected RenderType getRenderType(T animatable, @Nullable MultiBufferSource bufferSource) {
            ResourceLocation tex = getTextureResource(animatable);
            ResourceLocation maskLoc = MASK_OF.computeIfAbsent(tex, t -> t.withPath(p -> p.endsWith(".png") ? p.substring(0, p.length() - 4) + "_glowmask.png" : p));
            ResourceLocation glow = LowPolyGlowTexture.of(tex, maskLoc);
            return glow == null ? null : RenderType.entityTranslucentEmissive(glow);
        }

        @Override
        public void render(PoseStack poseStack, T animatable, BakedGeoModel bakedModel, @Nullable RenderType renderType, MultiBufferSource bufferSource,
                           @Nullable VertexConsumer buffer, float partialTick, int packedLight, int packedOverlay) {
            if (!enabled.getAsBoolean()) {
                return;
            }
            ResourceLocation tex = getTextureResource(animatable);
            ResourceLocation maskLoc = MASK_OF.computeIfAbsent(tex, t -> t.withPath(p -> p.endsWith(".png") ? p.substring(0, p.length() - 4) + "_glowmask.png" : p));
            boolean has = HAS_MASK.computeIfAbsent(tex, t -> Minecraft.getInstance().getResourceManager().getResource(maskLoc).isPresent());
            if (has) {
                LowPolyGeoRenderer<?> owner = getRenderer() instanceof LowPolyGeoRenderer<?> r ? r : null;
                if (owner != null) {
                    owner.glowPass = true;
                    owner.glowMask = maskLoc;
                }
                try {
                    // 眠る巨神 (DormantTitan) は、光が揺らぎながら消える
                    float factor = animatable instanceof jp.revati.skyabyss.titan.end.DormantTitan d ? d.glowFactor(partialTick) : 1f;
                    if (animatable instanceof jp.revati.skyabyss.entity.HeartBoss) {
                        factor *= HEART_GLOW;
                    }
                    if (factor > 0.003f) {
                        RenderType glow = getRenderType(animatable, bufferSource);
                        if (glow != null) {
                            int v = net.minecraft.util.Mth.clamp(Math.round(factor * 255f), 0, 255);
                            getRenderer().reRender(bakedModel, poseStack, bufferSource, animatable, glow, bufferSource.getBuffer(glow), partialTick,
                                    net.minecraft.client.renderer.LightTexture.FULL_BRIGHT, packedOverlay, 0xFF000000 | (v << 16) | (v << 8) | v);
                        }
                    }
                } finally {
                    if (owner != null) {
                        owner.glowPass = false;
                        owner.glowMask = null;
                    }
                }
            }
        }
    }
}
