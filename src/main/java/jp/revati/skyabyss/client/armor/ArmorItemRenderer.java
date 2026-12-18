package jp.revati.skyabyss.client.armor;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.ItemRenderer;
import com.mojang.math.Axis;
import jp.revati.skyabyss.client.item.GearFit;
import jp.revati.skyabyss.client.lowpoly.LowPolyArmor;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelLayers;
import net.minecraft.client.renderer.BlockEntityWithoutLevelRenderer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import software.bernie.geckolib.animatable.client.GeoRenderProvider;
import software.bernie.geckolib.renderer.GeoArmorRenderer;

// 防具の品の見た目 (持ち物の枠・手・地面・額縁): 体に着たときと同じ 3D の模型を、その部位だけ立ち姿で描く (2026-12-06「インベントリの見た目も 3D 模型のまま」)。
// 平らな品の絵は持たない。各防具の GeoRenderProvider#getGeoItemRenderer がこれを返す
public final class ArmorItemRenderer extends BlockEntityWithoutLevelRenderer {
    // 枠の中で模型のいちばん長い辺が占める割合
    private static final float FILL = 0.98f;
    // 少し斜めから見せる (正面だと平らな絵と見分けが付かない)
    private static final float TURN_Y = 25f;
    private static final float TILT_X = 12f;

    private static ArmorItemRenderer instance;
    private HumanoidModel<LivingEntity> inner;
    private HumanoidModel<LivingEntity> outer;

    private ArmorItemRenderer() {
        super(Minecraft.getInstance().getBlockEntityRenderDispatcher(), Minecraft.getInstance().getEntityModels());
    }

    public static synchronized ArmorItemRenderer get() {
        if (instance == null) {
            instance = new ArmorItemRenderer();
        }
        return instance;
    }

    @Override
    public void onResourceManagerReload(net.minecraft.server.packs.resources.ResourceManager manager) {
        inner = null;
        outer = null;
        GearFit.clear();
    }

    @Override
    public void renderByItem(ItemStack stack, ItemDisplayContext context, PoseStack pose, MultiBufferSource buffers, int light, int overlay) {
        Minecraft mc = Minecraft.getInstance();
        // GeckoLib の防具は着ている生き物が要る。世界に入る前 (題名の画面) は描かない
        if (!(stack.getItem() instanceof ArmorItem armor) || mc.player == null) {
            return;
        }
        EquipmentSlot slot = armor.getType().getSlot();
        String key = "a:" + BuiltInRegistries.ITEM.getKey(stack.getItem()) + LowPolyArmor.tierSuffix(stack) + "/" + jp.revati.skyabyss.client.look.GearLook.armor;
        GearFit.draw(key, FILL, pose, buffers, (p, b) -> drawPiece(stack, slot, p, b, light, overlay));
    }

    @SuppressWarnings({"unchecked", "rawtypes"})
    private void drawPiece(ItemStack stack, EquipmentSlot slot, PoseStack pose, MultiBufferSource buffers, int light, int overlay) {
        Minecraft mc = Minecraft.getInstance();
        HumanoidModel<LivingEntity> base = base(slot);
        // 立ち姿 (どの部位も既定の角度に戻す)
        base.young = false;
        base.crouching = false;
        base.riding = false;
        base.attackTime = 0f;
        base.head.resetPose();
        base.hat.resetPose();
        base.body.resetPose();
        base.rightArm.resetPose();
        base.leftArm.resetPose();
        base.rightLeg.resetPose();
        base.leftLeg.resetPose();
        HumanoidModel<?> model = GeoRenderProvider.of(stack).getGeoArmorRenderer(mc.player, stack, slot, (HumanoidModel) base);
        if (!(model instanceof GeoArmorRenderer geo)) {
            return;
        }
        // getGeoArmorRenderer は描き先なしで準備するので、この描き先で準備し直す
        geo.prepForRender(mc.player, stack, slot, base, buffers, 0f, 0f, 0f, 0f, 0f);
        Object item = geo.getAnimatable();
        if (item == null) {
            return;
        }
        pose.pushPose();
        // 生き物の描き方と同じく上下・左右を返す (模型の y は下向き)。そのうえで少し斜めに向ける
        pose.mulPose(Axis.XP.rotationDegrees(TILT_X));
        pose.mulPose(Axis.YP.rotationDegrees(180f + TURN_Y));
        pose.scale(-1f, -1f, 1f);
        // renderToBuffer は世界の描き先へ直に描くので使わず、同じ中身 (defaultRender) をこの描き先で呼ぶ (外接箱を測る描き先でも描けるように)
        RenderType type = geo.getRenderType((net.minecraft.world.item.Item) item, geo.getTextureLocation((software.bernie.geckolib.animatable.GeoAnimatable) item), buffers, 0f);
        VertexConsumer body = ItemRenderer.getArmorFoilBuffer(buffers, type, stack.hasFoil());
        geo.defaultRender(pose, (software.bernie.geckolib.animatable.GeoAnimatable) item, buffers, null, body, 0f, 0f, light);
        pose.popPose();
    }

    private HumanoidModel<LivingEntity> base(EquipmentSlot slot) {
        if (inner == null) {
            var models = Minecraft.getInstance().getEntityModels();
            inner = new HumanoidModel<>(models.bakeLayer(ModelLayers.PLAYER_INNER_ARMOR));
            outer = new HumanoidModel<>(models.bakeLayer(ModelLayers.PLAYER_OUTER_ARMOR));
        }
        return slot == EquipmentSlot.LEGS ? inner : outer;
    }
}
