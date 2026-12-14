# -*- coding: utf-8 -*-
"""主・王・敵 1 体のメッシュをゲームで撮る台本を書く（12/04）。

  python -I tools/models/mob/lord_shots.py <型> <札> [--cmd "skyabyss abyss boss {n} 0 - 40 9"] [--dist 11] [--eye 2.5]
  → tools/shots/mob_mesh_<型>_<札>.txt。撮るのは day_front・day_side・day_side2・day_back・day_head・mid・night_front・idle0〜3。
  流す: ./gradlew runShots -Pscript=tools/shots/mob_mesh_<型>_<札>.txt（同時に 1 つだけ、裏で）
  一覧: python -I tools/models/mob/mob_sheet.py mob_mesh_<型>_<札> <出力.png> --prefix <札>_
`-` の湧き位置はカメラ基準なので、湧かせる前にカメラを 0.5 -59 12.5 180 -6 へ戻す。
"""
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ap = argparse.ArgumentParser()
ap.add_argument('name')
ap.add_argument('tag')
ap.add_argument('--cmd', default='skyabyss abyss boss {n} 0 - 40 9')
ap.add_argument('--dist', type=float, default=11.0)
ap.add_argument('--eye', type=float, default=2.5, help='足もとからのカメラの高さ（ブロック）')
ap.add_argument('--head', default=None, help='頭の寄りのカメラ（x y z yaw pitch）。省くと camerahead（ゲームの中の当たりの箱から頭の前へ置く）')
ap.add_argument('--headbone', default=None, help='頭の骨の名前。--mscale と組で、頭の寄りのカメラを骨の支点から置く')
ap.add_argument('--mscale', type=float, default=2.0, help='描画の倍率（GuardRenderers の LowPolyGeoRenderer の数）')
ap.add_argument('--hdist', type=float, default=3.5, help='頭の寄りのカメラの距離（ブロック）')
ap.add_argument('--base', type=float, default=-60.0, help='足もとの高さ。-60 以外なら草の足場を敷く（CloudMob は高さ 20 より下で消える）')
ap.add_argument('--extra', default='', help='湧かせた後に流す命令（; 区切り、空白は +）。例: setblock+0+-59+3+minecraft:light[level=15]（光で姿を見せる敵）')
ap.add_argument('--anims', default='', help='撮る動き（カンマ区切り）。skyabyss dev anim で流し 6・12・20 tick 後に撮る')
a = ap.parse_args()
if a.headbone:
    import json
    geo = json.loads((ROOT / ('src/main/resources/assets/skyabyss/geo/entity/%s_lowpoly.geo.json' % a.name)).read_text(encoding='utf-8'))
    bones = geo['minecraft:geometry'][0]['bones']
    pv = [b['pivot'] for b in bones if b['name'] == a.headbone][0]
    s = a.mscale / 16.0
    hy, hz = a.base + pv[1] * s, 3.5 - pv[2] * s
    a.head = '0.5 %.2f %.2f 180 %d' % (hy + 0.2 * a.mscale - 1.62, hz + a.hdist, 4)  # camera y is the feet (eye = +1.62)
t = a.tag
y = a.base + a.eye - 1.62
B = a.base
a.cmd = a.cmd.replace('+', ' ')  # mesh_shoot.sh の 1 体の指定は空白で切るので、空白は + で書く
a.cmd = a.cmd.replace(' -60 ', ' %g ' % B)
D = a.dist
cz = 3.5  # 湧く位置（カメラ 12.5 から 9 ブロック先）
L = ['# %s %s: lowpoly mesh check' % (a.name, t), 'world mob_mesh_lords flat', 'size 1280 720', 'timeout 1800', 'render 8',
     'clouds off', 'wait 40', 'cmd skyabyss playtest skip opening', 'wait 60', 'cmd skyabyss cinematic stop',
     'cmd gamemode spectator', 'cmd time set noon', 'cmd gamerule doDaylightCycle false', 'cmd gamerule doMobSpawning false',
     'hud off', 'chat clear', 'camera 0.5 %g 12.5 180 -6' % (B + 1), 'waitchunks 300', 'wait 100',
     'cmd kill @e[type=!minecraft:player]', 'wait 10', 'cmd kill @e[type=!minecraft:player]', 'wait 10',
     'camera 0.5 %g 12.5 180 -6' % (B + 1), 'wait 10',
     'cmd ' + a.cmd.format(n=a.name),
     'cmd summon minecraft:zombie %.1f %g %.1f {NoAI:1b,Rotation:[180f,0f],PersistenceRequired:1b}' % (-3.5, B, cz - 1.0)]
L += ['cmd ' + c.strip().replace('+', ' ') for c in a.extra.split(';') if c.strip()]
if B != -60.0:  # 足場（湧かせる前に敷く）
    i = L.index('cmd ' + a.cmd.format(n=a.name))
    L[i:i] = ['cmd fill -24 %d -24 24 %d 24 minecraft:grass_block' % (B - 1, B - 1), 'wait 10']
views = [('day_front', 0.5, cz + D, 180), ('day_side', 0.5 + D * 0.72, cz + D * 0.72, 135), ('day_side2', 0.5 - D, cz, 270),
         ('day_back', 0.5, cz - D, 0)]
for nm, x, z, yaw in views:
    L += ['camera %.1f %.2f %.1f %d -4' % (x, y, z, yaw), 'wait %d' % (60 if nm == 'day_front' else 12), 'shot %s_%s' % (t, nm)]
L += [('camera ' + a.head) if a.head else 'camerahead', 'wait 10', 'shot %s_day_head' % t]
L += ['camera 0.5 %.2f %.1f 180 -2' % (y + 0.5, cz + D * 2.4), 'wait 10', 'shot %s_mid' % t]
L += ['cmd time set midnight', 'camera 0.5 %.2f %.1f 180 -4' % (y, cz + D), 'wait 30', 'shot %s_night_front' % t, 'cmd time set noon']
L += ['camera %.1f %.2f %.1f 135 -4' % (0.5 + D * 0.72, y, cz + D * 0.72), 'wait 10']
for i in range(4):
    L += ['shot %s_idle%d' % (t, i), 'wait 15']
SEL = '@e[type=!minecraft:player,type=!minecraft:zombie]'
for an in [x for x in a.anims.split(',') if x]:
    L += ['camera %.1f %.2f %.1f 135 -4' % (0.5 + D * 0.72, y, cz + D * 0.72), 'wait 20', 'cmd skyabyss dev anim %s %s' % (SEL, an)]
    last = 0
    for tck in (6, 12, 20):
        L += ['wait %d' % (tck - last), 'shot %s_anim_%s_%d' % (t, an, tck)]
        last = tck
    L += ['wait 40']
out = ROOT / 'tools/shots' / ('mob_mesh_%s_%s.txt' % (a.name, t))
out.write_text('\n'.join(L) + '\n', encoding='utf-8')
print(out)
