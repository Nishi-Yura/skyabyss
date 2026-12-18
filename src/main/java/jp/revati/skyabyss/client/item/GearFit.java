package jp.revati.skyabyss.client.item;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.BiConsumer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;

// 武器・防具の 3D の模型を、品の枠 (0..1 の立方体) へ収める (2026-12-06「インベントリの見た目も 3D 模型のまま」)。
// 一度だけ描画を測り (頂点を捨てて、変形後の位置の外接箱だけ取る)、模型ごとに覚えておく。
public final class GearFit {
    private static final Map<String, float[]> BOXES = new ConcurrentHashMap<>();

    private GearFit() {
    }

    // draw (pose, buffers) で描くものを、0..1 の立方体の真ん中に、いちばん長い辺が fill になる大きさで描く
    public static void draw(String key, float fill, PoseStack pose, MultiBufferSource buffers, BiConsumer<PoseStack, MultiBufferSource> draw) {
        float[] box = BOXES.get(key);
        if (box == null) {
            Bounds b = new Bounds();
            draw.accept(new PoseStack(), b);
            if (b.box[0] > b.box[3]) {
                draw.accept(pose, buffers);
                return;
            }
            box = b.box;
            BOXES.put(key, box);
        }
        float dx = box[3] - box[0];
        float dy = box[4] - box[1];
        float dz = box[5] - box[2];
        float s = fill / Math.max(1e-4f, Math.max(dx, Math.max(dy, dz)));
        pose.pushPose();
        pose.translate(0.5f, 0.5f, 0.5f);
        pose.scale(s, s, s);
        pose.translate(-(box[0] + box[3]) / 2f, -(box[1] + box[4]) / 2f, -(box[2] + box[5]) / 2f);
        draw.accept(pose, buffers);
        pose.popPose();
    }

    // 資源の読み直しで模型が変わるので、覚えた箱を捨てる
    public static void clear() {
        BOXES.clear();
    }

    // 頂点の位置だけ見て外接箱を取る描き先 ([minX, minY, minZ, maxX, maxY, maxZ])
    private static final class Bounds implements MultiBufferSource, VertexConsumer {
        final float[] box = {Float.MAX_VALUE, Float.MAX_VALUE, Float.MAX_VALUE, -Float.MAX_VALUE, -Float.MAX_VALUE, -Float.MAX_VALUE};

        @Override
        public VertexConsumer getBuffer(RenderType type) {
            return this;
        }

        @Override
        public VertexConsumer addVertex(float x, float y, float z) {
            box[0] = Math.min(box[0], x);
            box[1] = Math.min(box[1], y);
            box[2] = Math.min(box[2], z);
            box[3] = Math.max(box[3], x);
            box[4] = Math.max(box[4], y);
            box[5] = Math.max(box[5], z);
            return this;
        }

        @Override
        public VertexConsumer setColor(int r, int g, int b, int a) {
            return this;
        }

        @Override
        public VertexConsumer setUv(float u, float v) {
            return this;
        }

        @Override
        public VertexConsumer setUv1(int u, int v) {
            return this;
        }

        @Override
        public VertexConsumer setUv2(int u, int v) {
            return this;
        }

        @Override
        public VertexConsumer setNormal(float x, float y, float z) {
            return this;
        }
    }
}
