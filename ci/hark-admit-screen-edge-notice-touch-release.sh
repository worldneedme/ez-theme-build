#!/usr/bin/env bash
set -euo pipefail
fail(){ printf 'HARK_SCREEN_EDGE_RELEASE_ADMISSION result=fail phase=%s\n' "$1"; exit 78; }
full=965a0d9b4c2b94a88d40971629e02947e415e0d1
full_control=1042c6fbd5284b5bfee7cd04bf6d35ee3673accc
full_manifest=1aef065aadd035521214a50a635a0d0851c9d2b6ea7f5fb9750b1ce3b909b6cc
source=dca3c11be4f29ef2c7da47241ea0d51ef2468a9a
[[ "$GITHUB_REPOSITORY" == worldneedme/ez-theme-build && "$GITHUB_REF" == refs/heads/ci/hark-screen-edge-20261220 && "$GITHUB_EVENT_NAME" == push && "$GITHUB_ACTOR" == worldneedme && "$GITHUB_TRIGGERING_ACTOR" == worldneedme && "$GITHUB_RUN_ATTEMPT" == 1 && "$GITHUB_RUN_NUMBER" == 1 ]] || fail context
[[ "$APPROVED_CONTROL" =~ ^[0-9a-f]{40}$ && "$APPROVED_TRIGGER" =~ ^[0-9a-f]{40}$ ]] || fail missing_pins
[[ "$GITHUB_WORKFLOW_REF" == "worldneedme/ez-theme-build/.github/workflows/publish-hark-screen-edge-fixed-demo-notice-touch.yml@refs/heads/ci/hark-screen-edge-20261220" ]] || fail workflow_ref
[[ "$full" =~ ^[a-f0-9]{40}$ && "$full_manifest" =~ ^[a-f0-9]{64}$ ]] || fail missing_full_pins
test "$GITHUB_SHA" = "$APPROVED_TRIGGER" && test "$BEFORE" = "$APPROVED_CONTROL" || fail pins
jq -e --arg b "$APPROVED_CONTROL" --arg a "$APPROVED_TRIGGER" --arg f "$GITHUB_REF" '
  .before==$b and .after==$a and .repository.full_name=="worldneedme/ez-theme-build" and
  .repository.private==false and .sender.login=="worldneedme" and .ref==$f and
  .forced==false and .created==false and .deleted==false
' "$GITHUB_EVENT_PATH" >/dev/null 2>&1 || fail payload
test "$(git rev-parse HEAD)" = "$APPROVED_TRIGGER" || fail checkout
test "$(git rev-list --parents -n1 HEAD)" = "$APPROVED_TRIGGER $APPROVED_CONTROL" || fail ancestry
test "$(git rev-list --parents -n1 "$APPROVED_CONTROL")" = "$APPROVED_CONTROL $full" || fail control_base
test "$(git rev-list --parents -n1 "$full")" = "$full $full_control" || fail full_control_base
test "$full" = "965a0d9b4c2b94a88d40971629e02947e415e0d1" && test "$full_manifest" = "1aef065aadd035521214a50a635a0d0851c9d2b6ea7f5fb9750b1ce3b909b6cc" || fail full_retry_pins
test "$(git diff --name-status --no-renames "$APPROVED_CONTROL" HEAD)" = $'A\tci/hark-screen-edge-fixed-release-notice-touch.request' || fail marker
test -f ci/hark-screen-edge-fixed-release-notice-touch.request && test ! -L ci/hark-screen-edge-fixed-release-notice-touch.request || fail marker_type
cmp -s <(printf '%s\n' 'spec=hark-screen-edge-notice-touch-release-20261220' 'mode=publish-fixed-hark-demo' "candidate=$source" 'full_run=50632343087' "full_trigger=$full" "artifact_manifest=$full_manifest") ci/hark-screen-edge-fixed-release-notice-touch.request || fail request
[[ ${VERIFY_FULL_RECEIPT:-0} == 1 ]] || fail receipt_required
if [[ ${VERIFY_FULL_RECEIPT:-0} == 1 ]]; then
 curl -fsS --retry 3 --max-time 15 -H "Authorization: Bearer $GH_READ_TOKEN" -H 'Accept: application/vnd.github+json' https://api.github.com/repos/worldneedme/ez-theme-build/actions/runs/50632343087 > "$RUNNER_TEMP/hark-v2-full-run.json" || fail full_run_read
 curl -fsS --retry 3 --max-time 15 -H "Authorization: Bearer $GH_READ_TOKEN" -H 'Accept: application/vnd.github+json' https://api.github.com/repos/worldneedme/ez-theme-build/actions/runs/50632343087/attempts/1/jobs > "$RUNNER_TEMP/hark-v2-full-jobs.json" || fail full_jobs_read
 python3 - "$RUNNER_TEMP" <<'PY'
import json,sys
from pathlib import Path
p=Path(sys.argv[1])
r=json.loads((p/'hark-v2-full-run.json').read_text())
j=json.loads((p/'hark-v2-full-jobs.json').read_text())
assert r['id']==50632343087 and r['run_attempt']==1 and r['status']=='completed' and r['conclusion']=='success' and r['event']=='push' 
assert r['head_sha']=='965a0d9b4c2b94a88d40971629e02947e415e0d1' and r['head_branch']=='ci/hark-screen-edge-20261220'
assert r['repository']['full_name']=='worldneedme/ez-theme-build' and r['path'].split('@')[0]=='.github/workflows/validate-hark-screen-edge-notice-touch.yml'
assert j['total_count']==4 and len(j['jobs'])==4
assert all(x['status']=='completed' and x['conclusion']=='success' for x in j['jobs'])
assert {x['id']:x['name'] for x in j['jobs'] if x['conclusion']=='success'}=={156233780798:'admission',156233816276:'webkit / arm',156233816237:'chromium / arm',156239024841:'verdict'}
PY
fi
printf 'HARK_SCREEN_EDGE_RELEASE_ADMISSION result=pass full_run=50632343087\n'
