#!/bin/bash
# 自己テストを「新しい大陸のワールド」で流す (docs/HANDOFF.md の自己テスト。前は scratchpad にあって消えた)。
#   bash tools/dev/selftest_fresh.sh                       全部 (約 430 段。20〜30 分)
#   bash tools/dev/selftest_fresh.sh "cloudsea,skills"     段の指定 (SKYABYSS_SELFTEST_ONLY と同じ書き方)
#   bash tools/dev/selftest_fresh.sh "" myworld            ワールド名を決める (省くと selftest_<日時>)
# run/server.properties の level-name を一時的に替え、終わったら元に戻す。level-type は skyabyss:continent のまま。
# 雛形 (world_template.sh) は使わない (新しい世界で、建設から流すのが目的)。
set -u
only=${1:-}
name=${2:-selftest_$(date +%m%d_%H%M)}
props=run/server.properties
[ -f "$props" ] || { echo "no $props"; exit 1; }
orig=$(grep '^level-name=' "$props" | head -1)
grep -q '^level-type=skyabyss' "$props" || echo "[selftest_fresh] warning: level-type is not skyabyss:continent"
restore() { if [ -n "$orig" ]; then sed -i "s|^level-name=.*|$orig|" "$props"; fi; }
trap restore EXIT
if [ -n "$orig" ]; then sed -i "s|^level-name=.*|level-name=$name|" "$props"; else echo "level-name=$name" >> "$props"; fi
rm -rf "run/$name"
echo "[selftest_fresh] world run/$name only='${only}'"
SKYABYSS_NO_TEMPLATE=1 SKYABYSS_SELFTEST=1 SKYABYSS_SELFTEST_ONLY="$only" bash tools/dev/mc_run.sh runServer
code=$?
# まとめ: サーバーは段が落ちても 0 で終わるので、ログから数える。落ちた段があるか、最後まで流れていなければ終了コード 1
log=run/logs/latest.log
passed=$(grep -cE 'SELFTEST .* PASSED' "$log" 2>/dev/null)
failed=$(grep -cE 'SELFTEST .* FAILED' "$log" 2>/dev/null)
steps=$(grep -cE 'SELFTEST runner: .* took [0-9]+ ms' "$log" 2>/dev/null)
if ! grep -q 'SELFTEST runner: all steps done' "$log" 2>/dev/null; then
  echo "[selftest_fresh] SELFTEST FAILED: did not reach 'all steps done' (${steps:-0} steps ran, exit $code)"
  [ "$code" -eq 0 ] && code=1
elif [ "${failed:-0}" -gt 0 ]; then
  echo "[selftest_fresh] SELFTEST FAILED: $failed FAILED line(s), ${passed:-0} PASSED, $steps steps"
  grep -E 'SELFTEST .* FAILED' "$log" | sed -E 's/^.*SELFTEST /  /' | cut -c1-200 | head -20
  code=1
else
  echo "[selftest_fresh] SELFTEST PASSED: ${passed:-0} PASSED, 0 FAILED, $steps steps"
fi
echo "[selftest_fresh] exit $code (log: $log)"
exit $code
