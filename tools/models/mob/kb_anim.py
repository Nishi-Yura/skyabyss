# -*- coding: utf-8 -*-
"""骨の王 v2（背骨の蛇王）のアニメの sw_rib0〜9 を、背の肋の扇の動きに書き直す（12/03）。
  python -I tools/models/mob/kb_anim.py
sw_rib の支点は扇の中心（kb_layout.FAN）。扇の向き a_i = -81 + 18i 度（+ が +X 側）。rz に sgn を掛けると外へ開く。
待機（idle）は 3 秒で継ぎ目なし（anim_time*120 だけ）。ほかの骨のアニメはそのまま。
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

ROOT = Path(__file__).resolve().parents[3]
P = ROOT / 'src/main/resources/assets/skyabyss/animations/entity/king_bone.animation.json'
T = 'query.anim_time'
N = 10


def sgn(i):
    import kb_layout
    a = kb_layout.FAN_ANG[i] if i < len(kb_layout.FAN_ANG) else 0
    return 1 if a > 0 else -1


def kf(pairs, easing='easeInOutSine'):
    return {f'{t:.4f}': {'vector': v, 'easing': e if e else easing} for t, v, e in pairs}


def windup(i):
    s = sgn(i)
    return {'rotation': kf([(0, [0, 0, 0], None), (0.4, [4, 0, -4 * s], None), (1.3, [-10, 0, 16 * s], 'easeOutCubic'),
                            (2.0, [-12, 0, 18 * s], 'easeInOutSine')]),
            'position': kf([(0, [0, 0, 0], None), (1.3, [0, 2.0, 0], 'easeOutCubic'), (2.0, [0, 2.2, 0], None)])}


def strike(i):
    s = sgn(i)
    return {'rotation': kf([(0, [-12, 0, 18 * s], None), (0.12, [-38, 0, 6 * s], 'easeInQuad'), (0.5, [8, 0, -3 * s], 'easeOutCubic'),
                            (1.2, [0, 0, 0], 'easeInOutSine')]),
            'position': kf([(0, [0, 2.2, 0], None), (0.12, [0, -1.0, -1.5], 'easeInQuad'), (1.2, [0, 0, 0], None)])}


def pulse(i, amp, ln):
    s = sgn(i)
    return {'rotation': kf([(0, [0, 0, 0], None), (ln * 0.3, [-4, 0, amp * s], 'easeOutCubic'), (ln, [0, 0, 0], None)])}


def snap(i, ln):
    """攻撃: 溜めで外へ開き、打つ瞬間に前へ振り、戻る"""
    s = sgn(i)
    return {'rotation': kf([(0, [0, 0, 0], None), (ln * 0.3, [6, 0, 8 * s], 'easeOutQuad'), (ln * 0.5, [-26, 0, 2 * s], 'easeInQuad'),
                            (ln, [0, 0, 0], 'easeOutCubic')])}


def attack_body(ln):
    """攻撃（0.5 秒）の体と浮く右手: 右手を後ろ上へ引き（溜め）、前へ突き出して爪を握り、戻る。左手は少し添える"""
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
    }


def hurt(i):
    k = 6 if i % 2 else -6
    return {'rotation': kf([(0, [0, 0, 0], None), (0.06, [3, 0, k], 'easeOutQuad'), (0.3, [0, 0, 0], None)])}


def death(i):
    s = sgn(i)
    j = 1 + (i % 3) * 0.15
    return {'rotation': kf([(0, [0, 0, 0], None), (0.7, [6, 0, 20 * s], 'easeOutCubic'), (1.5, [30 * j, 0, 60 * s * j], 'easeInQuad'),
                            (2.2, [40 * j, 0, 80 * s * j], 'easeOutQuad')]),
            'position': kf([(0, [0, 0, 0], None), (1.5, [0, -6, 2], 'easeInQuad'), (2.2, [0, -10, 3], None)])}


def phase(i):
    return {'rotation': ['0', '0', f'math.sin({T}*360+{i * 36})*12*math.sin({T}*90)'],
            'position': [0, f'math.sin({T}*90)*2.5', 0]}


def loop(i, per):
    return {'rotation': [f'math.sin({T}*{per}+{i * 36 + 90})*2', 0, f'math.sin({T}*{per}+{i * 36})*3.2'],
            'position': [0, f'math.sin({T}*{per}+{i * 36 + 90})*0.8', 0]}


def main():
    d = json.loads(P.read_text(encoding='utf-8'))
    A = d['animations']
    for key, v in A.items():
        k = key.split('.')[-1]
        bones = v.setdefault('bones', {})
        ln = float(v.get('animation_length', 1.0))
        for i in range(N):
            if k == 'idle':
                ch = loop(i, 120)
            elif k == 'walk':
                ch = loop(i, 240)
            elif k.startswith('windup_'):
                ch = windup(i)
            elif k.startswith('strike_'):
                ch = strike(i)
            elif k in ('telegraph', 'heat'):
                ch = pulse(i, 10, ln)
            elif k in ('attack', 'mirror'):
                ch = snap(i, ln)
            elif k == 'hurt':
                ch = hurt(i)
            elif k == 'death':
                ch = death(i)
            elif k == 'phase':
                ch = phase(i)
            else:
                continue
            bones[f'sw_rib{i}'] = ch
        if k == 'attack':
            bones.update(attack_body(ln))
    P.write_text(json.dumps(d, indent=1), encoding='utf-8')
    print('ok', len(A))


if __name__ == '__main__':
    main()
