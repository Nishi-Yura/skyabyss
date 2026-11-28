# -*- coding: utf-8 -*-
"""実際の敵に攻撃させて録画する台本を書く (敵の攻撃の形 26 種を、それを撃つ敵で一度ずつ)。

  python -I tools/gen/shots/gen_enemy_fx_shots.py
  SKYABYSS_PROP_LOG=1 bash tools/dev/mc_run.sh runShots -Pscript=tools/shots/enemy_fx.txt -PshotsName=enemy_fx
  -> run/shots/enemy_fx/shots/enemy_fx/<敵>/0000.png ...、ログの "[prop] <形> by <敵>" で出た形を確かめる

録画の間は /tick rate 5 (論理時刻で撮る)。プレイヤーは耐性 255 で立ち、敵は北 10 マスに出す。
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "tools/shots/enemy_fx.txt"

# 敵 -> その敵が撃つ攻撃の形 (AttackProps.KINDS のうち敵のもの)
FOES = [
    ("bone_centipede", "bone_spike rock bone_shard"),
    ("shell_octopus", "tentacle ink_blob water_spout"),
    ("crystal_lizard", "crystal_spike"),
    ("lava_wyrm", "fireball lava_pillar"),
    ("ice_lord", "ice_spike icicle"),
    ("temple_keeper", "water_spout coral_spear"),
    ("cave_jelly", "lightning"),
    ("ash_lizard", "ash_ball"),
    ("bell_hermit", "shell_spike"),
    ("tide_crab", "pearl"),
    ("bandit_archer", "arrow"),
    ("bone_bowman", "arrow_volley"),
    ("thunder_owl", "wind_blade"),
    ("moss_dead", "spore"),
    ("stray_wisp", "wisp_orb"),
    ("mist_angler", "net wisp_orb"),
    ("ash_whirl", "whirlwind"),
    ("full_keeper", "light_pillar"),
    # pilgrim_plume (feather) は約束の島の lord_spawn に留まる作りなので、平らな世界では撮れない
    ("moon_scale", "weight"),
    ("forge_giant", "rock"),
    ("bubble_puffer", "bubble"),
    # 1 回目で出なかった形を撃つほかの敵 (引数で選んで、長めに撮る)
    ("spine_hare", "bone_shard"),
    ("rock_boar", "rock"),
    ("bone_mortar", "rock"),
    ("lamp_eye", "light_pillar"),
]
TICKS = 400   # 論理 tick (20 秒。主は登場の場面のあとに撃つ)
FPS = 4


def main() -> None:
    # 引数に敵の名を渡すと、その敵だけを 1.5 倍の長さで撮る台本 (enemy_fx_some.txt) を書く
    only = set(sys.argv[1:])
    global TICKS
    if only:
        TICKS = TICKS * 3 // 2
    lines = [
        "# 実際の敵の攻撃を録画する (tools/gen/shots/gen_enemy_fx_shots.py が書く)",
        "world enemy_fx flat",
        "size 1280 720",
        "timeout 12000",
        "render 8",
        "clouds off",
        "guiscale 2",
        "cmd time set noon",
        "cmd gamerule doWeatherCycle false",
        "cmd gamerule doDaylightCycle false",
        "cmd weather clear",
        "cmd gamemode survival",
        "cmd effect give @s minecraft:resistance infinite 255 true",
        "cmd effect give @s minecraft:regeneration infinite 255 true",
        "cmd skyabyss cinematic stop",
        "waitchunks",
        "chat clear",
        "wait 200",
        "hud off",
        "perspective back",
        "fov 70",
        "",
    ]
    for foe, kinds in FOES:
        if only and foe not in only:
            continue
        lines += [
            f"# ---- {foe} ({kinds})",
            "cmd tick rate 20",
            "cmd kill @e[type=!player]",
            "cmd tp @s 0.5 -60 0.5 180 10",
            "cmd skyabyss cinematic stop",
            "close",
            "perspective back",
            "fov 70",
            "hud off",
            "wait 10",
            f"cmd summon skyabyss:{foe} 0.5 -60 -9.5",
            "wait 10",
            "cmd tick rate 5",
            f"record {foe} {TICKS} {FPS}",
            # 主の登場の場面 (カメラが主へ寄る) を録画の間も止め続ける
            *[x for _ in range(TICKS // 40) for x in ("wait 40", "cmd skyabyss cinematic stop")],
            "recwait",
            "",
        ]
    lines += ["cmd tick rate 20", "cmd kill @e[type=!player]", ""]
    out = OUT.with_name("enemy_fx_some.txt") if only else OUT
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
