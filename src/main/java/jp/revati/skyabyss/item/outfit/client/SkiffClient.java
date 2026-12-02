package jp.revati.skyabyss.item.outfit.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.datafixers.util.Pair;
import com.mojang.math.Axis;

import jp.revati.skyabyss.SkyAbyss;
import jp.revati.skyabyss.item.outfit.MaterialGear;
import net.minecraft.client.model.BoatModel;
import net.minecraft.client.model.ListModel;
import net.minecraft.client.model.geom.ModelLayers;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.BoatRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.vehicle.Boat;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Vector3f;
import org.joml.Vector4f;
import software.bernie.geckolib.cache.GeckoLibCache;
import software.bernie.geckolib.cache.object.BakedGeoModel;
import software.bernie.geckolib.cache.object.GeoBone;
import software.bernie.geckolib.cache.object.GeoCube;
import software.bernie.geckolib.cache.object.GeoQuad;
import software.bernie.geckolib.cache.object.GeoVertex;
import software.bernie.geckolib.util.RenderUtil;

// 小舟 (item/outfit/MaterialGear.SkiffEntity) の描画: 箱の模型 (12/02 の作り直し。geo/entity/skiff_lowpoly.geo.json と textures/lowpoly/skiff.png、
// 設計 tools/models/mob/skiff_final.py)。動かないので GeckoLib の描き手は使わず、焼いた geo の箱を舟の描き手の中で直に描く。
// 揺れ (傷を受けたとき) と向きはバニラの舟と同じ。geo が読めないときだけ、バニラの舟の形に小舟の絵を貼る
@EventBusSubscriber(modid = SkyAbyss.MODID, value = Dist.CLIENT)
public final class SkiffClient {
    static final ResourceLocation TEXTURE = ResourceLocation.fromNamespaceAndPath(SkyAbyss.MODID, "textures/entity/skiff.png");
    static final ResourceLocation GEO = ResourceLocation.fromNamespaceAndPath(SkyAbyss.MODID, "geo/entity/skiff_lowpoly.geo.json");
    static final ResourceLocation ATLAS = ResourceLocation.fromNamespaceAndPath(SkyAbyss.MODID, "textures/lowpoly/skiff.png");
    static final int WHITE = 0xFFFFFFFF;

    private SkiffClient() {
    }

    @SubscribeEvent
    static void onRenderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(MaterialGear.SKIFF_ENTITY.get(), SkiffRenderer::new);
    }

    static final class SkiffRenderer extends BoatRenderer {
        private final Pair<ResourceLocation, ListModel<Boat>> look;

        SkiffRenderer(EntityRendererProvider.Context context) {
            super(context, false);
            this.look = Pair.of(TEXTURE, new BoatModel(context.bakeLayer(ModelLayers.createBoatModelName(Boat.Type.OAK))));
        }

        @Override
        public Pair<ResourceLocation, ListModel<Boat>> getModelWithLocation(Boat boat) {
            return look;
        }

        @Override
        public void render(Boat boat, float yaw, float partialTicks, PoseStack pose, MultiBufferSource buffers, int light) {
            BakedGeoModel model = GeckoLibCache.getBakedModels().get(GEO);
            if (model == null) {
                super.render(boat, yaw, partialTicks, pose, buffers, light);
                return;
            }
            pose.pushPose();
            pose.translate(0.0F, -0.05F, 0.0F);
            pose.mulPose(Axis.YP.rotationDegrees(180.0F - yaw));
            float hurt = boat.getHurtTime() - partialTicks;
            float damage = Math.max(0.0F, boat.getDamage() - partialTicks);
            if (hurt > 0.0F) {
                pose.mulPose(Axis.XP.rotationDegrees(Mth.sin(hurt) * hurt * damage / 10.0F * boat.getHurtDir()));
            }
            VertexConsumer vc = buffers.getBuffer(RenderType.entityCutoutNoCull(ATLAS));
            for (GeoBone bone : model.topLevelBones()) {
                drawBone(pose, bone, vc, light);
            }
            pose.popPose();
        }

        // GeckoLib の renderRecursively / renderCube と同じ行列の積み方で、骨と箱を描く (アニメなし)
        private static void drawBone(PoseStack pose, GeoBone bone, VertexConsumer vc, int light) {
            if (bone.isHidden()) {
                return;
            }
            pose.pushPose();
            RenderUtil.prepMatrixForBone(pose, bone);
            for (GeoCube cube : bone.getCubes()) {
                pose.pushPose();
                RenderUtil.translateToPivotPoint(pose, cube);
                RenderUtil.rotateMatrixAroundCube(pose, cube);
                RenderUtil.translateAwayFromPivotPoint(pose, cube);
                Matrix4f m = pose.last().pose();
                Matrix3f nm = pose.last().normal();
                for (GeoQuad quad : cube.quads()) {
                    if (quad == null) {
                        continue;
                    }
                    Vector3f n = nm.transform(new Vector3f(quad.normal()));
                    for (GeoVertex v : quad.vertices()) {
                        Vector3f p = v.position();
                        Vector4f w = m.transform(new Vector4f(p.x(), p.y(), p.z(), 1.0F));
                        vc.addVertex(w.x(), w.y(), w.z(), WHITE, v.texU(), v.texV(), OverlayTexture.NO_OVERLAY, light, n.x(), n.y(), n.z());
                    }
                }
                pose.popPose();
            }
            for (GeoBone child : bone.getChildBones()) {
                drawBone(pose, child, vc, light);
            }
            pose.popPose();
        }
    }
}
