#!/usr/bin/env bash
set -euo pipefail
umask 077
ctl="$GITHUB_WORKSPACE/ci"
p="$RUNNER_TEMP/ez-micro-v2-parity"
cd "$p"
trap 'rc=$?; if [[ -f "$p/sleigh-loop.raw" ]]; then grep -E "^HARK_(STATIC_FRAME_ENV|STATIC_COLD_FRAME_ENV|STATIC_RUNNER_LOAD|STATIC_FOREGROUND|STATIC_ATOMIC_READY|SLEIGH_STATIC) " "$p/sleigh-loop.raw" || true; fi; exit "$rc"' ERR
# Assemble only the immutable demo session fixture prefix, then append the
# dedicated read-only static contract, superseding traversal at the owner's instruction.
left="$(bash "$ctl/hark-parity-budget.sh")"
((left<=75)) || left=75
printf '%s  %s\n' 28039560bd336f03181d22d8a667edbdbe6ab4af329462efc47822d6cf75a614 "$ctl/hark-static-online-open-diagnostic-r3.cjs" | sha256sum --strict --status -c
cp "$ctl/hark-static-online-open-diagnostic-r3.cjs" "$RUNNER_TEMP/hark-sleigh-composed.cjs"
# The admission gate pins the exact control tree including the loopback-only R3 witness.
test "$(git -C "$GITHUB_WORKSPACE" hash-object "$ctl/hark-sg-static-atomic-witness-r3.cjs")" = "$(git -C "$GITHUB_WORKSPACE" rev-parse HEAD:ci/hark-sg-static-atomic-witness-r3.cjs)"
cat "$ctl/hark-sg-static-atomic-witness-r3.cjs" >> "$RUNNER_TEMP/hark-sleigh-composed.cjs"
bash "$ctl/hark-demo-playwright-oci-run-snow-b-r4.sh" "$left" "$RUNNER_TEMP/hark-sleigh-composed.cjs" >"$p/sleigh-loop.raw" 2>&1 || {
  grep -E '^HARK_(SLEIGH_STATIC|STATIC_OPEN|STATIC_OPEN_QUERY|STATIC_ROUTE_DIAG|STATIC_FRAME_ENV|STATIC_COLD_FRAME_ENV|STATIC_RUNNER_LOAD|STATIC_FOREGROUND|STATIC_ATOMIC_READY) ' "$p/sleigh-loop.raw" || true
  exit 1
}
test "$(grep -c '^HARK_SLEIGH_STATIC engine=.* result=pass$' "$p/sleigh-loop.raw")" = 6
python3 - "$p/sleigh-loop.raw" "$HARK_PARITY_ENGINE" <<'PY'
import json,sys
from pathlib import Path
raw=Path(sys.argv[1]).read_text().splitlines()
env=[json.loads(x[len('HARK_STATIC_FRAME_ENV '):]) for x in raw if x.startswith('HARK_STATIC_FRAME_ENV ')]
assert len(env)==1 and env[0]['engine']==sys.argv[2] and env[0]['where']=='same-engine-sterile-before-cold-contexts' and env[0]['visible'] is True and env[0]['count']==6 and env[0]['elapsed']<=1000
cold=[json.loads(x[len('HARK_STATIC_COLD_FRAME_ENV '):]) for x in raw if x.startswith('HARK_STATIC_COLD_FRAME_ENV ')]
assert len(cold)==11 and {(x['width'],x['height'],x['theme'],x['mode'],x['motion']) for x in cold}=={(w,h,t,m,motion) for w,h,t in ((320,700,'light'),(390,844,'light'),(390,844,'dark'),(1440,900,'light'),(1440,900,'dark')) for m,motion in (('cold-reduced','reduce'),('normal','no-preference'))}|{(390,844,'light','ordinary','no-preference')}
assert all(x['engine']==sys.argv[2] and x['where']=='same-profile-sterile-before-fresh-context' and x['visible'] is True and x['focused'] is True and x['count']>=6 and x['elapsed']<=1000 and len(x['gaps'])==x['count']-1 and min(x['gaps'])>=0 and max(x['gaps'])<=100 and sum(x['gaps'])>=319 for x in cold)
load=[json.loads(x[len('HARK_STATIC_RUNNER_LOAD '):]) for x in raw if x.startswith('HARK_STATIC_RUNNER_LOAD ')]
assert len([x for x in load if x['where']=='before-product-open'])==10 and len([x for x in load if x['where']=='profile-finally'])==5

foreground=[json.loads(x[len('HARK_STATIC_FOREGROUND '):]) for x in raw if x.startswith('HARK_STATIC_FOREGROUND ')]
assert len(foreground)==11 and all(x['before']['visible'] is True and x['after']['visible'] is True for x in foreground)
rows=[json.loads(x[len('HARK_STATIC_ATOMIC_READY '):]) for x in raw if x.startswith('HARK_STATIC_ATOMIC_READY ')]
assert len(rows)==20 and {(x['width'],x['theme'],x['mode']) for x in rows}=={(w,t,m) for w,t in ((320,'light'),(390,'light'),(390,'dark'),(1440,'light'),(1440,'dark')) for m in ('normal','cold-reduced','live-normal','live-reduced')}
for x in rows:
  assert x['engine']==sys.argv[2] and x['maxCount']==1 and x['readyMs']<=2500
  c=x['lastCard']; assert all(c[k] is True for k in ('loaded','fadeDone','identity','portal','aligned')) and c['opacity']>=.99
  q=x['independentDOM']; assert q['documentVisible'] is True and q['originCount']>=1 and q['paperCount']>=1 and q['activeCount']>=1 and q['allArt']>=1
  assert len(x['rafGaps'])==x['frames'] and all(t>=0 for t in x['rafGaps'])
  if x['mode'] in ('normal','cold-reduced'):
    assert x['readyMs']>=1000 and x['readyFrames']>=6
  else:
    assert x['initialCount']==1 and x['zeroFrames']==0 and x['nodeChanges']==0
print('HARK_STATIC_ATOMIC_GATE rows=20 exact_identity=1 same_node_live=1 sterile_profiles=11')
PY
for case in 320/light 390/light 390/dark 1440/light 1440/dark; do
 width=${case%/*}; theme=${case#*/}
 row=$(grep -Ex "^HARK_SLEIGH_STATIC engine=$HARK_PARITY_ENGINE width=$width theme=$theme .* normal=static reduced=static shadow=static result=pass$" "$p/sleigh-loop.raw")
 printf '%s\n' "$row" | LC_ALL=C awk '{for(i=1;i<=NF;i++){split($i,a,"=");v[a[1]]=a[2]}} END {exit !(NR==1 && v["settleFrames"]>=6 && v["settleMs"]<=2500 && v["entranceRelative"]<.2 && v["frames"]>=3 && v["sampleMs"]>=180 && v["drift"]<.2 && v["relative"]<.2)}'
done
grep -Fxq "HARK_SLEIGH_STATIC engine=$HARK_PARITY_ENGINE mode=ordinary no_christmas_art=1 result=pass" "$p/sleigh-loop.raw"
grep -E '^HARK_(STATIC_OPEN |STATIC_OPEN_QUERY |STATIC_ATOMIC_READY |STATIC_FRAME_ENV |STATIC_COLD_FRAME_ENV |STATIC_FOREGROUND |STATIC_RUNNER_LOAD )' "$p/sleigh-loop.raw"

grep '^HARK_SLEIGH_STATIC engine=.* result=pass$' "$p/sleigh-loop.raw"
