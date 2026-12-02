# -*- coding: utf-8 -*-
"""灰被りの屑（ash_husk）の箱の模型（12/02、手順 1 のラフ。組 ember01）。
  python -I tools/models/mob/ash_husk_final.py <出力フォルダ> [--part crust|flare|all]
四章の灰炉の村のまわりの敵。灰被りの未完成（殻の予習。殻 15、割れると燃えて速くなり 10 秒で燃え尽きる）。選ばれたラフ C「練りかけの土偶」。
骨は灰被りの geo（ash_thrall_lowpoly。root が Y 180° なので前は +Z）。設計は前 -Z で書き、最後に zflip で返す。描画は灰被りの 0.85 倍。
形: 中身は細く焦げた人形の芯。その上に灰を練った土の殻を厚く盛る（猫背の背の瘤・右の肩だけ大きな土の塊・左の腕は殻がなく芯がむき出し =
左右の非対称）。頭は丸い土の塊で、親指で押した目の穴 2 つ。胸に打ちかけの太い釘が背まで抜ける。殻の表に指で撫でた斜めの筋。
色: 殻は土色の灰 / 芯は焦げた黒と、ひびの線 / 釘は黒い鉄。光る所: 釘の刺さった周り（前と、背へ抜けた先）の熾だけ。
燃え上がった姿: 殻の骨（crust_*）が隠れ、炎の骨（flare_*）の透ける炎の板が出る。芯のひびが光る（絵 <名前>_F_flared.png・発光 <名前>_flared_glow.png）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, face_wh, FACES  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/ash_thrall_lowpoly.geo.json'
PPU = 2

MATS = {
    'ch': {'ramp': ['#0e0b0c', '#141014', '#1b1518', '#231b1c', '#2c2221', '#352a27', '#3f322e', '#4a3b35'], 'pat': 'plain', 'noise': 0.3},
    'cy': {'ramp': ['#3a2e26', '#47392f', '#554439', '#635043', '#715c4e', '#806959', '#8f7765', '#9e8572'], 'pat': 'plain', 'noise': 0.3},
    'ir': {'ramp': ['#121214', '#19191c', '#212125', '#2a2a2f', '#34343a', '#3e3e45', '#4a4a52', '#57575f'], 'pat': 'plain', 'noise': 0.2},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}
P = {
    'k': '#0a0809', 'd': '#2a1f1b', 'f': '#9c8370', 'g': '#4c3c32', 'F': '#c8b098',
    'c': '#3a2a22', 'e': '#d04812', 'E': '#ff8a2a', 'Y': '#ffd461', 'r': '#7a2a10',
}
FLARED = False


def paint(box, face, fn, glow=''):
    """面の大きさ（ppu=2）を道具から引き、fn(x, y, w, h) -> 字 で絵を作る"""
    w, h = face_wh(box, PPU)[FACES.index(face)]
    box.art[face] = ([''.join(fn(x, y, w, h) for x in range(w)) for y in range(h)], P, glow)
    return box


def smear(x, y, w, h):
    # 指で撫でた斜めの筋 1 本（面の上の寄りから下へ。明るい盛り上がり + 下に暗い溝）。繰り返さない
    if w < 6 or h < 6:
        return '.'
    k = x - (w // 4 + y // 2)
    if not (h // 5 <= y <= h * 4 // 5):
        return '.'
    return 'f' if k == 0 else ('g' if k == 1 else '.')


def clay(box, faces=('north', 'south', 'east', 'west')):
    for f in faces:
        paint(box, f, smear)
    paint(box, 'up', lambda x, y, w, h: 'F' if y == 0 else '.')
    return box


def crack_line(x, y, w, h):
    # 芯のひび 1 本: 上から下へ折れながら走る（列は 3 行ごとに 1 つずれ、半ばで向きを返す）
    if not 0 < y < h - 1 or w < 3:
        return False
    s = y // 3
    cx = w // 3 + (s if y < h // 2 else (h // 2) // 3 * 2 - s)
    return x == max(1, min(w - 2, cx))


def cracks(box, faces=('north', 'south', 'east', 'west')):
    # 芯のひび（殻の姿では暗い錆の線、燃え上がると熾の線になって光る）
    ch, gl = ('E', 'E') if FLARED else ('c', '')
    for f in faces:
        paint(box, f, lambda x, y, w, h: ch if crack_line(x, y, w, h) else ('k' if y == h - 1 else '.'), gl)
    return box


# ---------------------------------------------------------------- 芯（いつも見える。燃え上がった姿では殻がなくなりこれが体）
def core():
    b = []
    b.append(cracks(Box('torso', 'body', [-3.4, 15.0, -3.2], [3.4, 27.6, 1.4], 'ch')))
    b.append(Box('neck', 'body', [-1.4, 27.0, -2.0], [1.4, 28.6, 0.4], 'ch'))
    hd = cracks(Box('head_core', 'head', [-2.8, 28.2, -4.2], [2.8, 33.2, 1.2], 'ch'), faces=('south', 'east', 'west'))
    # 芯の顔: 目の穴だけ（燃え上がると穴の奥が光る）
    eye = 'Y' if FLARED else 'k'
    paint(hd, 'north', lambda x, y, w, h: eye if y in (5, 6) and x in (1, 2, w - 2, w - 3) else ('k' if y == h - 1 else '.'), 'Y' if FLARED else '')
    b.append(hd)
    # 脚（左。右は鏡）: 細い焦げた芯 + 足先は前へ
    lg = cracks(Box('leg_core_l', 'leg_l', [1.0, 1.8, -2.4], [4.0, 15.4, 0.8], 'ch'))
    ft = Box('foot_l', 'leg_l', [0.8, 0.0, -4.0], [4.2, 2.0, 1.0], 'ch')
    for x in (lg, ft):
        b += [x, mirror(x, x.name[:-2] + '_r', 'leg_r')]
    # 左の腕: 殻のない芯がむき出し（細く長い）。右の腕は芯の上に殻
    b.append(cracks(Box('arm_core_l', 'arm_l', [3.4, 18.6, -2.0], [5.8, 26.2, 0.4], 'ch')))
    b.append(cracks(Box('fore_core_l', 'forearm_l', [4.8, 11.4, -1.8], [6.8, 19.4, 0.4], 'ch')))
    fl = Box('fingers_l', 'forearm_l', [4.6, 9.4, -2.2], [7.0, 11.6, 0.6], 'ch')
    paint(fl, 'north', lambda x, y, w, h: 'k' if x % 2 and y > 1 else '.')
    b.append(fl)
    b.append(cracks(Box('arm_core_r', 'arm_r', [-7.0, 18.6, -2.2], [-3.4, 26.2, 0.6], 'ch')))
    b.append(cracks(Box('fore_core_r', 'forearm_r', [-7.0, 11.2, -2.0], [-4.6, 19.4, 0.6], 'ch')))
    b.append(Box('fist_r', 'forearm_r', [-7.4, 10.4, -3.0], [-4.2, 13.4, 0.4], 'ch'))
    b += poker()
    return b


# ---------------------------------------------------------------- 火掻き棒（socket_main。灰被りのものより粗い: 握りは土の塊、先は折れ曲がった鉄）
def poker():
    px, py, pz = -6.0, 12.5, -2.0          # 設計は前 -Z（zflip で +Z へ返る）
    lump = Box('pk_lump', 'socket_main', [px - 1.2, py - 3.0, pz - 1.2], [px + 1.2, py + 2.0, pz + 1.2], 'cy')
    paint(lump, 'up', lambda x, y, w, h: 'F' if y == 0 else '.')
    for f in ('north', 'south', 'east', 'west'):
        paint(lump, f, lambda x, y, w, h: 'g' if y == h - 1 else ('f' if y == 0 else '.'))
    butt = Box('pk_butt', 'socket_main', [px - 0.5, py - 10.0, pz - 0.5], [px + 0.5, py - 3.0, pz + 0.5], 'ir')
    shaft = Box('pk_shaft', 'socket_main', [px - 0.5, py + 2.0, pz - 0.5], [px + 0.5, py + 21.0, pz + 0.5], 'ir',
                rot=[4, 0, 0], pivot=[px, py + 2.0, pz])
    hot = Box('pk_hot', 'socket_main', [px - 0.6, py + 20.5, pz - 1.6], [px + 0.6, py + 26.0, pz - 0.4], 'ir',
              rot=[-16, 0, 0], pivot=[px, py + 20.5, pz - 1.0])
    for f in ('north', 'south', 'east', 'west'):
        paint(hot, f, lambda x, y, w, h: 'Y' if y < 2 else ('E' if y < 5 else ('e' if y < 8 else 'r')), 'eEY')
    paint(hot, 'up', lambda x, y, w, h: 'Y', 'Y')
    return [lump, butt, shaft, hot]


# ---------------------------------------------------------------- 殻（crust_*。割れると隠れる）
def crust():
    b = []
    # 胴の殻: 前は胸の土の板、後ろは猫背の瘤
    ch = Box('crust_chest', 'crust_body', [-5.6, 19.6, -5.0], [5.6, 27.8, 2.4], 'cy', rot=[-10, 0, 0], pivot=[0, 20, 0])
    clay(ch, ('east', 'west'))

    def ring_at(x, y, cx, cy):
        d = abs(x - cx) + abs(y - cy)
        if d <= 3:
            return 'Y' if d == 0 else ('E' if d == 1 else 'e')
        return 'r' if d == 4 else '.'

    def ring_face(x, y, w, h, cx=None, cy=None):
        cx, cy = w // 2 + 2, 11
        d = abs(x - cx) + abs(y - cy)
        if d <= 3:
            return 'Y' if d == 0 else ('E' if d == 1 else 'e')
        if d == 4:
            return 'r'
        return smear(x, y, w, h)
    paint(ch, 'north', ring_face, 'eEY')
    paint(ch, 'up', lambda x, y, w, h: 'F' if y == 0 else '.')
    b.append(ch)
    hump = Box('crust_hump', 'crust_body', [-4.6, 21.6, 0.6], [4.6, 29.4, 4.8], 'cy', rot=[-14, 0, 0], pivot=[0, 22, 1])
    clay(hump)
    paint(hump, 'south', lambda x, y, w, h: ring_at(x, y, w // 2 - 3, 12) if abs(x - (w // 2 - 3)) + abs(y - 12) <= 4 else smear(x, y, w, h), 'eEY')
    b.append(hump)
    hips = clay(Box('crust_hips', 'crust_body', [-4.6, 12.6, -4.2], [4.6, 20.2, 2.0], 'cy'))
    b.append(hips)
    # 胸の釘: 前の頭と、背へ抜けた先（光るのは周りの熾）
    nr = dict(rot=[-10, 0, 0], pivot=[0, 20, 0])
    nail = Box('nail_head', 'crust_body', [0.2, 21.4, -6.8], [2.4, 23.6, -4.8], 'ir', **nr)
    paint(nail, 'north', lambda x, y, w, h: 'k' if x in (0, w - 1) or y in (0, h - 1) else '.')
    shaft = Box('nail_shaft', 'crust_body', [0.8, 22.0, -4.8], [1.8, 23.0, 5.4], 'ir', **nr)
    tip = Box('nail_tip', 'crust_body', [1.0, 22.2, 5.4], [1.6, 22.8, 6.4], 'ir', **nr)
    b += [nail, shaft, tip]
    # 右の肩だけ大きな土の塊（非対称）
    sh = clay(Box('crust_shoulder_r', 'crust_arm_r', [-8.8, 23.4, -3.6], [-3.0, 28.4, 2.4], 'cy', rot=[0, 0, 12], pivot=[-5, 25.5, 0]))
    b.append(sh)
    b.append(clay(Box('crust_sleeve_r', 'crust_arm_r', [-7.6, 19.4, -2.8], [-3.0, 23.6, 1.2], 'cy')))
    b.append(clay(Box('crust_cuff_r', 'crust_fore_r', [-7.8, 13.8, -2.8], [-3.8, 18.6, 1.4], 'cy')))
    # 頭の殻: 丸い土の塊。前に親指で押した目の穴、上は練りかけで斜めに盛る
    hd = Box('crust_skull', 'crust_head', [-4.0, 27.2, -5.4], [4.0, 34.0, 2.0], 'cy', rot=[-12, 0, 0], pivot=[0, 28, 1])
    clay(hd, ('south', 'east', 'west'))
    paint(hd, 'north', lambda x, y, w, h: 'k' if y in (5, 6) and x in (3, 4, w - 4, w - 5) else (
        'g' if y == 7 and x in (3, 4, w - 4, w - 5) else ('f' if y == 4 and x in (2, 3, 4, w - 3, w - 4, w - 5) else smear(x, y, w, h))))
    b.append(hd)
    top = clay(Box('crust_crown', 'crust_head', [-3.2, 33.4, -3.8], [2.6, 36.0, 1.4], 'cy', rot=[-18, 0, -20], pivot=[0, 34, 0]))
    b.append(top)
    # 脚の殻: 足首の土の塊
    lg = clay(Box('crust_boot_l', 'crust_leg_l', [0.4, 0.6, -4.6], [4.6, 6.2, 1.6], 'cy'))
    b += [lg, mirror(lg, 'crust_boot_r', 'crust_leg_r')]
    return b


# ---------------------------------------------------------------- 炎（flare_*。燃え上がった姿だけ）
FLAME = [
    '.....Y.....Y....',
    '....YE....EY....',
    '...EYE...EYe..Y.',
    '..eEYE..eEYe.EY.',
    '..eEYEe.eEYEeEE.',
    '.eEYYEeeEYYEeEe.',
    '.eEYYYEeEYYYEEe.',
    'eEEYYYEEEYYYEEee',
    'eEEEYEEEEEYEEEee',
    '.eeEEEEeeEEEEee.',
]


def flame_plate(name, bone, frm, to, faces):
    p = Box(name, bone, frm, to, 'cl', rim=False)
    for f in faces:
        p.art[f] = (FLAME, P, 'eEY')
    return p


def flare():
    return [
        flame_plate('flare_front', 'flare_body', [-6.4, 24.0, 0.2], [6.4, 34.0, 0.2], ('north', 'south')),
        flame_plate('flare_side', 'flare_body', [0, 24.0, -3.0], [0, 34.0, 3.8], ('east', 'west')),
        flame_plate('flare_crown_f', 'flare_head', [-3.6, 32.4, -1.0], [3.6, 40.4, -1.0], ('north', 'south')),
        flame_plate('flare_crown_s', 'flare_head', [0, 32.4, -4.0], [0, 40.4, 2.0], ('east', 'west')),
    ]


def zflip(boxes):
    """前後を返す（rib_archer_final.py と同じ）"""
    sw = {'north': 'south', 'south': 'north'}
    for x in boxes:
        x.frm, x.to = [x.frm[0], x.frm[1], -x.to[2]], [x.to[0], x.to[1], -x.frm[2]]
        if x.pivot is not None:
            x.pivot = [x.pivot[0], x.pivot[1], -x.pivot[2]]
        if x.rot is not None:
            x.rot = [-x.rot[0], -x.rot[1], x.rot[2]]
        art = {}
        for f, (lines, pal, gl) in x.art.items():
            lines = lines[::-1] if f in ('up', 'down') else [ln[::-1] for ln in lines]
            art[sw.get(f, f)] = (lines, pal, gl)
        x.art = art
    return boxes


def model(part='all'):
    b = core()
    if part in ('all', 'crust'):
        b += crust()
    if part in ('all', 'flare'):
        b += flare()
    return zflip(b)


if __name__ == '__main__':
    out = Path(sys.argv[1])
    part = sys.argv[sys.argv.index('--part') + 1] if '--part' in sys.argv else 'all'
    out.mkdir(parents=True, exist_ok=True)
    sfx = '' if part == 'all' else '_' + part
    r = build(model(part), MATS, BONES, out / f'ash_husk_F{sfx}.geo.json', out / f'ash_husk_F{sfx}.png', PPU,
              'geometry.ash_husk', glow_png=out / f'ash_husk_glow{sfx}.png')
    print(r)
    if part == 'all':
        FLARED = True
        P.update({'c': '#ff8a2a'})
        r2 = build(model(part), MATS, BONES, out / 'ash_husk_F_tmp.geo.json', out / 'ash_husk_F_flared.png', PPU,
                   'geometry.ash_husk', glow_png=out / 'ash_husk_flared_glow.png')
        (out / 'ash_husk_F_tmp.geo.json').unlink()
        print('flared', r2)
