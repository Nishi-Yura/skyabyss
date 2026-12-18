# -*- coding: utf-8 -*-
"""旅の職人（npc_artisan、砥石の荷人）のアニメ（12/02 作り直し）。
  python -I tools/models/mob/npc_artisan_anim.py      # animations/entity/npc_artisan.animation.json を書く
骨は今のまま（root・body・head・hairB・armL/R・foreL/R・legL/R・hem・prop_r（槌）・prop_l・prop_back（砥石））。頭は NpcRenderer が相手へ向ける。
腕の数値は「+ で前へ」と書き、書き出しで X の符号を返す（ゲームでは X の - が前。arms_forward_is_minus）。前のアニメは tools/sources/anim_retired/ に残す。
  idle（4 秒）: 息と重心の移し。右手の槌で左の掌を二度軽く叩く。背の砥石は胴より少し遅れて揺れる。
  walk（1 秒）: 荷の重さで少し前のめり。左手は振り、槌の右手は小さく。砥石は一歩ごとに弾む。
  talk（3 秒）: 左手の身ぶり、ひと回りに一度槌で相手を指す。重心を左右へ。
"""
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'src/main/resources/assets/skyabyss/animations/entity/npc_artisan.animation.json'
KEEP = ROOT / 'tools/sources/anim_retired/npc_artisan.animation.json'


def kf(*pts):
    return {f'{t:.2f}': {'vector': list(v), 'easing': 'easeInOutSine'} for t, v in pts}


def s(amp, w, ph=0, base=0):
    return f'{base}+math.sin(query.anim_time*{w}+{ph})*{amp}'


def idle():
    w = 90   # 4 秒で一周
    return {'loop': True, 'animation_length': 4.0, 'bones': {
        'body': {'position': [0, s(0.18, w), 0], 'rotation': [s(0.6, w), 0, s(1.2, w / 2)]},
        'hem': {'rotation': [s(1.2, w, 60), 0, 0]},
        'hairB': {'rotation': [s(2.0, w, 120), 0, 0]},
        'prop_back': {'rotation': [s(1.4, w, 70), 0, s(1.6, w / 2, 50)]},
        # 左手は掌を上へ（肘を曲げて前へ）。右手の槌で 2 回叩く（2.2 秒と 2.7 秒）
        'armL': {'rotation': kf((0, [14, 0, -4]), (2.0, [16, 0, -4]), (2.2, [18, 0, -4]), (2.7, [18, 0, -4]), (3.2, [14, 0, -4]), (4.0, [14, 0, -4]))},
        'foreL': {'rotation': kf((0, [40, 0, 0]), (2.0, [44, 0, 0]), (2.2, [46, 0, 0]), (3.2, [40, 0, 0]), (4.0, [40, 0, 0]))},
        'armR': {'rotation': kf((0, [6, 0, 4]), (1.8, [20, 0, 8]), (2.05, [34, 0, 14]), (2.2, [26, 0, 12]), (2.5, [34, 0, 14]), (2.7, [26, 0, 12]),
                                (3.2, [10, 0, 6]), (4.0, [6, 0, 4]))},
        'foreR': {'rotation': kf((0, [10, 0, 0]), (1.8, [40, 0, 0]), (2.05, [56, 0, 0]), (2.2, [40, 0, 0]), (2.5, [56, 0, 0]), (2.7, [40, 0, 0]),
                                 (3.2, [16, 0, 0]), (4.0, [10, 0, 0]))},
    }}


def walk():
    w = 360
    return {'loop': True, 'animation_length': 1.0, 'bones': {
        'legL': {'rotation': [s(24, w), 0, 0]},
        'legR': {'rotation': [s(-24, w), 0, 0]},
        'body': {'position': [0, f'math.abs(math.sin(query.anim_time*{w}))*0.5', 0], 'rotation': [4, s(2.5, w), 0]},
        'hem': {'rotation': [s(3.0, w * 2, 30, 3), 0, 0]},
        'hairB': {'rotation': [s(3.0, w * 2, 60, 5), 0, 0]},
        'armL': {'rotation': [s(-20, w), 0, -3]},
        'foreL': {'rotation': [s(-8, w, 30, 12), 0, 0]},
        'armR': {'rotation': [s(6, w, 0, 8), 0, 4]},
        'foreR': {'rotation': [24, 0, 0]},
        # 砥石: 一歩ごとに少し遅れて弾む
        'prop_back': {'rotation': [s(3.5, w * 2, 80, 2), s(2.0, w, 40), 0], 'position': [0, f'math.abs(math.sin(query.anim_time*{w}+40))*0.35', 0]},
    }}


def talk():
    w = 120   # 3 秒で一周
    return {'loop': True, 'animation_length': 3.0, 'bones': {
        'body': {'position': [0, s(0.15, w), 0], 'rotation': [s(1.4, w, 0, 1.5), s(4, w / 2), s(1.5, w / 2, 90)]},
        'hem': {'rotation': [s(1.0, w, 40), 0, 0]},
        'hairB': {'rotation': [s(1.6, w, 90), 0, 0]},
        'prop_back': {'rotation': [s(1.2, w, 60), 0, s(1.4, w / 2, 120)]},
        # 左手の身ぶり（開いた掌を前へ出して戻す）
        'armL': {'rotation': kf((0, [8, 0, -4]), (0.4, [34, 0, -10]), (0.9, [30, 0, -14]), (1.3, [10, 0, -4]), (2.3, [8, 0, -4]), (3.0, [8, 0, -4]))},
        'foreL': {'rotation': kf((0, [10, 0, 0]), (0.4, [48, 0, 0]), (0.9, [40, 0, 6]), (1.3, [14, 0, 0]), (3.0, [10, 0, 0]))},
        # 槌で相手を指す（1.6〜2.4 秒）
        'armR': {'rotation': kf((0, [6, 0, 4]), (1.4, [8, 0, 4]), (1.75, [52, 0, 6]), (2.2, [50, 0, 6]), (2.6, [10, 0, 4]), (3.0, [6, 0, 4]))},
        'foreR': {'rotation': kf((0, [8, 0, 0]), (1.4, [12, 0, 0]), (1.75, [16, 0, 0]), (2.2, [14, 0, 0]), (2.6, [10, 0, 0]), (3.0, [8, 0, 0]))},
    }}


ARMS = ('armL', 'armR', 'foreL', 'foreR')


def arms_forward_is_minus(a):
    """腕を前へ出すのは X の -（ゲームで撮って確かめた。前のアニメの + は腕が後ろへ行っていた）。上の数値は + で書いたので符号を返す"""
    for bone in ARMS:
        r = a['bones'].get(bone, {}).get('rotation')
        if isinstance(r, dict):
            for k in r.values():
                k['vector'][0] = -k['vector'][0]
        elif isinstance(r, list) and isinstance(r[0], (int, float)):
            r[0] = -r[0]
        elif isinstance(r, list):
            r[0] = f'-({r[0]})'
    return a


if __name__ == '__main__':
    if not KEEP.exists():
        KEEP.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(OUT, KEEP)
    out = {'format_version': '1.8.0', 'animations': {f'animation.artisan.{k}': arms_forward_is_minus(f()) for k, f in (('idle', idle), ('walk', walk), ('talk', talk))}}
    OUT.write_text(json.dumps(out, indent=1), encoding='utf-8')
    print(len(out['animations']), 'animations ->', OUT.name)
