# -*- coding: utf-8 -*-
"""箱の模型の撮影の台本を書く（12/02）。1 回の起動で何体も撮る。
  python -I tools/models/mob/mob_shots.py <台本.txt> <名前> [<名前> ...]
体ごとに: 昼の前・横・背・頭の寄り → 技の途中（横から）→ 夜の前。絵の名前は <名前>_<向き>。
一覧は python -I tools/models/mob/mob_sheet.py <台本の名前> <出力.png> --prefix <名前>_
寸法（中心の高さ・離れ・頭の位置）と技は下の SPEC に足す。前は世界の +Z（Rotation 0）。
"""
import math
import sys
from pathlib import Path

# 名前: (中心の高さ, 離れ, 頭 (x, y, z), 頭の離れ, [(技, [撮る tick ...])])
SPEC = {
    'grain_rat': (0.32, 2.2, (0, 0.36, 0.5), 2.0, [('bite', [3, 6, 9, 14])]),
    'feral_dog': (0.7, 3.4, (0, 0.85, 0.65), 2.4, [('bite', [5, 10, 16]), ('howl', [12])]),
    'stray_wisp': (1.15, 2.8, (0, 1.15, 0), 2.2, [('pulse', [6, 12, 14])]),
    'bone_footman': (1.0, 4.2, (0, 1.75, 0), 2.4, [('thrust', [6, 12, 18]), ('block', [5])]),
    'bone_bowman': (1.0, 4.2, (0, 1.75, 0), 2.4, [('shoot', [8, 16, 22]), ('bash', [8])]),
    'bone_standard': (1.2, 4.8, (0, 2.0, 0), 2.6, [('sweep', [8, 14, 20]), ('plant', [14, 24])]),
    'rock_shell_beetle': (0.5, 3.6, (0, 0.4, 0.6), 2.4, [('charge', [8, 16, 19, 26])]),
    'moss_crawler': (0.35, 3.6, (0, 0.4, 0.55), 2.2, [('pounce', [4, 6, 11])]),
    'bone_gull': (0.5, 3.6, (0, 0.6, 0.45), 2.4, [('cry', [6, 14]), ('dive', [3, 7])]),
    'rib_archer': (1.0, 4.2, (0, 1.6, 0.2), 2.4, [('shoot', [6, 12, 16])]),
    'bone_hauler': (0.6, 3.6, (0, 0.6, 0.6), 2.4, [('startle', [3, 6])]),
    'moss_dead': (1.1, 4.6, (0, 1.9, 0), 2.6, [('slam', [10, 18, 22, 30]), ('spores', [14, 24, 27])]),
    'spine_hare': (0.5, 3.3, (0, 0.6, 0.45), 2.3, [('shoot', [8, 15, 19, 25])]),
}

HEAD = """world shots flat
size 1280 720
timeout 1500
render 8
clouds off
wait 40
cmd skyabyss playtest skip opening
wait 40
cmd skyabyss cinematic stop
close
cmd weather clear
cmd gamemode spectator
cmd fill -30 -61 -30 30 -61 30 minecraft:calcite destroy
fov 50
hud off
chat clear
"""


def cam(tx, ty, tz, yaw, pitch, d):
    dx, dz = -math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
    cp = math.cos(math.radians(pitch))
    x, z = tx - dx * d * cp, tz - dz * d * cp
    y = ty + d * math.sin(math.radians(pitch)) - 1.62
    return f'camera minecraft:overworld {x:.2f} {y:.2f} {z:.2f} {yaw} {pitch}'


def mob(n):
    hc, d, (hx, hy, hz), hd, anims = SPEC[n]
    F = -60.0
    o = [f'cmd kill @e[type=!minecraft:player,distance=..60]',
         f'cmd summon skyabyss:{n} 0 -60 0 {{NoAI:1b,Rotation:[0f,0f],PersistenceRequired:1b,Tags:["anim"]}}',
         'cmd time set 6000', cam(0, F + hc, 0, 140, 12, d), 'waitchunks', 'wait 80', 'chat clear', f'shot {n}_day_front',
         cam(0, F + hc, 0, -90, 6, d), 'wait 20', f'shot {n}_day_side',
         cam(0, F + hc, 0, 90, 6, d), 'wait 20', f'shot {n}_day_side2',
         cam(0, F + hc, 0, 40, 12, d), 'wait 20', f'shot {n}_day_back',
         cam(hx, F + hy, hz, 150, 8, hd), 'wait 20', f'shot {n}_day_head',
         cam(0, F + hc, 0, -90, 6, d), 'wait 20']
    for a, ticks in anims:
        o.append(f'cmd skyabyss dev anim @e[tag=anim] {a}')
        t0 = 0
        for t in ticks:
            o += [f'wait {t - t0}', f'shot {n}_{a}_{t:02d}']
            t0 = t
        o.append('wait 30')
    o += ['cmd time set 18000', cam(0, F + hc, 0, 140, 12, d), 'wait 40', f'shot {n}_night_front']
    return o


if __name__ == '__main__':
    out, names = sys.argv[1], sys.argv[2:]
    body = [f'# 箱の模型を撮る（tools/models/mob/mob_shots.py が書いた）: {" ".join(names)}', HEAD.rstrip()]
    for n in names:
        body += mob(n)
    body.append('quit')
    Path(out).write_text('\n'.join(body) + '\n', encoding='utf-8')
    print(out, len(body))
