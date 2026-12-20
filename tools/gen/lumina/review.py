# -*- coding: utf-8 -*-
"""新旧の聞き比べページ: docs/review/sound_lumina/index.html (build.py の後に流す)

使い方 (リポジトリ直下で): python -I tools/gen/lumina/review.py
古い音は build.py が docs/review/sound_lumina/old/ に写したもの (バニラの音は写さない。名前だけ出す)。
"""
import html
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "docs", "review", "sound_lumina")
SND = "../../../src/main/resources/assets/skyabyss/sounds/"


def main():
    with open(os.path.join(ROOT, "build", "lumina_se", "report.json"), encoding="utf-8") as f:
        rep = json.load(f)
    by = {}
    for r in rep:
        by.setdefault((r["ns"], r["ev"]), []).append(r)
    groups = {}
    for (ns, ev), lst in by.items():
        g = "バニラの置きかえ" if ev.startswith("se.") else ns
        groups.setdefault(g, []).append((ev, lst))
    rows = []
    for g in sorted(groups):
        rows.append("<h2>%s (%d)</h2><table>" % (html.escape(g), len(groups[g])))
        for ev, lst in sorted(groups[g]):
            r0 = lst[0]
            old = r0.get("old") or ""
            if old.startswith("vanilla:"):
                o = "<span class=v>%s</span>" % html.escape(old[8:])
            elif old:
                o = '<audio controls preload=none src="old/%s"></audio>' % html.escape(old.replace("/", "__"))
            else:
                o = "—"
            news = "".join('<audio controls preload=none src="%s%s.ogg"></audio>' % (SND, html.escape(r["rel"])) for r in sorted(lst, key=lambda x: x["rel"]))
            rows.append("<tr><td class=e>%s<br><small>%s・%.1f 秒</small></td><td>%s</td><td>%s</td><td class=l>%s</td></tr>"
                        % (html.escape(ev), html.escape(r0["act"]), r0["dur"], o, news, html.escape(" + ".join(r0["layers"]))))
        rows.append("</table>")
    page = """<!doctype html><meta charset=utf-8><title>効果音 新旧 (lumina-sfx)</title>
<style>body{font:14px sans-serif;background:#16161c;color:#ddd;margin:20px}table{border-collapse:collapse;width:100%%}
td{border-bottom:1px solid #333;padding:4px;vertical-align:top}td.e{width:16em}td.l{color:#888;font-size:12px}audio{height:28px;width:200px}
.v{color:#999}h2{margin-top:28px}</style>
<h1>効果音の作り直し (lumina-sfx) — 左が古い音、右が新しい音 (変種つき)</h1><p>出来事 %d・ファイル %d</p>%s""" % (len(by), len(rep), "".join(rows))
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(page)
    print(os.path.join(OUT, "index.html"))


if __name__ == "__main__":
    main()
