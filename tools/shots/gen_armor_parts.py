# -*- coding: utf-8 -*-
"""防具の組ごとに、4 部位それぞれを防具立てで前・斜め・後ろからアップで撮る台本を書く（清書の見直し用）。
  python -I tools/shots/gen_armor_parts.py <台本の出力> [--parts=helmet,boots] <組> [組 ...]
  ./gradlew runShots --offline --no-daemon -Pscript=<台本> -PshotsName=<名前>
"""
import sys

HEAD = """world shots flat
size 960 720
timeout 4000
render 8
clouds off
wait 100
cmd skyabyss cinematic stop
wait 10
cmd skyabyss cinematic stop
cmd time set noon
cmd weather clear
cmd gamemode spectator
cmd fill -20 -61 -20 20 -61 20 minecraft:smooth_basalt destroy
cmd kill @e[type=!minecraft:player,distance=..64]
hud off
armortier auto
armorlevel 0
"""
# 部位: (ArmorItems の位置, カメラ y, z, 見下ろし)
PART = {
    'helmet': (3, -59.4, 2.6, 5),
    'chestplate': (2, -60.5, 2.4, 4),
    'leggings': (1, -61.0, 2.4, 4),
    'boots': (0, -61.4, 1.9, 6),
}
ANG = [('front', 0), ('q34', 35), ('back', 165)]

out, sets = sys.argv[1], sys.argv[2:]
if sets and sets[0].startswith('--parts='):  # 例: --parts=helmet,boots
    keep = sets.pop(0).split('=', 1)[1].split(',')
    PART = {k: v for k, v in PART.items() if k in keep}
L = [HEAD]
first = True
def stand(rot, items):
    L.append('cmd kill @e[type=minecraft:armor_stand]')
    L.append('cmd summon armor_stand 0 -60 0 {ShowArms:1b,NoBasePlate:1b,Rotation:[%sf,0f],ArmorItems:[%s]}' % (rot, ','.join(items)))


# 裸の防具立て (差を取って防具だけを切り抜くため)
for part, (slot, cy, cz, pitch) in PART.items():
    L.append(f'camera minecraft:overworld 0 {cy} {cz} 180 {pitch}')
    for name, rot in ANG:
        stand(rot, ['{}'] * 4)
        if first:
            L.append('waitchunks')
            first = False
        L.append('wait 20')
        L.append(f'shot empty__{part}__{name}')
for s in sets:
    for part, (slot, cy, cz, pitch) in PART.items():
        items = ['{}'] * 4
        items[slot] = '{id:"skyabyss:%s_%s",count:1}' % (s, part)
        L.append(f'camera minecraft:overworld 0 {cy} {cz} 180 {pitch}')
        for name, rot in ANG:
            stand(rot, items)
            L.append('wait 20')
            L.append(f'shot {s}__{part}__{name}')
open(out, 'w', encoding='utf-8', newline='\n').write('\n'.join(L) + '\n')
print(out, len(sets) * len(PART) * len(ANG), 'shots')
