#!/usr/bin/env bash
set -euo pipefail
umask 077
fail(){ printf 'HARK_UI_FIXED_ADMISSION result=fail phase=%s\n' "$1"; exit 78; }
repo=worldneedme/ez-theme-build
ref=refs/heads/ci/hark-ui-a11y-fixed-sleigh-phase-20261223
workflow=.github/workflows/hark-ui-a11y-fixed-sleigh-phase-20261223.yml
marker=ci/hark-ui-a11y-fixed-sleigh-phase-20261223.request
accepted=7a57b545c216bab8c6d354d91b4205fe36b6f3fc
accepted_base=a1fcc5b9b9104e7740eb02cc7c689b9cacbf0ad7
[[ "$GITHUB_REPOSITORY" == "$repo" && "$GITHUB_REF" == "$ref" && "$GITHUB_WORKFLOW_REF" == "$repo/$workflow@$ref" &&
   "$GITHUB_EVENT_NAME" == push && "$GITHUB_ACTOR" == worldneedme && "$GITHUB_TRIGGERING_ACTOR" == worldneedme &&
   "$GITHUB_RUN_ATTEMPT" == 1 && "$GITHUB_RUN_NUMBER" == 1 && "${VERIFY_FULL_RECEIPT:-0}" == 1 ]] || fail context
[[ "$APPROVED_CONTROL" =~ ^[0-9a-f]{40}$ && "$APPROVED_TRIGGER" =~ ^[0-9a-f]{40}$ &&
   "$GITHUB_SHA" == "$APPROVED_TRIGGER" && "$BEFORE" == "$APPROVED_CONTROL" ]] || fail pins
jq -e --arg b "$APPROVED_CONTROL" --arg a "$APPROVED_TRIGGER" --arg r "$repo" --arg f "$ref" '
   .before==$b and .after==$a and .repository.full_name==$r and .repository.private==false and .sender.login=="worldneedme"
   and .ref==$f and .forced==false and .created==false and .deleted==false
' "$GITHUB_EVENT_PATH" >/dev/null || fail payload
[[ "$(git rev-parse HEAD)" == "$APPROVED_TRIGGER" &&
   "$(git rev-list --parents -n1 HEAD)" == "$APPROVED_TRIGGER $APPROVED_CONTROL" &&
   "$(git rev-list --parents -n1 "$APPROVED_CONTROL")" == "$APPROVED_CONTROL a60ca47b111c219689a022a1a6e720aa01da6c97" &&
   "$(git rev-list --parents -n1 a60ca47b111c219689a022a1a6e720aa01da6c97)" == "a60ca47b111c219689a022a1a6e720aa01da6c97 6cea40d5f3f12faf2122ab9f43038e02782ff3c1" &&
   "$(git rev-list --parents -n1 6cea40d5f3f12faf2122ab9f43038e02782ff3c1)" == "6cea40d5f3f12faf2122ab9f43038e02782ff3c1 d7faf9ae29a5cb4889796a98eb612827b9cd6845" &&
   "$(git rev-list --parents -n1 d7faf9ae29a5cb4889796a98eb612827b9cd6845)" == "d7faf9ae29a5cb4889796a98eb612827b9cd6845 0599fa4edcce6789b9048cd74adc173bcee7c45a" &&
   "$(git rev-list --parents -n1 0599fa4edcce6789b9048cd74adc173bcee7c45a)" == "0599fa4edcce6789b9048cd74adc173bcee7c45a 8538764433a0c412e2ea023b3d12e591bb59a980" &&
   "$(git rev-list --parents -n1 "8538764433a0c412e2ea023b3d12e591bb59a980")" == "8538764433a0c412e2ea023b3d12e591bb59a980 3588b2375c775445329fbb36dd4176f1d626ea16" &&
   "$(git rev-list --parents -n1 "3588b2375c775445329fbb36dd4176f1d626ea16")" == "3588b2375c775445329fbb36dd4176f1d626ea16 $accepted" &&
   "$(git rev-list --parents -n1 "$accepted")" == "$accepted $accepted_base" &&
   "$(git diff --name-status --no-renames "$APPROVED_CONTROL" HEAD)" == $'A\tci/hark-ui-a11y-fixed-sleigh-phase-20261223.request' ]] || fail ancestry
[[ -f "$marker" && ! -L "$marker" ]] || fail marker_type
cmp -s "$marker" <(printf '%s\n' 'spec=hark-ui-a11y-fixed-sleigh-phase-20261223' mode=publish-fixed-demo-only candidate=edce17b3f47c90520374f8aff574c27da4b962ac accepted_trigger="$accepted" accepted_run=51126422005 manifest=3b308910b7e4423a649576287e17beb17ba649d3b45484f3dee41404ce744be4 index=8dc3f9976c3eb38a2ecbfd3a886a7bda0895a11443070d15c5cb6a9725141034) || fail marker
p=$(mktemp -d -- "$RUNNER_TEMP/hark-ui-receipt.XXXXXXXX")
trap 'rm -rf -- "$p"' EXIT
export HARK_RECEIPT_DIR="$p"
read_api() {
  curl -fsSL --proto '=https' --proto-redir '=https' --max-redirs 2 --retry 2 --max-time 25 \
    -H "Authorization: Bearer $GH_READ_TOKEN" -H 'Accept: application/vnd.github+json' \
    "https://api.github.com/repos/worldneedme/ez-theme-build/actions/$1" > "$p/$2"
}
read_api runs/51126422005 run || fail run
read_api runs/51126422005/attempts/1/jobs jobs || fail jobs
read_api jobs/157896952164/logs verdict || fail verdict
read_api jobs/157885422791/logs webkit || fail webkit
read_api jobs/157885423131/logs chromium || fail chromium
python3 ci/hark-ui-fixed-release-receipt.py "$p" || fail receipt
read_api runs/51132377193 old-run || fail old_run
read_api runs/51132377193/attempts/1/jobs old-jobs || fail old_jobs
read_api jobs/157907387291/logs old-deploy-log || fail old_deploy_log
python3 ci/hark-ui-failed-release-receipt.py "$p" || fail old_rollback
read_api runs/51148318445 older-run || fail older_run
read_api runs/51148318445/attempts/1/jobs older-jobs || fail older_jobs
read_api jobs/157962604096/logs older-deploy-log || fail older_deploy_log
python3 ci/hark-ui-sleigh-retired-receipt.py "$p" || fail older_rollback
printf '%s\n' 'HARK_UI_FIXED_ADMISSION result=pass accepted_run=51126422005'
