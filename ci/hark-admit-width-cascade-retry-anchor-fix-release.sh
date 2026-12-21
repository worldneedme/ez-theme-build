#!/usr/bin/env bash
set -euo pipefail
fail(){ printf 'HARK_SCREEN_EDGE_RELEASE_ADMISSION result=fail phase=%s\n' "$1"; exit 78; }
full=71d3197b74403e81a2699292abcc51e22def2412
full_control=fab9531774faf88517c421ebe43493bbc7607962
full_manifest=a28579700f1deb80a9c9d421fdcadb80e6e725b799a7f7aa2f579e380b44ecca
source=c41f409b8063bf94eeba313bdee44f09edebe913
[[ "$GITHUB_REPOSITORY" == worldneedme/ez-theme-build && "$GITHUB_REF" == refs/heads/ci/hark-width-cascade-retry-20261221 && "$GITHUB_EVENT_NAME" == push && "$GITHUB_ACTOR" == worldneedme && "$GITHUB_TRIGGERING_ACTOR" == worldneedme && "$GITHUB_RUN_ATTEMPT" == 1 && "$GITHUB_RUN_NUMBER" == 1 ]] || fail context
[[ "$APPROVED_CONTROL" =~ ^[0-9a-f]{40}$ && "$APPROVED_TRIGGER" =~ ^[0-9a-f]{40}$ ]] || fail missing_pins
[[ "$GITHUB_WORKFLOW_REF" == "worldneedme/ez-theme-build/.github/workflows/publish-hark-width-cascade-retry-anchor-fix-fixed-demo.yml@refs/heads/ci/hark-width-cascade-retry-20261221" ]] || fail workflow_ref
[[ "$full" =~ ^[a-f0-9]{40}$ && "$full_manifest" =~ ^[a-f0-9]{64}$ ]] || fail missing_full_pins
test "$GITHUB_SHA" = "$APPROVED_TRIGGER" && test "$BEFORE" = "$APPROVED_CONTROL" || fail pins
jq -e --arg b "$APPROVED_CONTROL" --arg a "$APPROVED_TRIGGER" --arg f "$GITHUB_REF" '
  .before==$b and .after==$a and .repository.full_name=="worldneedme/ez-theme-build" and
  .repository.private==false and .sender.login=="worldneedme" and .ref==$f and
  .forced==false and .created==false and .deleted==false
' "$GITHUB_EVENT_PATH" >/dev/null 2>&1 || fail payload
test "$(git rev-parse HEAD)" = "$APPROVED_TRIGGER" || fail checkout
test "$(git rev-list --parents -n1 HEAD)" = "$APPROVED_TRIGGER $APPROVED_CONTROL" || fail ancestry
test "$(git rev-list --parents -n1 "$APPROVED_CONTROL")" = "$APPROVED_CONTROL e6d60203df6dbf5f4fe16a49423b8c3eeda987d5" || fail control_base
test "$(git rev-list --parents -n1 "e6d60203df6dbf5f4fe16a49423b8c3eeda987d5")" = "e6d60203df6dbf5f4fe16a49423b8c3eeda987d5 4e3ebfc01b4238545ffda02eb9ce5ee87d1b98f6" || fail failed_publish_parent
test "$(git rev-list --parents -n1 "4e3ebfc01b4238545ffda02eb9ce5ee87d1b98f6")" = "4e3ebfc01b4238545ffda02eb9ce5ee87d1b98f6 $full" || fail recovered_full_base
test "$(git rev-list --parents -n1 "$full")" = "$full $full_control" || fail full_control_base
test "$full" = "71d3197b74403e81a2699292abcc51e22def2412" && test "$full_manifest" = "a28579700f1deb80a9c9d421fdcadb80e6e725b799a7f7aa2f579e380b44ecca" || fail full_retry_pins
test "$(git diff --name-status --no-renames "$APPROVED_CONTROL" HEAD)" = $'A\tci/hark-width-cascade-retry-anchor-fix-fixed-release.request' || fail marker
test -f ci/hark-width-cascade-retry-anchor-fix-fixed-release.request && test ! -L ci/hark-width-cascade-retry-anchor-fix-fixed-release.request || fail marker_type
cmp -s <(printf '%s\n' 'spec=hark-width-cascade-retry-anchor-fix-release-20261221' 'mode=publish-fixed-hark-demo' "candidate=$source" 'full_run=50821510813' "full_trigger=$full" "artifact_manifest=$full_manifest" "artifact_index=19b07d674a33e53be94de72aec663c7b0aa94eb4dd9a7cff488a10546daab2d7") ci/hark-width-cascade-retry-anchor-fix-fixed-release.request || fail request
[[ ${VERIFY_FULL_RECEIPT:-0} == 1 ]] || fail receipt_required
if [[ ${VERIFY_FULL_RECEIPT:-0} == 1 ]]; then
 curl -fsS --proto '=https' --retry 3 --max-time 15 -H "Authorization: Bearer $GH_READ_TOKEN" -H 'Accept: application/vnd.github+json' https://api.github.com/repos/worldneedme/ez-theme-build/actions/runs/50827359434 > "$RUNNER_TEMP/hark-width-previous-publish.json" || fail previous_publish_read
 curl -fsS --proto '=https' --retry 3 --max-time 15 -H "Authorization: Bearer $GH_READ_TOKEN" -H 'Accept: application/vnd.github+json' https://api.github.com/repos/worldneedme/ez-theme-build/actions/runs/50827359434/attempts/1/jobs > "$RUNNER_TEMP/hark-width-previous-jobs.json" || fail previous_publish_jobs
 python3 - "$RUNNER_TEMP" <<'HARK_PREVIOUS_PY' || fail previous_publish_was_not_prealias_abort
import json,sys
from pathlib import Path
p=Path(sys.argv[1]); r=json.loads((p/'hark-width-previous-publish.json').read_text()); j=json.loads((p/'hark-width-previous-jobs.json').read_text())
assert r['id']==50827359434 and r['run_attempt']==1 and r['event']=='push' and r['status']=='completed' and r['conclusion']=='failure'
assert r['repository']['full_name']=='worldneedme/ez-theme-build' and r['head_sha']=='e6d60203df6dbf5f4fe16a49423b8c3eeda987d5'
assert r['head_branch']=='ci/hark-width-cascade-retry-20261221' and r['path'].split('@')[0]=='.github/workflows/publish-hark-width-cascade-retry-fixed-demo.yml'
assert j['total_count']==len(j['jobs'])==2
jobs={x['id']:x for x in j['jobs']}
assert set(jobs)=={156865361722,156866082257}
assert all(x['head_sha']==r['head_sha'] and x['run_attempt']==1 and x['status']=='completed' for x in jobs.values())
assert jobs[156865361722]['name']=='build' and jobs[156865361722]['conclusion']=='success'
d=jobs[156866082257]; assert d['name']=='deploy-demo / Deploy Dist & 3-Round Live HTTPS Smoke' and d['conclusion']=='failure'
steps={v['name']:v['conclusion'] for v in d['steps']}
assert steps['Verify original Hark is serving the exact rollback build']=='failure'
assert all(steps[k]=='skipped' for k in ('Capture previous DEMO production deployment for rollback','Stage immutable Hark candidate and verify its exact files before switching the fixed alias','Roll back DEMO alias if any deployment acceptance step failed'))
print('HARK_WIDTH_PREVIOUS_PUBLISH result=preflight_abort alias_stage=skipped run=50827359434')
HARK_PREVIOUS_PY
 curl -fsS --retry 3 --max-time 15 -H "Authorization: Bearer $GH_READ_TOKEN" -H 'Accept: application/vnd.github+json' https://api.github.com/repos/worldneedme/ez-theme-build/actions/runs/50821510813 > "$RUNNER_TEMP/hark-v2-full-run.json" || fail full_run_read
 curl -fsS --retry 3 --max-time 15 -H "Authorization: Bearer $GH_READ_TOKEN" -H 'Accept: application/vnd.github+json' https://api.github.com/repos/worldneedme/ez-theme-build/actions/runs/50821510813/attempts/1/jobs > "$RUNNER_TEMP/hark-v2-full-jobs.json" || fail full_jobs_read
 curl -fsSL --proto "=https" --proto-redir "=https" --retry 3 --max-time 25 -H "Authorization: Bearer $GH_READ_TOKEN" -H 'Accept: application/vnd.github+json' https://api.github.com/repos/worldneedme/ez-theme-build/actions/jobs/156855769459/logs > "$RUNNER_TEMP/hark-width-verdict.log" || fail full_verdict_read
 python3 ci/verify-width-green.py "$RUNNER_TEMP/hark-v2-full-run.json" "$RUNNER_TEMP/hark-v2-full-jobs.json" 156855769459 "$RUNNER_TEMP/hark-width-verdict.log" > "$RUNNER_TEMP/hark-width-official.json" || fail full_result_guard
 jq -e --arg sha "a28579700f1deb80a9c9d421fdcadb80e6e725b799a7f7aa2f579e380b44ecca" --arg index "19b07d674a33e53be94de72aec663c7b0aa94eb4dd9a7cff488a10546daab2d7" '.manifest==$sha and .index==$index' "$RUNNER_TEMP/hark-width-official.json" >/dev/null || fail full_exact_artifact
fi
printf 'HARK_SCREEN_EDGE_RELEASE_ADMISSION result=pass full_run=50821510813\n'
