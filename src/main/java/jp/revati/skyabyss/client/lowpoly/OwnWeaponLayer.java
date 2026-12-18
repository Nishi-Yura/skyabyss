package jp.revati.skyabyss.client.lowpoly;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.Function;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.Entity;
import software.bernie.geckolib.animatable.GeoAnimatable;
import software.bernie.geckolib.cache.object.GeoBone;
import software.bernie.geckolib.renderer.GeoRenderer;
import software.bernie.geckolib.renderer.layer.GeoRenderLayer;
import software.bernie.geckolib.util.RenderUtil;

// 体から分けた敵の武器を受け口の骨に描く層 (LowPolyGeoRenderer がどの敵にも付ける)。
// 武器のメッシュは lowpoly/<持ち主>__<受け口の骨>.json (tools/install/install_lowpoly.py --split。頂点は受け口の pivot からの相対、
// UV は持ち主のアトラス)。絵・光る画素・色 (被弾の赤・熱) は持ち主の体と同じにする: 段の絵 (_s1 ...) や燃えた姿の絵に替わると武器も替わる
public class OwnWeaponLayer<T extends Entity & GeoAnimatable> extends GeoRenderLayer<T> {
    private static final Map<ResourceLocation, Optional<ResourceLocation>> GLOW = new ConcurrentHashMap<>();
    private final Function<T, String> meshName;

    public OwnWeaponLayer(GeoRenderer<T> renderer, Function<T, String> meshName) {
        super(renderer);
        this.meshName = meshName;
    }

    static void clear() {
        GLOW.clear();
    }

    // 持ち主の絵 <名>.png の光る画素の絵 <名>_glowmask.png (光る画素に元の色。無ければ空)
    private static Optional<ResourceLocation> glowOf(ResourceLocation tex) {
        return GLOW.computeIfAbsent(tex, t -> {
            String p = t.getPath();
            ResourceLocation g = ResourceLocation.fromNamespaceAndPath(t.getNamespace(), p.substring(0, p.length() - 4) + "_glowmask.png");
            return Minecraft.getInstance().getResourceManager().getResource(g).isPresent() ? Optional.of(g) : Optional.empty();
        });
    }

    @Override
    public void renderForBone(PoseStack poseStack, T animatable, GeoBone bone, RenderType renderType, MultiBufferSource bufferSource,
                              VertexConsumer buffer, float partialTick, int packedLight, int packedOverlay) {
        if (!LowPoly.enabled || bone.isHidden()) {
            return;
        }
        String w = LowPolyMeshes.weaponsOf(meshName.apply(animatable)).get(bone.getName());
        LowPolyMesh mesh = w == null ? null : LowPolyMeshes.get(w);
        if (mesh == null) {
            return;
        }
        poseStack.pushPose();
        RenderUtil.translateToPivotPoint(poseStack, bone);
        ResourceLocation tex = getTextureResource(animatable);
        int colour = getRenderer().getRenderColor(animatable, partialTick, packedLight).argbInt();
        LowPoly.drawAll(poseStack, bufferSource.getBuffer(RenderType.entityCutoutNoCull(tex)), mesh, packedLight, packedOverlay, colour);
        Optional<ResourceLocation> glow = glowOf(tex);
        if (glow.isPresent()) {
            LowPoly.drawAll(poseStack, bufferSource.getBuffer(RenderType.entityTranslucentEmissive(glow.get())), mesh, 0xF000F0, packedOverlay, colour);
        }
        poseStack.popPose();
    }
}
