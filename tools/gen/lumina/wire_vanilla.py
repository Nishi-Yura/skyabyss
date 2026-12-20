# -*- coding: utf-8 -*-
"""コードの SoundEvents.X (バニラの音) を、この mod の音 SeSounds.X (skyabyss:se.x) に置きかえる。

使い方 (リポジトリ直下で): python -I tools/gen/lumina/wire_vanilla.py
  - targets.json の "vanilla:X" (build.py が作った一覧) から registry/SeSounds.java を書く
  - src/main/java の SoundEvents.X を置きかえる (Holder で使う所は SeSounds.X、SoundEvent で使う所は SeSounds.X.get())
  - SkyAbyss.java に SeSounds.register を足す
何度流しても同じ結果になる (置きかえ済みの所は触らない)。
"""
import glob
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
JAVA = os.path.join(ROOT, "src", "main", "java")
PKG = os.path.join(JAVA, "jp", "revati", "skyabyss")
FQ = "jp.revati.skyabyss.registry.SeSounds"
# Holder<SoundEvent> のまま渡す所 (.value() を付けずに使う Holder の定数)
HOLDER_PREFIX = ("ARMOR_EQUIP_",)
SPECIAL = {r"SoundEvents\.GOAT_HORN_SOUND_VARIANTS\.get\(0\)\.value\(\)": "GOAT_HORN"}


def main():
    with open(os.path.join(HERE, "targets.json"), encoding="utf-8") as f:
        t = json.load(f)
    consts = sorted(k.split(":", 1)[1] for k in t if k.startswith("vanilla:"))
    files = glob.glob(os.path.join(JAVA, "**", "*.java"), recursive=True)
    texts = {}
    for p in files:
        with open(p, encoding="utf-8", newline="") as f:
            texts[p] = f.read()
    holder = {c for c in consts if c.startswith(HOLDER_PREFIX)}
    for s in texts.values():
        holder |= set(re.findall(r"SoundEvents\.([A-Z0-9_]+)\.value\(\)", s))
    cs = set(consts)
    changed = 0
    for p, s in texts.items():
        if p.endswith("SeSounds.java"):
            continue
        o = s
        for rx, c in SPECIAL.items():
            if c in cs:
                s = re.sub(r"(net\.minecraft\.sounds\.)?" + rx, FQ + "." + c + ".get()", s)

        def rep(m):
            c = m.group(2)
            if c not in cs:
                return m.group(0)
            if m.group(3):  # .value()
                return FQ + "." + c + ".value()"
            if c in holder:
                return FQ + "." + c
            return FQ + "." + c + ".get()"
        s = re.sub(r"(net\.minecraft\.sounds\.)?SoundEvents\.([A-Z0-9_]+)\b(\.value\(\))?", rep, s)
        if s != o:
            with open(p, "w", encoding="utf-8", newline="") as f:
                f.write(s)
            changed += 1
    nl = "\n"
    lines = ["package jp.revati.skyabyss.registry;", "", "import jp.revati.skyabyss.SkyAbyss;",
             "import net.minecraft.core.registries.Registries;", "import net.minecraft.resources.ResourceLocation;",
             "import net.minecraft.sounds.SoundEvent;", "import net.neoforged.bus.api.IEventBus;",
             "import net.neoforged.neoforge.registries.DeferredHolder;", "import net.neoforged.neoforge.registries.DeferredRegister;", "",
             "// コードが鳴らす汎用の効果音 (もとはバニラの音)。音源は tools/gen/lumina (lumina-sfx)。tools/gen/lumina/wire_vanilla.py が書く",
             "public final class SeSounds {",
             "    private static final DeferredRegister<SoundEvent> SOUNDS = DeferredRegister.create(Registries.SOUND_EVENT, SkyAbyss.MODID);", ""]
    for c in consts:
        lines.append('    public static final DeferredHolder<SoundEvent, SoundEvent> %s = register("se.%s");' % (c, c.lower()))
    lines += ["", "    private SeSounds() {", "    }", "",
              "    private static DeferredHolder<SoundEvent, SoundEvent> register(String name) {",
              "        return SOUNDS.register(name, () -> SoundEvent.createVariableRangeEvent(ResourceLocation.fromNamespaceAndPath(SkyAbyss.MODID, name)));",
              "    }", "", "    public static void register(IEventBus modEventBus) {", "        SOUNDS.register(modEventBus);", "    }", "}", ""]
    with open(os.path.join(PKG, "registry", "SeSounds.java"), "w", encoding="utf-8", newline="\n") as f:
        f.write(nl.join(lines))
    main_java = os.path.join(PKG, "SkyAbyss.java")
    with open(main_java, encoding="utf-8", newline="") as f:
        s = f.read()
    if "SeSounds.register" not in s:
        eol = "\r\n" if "\r\n" in s else "\n"
        s = s.replace("MobSounds.register(modEventBus);", "MobSounds.register(modEventBus);" + eol + "        jp.revati.skyabyss.registry.SeSounds.register(modEventBus);", 1)
        with open(main_java, "w", encoding="utf-8", newline="") as f:
            f.write(s)
    left = sum(len(re.findall(r"SoundEvents\.[A-Z0-9_]+", s)) for s in texts.values())
    print("定数 %d・書き換えたファイル %d" % (len(consts), changed))


if __name__ == "__main__":
    main()
