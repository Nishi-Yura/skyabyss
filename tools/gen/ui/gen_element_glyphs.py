# -*- coding: utf-8 -*-
"""技の属性の記号 (ドット) のフォントを作る (docs/design/59 の 3.1。rpg/skill/SkillElement)。

    python -I tools/gen/ui/gen_element_glyphs.py

出すもの: assets/skyabyss/textures/font/element.png (7x7 の記号を横に 6 つ。白い画素、色は字の色で付く) と
          assets/skyabyss/font/element.json (U+E100 から 岩・風・潮・熾・骨・雷 の順)。
傷の数字の前と、スキルの説明の属性の行に 1 文字出す (色の見分けにくい人のため、色だけに頼らない)。
"""
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
ASSETS = ROOT / 'src/main/resources/assets/skyabyss'
SIZE = 7

# 並びは SkillElement と同じ (岩 菱・風 波・潮 輪と芯・熾 火花・骨 十字・雷 稲妻)
GLYPHS = [
    ['...X...', '..XXX..', '.XXXXX.', 'XXXXXXX', '.XXXXX.', '..XXX..', '...X...'],
    ['.......', '.XX...X', 'X..XXX.', '.......', '.XX...X', 'X..XXX.', '.......'],
    ['..XXX..', '.X...X.', 'X.....X', 'X..X..X', 'X.....X', '.X...X.', '..XXX..'],
    ['X..X..X', '.X.X.X.', '..XXX..', 'XXXXXXX', '..XXX..', '.X.X.X.', 'X..X..X'],
    ['..XXX..', '...X...', 'X..X..X', 'XXXXXXX', 'X..X..X', '...X...', '..XXX..'],
    ['....XX.', '...XX..', '..XX...', '.XXXXX.', '...XX..', '..XX...', '.XX....'],
]


def main():
    img = Image.new('RGBA', (SIZE * len(GLYPHS), SIZE), (0, 0, 0, 0))
    for i, rows in enumerate(GLYPHS):
        assert len(rows) == SIZE and all(len(r) == SIZE for r in rows), i
        for y, row in enumerate(rows):
            for x, c in enumerate(row):
                if c == 'X':
                    img.putpixel((i * SIZE + x, y), (255, 255, 255, 255))
    out = ASSETS / 'textures/font/element.png'
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out)
    chars = ''.join(chr(0xE100 + i) for i in range(len(GLYPHS)))
    font = {'providers': [{'type': 'bitmap', 'file': 'skyabyss:font/element.png', 'height': SIZE, 'ascent': SIZE, 'chars': [chars]}]}
    fp = ASSETS / 'font/element.json'
    fp.parent.mkdir(parents=True, exist_ok=True)
    fp.write_text(json.dumps(font, ensure_ascii=True, indent=2) + '\n', encoding='utf-8')
    print(out)
    print(fp)


if __name__ == '__main__':
    main()
