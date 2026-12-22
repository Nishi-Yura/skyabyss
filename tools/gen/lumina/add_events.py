# -*- coding: utf-8 -*-
"""新しい効果音の出来事を sounds.json・字幕 (ja/en)・MobSounds.java に足す (何度流しても同じ)。
音そのものは build.py が se_map.py の PROFILES / SPECIAL から作る。
使い方: python -I tools/gen/lumina/add_events.py
"""
import io
import json
import os
import re

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
ASSETS = os.path.join(ROOT, "src", "main", "resources", "assets", "skyabyss")
JAVA = os.path.join(ROOT, "src", "main", "java", "jp", "revati", "skyabyss", "registry", "MobSounds.java")

# 出来事: (日本語の字幕, 英語の字幕)
EVENTS = {
    "heart_warden_ambient": ("心臓の番人が闇で息づく", "Heart Warden breathes in the dark"),
    "heart_warden_hurt": ("心臓の番人が傷つく", "Heart Warden hurts"),
    "heart_warden_death": ("心臓の番人が崩れる", "Heart Warden collapses"),
    "heart_warden_step": ("重い足音", "Heavy footsteps"),
    "rare_beast_ambient": ("逃げる獣が鳴く", "Fleeing beast calls"),
    "rare_beast_hurt": ("逃げる獣が傷つく", "Fleeing beast hurts"),
    "rare_beast_death": ("逃げる獣が倒れる", "Fleeing beast falls"),
    "rare_beast_step": ("小さな足音", "Light footsteps"),
    "ui_open": ("画面を開く", "Screen opens"),
    "ui_close": ("画面を閉じる", "Screen closes"),
    "ui_click": ("押す", "Click"),
    "ui_confirm": ("決める", "Confirm"),
    "ui_cancel": ("やめる", "Cancel"),
    "ui_tab": ("札を替える", "Tab switches"),
    "ui_wheel": ("輪を回す", "Wheel turns"),
    "ui_slot": ("欄に収める", "Item placed"),
    # 12/23 乗り物の声と足音 (見た目ごと)
    "mount_horn_beast_ambient": ("角の荷獣が鳴く", "Horned Hauler calls"),
    "mount_horn_beast_hurt": ("角の荷獣が傷つく", "Horned Hauler hurts"),
    "mount_horn_beast_step": ("角の荷獣の足音", "Horned Hauler steps"),
    "mount_ash_deer_ambient": ("灰色の鹿が鳴く", "Ash Deer calls"),
    "mount_ash_deer_hurt": ("灰色の鹿が傷つく", "Ash Deer hurts"),
    "mount_ash_deer_step": ("灰色の鹿の足音", "Ash Deer steps"),
    "mount_great_lizard_ambient": ("大トカゲが鳴く", "Great Lizard calls"),
    "mount_great_lizard_hurt": ("大トカゲが傷つく", "Great Lizard hurts"),
    "mount_great_lizard_step": ("大トカゲの足音", "Great Lizard steps"),
    "mount_whale_calf_ambient": ("岩の子鯨が鳴く", "Stone Calf calls"),
    "mount_whale_calf_hurt": ("岩の子鯨が傷つく", "Stone Calf hurts"),
    "mount_whale_calf_step": ("岩の子鯨の足音", "Stone Calf steps"),
    "mount_shell_tortoise_ambient": ("殻の亀が鳴く", "Shell Tortoise calls"),
    "mount_shell_tortoise_hurt": ("殻の亀が傷つく", "Shell Tortoise hurts"),
    "mount_shell_tortoise_step": ("殻の亀の足音", "Shell Tortoise steps"),
    "mount_storm_chick_ambient": ("雷の雛が鳴く", "Storm Chick calls"),
    "mount_storm_chick_hurt": ("雷の雛が傷つく", "Storm Chick hurts"),
    "mount_storm_chick_step": ("雷の雛の足音", "Storm Chick steps"),
    "mount_ember_fox_ambient": ("炉の狐が鳴く", "Ember Fox calls"),
    "mount_ember_fox_hurt": ("炉の狐が傷つく", "Ember Fox hurts"),
    "mount_ember_fox_step": ("炉の狐の足音", "Ember Fox steps"),
    "mount_abyss_gecko_ambient": ("灯り守の大守宮が鳴く", "Lamp-Keeper Gecko calls"),
    "mount_abyss_gecko_hurt": ("灯り守の大守宮が傷つく", "Lamp-Keeper Gecko hurts"),
    "mount_abyss_gecko_step": ("灯り守の大守宮の足音", "Lamp-Keeper Gecko steps"),
    "mount_star_lynx_ambient": ("星読みの大猫が鳴く", "Star-Reader Lynx calls"),
    "mount_star_lynx_hurt": ("星読みの大猫が傷つく", "Star-Reader Lynx hurts"),
    "mount_star_lynx_step": ("星読みの大猫の足音", "Star-Reader Lynx steps"),
    "mount_sky_ray_ambient": ("空鱏が鳴く", "Sky Ray calls"),
    "mount_sky_ray_hurt": ("空鱏が傷つく", "Sky Ray hurts"),
    "mount_sky_ray_step": ("空鱏の足音", "Sky Ray steps"),
    "mount_carriage_ambient": ("幌の荷車の馬が鳴く", "Wagon horse calls"),
    "mount_carriage_hurt": ("幌の荷車の馬が傷つく", "Wagon horse hurts"),
    "mount_carriage_step": ("幌の荷車の馬の足音", "Wagon horse steps"),
}
NO_SUBTITLE = {"ui_click", "ui_tab", "ui_wheel", "ui_slot", "ui_open", "ui_close", "ui_confirm", "ui_cancel"}


def edit_json(path, fn):
    with io.open(path, encoding="utf-8") as f:
        data = json.load(f)
    fn(data)
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def main():
    def snd(d):
        for ev in EVENTS:
            if ev not in d:
                d[ev] = {"sounds": []}
                if ev not in NO_SUBTITLE:
                    d[ev]["subtitle"] = "subtitles.skyabyss." + ev
    edit_json(os.path.join(ASSETS, "sounds.json"), snd)
    for lang, i in (("ja_jp", 0), ("en_us", 1)):
        def tr(d, i=i):
            for ev, names in EVENTS.items():
                if ev not in NO_SUBTITLE:
                    d.setdefault("subtitles.skyabyss." + ev, names[i])
        edit_json(os.path.join(ASSETS, "lang", lang + ".json"), tr)
    src = io.open(JAVA, encoding="utf-8").read()
    add = ""
    for ev in EVENTS:
        c = ev.upper()
        if re.search(r"\b%s = register" % c, src) is None:
            add += '    public static final DeferredHolder<SoundEvent, SoundEvent> %s = register("%s");\n' % (c, ev)
    if add:
        mark = "\n    private MobSounds() {"
        src = src.replace(mark, "\n" + add + mark, 1)
        io.open(JAVA, "w", encoding="utf-8", newline="").write(src)
    print("events", len(EVENTS), "java added", add.count("register("))


if __name__ == "__main__":
    main()
