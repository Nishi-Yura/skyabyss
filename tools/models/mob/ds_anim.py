# -*- coding: utf-8 -*-
"""影の王 v2（這う影の王）のアニメ書き直し（12/03）。背の刃（crown）と床の手（arm・fore）の動きだけ直す。
  python -I tools/models/mob/ds_anim.py
待機は 3 秒で継ぎ目なし: 刃は 3 秒で開閉（z 回しの正弦）+ 上下、手は 1.5 秒周期で床を這うように前後・指が浮く。胴は 3 秒で呼吸。
歩きは 1.5 秒の倍数。攻撃（0.5 秒）は右手を持ち上げて引き、床へ叩きつける。頭と胴は前へ突っ込み、刃は一瞬開く。
手は支点が肩の高さにあるので回さず position で動かす（回すと大きな弧になる）。
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
P = ROOT / 'src/main/resources/assets/skyabyss/animations/entity/king_shadow.animation.json'
T = 'query.anim_time'


def kf(pairs, easing='easeInOutSine'):
    return {f'{t:.4f}': {'vector': v, 'easing': e if e else easing} for t, v, e in pairs}


def attack_body(ln):
    t1, t2, t3 = ln * 0.3, ln * 0.5, ln * 0.64
    E = 'easeOutQuad'
    Z = [0, 0, 0]
    return {
        'arm_r': {'position': kf([(0, Z, None), (t1, [2, 9, 8], E), (t2, [-3, -1, -16], 'easeInQuad'), (t3, [-3, -1, -15], 'linear'), (ln, Z, 'easeInOutSine')])},
        'fore_r': {'position': kf([(0, Z, None), (t1, [0, 2, 3], E), (t2, [0, -1, -6], 'easeInQuad'), (ln, Z, 'easeInOutSine')]),
                   'rotation': kf([(0, Z, None), (t1, [-3, 0, 0], E), (t2, [4, 0, 0], 'easeInQuad'), (ln, Z, 'easeInOutSine')])},
        'arm_l': {'position': kf([(0, Z, None), (t2, [2, 2, -5], 'easeInQuad'), (ln, Z, 'easeInOutSine')])},
        'chest': {'rotation': kf([(0, Z, None), (t1, [-8, -14, 0], E), (t2, [16, 12, 0], 'easeInQuad'), (t3, [14, 10, 0], 'linear'), (ln, Z, 'easeInOutSine')])},
        'head': {'rotation': kf([(0, Z, None), (t1, [-10, -8, 0], E), (t2, [14, 8, 0], 'easeInQuad'), (ln, Z, 'easeInOutSine')])},
        'crown': {'position': kf([(0, Z, None), (t1, [0, 3, 2], E), (t2, [0, 1, -4], 'easeInQuad'), (ln, Z, 'easeInOutSine')]),
                  'rotation': kf([(0, Z, None), (t1, [-6, 0, 0], E), (t2, [10, 0, 0], 'easeInQuad'), (ln, Z, 'easeInOutSine')])},
    }


def main():
    d = json.loads(P.read_text(encoding='utf-8'))
    A = d['animations']
    for key, v in A.items():
        k = key.split('.')[-1]
        if not key.startswith('animation.king_shadow.'):
            continue
        b = v.setdefault('bones', {})
        ln = float(v.get('animation_length', 1.0))
        if k == 'idle':
            c = b.setdefault('crown', {})
            c['rotation'] = [f'math.sin({T} * 120) * 3', 0, f'math.sin({T} * 120 + 40) * 5']
            c['position'] = [0, f'math.sin({T} * 120) * 1.2', 0]
            for s, nm in ((-1, 'l'), (1, 'r')):
                ph = 0 if s < 0 else 180
                a = b.setdefault(f'arm_{nm}', {})
                a['rotation'] = [0, 0, 0]
                a['position'] = [f'math.sin({T} * 240 + {ph}) * 1.6', f'math.sin({T} * 240 + {ph} + 90) * 0.8', f'math.sin({T} * 240 + {ph}) * 2.0']
                f = b.setdefault(f'fore_{nm}', {})
                f['rotation'] = [f'math.sin({T} * 240 + {ph + 90}) * 1.5', 0, 0]
            for i in range(14):  # 触手: 輪に沿って位相をずらし、3 秒で継ぎ目なし
                b.setdefault(f'sw_train{i}', {})['rotation'] = [f'math.sin({T} * 120 + {i * 26}) * 5', 0, f'math.sin({T} * 240 + {i * 26 + 70}) * 5']
            ch = b.setdefault('chest', {})
            ch['rotation'] = [f'math.sin({T} * 120) * 1.6', 0, 0]
        elif k == 'walk':
            c = b.setdefault('crown', {})
            c['rotation'] = [0, 0, f'math.sin({T} * 240) * 6']
            c['position'] = [0, f'math.sin({T} * 240) * 1.0', 0]
            for i in range(14):
                b.setdefault(f'sw_train{i}', {})['rotation'] = [f'math.sin({T} * 240 + {i * 26}) * 9', 0, f'math.sin({T} * 480 + {i * 26 + 70}) * 6']
        elif k == 'attack':
            b.update(attack_body(ln))
    P.write_text(json.dumps(d, indent=1), encoding='utf-8')
    print('ok', len(A))


if __name__ == '__main__':
    main()
