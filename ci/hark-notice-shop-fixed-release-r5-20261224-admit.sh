#!/usr/bin/env bash
set -euo pipefail
umask 077
fail(){ printf 'HARK_UI_FIXED_ADMISSION result=fail phase=%s\n' "$1"; exit 78; }
repo=worldneedme/ez-theme-build
ref=refs/heads/ci/hark-notice-shop-fixed-release-r5-20261224
workflow=.github/workflows/hark-notice-shop-fixed-release-r5-20261224.yml
marker=ci/hark-notice-shop-fixed-release-r5-20261224.request
accepted=91651dc90b34ec639d1687a3c7a5fa6d26d2fdeb
accepted_base=ee4ccd36ef233117070d138f4d76ec90ac34dbe3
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
   "$(git rev-list --parents -n1 "$APPROVED_CONTROL")" == "$APPROVED_CONTROL 4beaf988474d1402293bb06f84f94ba33ea4b87b" &&
   "$(git diff --name-status --no-renames "$APPROVED_CONTROL" HEAD)" == $'A\tci/hark-notice-shop-fixed-release-r5-20261224.request' ]] || fail ancestry
[[ -f "$marker" && ! -L "$marker" ]] || fail marker_type
cmp -s "$marker" <(printf '%s\n' 'spec=hark-notice-shop-fixed-release-r5-20261224' mode=recover-fixed-demo-only candidate=323323c2a62addc12972ace3f5c255cb063d95de accepted_trigger="$accepted" accepted_run=51583493218 manifest=f074ddcc9a5d2c2117f4251c9a2f24429acdff5f26a8d77080e5f2e7920db0ca index=df81d449137c8f278a86cf5146a3dad576707a3aa10839a085bf1215a05dfeda) || fail marker
p=$(mktemp -d -- "$RUNNER_TEMP/hark-release-receipt.XXXXXXXX")
trap 'rm -rf -- "$p"' EXIT
read_api() {
  curl -fsSL --proto '=https' --proto-redir '=https' --max-redirs 2 --retry 2 --max-time 25     -H "Authorization: Bearer $GH_READ_TOKEN" -H 'Accept: application/vnd.github+json'     "https://api.github.com/repos/worldneedme/ez-theme-build/actions/$1" > "$p/$2"
}
read_api runs/51583493218 run || fail run
read_api runs/51583493218/attempts/1/jobs jobs || fail jobs
read_api jobs/159439489015/logs verdict || fail verdict
read_api jobs/159431156642/logs notice || fail notice
read_api jobs/159431156721/logs grid || fail grid
read_api jobs/159431156811/logs chromium-classic || fail chromium_classic
read_api jobs/159431156907/logs webkit-classic || fail webkit_classic
curl -fsSL --proto '=https' --proto-redir '=https' --max-redirs 2 --retry 2 --max-time 25 -H "Authorization: Bearer $GH_READ_TOKEN" -H 'Accept: application/vnd.github+json' "https://api.github.com/repos/$repo/commits/$accepted" > "$p/accepted-commit" || fail accepted_commit
jq -e --arg t "$accepted" --arg c "$accepted_base" '.sha==$t and (.parents|length)==1 and .parents[0].sha==$c and (.files|length)==1 and .files[0].filename=="ci/hark-notice-demo-r4.request" and .files[0].status=="added"' "$p/accepted-commit" >/dev/null || fail accepted_ancestry
read_api runs/51332095348 prior-run || fail prior_run
read_api runs/51332095348/attempts/1/jobs prior-jobs || fail prior_jobs
read_api jobs/158582111707/logs prior-deploy-log || fail prior_deploy_log
read_api runs/51589450251 failed-run || fail failed_run
read_api runs/51589450251/attempts/1/jobs failed-jobs || fail failed_jobs
read_api jobs/159451621147/logs failed-deploy-log || fail failed_log
read_api runs/51593376816 recovery-run || fail recovery_run
read_api runs/51593376816/attempts/1/jobs recovery-jobs || fail recovery_jobs
read_api jobs/159464357341/logs recovery-deploy-log || fail recovery_log
read_api runs/51597718366 recovery3-run || fail recovery3_run
read_api runs/51597718366/attempts/1/jobs recovery3-jobs || fail recovery3_jobs
read_api jobs/159478738085/logs recovery3-deploy-log || fail recovery3_log
read_api runs/51602127075 recovery4-run || fail recovery4_run
read_api runs/51602127075/attempts/1/jobs recovery4-jobs || fail recovery4_jobs
read_api jobs/159493446475/logs recovery4-deploy-log || fail recovery4_log
python3 ci/hark-notice-shop-fixed-r5-receipt.py "$p" || fail receipts
printf '%s\n' 'HARK_NOTICE_SHOP_FIXED_ADMISSION result=pass accepted_run=51583493218'
