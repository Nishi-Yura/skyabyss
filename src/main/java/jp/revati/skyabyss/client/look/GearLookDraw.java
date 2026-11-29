package jp.revati.skyabyss.client.look;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import jp.revati.skyabyss.client.lowpoly.LowPolyMesh;
import jp.revati.skyabyss.client.lowpoly.LowPolyMeshes;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;

// 試作の描き方 (GearLook): 立方体の模型 (tools/gen/cube/cube_gear.py が lowpoly/look/<案>/ に書く) を、絵をそのまま貼って描く
public final class GearLookDraw {
    private GearLookDraw() {
    }

    // 今の案の立方体の模型 (無ければ null)。name は lowpoly/look/<案>/ からの名前
    public static LowPolyMesh cube(char look, String name) {
        return look == '0' ? null : LowPolyMeshes.get("look/" + look + "/" + name);
    }

    // 模型の面をそのまま描く (bone = null なら全部の骨)。光る画素は明るさ一定でもう一度重ねる
    public static void mesh(LowPolyMesh mesh, String bone, PoseStack pose, MultiBufferSource buffers, int light, int overlay) {
        mesh(mesh, bone, pose, buffers, light, overlay, 0f);
    }

    // 手に持つ武器 (docs/design/03 の 1.2): 輝き (foil) はバニラの品と同じきらめきを本体に重ね、神器は光る画素が 2 秒ごとに脈打つ
    // 強化 +5/+10 (docs/design/03 の 1.2): 模型を少し太らせた裏面だけを足し光で描き、輪郭に光の縁を付ける。+10 はより太く明るい
    private static final ResourceLocation WHITE = ResourceLocation.withDefaultNamespace("textures/misc/white.png");
    private static final java.util.Map<LowPolyMesh.Bone, float[]> RIM_DIRS = new java.util.WeakHashMap<>();

    public static void gear(LowPolyMesh mesh, PoseStack pose, MultiBufferSource buffers, int light, int overlay, boolean foil, boolean mythic, int level) {
        gear(mesh, pose, buffers, light, overlay, foil, mythic);
        if (level >= 5) {
            boolean ten = level >= 10;
            rim(mesh, pose, buffers.getBuffer(RenderType.eyes(WHITE)), ten ? 0.022f : 0.014f, ten ? 0xFFE8D49A : 0xFF7A6A48);
        }
    }

    // 各頂点を、同じ位置に集まる面の向きの平均の方へ d だけ押し出す (角でも割れない)。向きを逆にして描くので、外へ出た裏面だけが縁として見える
    private static void rim(LowPolyMesh mesh, PoseStack pose, VertexConsumer buf, float d, int color) {
        PoseStack.Pose p = pose.last();
        for (LowPolyMesh.Bone b : mesh.bones.values()) {
            float[] dir = RIM_DIRS.computeIfAbsent(b, GearLookDraw::rimDirs);
            for (int q = 0; q < b.quadCount; q++) {
                if (dir[b.quadCount * 12 + q] != 0f) {
                    continue;
                }
                for (int k = 3; k >= 0; k--) {
                    int o = q * 12 + k * 3;
                    buf.addVertex(p, b.pos[o] + dir[o] * d, b.pos[o + 1] + dir[o + 1] * d, b.pos[o + 2] + dir[o + 2] * d).setColor(color)
                            .setUv(0.5f, 0.5f).setOverlay(OverlayTexture.NO_OVERLAY).setLight(LightTexture.FULL_BRIGHT)
                            .setNormal(p, -b.nrm[q * 3], -b.nrm[q * 3 + 1], -b.nrm[q * 3 + 2]);
                }
            }
        }
    }

    private static float[] rimDirs(LowPolyMesh.Bone b) {
        java.util.Map<Long, float[]> sum = new java.util.HashMap<>();
        int n = b.quadCount * 4;
        long[] keys = new long[n];
        for (int v = 0; v < n; v++) {
            int o = v * 3, q = v / 4;
            long key = (Math.round(b.pos[o] * 4096f) & 0x1FFFFFL) << 42 | (Math.round(b.pos[o + 1] * 4096f) & 0x1FFFFFL) << 21 | (Math.round(b.pos[o + 2] * 4096f) & 0x1FFFFFL);
            keys[v] = key;
            float[] s = sum.computeIfAbsent(key, x -> new float[3]);
            s[0] += b.nrm[q * 3];
            s[1] += b.nrm[q * 3 + 1];
            s[2] += b.nrm[q * 3 + 2];
        }
        // 末尾の quadCount 個: 1 なら縁を付けない面。裏表 2 枚で描く薄い板 (光の筋などの絵) は太らせると板ごと光るので除く
        float[] dir = new float[n * 3 + b.quadCount];
        java.util.Map<Long, Integer> centers = new java.util.HashMap<>();
        for (int q = 0; q < b.quadCount; q++) {
            int o = q * 12;
            long key = (Math.round((b.pos[o] + b.pos[o + 6]) * 2048f) & 0x1FFFFFL) << 42 | (Math.round((b.pos[o + 1] + b.pos[o + 7]) * 2048f) & 0x1FFFFFL) << 21
                    | (Math.round((b.pos[o + 2] + b.pos[o + 8]) * 2048f) & 0x1FFFFFL);
            Integer other = centers.putIfAbsent(key, q);
            if (other != null && b.nrm[q * 3] * b.nrm[other * 3] + b.nrm[q * 3 + 1] * b.nrm[other * 3 + 1] + b.nrm[q * 3 + 2] * b.nrm[other * 3 + 2] < -0.9f) {
                dir[n * 3 + q] = 1f;
                dir[n * 3 + other] = 1f;
            }
        }
        for (int v = 0; v < n; v++) {
            float[] s = sum.get(keys[v]);
            float len = (float) Math.sqrt(s[0] * s[0] + s[1] * s[1] + s[2] * s[2]);
            if (len > 1e-4f) {
                dir[v * 3] = s[0] / len;
                dir[v * 3 + 1] = s[1] / len;
                dir[v * 3 + 2] = s[2] / len;
            }
        }
        return dir;
    }

    public static void gear(LowPolyMesh mesh, PoseStack pose, MultiBufferSource buffers, int light, int overlay, boolean foil, boolean mythic) {
        draw(mesh, null, pose, net.minecraft.client.renderer.entity.ItemRenderer.getFoilBuffer(buffers, RenderType.entityCutoutNoCull(mesh.texture), true, foil),
                light, overlay, 0f, false, -1);
        if (mesh.glowMask != null) {
            int color = -1;
            if (mythic) {
                double t = (System.currentTimeMillis() % 2000L) / 2000.0;
                int v = (int) (255 * (0.45 + 0.55 * (0.5 + 0.5 * Math.cos(t * 2 * Math.PI))));
                color = 0xFF000000 | v << 16 | v << 8 | v;
            }
            draw(mesh, null, pose, buffers.getBuffer(RenderType.eyes(mesh.glowMask)), LightTexture.FULL_BRIGHT, overlay, 0f, false, color);
        }
    }

    // clear > 0: カメラから clear ブロック以内の面は描かない (技の形が画面をふさがない。描く空間の原点がカメラのとき)
    public static void mesh(LowPolyMesh mesh, String bone, PoseStack pose, MultiBufferSource buffers, int light, int overlay, float clear) {
        mesh(mesh, bone, pose, buffers, light, overlay, clear, false);
    }

    // flat: 面の向きの陰を付けない (どの面も上向きの明るさ)。光そのものの技 (炎など) 用
    public static void mesh(LowPolyMesh mesh, String bone, PoseStack pose, MultiBufferSource buffers, int light, int overlay, float clear, boolean flat) {
        draw(mesh, bone, pose, buffers.getBuffer(RenderType.entityCutoutNoCull(mesh.texture)), light, overlay, clear, flat, -1);
        if (mesh.glowMask != null) {
            draw(mesh, bone, pose, buffers.getBuffer(RenderType.eyes(mesh.glowMask)), LightTexture.FULL_BRIGHT, overlay, clear, flat, -1);
        }
    }

    private static void draw(LowPolyMesh mesh, String bone, PoseStack pose, VertexConsumer buf, int light, int overlay, float clear, boolean flat, int color) {
        PoseStack.Pose p = pose.last();
        org.joml.Vector3f c = new org.joml.Vector3f();
        for (LowPolyMesh.Bone b : mesh.bones.values()) {
            if (bone != null && !bone.equals(b.name)) {
                continue;
            }
            for (int q = 0; q < b.quadCount; q++) {
                if (clear > 0f) {
                    int o0 = q * 12;
                    c.set((b.pos[o0] + b.pos[o0 + 6]) / 2f, (b.pos[o0 + 1] + b.pos[o0 + 7]) / 2f, (b.pos[o0 + 2] + b.pos[o0 + 8]) / 2f);
                    p.pose().transformPosition(c);
                    if (c.lengthSquared() < clear * clear) {
                        continue;
                    }
                }
                float nx = flat ? 0f : b.nrm[q * 3], ny = flat ? 1f : b.nrm[q * 3 + 1], nz = flat ? 0f : b.nrm[q * 3 + 2];
                for (int k = 0; k < 4; k++) {
                    int o = q * 12 + k * 3;
                    buf.addVertex(p, b.pos[o], b.pos[o + 1], b.pos[o + 2]).setColor(color).setUv(b.uv[q * 8 + k * 2], b.uv[q * 8 + k * 2 + 1])
                            .setOverlay(overlay).setLight(light).setNormal(p, nx, ny, nz);
                }
            }
        }
    }
}
