#!/usr/bin/env bash
set -euo pipefail
umask 077
fail(){ printf 'HARK_UI_FIXED_ADMISSION result=fail phase=%s\n' "$1"; exit 78; }
repo=worldneedme/ez-theme-build
ref=refs/heads/ci/hark-snow-b-fixed-release-r3-20261225
workflow=.github/workflows/hark-snow-b-fixed-release-r3-20261225.yml
marker=ci/hark-snow-b-fixed-release-r3-20261225.request
accepted=d3bff01ae6d66c64cd48a00e4150b3c3ab6c08df
accepted_base=96079b3567ce9bd914e951199f81c14d03fd4610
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
   "$(git rev-list --parents -n1 "$APPROVED_CONTROL")" == "$APPROVED_CONTROL 2b04d3684aa6b4c1c2f7e846577f74692e31ff2e" &&
   "$(git diff --name-status --no-renames "$APPROVED_CONTROL" HEAD)" == $'A\tci/hark-snow-b-fixed-release-r3-20261225.request' ]] || fail ancestry
[[ -f "$marker" && ! -L "$marker" ]] || fail marker_type
cmp -s "$marker" <(printf '%s\n' 'spec=hark-snow-b-fixed-release-r3-20261225' mode=publish-fixed-demo-only candidate=7b7318f5debc84ae59ad3f319092f1d4b35aea87 accepted_trigger="$accepted" accepted_run=51639156637 manifest=94edd658e0f16fa00477f29d40a6e83cbc7f48a8fe91e7ddac7c8dd1f6154b67 index=915d0f561786456e82d32f85834ff6af1a775d040dbc83b8c4373d5498ab33c2) || fail marker
p=$(mktemp -d -- "$RUNNER_TEMP/hark-release-receipt.XXXXXXXX")
trap 'rm -rf -- "$p"' EXIT
read_api() {
  curl -fsSL --proto '=https' --proto-redir '=https' --max-redirs 2 --retry 2 --max-time 25     -H "Authorization: Bearer $GH_READ_TOKEN" -H 'Accept: application/vnd.github+json'     "https://api.github.com/repos/worldneedme/ez-theme-build/actions/$1" > "$p/$2"
}
read_api runs/51639156637 run || fail run
read_api runs/51639156637/attempts/1/jobs jobs || fail jobs
read_api jobs/159625909965/logs verdict || fail verdict
read_api jobs/159617343561/logs notice || fail notice
read_api jobs/159617343527/logs grid || fail grid
read_api jobs/159617343484/logs snow || fail snow
read_api jobs/159617343646/logs chromium-classic || fail chromium_classic
read_api jobs/159617343786/logs webkit-classic || fail webkit_classic
curl -fsSL --proto '=https' --proto-redir '=https' --max-redirs 2 --retry 2 --max-time 25 -H "Authorization: Bearer $GH_READ_TOKEN" -H 'Accept: application/vnd.github+json' "https://api.github.com/repos/$repo/commits/$accepted" > "$p/accepted-commit" || fail accepted_commit
jq -e --arg t "$accepted" --arg c "$accepted_base" '.sha==$t and (.parents|length)==1 and .parents[0].sha==$c and (.files|length)==1 and .files[0].filename=="ci/hark-notice-demo-snow-b-r4.request" and .files[0].status=="added"' "$p/accepted-commit" >/dev/null || fail accepted_ancestry
read_api runs/51606350791 prior-run || fail prior_run
read_api runs/51606350791/attempts/1/jobs prior-jobs || fail prior_jobs
read_api jobs/159507599952/logs prior-deploy-log || fail prior_deploy_log
read_api runs/51644738880 r1-run || fail r1_run
read_api runs/51644738880/attempts/1/jobs r1-jobs || fail r1_jobs
read_api jobs/159635792536/logs r1-build-log || fail r1_build_log
read_api jobs/159636528076/logs r1-deploy-log || fail r1_deploy_log
read_api runs/51648658800 r2-run || fail r2_run
read_api runs/51648658800/attempts/1/jobs r2-jobs || fail r2_jobs
read_api jobs/159648894697/logs r2-build-log || fail r2_build_log
read_api jobs/159649121215/logs r2-deploy-log || fail r2_deploy_log
python3 ci/hark-snow-b-fixed-r3-receipt.py "$p" || fail receipts
printf '%s\n' 'HARK_NOTICE_SHOP_FIXED_ADMISSION result=pass accepted_run=51639156637'
