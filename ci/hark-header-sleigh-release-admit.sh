#!/usr/bin/env bash
set -euo pipefail
fail(){ printf 'HARK_V2_RELEASE_ADMISSION result=fail phase=%s\n' "$1"; exit 78; }
full=0b27494e8bc8d94bb514a24b7434fabdf20fd3f0
previous_attempt=81295a5baf5dd85b49da8af4987a211ce3258883
source=baff41316a854d0709434330bd19e5daac0cb8b9
[[ "$GITHUB_REPOSITORY" == worldneedme/ez-theme-build && "$GITHUB_REF" == refs/heads/ci/hark-header-sleigh-retry-20261220 && "$GITHUB_EVENT_NAME" == push && "$GITHUB_ACTOR" == worldneedme && "$GITHUB_TRIGGERING_ACTOR" == worldneedme && "$GITHUB_RUN_ATTEMPT" == 1 && "$GITHUB_RUN_NUMBER" == 1 ]] || fail context
[[ "$APPROVED_CONTROL" =~ ^[0-9a-f]{40}$ && "$APPROVED_TRIGGER" =~ ^[0-9a-f]{40}$ ]] || fail missing_pins
test "$GITHUB_SHA" = "$APPROVED_TRIGGER" && test "$BEFORE" = "$APPROVED_CONTROL" || fail pins
test "$(git rev-list --parents -n1 HEAD)" = "$APPROVED_TRIGGER $APPROVED_CONTROL" || fail ancestry
test "$(git rev-list --parents -n1 "$APPROVED_CONTROL")" = "$APPROVED_CONTROL $previous_attempt" || fail control_base
test "$(git diff --name-status --no-renames "$APPROVED_CONTROL" HEAD)" = $'A\tci/hark-header-sleigh-release-retry.request' || fail marker
cmp -s <(printf '%s\n%s\n' "$source" '50608502629' '50610646124') ci/hark-header-sleigh-release-retry.request || fail request
if [[ ${VERIFY_FULL_RECEIPT:-0} == 1 ]]; then
 curl -fsS --retry 3 --max-time 15 -H "Authorization: Bearer $GH_READ_TOKEN" -H 'Accept: application/vnd.github+json' https://api.github.com/repos/worldneedme/ez-theme-build/actions/runs/50608502629 > "$RUNNER_TEMP/hark-v2-full-run.json" || fail full_run_read
 curl -fsS --retry 3 --max-time 15 -H "Authorization: Bearer $GH_READ_TOKEN" -H 'Accept: application/vnd.github+json' https://api.github.com/repos/worldneedme/ez-theme-build/actions/runs/50608502629/attempts/1/jobs > "$RUNNER_TEMP/hark-v2-full-jobs.json" || fail full_jobs_read
 python3 - "$RUNNER_TEMP" <<'PY'
import json,sys
from pathlib import Path
p=Path(sys.argv[1])
r=json.loads((p/'hark-v2-full-run.json').read_text())
j=json.loads((p/'hark-v2-full-jobs.json').read_text())
assert r['id']==50608502629 and r['run_attempt']==1 and r['conclusion']=='success' and r['event']=='push'
assert r['head_sha']=='0b27494e8bc8d94bb514a24b7434fabdf20fd3f0' and r['head_branch']=='ci/hark-header-sleigh-retry-20261220'
assert r['repository']['full_name']=='worldneedme/ez-theme-build' and r['path'].split('@')[0]=='.github/workflows/validate-hark-header-sleigh-retry.yml'
assert j['total_count']==4
assert {x['id']:x['name'] for x in j['jobs'] if x['conclusion']=='success'}=={156159265969:'admission',156159301733:'webkit / arm',156159301660:'chromium / arm',156164033325:'verdict'}
PY
fi
printf 'HARK_V2_RELEASE_ADMISSION result=pass full_run=50608502629\n'
