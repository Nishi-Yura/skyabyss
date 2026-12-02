# -*- coding: utf-8 -*-
"""磯走り（reef_scuttler）の箱の模型（12/02、全自動の 1 案で清書）。
  python -I tools/models/mob/reef_scuttler_final.py <出力フォルダ>
潮の地上の敵。瓦の殻を背負った小さな蟹で、3〜5 体の群れで速く走る。跳びながらの会心で裏返る（08 の 5.1 節）。描画は 0.45 倍。
前は +Z（root の骨が Y に 180 回っているので、この模型だけ前が +Z。はさみの骨の支点が z +4）。左（leg_l・claw_l）は +X。1 単位 = 1 画素。
形: 低く平たい赤い甲（前の縁に口の板と目の柄 2 本）・背に瓦屋根の殻（左右に傾けた 2 枚の瓦の板・棟の箱・前の端の鬼瓦）・
左右 3 本ずつの細い脚（上へ折れて下へ）・右のはさみが大きく左が小さい（片寄り）。
色: 甲と脚とはさみは珊瑚の赤（腹は明るい橙）/ 瓦の殻は暗い灰青（瓦の筋の明暗と軒の丸い瓦の端は明るい）/ はさみの先と脚の先は生成り /
殻の上の苔は青緑、小さな珊瑚の枝は桃 / 目は黒に白い点。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/reef_scuttler_lowpoly.geo.json'

MATS = {
    'rd': {'ramp': ['#3a0f0c', '#4e1610', '#631d14', '#782619', '#8c301f', '#a03c26', '#b2492e', '#c25838'], 'pat': 'plain', 'noise': 0.35},
    'or': {'ramp': ['#6e3a1c', '#844822', '#9a5729', '#ae6731', '#c07839', '#cf8a45', '#dc9c55', '#e6ad68'], 'pat': 'plain', 'noise': 0.3},
    'tl': {'ramp': ['#1a1f26', '#222831', '#2b323c', '#353d48', '#404955', '#4c5562', '#58626f', '#65707d'], 'pat': 'plain', 'noise': 0.3},
    'bn': {'ramp': ['#7a7466', '#8f897a', '#a49e8f', '#b8b3a4', '#cbc6b8', '#dcd8cb', '#ebe8dd', '#f6f4ec'], 'pat': 'plain', 'noise': 0.3},
    'ey': {'ramp': ['#0b0b0d'] * 8, 'pat': 'plain', 'noise': 0},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#0b0b0d', 'w': '#f6f4ec', 'W': '#cbc6b8',
    'r': '#782619', 'R': '#b2492e', 'D': '#3a0f0c', 'o': '#cf8a45', 'O': '#e6ad68',
    't': '#2b323c', 'T': '#1a1f26', 'l': '#58626f', 'L': '#7d8896',
    'm': '#2c5c55', 'M': '#4a8a7e', 'p': '#e07a8a', 'P': '#f2a5b0',
}

# 瓦の板の上（6 x 10、上が前 = -Z の端。この模型は前が +Z なので下の行が前）: 瓦の筋（明暗の縞）
TILES = [
    'llllll', 'TTTTTT', 'LlLlLl', 'llllll', 'TTTTTT', 'llllll', 'LlllLl', 'TTTTTT', 'llllll', 'llllll',
]
# 軒の丸い瓦の端（10 x 1、板の外の端）
EAVE = ['wTwTwTwTwT']
CORAL = ['p.P', 'P.p', '.pP', '.P.', '.p.']


def legs_l():
    """左（+X）の脚 3 本: 腿は外へ上がり、脛は下へ。先は生成り"""
    b = []
    for i, z in enumerate((-2.8, -0.4, 2.0)):
        b += [
            Box(f'femur{i}_l', 'leg_l', [4.6, 3.6, z - 0.5], [8.4, 4.6, z + 0.5], 'rd', rot=[0, (i - 1) * 14, 24], pivot=[5.0, 4.0, z],
                art={'up': (['RRRR'], P, '')}),
            Box(f'tibia{i}_l', 'leg_l', [7.6, 0.6, z - 0.45], [8.6, 6.0, z + 0.45], 'rd', rot=[0, (i - 1) * 14, -10], pivot=[8.0, 5.6, z],
                art={'east': (['R', 'r', 'r', 'r', 'O'], P, '')}),
            Box(f'tip{i}_l', 'leg_l', [8.1, -0.2, z - 0.3], [8.9, 0.8, z + 0.3], 'bn', rot=[0, (i - 1) * 14, -10], pivot=[8.0, 5.6, z]),
        ]
    return b


def claw(side, s):
    """はさみ（side は 'l' か 'r'、s は大きさ）。腕・掌・動かない指・動く指"""
    x = 1 if side == 'l' else -1
    bone = f'claw_{side}'
    def X(a, c):
        return [min(x * a, x * c), max(x * a, x * c)]
    xa = X(3.2, 5.0)
    xh = X(4.0 - 2.0 * s, 4.0 + 2.0 * s)
    return [
        Box(f'arm_{side}', bone, [xa[0], 2.6, 3.6], [xa[1], 4.4, 7.4], 'rd', rot=[0, -x * 18, 0], pivot=[x * 4.0, 3.5, 4.0],
            art={'up': (['RR', 'rr', 'rr', 'rr'], P, '')}),
        Box(f'palm_{side}', bone, [xh[0], 2.0, 7.0], [xh[1], 2.0 + 3.8 * s, 7.0 + 3.6 * s], 'rd', rot=[0, -x * 12, 0], pivot=[x * 4.0, 3.5, 4.0],
            art={'up': (['RRRRR', 'rRrRr', 'rrrrr'], P, ''), 'down': (['ooooo'] * 4, P, '')}),
        Box(f'finger_lo_{side}', bone, [xh[0] + 0.4 * s, 2.0, 7.0 + 3.4 * s], [xh[1] - 0.4 * s, 2.0 + 1.2 * s, 7.0 + 6.4 * s], 'rd',
            rot=[0, -x * 12, 0], pivot=[x * 4.0, 3.5, 4.0], art={'up': (['ww.w', 'RRRR', 'RRRR'], P, ''), 'south': (['RwwR'], P, '')}),
        Box(f'finger_up_{side}', bone, [xh[0] + 0.4 * s, 2.0 + 2.2 * s, 7.0 + 3.4 * s], [xh[1] - 0.4 * s, 2.0 + 3.6 * s, 7.0 + 6.0 * s], 'rd',
            rot=[-14, -x * 12, 0], pivot=[x * 4.0, 3.5, 4.0], art={'down': (['w.ww', 'RRRR', 'RRRR'], P, ''), 'south': (['RwwR'], P, '')}),
    ]


def crab():
    b = [
        # 甲: 低く平たい。腹は明るい橙。前の縁に口の板
        Box('carapace', 'body', [-5.2, 2.8, -4.2], [5.2, 6.0, 4.6], 'rd',
            art={'south': (['RRRRRRRRRR', 'rDrrDDrrDr', 'rrrrrrrrrr'], P, ''), 'east': (['RRRRRRRR', 'rrrrrrrr', 'oooooooo'], P, ''),
                 'west': (['RRRRRRRR', 'rrrrrrrr', 'oooooooo'], P, ''), 'down': (['o' * 10] * 8, P, '')}),
        Box('belly', 'body', [-4.0, 2.0, -3.4], [4.0, 2.8, 3.8], 'or'),
        Box('mouth', 'body', [-2.0, 2.6, 4.6], [2.0, 4.6, 5.4], 'or', art={'south': (['OoOo', 'oDDo'], P, '')}),
        # 目の柄
        Box('stalk_l', 'body', [0.9, 5.6, 3.8], [1.7, 7.8, 4.6], 'rd', rot=[16, 0, -10], pivot=[1.3, 5.8, 4.2]),
        Box('eye_l', 'body', [0.7, 7.6, 3.8], [2.1, 8.8, 5.2], 'ey', rot=[16, 0, -10], pivot=[1.3, 5.8, 4.2],
            art={'south': (['kw', 'kk'], P, ''), 'up': (['kw', 'kk'], P, '')}),
        # 瓦の殻: 左右に傾けた瓦の板・棟・前の鬼瓦・後ろの低い板
        Box('roof_l', 'body', [0.0, 8.6, -4.8], [6.6, 9.6, 5.2], 'tl', rot=[0, 0, -30], pivot=[0, 9.6, 0],
            art={'up': (TILES, P, ''), 'east': (EAVE, P, ''), 'down': (['tttttt'] * 10, P, '')}),
        Box('roof_core', 'body', [-3.6, 6.0, -4.0], [3.6, 8.8, 4.6], 'tl', art={'south': (['tTtTtTt', 'TtTtTtT'], P, ''),
                                                                               'north': (['tTtTtTt', 'TtTtTtT'], P, '')}),
        Box('ridge', 'body', [-1.0, 9.0, -5.2], [1.0, 10.6, 5.4], 'tl', art={'up': (['LL'] * 11, P, ''), 'east': (['LlLlLlLlLlL'], P, ''),
                                                                            'west': (['LlLlLlLlLlL'], P, '')}),
        Box('onigawara', 'body', [-1.8, 8.6, 5.2], [1.8, 11.8, 6.2], 'tl', art={'south': (['L..L', 'LwwL', 'lTTl', 'llll'], P, '')}),
        Box('ridge_end', 'body', [-1.4, 8.8, -5.8], [1.4, 10.8, -5.0], 'tl', art={'north': (['LllL', 'lwwl'], P, '')}),
        # 苔と珊瑚の枝
        Box('moss', 'body', [-4.8, 8.4, -2.6], [-3.0, 8.9, 0.4], 'cl', rim=False, rot=[0, 0, 30], pivot=[0, 9.6, 0],
            art={'up': (['Mm', 'mM', 'Mm'], P, '')}),
        Box('coral', 'body', [2.6, 9.0, -2.4], [2.6, 13.8, 0.6], 'cl', rim=False, rot=[0, 0, -30], pivot=[0, 9.6, 0],
            art={'east': (CORAL, P, ''), 'west': ([ln[::-1] for ln in CORAL], P, '')}),
    ]
    b += legs_l()
    b += claw('l', 0.8)
    b += claw('r', 1.15)
    by = {x.name: x for x in b}
    pairs = {'stalk_l': ('stalk_r', 'body'), 'eye_l': ('eye_r', 'body'), 'roof_l': ('roof_r', 'body')}
    for i in range(3):
        for part in ('femur', 'tibia', 'tip'):
            pairs[f'{part}{i}_l'] = (f'{part}{i}_r', 'leg_r')
    for src, (nm, bone) in pairs.items():
        b.append(mirror(by[src], nm, bone))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(crab(), MATS, BONES, out / 'reef_scuttler_F.geo.json', out / 'reef_scuttler_F.png', 1,
              'geometry.reef_scuttler_lowpoly')
    print(r)
