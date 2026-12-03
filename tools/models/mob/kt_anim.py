# -*- coding: utf-8 -*-
"""雷の王 v2（避雷針の林の王）のアニメ書き直し（12/03）。浮く冠（crown）と浮く手（arm・fore）の動きだけ直す。
  python -I tools/models/mob/ks_anim.py
待機は 3 秒で継ぎ目なし: 冠は 3 秒で 1 周（anim_time*120）+ ゆっくり上下、手は 1.5 秒周期で上下して冠と周期をずらす。
歩きは 1.5 秒の倍数（冠は 1.5 秒で 1 周）。攻撃（0.5 秒）は右手を後ろ上へ引いて前へ突き出し、冠が一瞬持ち上がる。
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
P = ROOT / 'src/main/resources/assets/skyabyss/animations/entity/king_storm.animation.json'
T = 'query.anim_time'


def kf(pairs, easing='easeInOutSine'):
    return {f'{t:.4f}': {'vector': v, 'easing': e if e else easing} for t, v, e in pairs}


def attack_body(ln):
    t1, t2, t3 = ln * 0.3, ln * 0.5, ln * 0.64
    E = 'easeOutQuad'
    return {
        'arm_r': {'rotation': kf([(0, [0, 0, 0], None), (t1, [-35, 0, -25], E), (t2, [75, 0, 28], 'easeInQuad'), (t3, [70, 0, 26], 'linear'), (ln, [0, 0, 0], 'easeInOutSine')]),
                  'position': kf([(0, [0, 0, 0], None), (t1, [0, 4, 6], E), (t2, [-6, -2, -12], 'easeInQuad'), (t3, [-6, -2, -11], 'linear'), (ln, [0, 0, 0], 'easeInOutSine')])},
        'fore_r': {'rotation': kf([(0, [0, 0, 0], None), (t1, [-20, 0, 0], E), (t2, [45, 0, 0], 'easeInQuad'), (ln, [0, 0, 0], 'easeInOutSine')])},
        'arm_l': {'rotation': kf([(0, [0, 0, 0], None), (t1, [10, 0, 6], E), (t2, [-12, 0, -4], 'easeInQuad'), (ln, [0, 0, 0], 'easeInOutSine')]),
                  'position': kf([(0, [0, 0, 0], None), (t2, [0, 1.5, -2], 'easeInQuad'), (ln, [0, 0, 0], 'easeInOutSine')])},
        'chest': {'rotation': kf([(0, [0, 0, 0], None), (t1, [-6, -20, 0], E), (t2, [14, 18, 0], 'easeInQuad'), (t3, [12, 16, 0], 'linear'), (ln, [0, 0, 0], 'easeInOutSine')])},
        'head': {'rotation': kf([(0, [0, 0, 0], None), (t1, [-10, -8, 0], E), (t2, [14, 10, 0], 'easeInQuad'), (ln, [0, 0, 0], 'easeInOutSine')])},
        'crown': {'position': kf([(0, [0, 0, 0], None), (t1, [0, 3, 0], E), (t2, [0, 1, -3], 'easeInQuad'), (ln, [0, 0, 0], 'easeInOutSine')])},
    }


def main():
    d = json.loads(P.read_text(encoding='utf-8'))
    A = d['animations']
    for key, v in A.items():
        k = key.split('.')[-1]
        b = v.setdefault('bones', {})
        ln = float(v.get('animation_length', 1.0))
        if k == 'idle':
            c = b['crown']
            c['rotation'] = [0, f'{T} * 120', 0]
            c['position'] = [0, f'math.sin({T} * 120) * 1.2', 0]
            for s, nm in ((-1, 'l'), (1, 'r')):
                ph = 0 if s < 0 else 180
                b[f'arm_{nm}']['rotation'] = [f'math.sin({T} * 240 + {ph}) * 3', 0, f'math.sin({T} * 120 + {ph}) * {-2 * s}']
                b[f'arm_{nm}']['position'] = [0, f'math.sin({T} * 240 + {ph}) * 1.2', 0]
                b[f'fore_{nm}']['rotation'] = [f'math.sin({T} * 240 + {ph + 90}) * 5', 0, 0]
        elif k == 'walk':
            b.setdefault('crown', {})['rotation'] = [0, f'{T} * 240', 0]
            b['crown']['position'] = [0, f'math.sin({T} * 240) * 1.0', 0]
        elif k == 'attack':
            b.update(attack_body(ln))
    P.write_text(json.dumps(d, indent=1), encoding='utf-8')
    print('ok', len(A))


if __name__ == '__main__':
    main()
