# -*- coding: utf-8 -*-
"""敵を 1 回の起動で全部撮る: 1 体ずつ出して斜め前と斜め後ろを撮り、1 枚の一覧にまとめる（12/23）。

    python -X utf8 tools/shots/foe_lineup.py script <台本.txt> [名前 ...]      # 名前なし = 敵の全部（心臓を除く）
    bash tools/dev/mc_run.sh runShots -Pscript=<台本.txt>
    python -X utf8 tools/shots/foe_lineup.py sheet <台本.txt> <出力.png> [1 枚の数]

距離はメッシュの寸法から決める。段の形 `<名前>_s1` は abyss_stage、主と王は `/skyabyss abyss boss` で出す。"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'tools/sheets')]
LOW = ROOT / 'src/main/resources/assets/skyabyss/lowpoly'
HEAD = """world mob_mesh_lords flat
size 960 720
timeout 1500
render 6
clouds off
wait 40
cmd skyabyss playtest skip opening
wait 60
cmd skyabyss cinematic stop
cmd gamemode spectator
cmd time set noon
cmd gamerule doDaylightCycle false
cmd gamerule doMobSpawning false
hud off
chat clear
camera 0.5 -58 9.5 180 5
waitchunks 300
wait 100
cmd kill @e[type=!minecraft:player]
wait 10
"""


def box(n):
    d = json.loads((LOW / (n + '.json')).read_text(encoding='utf-8'))
    V = [v for b in d['bones'].values() for v in b['vertices']]
    for f in LOW.glob(n + '__*.json'):
        pass
    a = [min(v[i] for v in V) / 16 for i in range(3)]
    b = [max(v[i] for v in V) / 16 for i in range(3)]
    return a, b


def script(out, names):
    import foe_sheet
    names = names or [n for n in foe_sheet.foes() if '_heart_p' not in n]
    L = ['# foe_lineup', HEAD.rstrip()]
    import math
    SCALES = scales()
    F, N = 100, 6  # 高い所の床（地面の近くでは姿を消す敵がいる）。6 つの床を順に使い、前の 1 体は次の床へ移ってから消す（消えるときの煙が写らない）
    for i in range(N):
        L += ['camera %.1f %d 8 180 10' % (i * 40 + .5, F + 2), 'waitchunks 200', 'cmd fill %d %d -9 %d %d 9 minecraft:stone' % (i * 40 - 9, F - 1, i * 40 + 9, F - 1)]
    for i, n in enumerate(names):
        a, b = box(n)
        h, w = b[1] - a[1], max(b[0] - a[0], b[2] - a[2], .6)
        spot = lambda j: (0, 2, 4, 5, 3, 1)[j % N] * 40  # 隣どうしを 80 より離さない（遠いと前の 1 体が読み込みの外で消せない）
        x = spot(i) + .5
        nbt = 'NoAI:1b,Tags:["anim"],Rotation:[0f,0f],PersistenceRequired:1b'
        e = n[6:] if n.startswith('abyss_') else n
        L.append('camera %.1f %.1f 9.5 180 0' % (x, F + 1.6))
        boss = re.match(r'(king_[a-z]+)_c(\d)$|(lord_[a-z]+)$', n)
        k = (2.0 if boss[3] else 1.6 + .5 * int(boss[2])) if boss else 1.0
        if boss:  # 主と王は専用の命令で置く（人の 9 先。1.6〜2 倍に描かれる）
            L += ['wait 3', 'cmd skyabyss abyss boss %s %s - 40 9' % (boss[1] or boss[3], boss[2] or 0)]
        elif n == 'watcher':
            L.append('watcher %.1f %d 0.5 0' % (x, F))
        else:
            m = re.match(r'(.+)_s([1-3])$', e)
            if m:
                nbt = 'abyss_stage:%d,abyss_y:%dd,' % (int(m[2]) + (e == n), F) + nbt  # 深淵の 9 種は s1〜s3 が段 1〜3、ほかは元の形が段 1
                e = m[1]
            L.append('cmd summon skyabyss:%s %.1f %d 0.5 {%s}' % (e, x, F, nbt))
        if i:  # 奈落へ飛ばして消す（kill だと、離れた床では倒れる動きが止まって残る）
            L.append('cmd execute as @e[type=!minecraft:player,x=%d,y=%d,z=-20,dx=39,dy=40,dz=40] at @s run tp @s ~ -300 ~' % (spot(i - 1) - 20, F - 10))
        if not boss:
            k = SCALES.get(re.sub(r'_s\d$', '', n), 1.0)
        h, w = h * k, w * k
        dist = min(max(h * 1.0, w * .85) + w * .3 + .4, 44)  # 遠すぎると敵が描かれない
        cy = F + (a[1] + b[1]) / 2 * k
        y = max(cy + dist * .22, F + .4) - 1.62
        pit = math.degrees(math.atan2(y + 1.62 - cy, dist))
        L += ['wait %d' % (60 if boss else 8), 'camera %.2f %.2f %.2f 145 %.1f' % (x + dist * .57, y, .5 + dist * .82, pit), 'wait 10', 'shot %s__f' % n,
              'camera %.2f %.2f %.2f -35 %.1f' % (x - dist * .57, y, .5 - dist * .82, pit), 'wait 3', 'shot %s__b' % n]
    L.append('quit')
    Path(out).write_text('\n'.join(L) + '\n', encoding='utf-8')
    print(len(names), 'foes ->', out)


def scales():
    """描く倍率 (LowPolyGeoRenderer の登録から読む)"""
    out = {'heart_warden': 1.35, 'shell_octopus': 2.0}  # 専用の描き手。心臓の番は灯りの外なので錠だけ写る（全身は深淵を建てて dev lamp。abyss_boss_moves2.txt）
    for f in (ROOT / 'src/main/java').rglob('*Render*.java'):
        for m in re.finditer(r'LowPolyGeoRenderer<[^>]*>\(\w+, "(\w+)", ([\d.]+)f', f.read_text(encoding='utf-8')):
            out[m[1]] = float(m[2])
        for m in re.finditer(r'\.([A-Z_]+)\.get\(\), \w+ -> new Foe<>\(\w+, [^,]+, [\d.]+f, ([\d.]+)f', f.read_text(encoding='utf-8')):
            out[m[1].lower()] = float(m[2])
    return out


def sheet(src, out, per):
    from PIL import Image, ImageDraw
    names = re.findall(r'^shot (.+)__f$', Path(src).read_text(encoding='utf-8'), re.M)
    D = next((ROOT / 'run/shots' / Path(src).stem).rglob('shots.log')).parent
    W, H = 232, 220
    n = 0
    for at in range(0, len(names), per):
        part = names[at:at + per]
        cols = 4
        im = Image.new('RGB', (cols * W * 2, -(-len(part) // cols) * (H + 14)), (20, 22, 30))
        dr = ImageDraw.Draw(im)
        for i, nm in enumerate(part):
            x, y = i % cols * W * 2, i // cols * (H + 14)
            dr.text((x + 3, y + 1), nm, fill=(240, 240, 240))
            for j, s in enumerate('fb'):
                p = D / ('%s__%s.png' % (nm, s))
                if p.exists():
                    q = Image.open(p).convert('RGB')
                    c = (q.width - q.height * W / H) / 2
                    im.paste(q.crop((int(c), 0, int(q.width - c), q.height)).resize((W - 2, H), Image.LANCZOS), (x + j * W, y + 13))
                    n += 1
        f = Path(out).with_name(Path(out).stem + ('_%02d' % (at // per + 1) if len(names) > per else '') + '.png')
        im.save(f)
        print(f)
    print(n, 'shots')


if __name__ == '__main__':
    if sys.argv[1] == 'script':
        script(sys.argv[2], sys.argv[3:])
    else:
        sheet(sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 24)
