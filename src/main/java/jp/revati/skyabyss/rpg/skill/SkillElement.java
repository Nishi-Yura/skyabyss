package jp.revati.skyabyss.rpg.skill;

import org.jetbrains.annotations.Nullable;

import jp.revati.skyabyss.item.extra.PowderArts;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.network.chat.Style;
import net.minecraft.resources.ResourceLocation;

// 技の属性 (名札だけ。docs/design/59 の 3.1)。傷の倍率は持たない。傷の数字とスキルの説明の一行に、色と記号を付けるだけ。
//   並びは粉 (item/extra/Element) と同じ 岩・風・潮・熾 (粉の灰)・骨 に、粉のない 雷 を足したもの。色は粉の色 (PowderArts.COLORS)、雷だけここで持つ。
//   技の属性は技のタグ (SkillTag) と同じ。魔法使いの木 (タグのない木) だけ、技ごとに 雷・熾・潮 を付ける。属性のない技は null (数字は今の金)
public enum SkillElement {
    ROCK("rock", ''),
    WIND("wind", ''),
    TIDE("tide", ''),
    EMBER("ash", ''),
    BONE("bone", ''),
    THUNDER("thunder", '');

    // 記号のドットのフォント (assets/skyabyss/font/element.json。絵は tools/gen/ui/gen_element_glyphs.py)
    public static final ResourceLocation FONT = ResourceLocation.fromNamespaceAndPath("skyabyss", "element");
    static final int THUNDER_RGB = 0xF7F06A;

    public final String id;
    public final char glyph;

    SkillElement(String id, char glyph) {
        this.id = id;
        this.glyph = glyph;
    }

    public int rgb() {
        return this == THUNDER ? THUNDER_RGB : PowderArts.COLORS[ordinal()];
    }

    public String nameKey() {
        return "attribute.skyabyss." + name().toLowerCase(java.util.Locale.ROOT);
    }

    // 記号 1 文字 (記号のフォント)。色は呼ぶ側が付ける
    public MutableComponent mark() {
        return Component.literal(String.valueOf(glyph)).withStyle(Style.EMPTY.withFont(FONT));
    }

    @Nullable
    public static SkillElement byIndex(int i) {
        return i >= 0 && i < values().length ? values()[i] : null;
    }

    @Nullable
    public static SkillElement of(@Nullable Skill skill) {
        if (skill == null) {
            return null;
        }
        if (skill.tree == SkillTree.STAR) {
            return switch (skill) {
                case THUNDER_BOLT -> THUNDER;
                case EMBER_ORB -> EMBER;
                case FROST_TIDE -> TIDE;
                default -> null;
            };
        }
        if (skill.tree == SkillTree.ABYSS) {
            return null;
        }
        SkillTag tag = SkillTag.of(skill);
        return tag == null ? null : values()[tag.ordinal()];
    }
}
