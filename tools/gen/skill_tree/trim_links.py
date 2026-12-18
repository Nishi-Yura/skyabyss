# -*- coding: utf-8 -*-
# 技の木の線を「星座に描く線 = 買える道」にそろえる (12/06)。
#   requires[0] = 星座の親 (根から必ずたどれる。刻印・排他・転生や型の点の重い節は、ほかに道があれば親にしない)
#   requires[1:] = ときどき足す線 (同じ型で、星座の上で近い節どうし。1 本の木に数本だけ)
# 何度流しても同じ結果。gen_trees_v3.py の write() からも呼ぶ。
#   python -I tools/gen/skill_tree/trim_links.py          … 全部の木を直して書き戻す
#   python -I tools/gen/skill_tree/trim_links.py --check  … 直す所があれば 1 で終わる
import io
import json
import pathlib
import sys

OUT = pathlib.Path(__file__).resolve().parents[3] / "src/main/resources/assets/skyabyss/skill_tree"
EXTRA_PER_TREE = 8   # 木 1 本に足す線の上限
EXTRA_TREE_DIST = 3  # 足す線は、星座の木の上でこの数以内に近い節どうし


def _risky(n, child, blocked):
    # 親にすると、その子を取らない組み立てでしか通れない節 (ほかに道があれば避ける)
    return (n["kind"] == "rune" or n["id"] in blocked or n.get("rebirth_at", 0) > child.get("rebirth_at", 0)
            or n.get("arch_points", 0) > child.get("arch_points", 0))


def _clash(a, b):
    # 同じ組み立てに並べない節どうし (排他・同じ技の刻印)
    return (b["id"] in a.get("blocks", []) or a["id"] in b.get("blocks", [])
            or a["kind"] == "rune" and b["kind"] == "rune" and a.get("skill") == b.get("skill"))


def link(nodes):
    by = {n["id"]: n for n in nodes}
    orig = {n["id"]: [r for r in n.get("requires", []) if r in by] for n in nodes}
    blocked = set()
    for n in nodes:
        if n.get("blocks"):
            blocked.add(n["id"])
            blocked.update(n["blocks"])
    parent = {}
    placed = {n["id"] for n in nodes if not orig[n["id"]]}
    order = sorted(nodes, key=lambda n: (n["y"], n["x"]))

    def up(i):
        out = []
        while i in parent:
            i = parent[i]
            out.append(i)
        return out

    # 技の段・刻印・変異は、その技の節の先に (技を持たずに効かない変化を買えないように)
    owner = {}
    for n in nodes:
        if n["kind"] in ("active", "passive") and n.get("skill"):
            owner[n["skill"]] = n["id"]

    def need(n):
        o = owner.get(n.get("skill")) if n["kind"] not in ("active", "passive") else None
        return o if o != n["id"] else None

    loose = []  # 技の節の先に置けなかった節 (最後の手。流したときに名を出す)
    stage = [0]  # 0 = 危うい親を避ける、1 = 危うい親も、2 = 技の節の先でなくても

    def ok(r, n):
        # 親の筋 (親とその先の祖先) に、その子と並べない節がなく、その子の技の節がある
        line = [r] + up(r)
        return all(not _clash(by[a], n) for a in line) and (stage[0] >= 2 or need(n) is None or need(n) in line)

    while True:
        moved = False
        for n in order:
            i = n["id"]
            if i in placed:
                continue
            cand = [r for r in orig[i] if r in placed and by[r]["y"] <= n["y"] and ok(r, n)]
            if stage[0] == 0:
                cand = [r for r in cand if not _risky(by[r], n, blocked)]
            if not cand:
                continue
            first = orig[i][0]
            if stage[0] > 0:
                # 危うい親しかないときも、刻印より排他の節、排他の節よりふつうの節を選ぶ
                p = min(cand, key=lambda r: (by[r]["kind"] == "rune", r in blocked, r != first, n["y"] - by[r]["y"], abs(n["x"] - by[r]["x"])))
            else:
                p = first if first in cand else min(cand, key=lambda r: (n["y"] - by[r]["y"], abs(n["x"] - by[r]["x"])))
            if stage[0] == 2 and need(n) is not None and need(n) not in [p] + up(p):
                loose.append(i)
            parent[i] = p
            placed.add(i)
            moved = True
            if stage[0] > 0:
                break
        if moved:
            stage[0] = 0
        elif stage[0] < 2:
            stage[0] += 1
        else:
            break
    def bad():
        # 決まりの崩れ: 並べない節が筋にある / 技の節の先にない / 輪
        out = []
        for n in nodes:
            line = up(n["id"]) if len(up(n["id"])) < len(nodes) else None
            if line is None or any(_clash(by[x], n) for x in line) or need(n) is not None and need(n) not in line:
                out.append(n["id"])
        return out

    def up_safe(i):
        out, seen = [], {i}
        while i in parent:
            i = parent[i]
            if i in seen:
                return None
            seen.add(i)
            out.append(i)
        return out

    up_plain = up

    def up(i):  # noqa: F811 (輪があっても止まる版に差し替える)
        r = up_safe(i)
        return r if r is not None else list(range(len(nodes) + 1))

    # 技の節の先に置けなかった節は、元の線の中で技の節からその節までの道を探し、道の上の節の親を付け替える (崩れが増えなければ採る)
    for i in list(loose):
        o = need(by[i])
        prev = {o: None}
        q = [o]
        while q and i not in prev:
            cur = q.pop(0)
            for n in order:
                if n["id"] not in prev and cur in orig[n["id"]] and by[cur]["y"] <= n["y"] and not _clash(by[cur], n):
                    prev[n["id"]] = cur
                    q.append(n["id"])
        if i not in prev:
            continue
        before = len(bad())
        saved = dict(parent)
        x = i
        while prev[x] is not None:
            parent[x] = prev[x]
            x = prev[x]
        if len(bad()) < before:
            loose.remove(i)
        else:
            parent.clear()
            parent.update(saved)
    if bad():
        print("  rules broken:", bad())
    lost = [n["id"] for n in nodes if n["id"] not in placed]
    assert not lost, "unreachable: %s" % lost

    def chain(i):
        return [i] + up(i)

    def dist(a, b):
        ca, cb = chain(a), chain(b)
        sb = {x: k for k, x in enumerate(cb)}
        for k, x in enumerate(ca):
            if x in sb:
                return k + sb[x]
        return 99

    extras = []
    for n in order:
        i = n["id"]
        for r in orig[i]:
            if r == parent.get(i) or by[r]["y"] > n["y"] or by[r].get("arch") != n.get("arch") or i in chain(r) or _clash(by[r], n):
                continue
            d = dist(i, r)
            if d <= EXTRA_TREE_DIST:
                extras.append((d, n["y"], n["x"], i, r))
    extras.sort()
    keep, used = {}, set()
    for d, _, _, i, r in extras:
        if len(keep) >= EXTRA_PER_TREE:
            break
        # 1 つの節に足すのは 1 本だけ (つながる線が 3〜4 本の星がときどきある程度に)
        if i in used or r in used:
            continue
        keep[i] = r
        used.update((i, r))
    for n in nodes:
        i = n["id"]
        if i in parent:
            n["requires"] = [parent[i]] + ([keep[i]] if i in keep else [])
        else:
            n.pop("requires", None)
    return len(keep)


def dump(d):
    lines = ['{', '  "archetypes": %s,' % json.dumps(d["archetypes"]), '  "nodes": [']
    for i, nd in enumerate(d["nodes"]):
        lines.append("    " + json.dumps(nd, ensure_ascii=False) + ("," if i < len(d["nodes"]) - 1 else ""))
    lines += ["  ]", "}", ""]
    return "\n".join(lines)


def main():
    check = "--check" in sys.argv
    dirty = 0
    for path in sorted(OUT.glob("*.json")):
        text = io.open(path, encoding="utf-8").read()
        d = json.loads(text)
        before = sum(len(n.get("requires", [])) for n in d["nodes"])
        extra = link(d["nodes"])
        after = sum(len(n.get("requires", [])) for n in d["nodes"])
        new = dump(d)
        if new != text.replace("\r\n", "\n"):
            dirty += 1
            if not check:
                io.open(path, "w", encoding="utf-8", newline="\n").write(new)
        print("%s lines %d -> %d (extra %d)" % (path.name, before, after, extra))
    if check and dirty:
        sys.exit(1)


if __name__ == "__main__":
    main()
