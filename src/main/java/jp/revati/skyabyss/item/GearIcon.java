package jp.revati.skyabyss.item;

import java.io.InputStream;
import java.nio.charset.StandardCharsets;

// 自己テスト用: 品の見た目が 3D の模型か (models/item/<id>.json が builtin/entity を親にしている)。
// 武器・防具は持ち物の枠でも 3D の模型で描き、平らな品の絵 (textures/item/<id>.png) を持たない (2026-12-06)
public final class GearIcon {
    private GearIcon() {
    }

    public static boolean drawn3d(String id) {
        try (InputStream in = GearIcon.class.getResourceAsStream("/assets/skyabyss/models/item/" + id + ".json")) {
            return in != null && new String(in.readAllBytes(), StandardCharsets.UTF_8).contains("builtin/entity");
        } catch (java.io.IOException e) {
            return false;
        }
    }
}
