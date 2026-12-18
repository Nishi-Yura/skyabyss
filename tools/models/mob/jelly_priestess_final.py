# -*- coding: utf-8 -*-
"""大海月の巫女（jelly_priestess）の箱の模型（12/02、手順 1 の設計ファイル）。
  python -I tools/models/mob/jelly_priestess_final.py <出力フォルダ>
沈んだ神殿（deep_temple）の主（Lv 22）。珊瑚に呑まれた祭司: 大きな海月が巫女の頭を傘の下へ呑み、巫女はその下に吊られて浮く。
技は触手の鞭・毒の雨・脈打ち（doc 55）。前は -Z、1 単位 = 1 画素。骨は今の geo のまま（傘 bell・触手 tent0〜7・巫女 priest・頭 phead）。
形: 段々の丸い大きな傘（上ほど細る 5 段、縁から垂れる波の縁飾り）・傘の上に浮く真珠の欠片 4 つ（1 つだけ大きい）・傘の左前に食い込んだ珊瑚の塊・
太い口腕（ひだの板つき）と細い刺し触手が交互に 8 本・傘の下に吊られた巫女（白い祭服に金の帯、頭巾の上は海月の肉に呑まれる）・
右手に巻貝の頭の杖、左手は傘へ差し上げる（左右非対称）。覆わない顔なので閉じた目と開いた口を描く。
色: 傘は青白い藍 / 傘の裏は暗い紺 / 触手は薄い藤色 / 祭服は色あせた白緑と金 / 珊瑚は紅と橙 / 真珠は白。
光る所は傘の横を巡る四つの輪（海月の生殖巣の輪。海月の命の光）だけ。
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, build, unplane  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/jelly_priestess_lowpoly.geo.json'

MATS = {
    'bl': {'ramp': ['#3b4a86', '#4a5c9c', '#5b6fb0', '#6e83c2', '#8398d1', '#99addd', '#b1c2e8', '#cad6f1'], 'pat': 'plain', 'noise': 0.5},
    'bu': {'ramp': ['#16132d', '#1c1838', '#231e45', '#2a2552', '#322c5f', '#3a346c', '#433c79', '#4c4586'], 'pat': 'plain', 'noise': 0.4},
    'tn': {'ramp': ['#4e3360', '#5f3f70', '#704c80', '#825a90', '#9468a0', '#a678b0', '#b889bf', '#c99bcd'], 'pat': 'plain', 'noise': 0.4},
    'rb': {'ramp': ['#4f5b5a', '#5f6b6a', '#6f7c7a', '#808d8b', '#919e9b', '#a3afac', '#b5c0bc', '#c6d0cc'], 'pat': 'cloth', 'noise': 0.4},
    'gd': {'ramp': ['#4a3510', '#5e4416', '#73541c', '#886524', '#9d772d', '#b18a38', '#c49d46', '#d6b157'], 'pat': 'metal', 'noise': 0.3},
    'sk': {'ramp': ['#3f4a58', '#4a5665', '#566272', '#626f7f', '#6f7c8b', '#7c8997', '#8a96a3', '#98a3af'], 'pat': 'plain', 'noise': 0.3},
    'hd': {'ramp': ['#16262a', '#1c2f33', '#22383d', '#294247', '#304c51', '#38565b', '#406065', '#486a6f'], 'pat': 'cloth', 'noise': 0.4},
    'co': {'ramp': ['#5a1e22', '#72282a', '#8a3432', '#a2413a', '#b85044', '#cb6250', '#db765e', '#e88c70'], 'pat': 'plain', 'noise': 0.5},
    'pr': {'ramp': ['#7f7a8c', '#918c9e', '#a39eb0', '#b5b0c1', '#c6c2d1', '#d6d3df', '#e5e3ec', '#f3f2f8'], 'pat': 'plain', 'noise': 0.3},
    'wd': {'ramp': ['#2e261e', '#392f25', '#44382c', '#4f4234', '#5a4c3c', '#665644', '#72614d', '#7e6b56'], 'pat': 'wood', 'noise': 0.4},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#0d0b18', 'u': '#231e45', 'U': '#3a346c', 'b': '#6e83c2', 'B': '#cad6f1', 'W': '#e8eefb',
    'v': '#8a5ad0', 'V': '#c9a0ff', 'X': '#f1e2ff',
    't': '#704c80', 'T': '#b889bf', 'm': '#4e3360',
    'r': '#808d8b', 'R': '#b5c0bc', 'g': '#9d772d', 'G': '#d6b157',
    's': '#6f7c8b', 'S': '#98a3af', 'd': '#3f4a58', 'h': '#294247', 'H': '#406065',
    'c': '#b85044', 'C': '#e88c70', 'o': '#8a3432', 'p': '#d6d3df', 'P': '#f3f2f8', 'n': '#5a4c3c',
}

# 傘の縁から垂れる波の縁飾り（透ける板、1 周期 6 字）
SCALLOP = ['bbbbbb', 'bBbbBb', '.bbbb.', '..bb..']
# 生殖巣の輪（傘の横の帯、1 周期 8 字。光る字 V X）
RING = ['..vVVv..', '.vX..Xv.', '.vX..Xv.', '..vVVv..']
# 口腕のひだ（透ける板 7 x 12。腕の両側へ波打つ）
FRILL = ['TTt.tTT', '.TTtTT.', '..TtT..', '.TTtTT.', 'TTt.tTT', '.TTtTT.', '..TtT..', '.TTtTT.', 'TTt.tTT', '.TTtTT.', '..tTt..', '...t...']
# 祭服の前（10 x 6）: 金の帯の真ん中と縁
ROBE_LOW_N = ['RRRRgGgRRRRR', 'rrrrgGgrrrrr', 'rrrrgGgrrrrr', 'rrrrgGgrrrrr', 'rrrrgGgrrrrr', 'GgGgGgGgGgGg']
TATTER = ['rrrrrrrrrrrr', 'r.rrr.rr.rrr', 'r..r..r..r.r', '...r.....r..']
# 顔（5 x 5）: 閉じた目・開いた口
FACE = ['SSSSS', 'ddsdd', 'sssss', 'ssdss', 'sskss']  # 12/02 Blockbench: 閉じた目を左右そろえた 2 画素のまぶたに


def disc(prefix, bone, y0, y1, r, mat, art=None, tiles=None):
    """段々の丸（十字 2 つと角の四角）。art = {面: 絵} は外へ向く面へ、tiles は脇の 4 面へ"""
    a = round(0.6 * r)   # 12/02 手順 2: 整数の座標（端数の段はかくかくに見えた）
    c = r - 2
    out = [Box(prefix + '_x', bone, [-r, y0, -a], [r, y1, a], mat),
           Box(prefix + '_z', bone, [-a, y0, -r], [a, y1, r], mat),
           Box(prefix + '_c', bone, [-c, y0, -c], [c, y1, c], mat)]
    for x in out:
        if tiles:
            x.tiles = list(tiles)
        if art:
            x.art = dict(art)
    return out


def tentacle(i, pv):
    """触手 i（骨 tent i、支点 pv）。偶数は太い口腕とひだ、奇数は細い刺し触手"""
    px, py, pz = pv
    ang = math.degrees(math.atan2(pz, px))
    bone = 'tent%d' % i
    if i % 2 == 0:
        core = ['TT', 'tt', 'tt', 'mt'] * 9
        b = [Box(bone + '_root', bone, [px - 1.6, 36.0, pz - 1.6], [px + 1.6, 41.6, pz + 1.6], 'tn',
                 art={f: (['TTT', 'ttt', 'tmt', 'ttt', 'mtm'], P, '') for f in ('north', 'south', 'east', 'west')}),
             Box(bone + '_arm', bone, [px - 1.2, 6.0, pz - 1.2], [px + 1.2, 36.4, pz + 1.2], 'tn',
                 art={f: (core, P, '') for f in ('north', 'south', 'east', 'west')}),
             Box(bone + '_frill', bone, [px - 3.5, 8.0, pz], [px + 3.5, 34.0, pz], 'cl', rim=False, rot=[0, -ang + 90, 0], pivot=[px, 34.0, pz],
                 art={'north': (FRILL, P, ''), 'south': ([ln[::-1] for ln in FRILL], P, '')})]
    else:
        node = ['T', 't', 't', 'm', 't', 't'] * 7
        b = [Box(bone + '_root', bone, [px - 1.0, 37.0, pz - 1.0], [px + 1.0, 41.6, pz + 1.0], 'tn'),
             Box(bone + '_str', bone, [px - 0.6, 1.4, pz - 0.6], [px + 0.6, 37.4, pz + 0.6], 'tn', rim=False,
                 art={f: (node, P, '') for f in ('north', 'south', 'east', 'west')})]
    return b


def priestess():
    g = json.loads(BONES.read_text(encoding='utf-8'))['minecraft:geometry'][0]['bones']
    piv = {x['name']: x['pivot'] for x in g}
    b = []
    # ---- 傘（骨 bell）: 5 段の丸、縁は暗い裏、横を巡る光る輪
    under = ['uUuuUuuU']
    b += disc('rim', 'bell', 40, 43, 15, 'bl', art={'down': (['u' * 30] * 30, P, '')},
              tiles=[(('north', 'south', 'east', 'west'), ['B'], P, '', 0), (('north', 'south', 'east', 'west'), ['u'], P, '', -1)])
    b += disc('dome1', 'bell', 43, 49, 14, 'bl', tiles=[(('north', 'south', 'east', 'west'), RING, P, 'vVX', 2)])
    b += disc('dome2', 'bell', 49, 54, 12, 'bl', tiles=[(('north', 'south', 'east', 'west'), ['bBbbbBbb'], P, '', 0)])
    b += disc('dome3', 'bell', 54, 58, 10, 'bl', tiles=[(('north', 'south', 'east', 'west'), ['B'], P, '', 0)])
    b += disc('dome4', 'bell', 58, 61, 7, 'bl', tiles=[(('north', 'south', 'east', 'west'), ['B'], P, '', 0)])
    b += disc('cap', 'bell', 61, 63, 4, 'bl')
    # 傘の裏（中の暗がり。巫女が吊られる所）
    b.append(Box('hollow', 'bell', [-10.0, 39.4, -10.0], [10.0, 40.2, 10.0], 'bu', rim=False,
                 art={'down': ([''.join(under[0][(x + y) % 8] for x in range(20)) for y in range(20)], P, '')}))
    # 縁から垂れる波の縁飾り（4 面。両面に絵）
    for nm, frm, to in (('sc_n', [-12, 36.6, -15.05], [12, 40.2, -15.05]), ('sc_s', [-12, 36.6, 15.05], [12, 40.2, 15.05])):
        b.append(Box(nm, 'bell', frm, to, 'cl', rim=False,
                     art={'north': ([(ln * 4)[:24] for ln in SCALLOP], P, ''), 'south': ([(ln * 4)[:24] for ln in SCALLOP], P, '')}))
    for nm, frm, to in (('sc_w', [-15.05, 36.6, -12], [-15.05, 40.2, 12]), ('sc_e', [15.05, 36.6, -12], [15.05, 40.2, 12])):
        b.append(Box(nm, 'bell', frm, to, 'cl', rim=False,
                     art={'east': ([(ln * 4)[:24] for ln in SCALLOP], P, ''), 'west': ([(ln * 4)[:24] for ln in SCALLOP], P, '')}))
    # 傘の左前に食い込んだ珊瑚の塊（左右非対称 1）
    b += [
        Box('coral_a', 'bell', [-14.6, 43.0, -12.0], [-9.4, 49.0, -7.0], 'co', rot=[0, 45, 0], pivot=[-12.0, 46.0, -9.5],
            art={f: (['cCcCc', 'ocCoc', 'cocoo', 'oocoo', 'ooooo', 'ooooo'], P, '') for f in ('north', 'south', 'east', 'west')}),
        Box('coral_b', 'bell', [-13.6, 48.0, -10.8], [-11.6, 55.0, -8.8], 'co', rot=[-14, 0, 22], pivot=[-12.6, 48.0, -9.8],
            art={f: (['CC', 'cc', 'cc', 'oc', 'oo', 'oo', 'oo'], P, '') for f in ('north', 'south', 'east', 'west')}),
        Box('coral_c', 'bell', [-16.6, 45.0, -9.4], [-14.8, 50.4, -7.6], 'co', rot=[0, 0, 34], pivot=[-15.7, 45.0, -8.5],
            art={f: (['CC', 'cc', 'oc', 'oo', 'oo'], P, '') for f in ('north', 'south', 'east', 'west')}),
        Box('coral_d', 'bell', [-10.4, 49.0, -12.6], [-8.8, 53.0, -11.0], 'co', rot=[-30, 0, 0], pivot=[-9.6, 49.0, -11.8],
            art={f: (['CC', 'cc', 'oc', 'oo'], P, '') for f in ('north', 'south', 'east', 'west')}),
    ]
    # 傘の上に浮く真珠の欠片（浮く部品。1 つだけ大きい）
    for nm, cx, cz, s, h in (('shard_big', -3.0, -4.0, 3.2, 8.0), ('shard_a', 6.0, -1.0, 2.0, 4.6), ('shard_b', -1.0, 6.4, 2.0, 4.6), ('shard_c', -7.0, 3.0, 1.6, 3.6)):
        b.append(Box(nm, 'bell', [cx - s / 2, 65.0, cz - s / 2], [cx + s / 2, 65.0 + h, cz + s / 2], 'pr', rot=[12, 45, 0], pivot=[cx, 65.0 + h / 2, cz],
                     art={f: (['P' * 3, 'pPp'] + ['p' * 3] * 4, P, '') for f in ('north', 'south', 'east', 'west')}))
    # ---- 触手 8 本
    for i in range(8):
        b += tentacle(i, piv['tent%d' % i])
    # ---- 巫女（骨 priest）: 祭服 3 段・裾のぼろ・右手の巻貝の杖・左手は傘へ
    b += [
        Box('robe_top', 'priest', [-3.8, 24.0, -2.4], [3.8, 31.4, 2.4], 'rb',
            art={'north': (['RRRRRRRR', 'rrrgGrrr', 'rrrgGrrr', 'rrrgGrrr', 'rrrgGrrr', 'rrrgGrrr', 'rrrgGrrr'], P, ''),
                 'south': (['RRRRRRRR', 'rrrrrrrr', 'rrrgGrrr', 'rrrrrrrr', 'rrrrrrrr', 'rrrrrrrr', 'rrrrrrrr'], P, '')}),
        Box('robe_mid', 'priest', [-4.8, 18.0, -3.2], [4.8, 24.4, 3.2], 'rb',
            art={'north': (['GgGgGgGgGg', 'rrrrgGrrrr', 'rrrrgGrrrr', 'rrrrgGrrrr', 'rrrrgGrrrr', 'rrrrgGrrrr'], P, ''),
                 'south': (['GgGgGgGgGg', 'rrrrrrrrrr', 'rrrrrrrrrr', 'rrrrrrrrrr', 'rrrrrrrrrr', 'rrrrrrrrrr'], P, '')}),
        Box('robe_low', 'priest', [-6.0, 12.0, -4.0], [6.0, 18.2, 4.0], 'rb',
            art={'north': (ROBE_LOW_N, P, ''), 'south': ([ln.replace('gGg', 'rrr') for ln in ROBE_LOW_N], P, '')}),
        Box('tatter_n', 'priest', [-6.0, 8.2, -4.05], [6.0, 12.2, -4.05], 'cl', rim=False, art={'north': (TATTER, P, ''), 'south': (TATTER, P, '')}),
        Box('tatter_s', 'priest', [-6.0, 8.2, 4.05], [6.0, 12.2, 4.05], 'cl', rim=False, art={'north': (TATTER, P, ''), 'south': (TATTER, P, '')}),
        Box('tatter_w', 'priest', [-6.05, 8.2, -4.0], [-6.05, 12.2, 4.0], 'cl', rim=False, art={'east': ([ln[:8] for ln in TATTER], P, ''), 'west': ([ln[:8] for ln in TATTER], P, '')}),
        Box('tatter_e', 'priest', [6.05, 8.2, -4.0], [6.05, 12.2, 4.0], 'cl', rim=False, art={'east': ([ln[:8] for ln in TATTER], P, ''), 'west': ([ln[:8] for ln in TATTER], P, '')}),
        Box('mantle', 'priest', [-5.0, 28.6, -3.0], [5.0, 31.6, 3.0], 'hd',
            art={f: (['HHHHHHHHHH', 'hhhhhhhhhh', 'GgGgGgGgGg'], P, '') for f in ('north', 'south')}),
        # 右腕: 広い袖・前へ出した手・巻貝の頭の杖
        Box('sleeve_r', 'priest', [-7.0, 22.0, -1.8], [-4.4, 30.6, 1.8], 'rb',
            art={f: (['RRR', 'rrr', 'rrr', 'rrr', 'rrr', 'rrr', 'rrr', 'GgG'], P, '') for f in ('north', 'south', 'east', 'west')}),
        Box('cuff_r', 'priest', [-7.2, 19.6, -3.6], [-4.2, 22.6, 0.2], 'rb', art={'north': (['GgG', 'rrr', 'rrr'], P, '')}),
        Box('hand_r', 'priest', [-6.8, 18.0, -3.4], [-4.6, 20.0, -1.0], 'sk'),
        Box('staff', 'priest', [-6.2, 3.0, -2.7], [-5.2, 34.0, -1.7], 'wd',
            art={f: (['n'] * 31, P, '') for f in ('north', 'south', 'east', 'west')}),
        Box('shell', 'priest', [-7.6, 33.4, -3.8], [-3.8, 37.6, -0.6], 'pr',
            art={'west': (['.pPP', 'pPpp', 'pppP', 'Pppp'], P, ''), 'east': (['PPp.', 'ppPp', 'Pppp', 'pppP'], P, ''),
                 'north': (['pPPp', 'PppP', 'pPPp', 'pppp'], P, ''), 'south': (['pPPp', 'PppP', 'pPPp', 'pppp'], P, '')}),
        Box('shell_tip', 'priest', [-6.4, 37.4, -2.8], [-5.0, 39.4, -1.4], 'pr', rot=[0, 0, -20], pivot=[-5.7, 37.4, -2.1]),
        # 左腕: 傘へ差し上げる（左右非対称 2）
        Box('sleeve_l', 'priest', [4.2, 26.0, -1.8], [6.8, 34.0, 1.8], 'rb', rot=[0, 0, 20], pivot=[5.0, 29.0, 0],
            art={f: (['GgG', 'rrr', 'rrr', 'rrr', 'rrr', 'rrr', 'rrr', 'RRR'], P, '') for f in ('north', 'south', 'east', 'west')}),
        Box('hand_l', 'priest', [4.6, 33.8, -1.2], [6.6, 36.6, 1.2], 'sk', rot=[0, 0, 20], pivot=[5.0, 29.0, 0],
            art={f: (['s.s', 'sss', 'sss'], P, '') for f in ('north', 'south')}),
    ]
    # ---- 頭（骨 phead）: 首・顔・頭巾、頭巾の上は海月の肉に呑まれる
    b += [
        Box('neck', 'phead', [-1.0, 30.8, -1.0], [1.0, 33.0, 1.0], 'sk'),
        Box('head', 'phead', [-2.6, 32.4, -2.8], [2.6, 37.6, 2.4], 'sk', art={'north': (FACE, P, '')}),
        Box('hood_top', 'phead', [-3.2, 37.2, -3.2], [3.2, 38.8, 3.0], 'hd'),
        Box('hood_back', 'phead', [-3.2, 31.6, 1.6], [3.2, 37.6, 3.0], 'hd', art={'south': (['HHHHHH', 'hhhhhh', 'hhhhhh', 'hhGhhh', 'hhhhhh', 'GgGgGg'], P, '')}),
        Box('hood_l', 'phead', [2.4, 32.0, -2.6], [3.2, 37.6, 2.0], 'hd'),
        Box('hood_r', 'phead', [-3.2, 32.0, -2.6], [-2.4, 37.6, 2.0], 'hd'),
        Box('swallow', 'phead', [-2.2, 38.4, -2.0], [2.2, 41.6, 1.8], 'tn',
            art={f: (['TtTt', 'tTtT', 'TtTt'], P, '') for f in ('north', 'south', 'east', 'west')}),
    ]
    return unplane(b)  # 同じ高さの平らな面のちらつきを止める


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(priestess(), MATS, BONES, out / 'jelly_priestess_F.geo.json', out / 'jelly_priestess_F.png', 1,
              'geometry.jelly_priestess_lowpoly', glow_png=out / 'jelly_priestess_glow.png')
    print(r)
