package jp.revati.skyabyss.rpg.client.skill;

import java.util.List;

import jp.revati.skyabyss.rpg.aspect.Aspect;
import jp.revati.skyabyss.rpg.skill.SkillData;
import net.minecraft.network.chat.Component;

// K 画面のアスペクトの頁の色と説明を、ほかの画面 (祠の司祭の「報い」の頁) でも同じに見せるための口
public final class SkillScreenAccess {
    private SkillScreenAccess() {
    }

    public static int rarityColor(int rarity) {
        return ExtPage.RARITY[rarity];
    }

    public static List<Component> aspectTip(SkillData d, Aspect a) {
        return ExtPage.tip(d, a);
    }

    // 品の札 (場所の皮の札に技の絵・稀さは右上の菱。名残のページと同じ) と Lv の点。祠の板の報いの棚に置く。seq は札の面の模様を散らす番号
    public static void aspectTile(net.minecraft.client.gui.GuiGraphics g, jp.revati.skyabyss.client.ui.PlaceSkin skin, int x, int y, int size, Aspect a, int lv, boolean hover, int seq) {
        ExtPage.skinTile(g, skin, x, y, size, a, lv, hover, false, seq);
        if (lv > 0) {
            ExtPage.skinPips(g, skin, x, y + size + 1, size, lv);
        }
    }

    // まだ持っていない品: 面に彫った窪みと小さな菱
    public static void aspectWell(net.minecraft.client.gui.GuiGraphics g, jp.revati.skyabyss.client.ui.PlaceSkin skin, int x, int y, int size, boolean hover) {
        ExtPage.unknownWell(g, skin, x, y, size, hover);
    }

    public static Component groupName(String shrine) {
        return ExtPage.groupName(shrine);
    }
}
