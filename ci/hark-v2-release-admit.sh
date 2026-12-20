#!/usr/bin/env bash
set -euo pipefail
fail(){ printf 'HARK_V2_RELEASE_ADMISSION result=fail phase=%s\n' "$1"; exit 78; }
full=8c83da091b045458f303e87bed6e3ecb6b452086
source=badf95133ef8003c10396c4da36592aaf2a38b36
[[ "$GITHUB_REPOSITORY" == worldneedme/ez-theme-build && "$GITHUB_REF" == refs/heads/ci/hark-micro-v2-parity-20261220 && "$GITHUB_EVENT_NAME" == push && "$GITHUB_RUN_ATTEMPT" == 1 && "$GITHUB_RUN_NUMBER" == 1 ]] || fail context
[[ "$APPROVED_CONTROL" =~ ^[0-9a-f]{40}$ && "$APPROVED_TRIGGER" =~ ^[0-9a-f]{40}$ ]] || fail missing_pins
test "$GITHUB_SHA" = "$APPROVED_TRIGGER" && test "$BEFORE" = "$APPROVED_CONTROL" || fail pins
test "$(git rev-list --parents -n1 HEAD)" = "$APPROVED_TRIGGER $APPROVED_CONTROL" || fail ancestry
test "$(git rev-list --parents -n1 "$APPROVED_CONTROL")" = "$APPROVED_CONTROL $full" || fail control_base
test "$(git diff --name-status --no-renames "$APPROVED_CONTROL" HEAD)" = $'A\tci/hark-micro-v2-release.request' || fail marker
cmp -s <(printf '%s\n%s\n' "$source" '50589274329') ci/hark-micro-v2-release.request || fail request
if [[ ${VERIFY_FULL_RECEIPT:-0} == 1 ]]; then
 curl -fsS --retry 3 --max-time 15 -H 'Accept: application/vnd.github+json' https://api.github.com/repos/worldneedme/ez-theme-build/actions/runs/50589274329 > "$RUNNER_TEMP/hark-v2-full-run.json" || fail full_run_read
 curl -fsS --retry 3 --max-time 15 -H 'Accept: application/vnd.github+json' https://api.github.com/repos/worldneedme/ez-theme-build/actions/runs/50589274329/attempts/1/jobs > "$RUNNER_TEMP/hark-v2-full-jobs.json" || fail full_jobs_read
 python3 - "$RUNNER_TEMP" <<'PY'
import json,sys
from pathlib import Path
p=Path(sys.argv[1])
r=json.loads((p/'hark-v2-full-run.json').read_text())
j=json.loads((p/'hark-v2-full-jobs.json').read_text())
assert r['id']==50589274329 and r['run_attempt']==1 and r['conclusion']=='success' and r['event']=='push'
assert r['head_sha']=='8c83da091b045458f303e87bed6e3ecb6b452086' and r['head_branch']=='ci/hark-micro-v2-parity-20261220'
assert r['repository']['full_name']=='worldneedme/ez-theme-build' and r['path'].split('@')[0]=='.github/workflows/validate-hark-micro-v2-full.yml'
assert j['total_count']==4
assert {x['id']:x['name'] for x in j['jobs'] if x['conclusion']=='success'}=={156099370733:'admission',156099418533:'webkit / arm',156099418568:'chromium / arm',156103918057:'verdict'}
PY
fi
printf 'HARK_V2_RELEASE_ADMISSION result=pass full_run=50589274329\n'
