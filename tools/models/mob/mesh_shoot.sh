#!/bin/bash
# 敵メッシュの実機撮影を 1 体ずつ順に回す（同時に 1 つだけ）。バックグラウンドで流す。
#   bash tools/models/mob/mesh_shoot.sh <ログ> "<名前> <版> --dist 12 --eye 3 --headbone head --mscale 1.4 --hdist 5 --anims a,b" ...
# 1 体ごとに lord_shots.py（台本）→ runShots → mob_sheet.py（docs/review/mob_rebuild/<名前>_mesh_<版>_ingame_1204.png）。
# 終わるとログに ALLDONE。起動時に落ちた体（ログに "Game crashed"）はもう一度流す。
cd "$(dirname "$0")/../../.."
LOG=$1; shift
: > "$LOG"
SUM='summon skyabyss:{n} 0.5 -60 3.5 {{NoAI:1b,Rotation:[0f,0f],PersistenceRequired:1b}}'
for spec in "$@"; do
  set -- $spec
  n=$1; t=$2; shift 2
  python -I tools/models/mob/lord_shots.py $n $t --cmd "$SUM" "$@" >> "$LOG" 2>&1
  ./gradlew runShots -Pscript=tools/shots/mob_mesh_${n}_${t}.txt >> "$LOG" 2>&1
  python -I tools/models/mob/mob_sheet.py mob_mesh_${n}_${t} docs/review/mob_rebuild/${n}_mesh_${t}_ingame_1204.png --prefix ${t}_ >> "$LOG" 2>&1
  echo "DONE $n $t" >> "$LOG"
done
echo ALLDONE >> "$LOG"
