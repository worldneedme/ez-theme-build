#!/usr/bin/env bash
set -euo pipefail
umask 077
fail(){ printf 'HARK_UI_FIXED_ADMISSION result=fail phase=%s\n' "$1"; exit 78; }
repo=worldneedme/ez-theme-build
ref=refs/heads/ci/hark-order-max-static-fixed-release-r3-20261223
workflow=.github/workflows/hark-order-max-static-fixed-release-r3-20261223.yml
marker=ci/hark-order-max-static-fixed-release-r3-20261223.request
accepted=64746056287f7a8a47cedb8262db3802f50f92fa
accepted_base=02fc67f0a978ed8a15f01c04f12b9396c3ea4fc7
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
   "$(git rev-list --parents -n1 "$APPROVED_CONTROL")" == "$APPROVED_CONTROL e4fb079cd33b89c25e9a06e8f4865d1d85842fb9" &&
   "$(git diff --name-status --no-renames "$APPROVED_CONTROL" HEAD)" == $'A\tci/hark-order-max-static-fixed-release-r3-20261223.request' ]] || fail ancestry
[[ -f "$marker" && ! -L "$marker" ]] || fail marker_type
cmp -s "$marker" <(printf '%s\n' 'spec=hark-order-max-static-fixed-release-r3-20261223' mode=publish-fixed-demo-only candidate=e576d9ebaa8473ed5166ff199e1a25415aa2b616 accepted_trigger="$accepted" accepted_run=51312193537 manifest=b2fb3716a39b7bced3f053c5b43d09ad29602236962386b79463b89952e1f841 index=1a56282ac697fe4ae3b75dea18c47f285ae2bfeda0cbc8a37559f74124306c1e) || fail marker
p=$(mktemp -d -- "$RUNNER_TEMP/hark-ui-receipt.XXXXXXXX")
trap 'rm -rf -- "$p"' EXIT
export HARK_RECEIPT_DIR="$p"
read_api() {
  curl -fsSL --proto '=https' --proto-redir '=https' --max-redirs 2 --retry 2 --max-time 25 \
    -H "Authorization: Bearer $GH_READ_TOKEN" -H 'Accept: application/vnd.github+json' \
    "https://api.github.com/repos/worldneedme/ez-theme-build/actions/$1" > "$p/$2"
}
read_api runs/51312193537 run || fail run
read_api runs/51312193537/attempts/1/jobs jobs || fail jobs
read_api jobs/158524517869/logs verdict || fail verdict
read_api jobs/158514046730/logs webkit || fail webkit
read_api jobs/158514046858/logs chromium || fail chromium
read_api jobs/158514046923/logs chromium-classic || fail chromium_classic
read_api jobs/158514046648/logs webkit-classic || fail webkit_classic
# Independent original acceptance trigger commit verification.
curl -fsSL --proto '=https' --proto-redir '=https' --max-redirs 2 --max-time 25 -H "Authorization: Bearer $GH_READ_TOKEN" -H 'Accept: application/vnd.github+json' "https://api.github.com/repos/$repo/commits/$accepted" > "$p/accepted-commit" || fail accepted_commit
jq -e --arg t "$accepted" --arg c "$accepted_base" '.sha==$t and (.parents|length)==1 and .parents[0].sha==$c and (.files|length)==1 and .files[0].filename=="ci/hark-order-max-clean-r7.request" and .files[0].status=="added"' "$p/accepted-commit" >/dev/null || fail accepted_ancestry
python3 ci/hark-ui-fixed-release-receipt.py "$p" || fail receipt
read_api runs/51132377193 old-run || fail old_run
read_api runs/51132377193/attempts/1/jobs old-jobs || fail old_jobs
read_api jobs/157907387291/logs old-deploy-log || fail old_deploy_log
python3 ci/hark-ui-failed-release-receipt.py "$p" || fail old_rollback
read_api runs/51148318445 older-run || fail older_run
read_api runs/51148318445/attempts/1/jobs older-jobs || fail older_jobs
read_api jobs/157962604096/logs older-deploy-log || fail older_deploy_log
python3 ci/hark-ui-sleigh-retired-receipt.py "$p" || fail older_rollback
read_api runs/51159850716 prior-run || fail prior_run
read_api runs/51159850716/attempts/1/jobs prior-jobs || fail prior_jobs
jq -e '.id==51159850716 and .run_attempt==1 and .status=="completed" and .conclusion=="success" and .head_sha=="713dfe4af8f71eabc66f8a24fc53b2e952662f51"' "$p/prior-run" >/dev/null || fail prior_receipt
jq -e 'any(.jobs[]; .id==158003021186 and .status=="completed" and .conclusion=="success")' "$p/prior-jobs" >/dev/null || fail prior_deploy
read_api jobs/158003021186/logs prior-deploy-log || fail prior_deploy_log
grep -Eq '^\S+ DEMO_CANDIDATE_TRANSACTION release=a39eb024f9c85c90c23d103b81bff681b1ff340489ea06089ec33df29388a848 source=edce17b3f47c90520374f8aff574c27da4b962ac dist=1cd7d8e7e10012125d602bde730c972e53e3a254 manifest=a1238e4c75fdbe7f728e9b12768a3ad34ab85d0c15b3a64b7e0b6c0fd9de8446 files=409' "$p/prior-deploy-log" || fail prior_transaction
grep -Eq '^\S+ DEMO_ALIAS_ASSIGNED=ez1105-hark-demo.vercel.app deployment=dpl_Hg3neKviXyese5pbU5BfiLcYiGRL previous=dpl_6UVGDWTgfiJ8tB73uD2Y8Bto8hsZ' "$p/prior-deploy-log" || fail prior_alias
grep -Eq '^\S+ DEMO_ALIAS_CONTENT_READY status=200 index_sha256=8dc3f9976c3eb38a2ecbfd3a886a7bda0895a11443070d15c5cb6a9725141034' "$p/prior-deploy-log" || fail prior_index
read_api runs/51318342055 failed-static-run || fail failed_static_run
read_api runs/51318342055/attempts/1/jobs failed-static-jobs || fail failed_static_jobs
jq -e '.id==51318342055 and .run_attempt==1 and .status=="completed" and .conclusion=="failure" and .head_sha=="f1d2d6b72d0168267599e0517624499e95a6370b"' "$p/failed-static-run" >/dev/null || fail failed_static_receipt
jq -e '.total_count==2 and any(.jobs[]; .id==158534843710 and .status=="completed" and .conclusion=="success") and any(.jobs[]; .id==158535626500 and .status=="completed" and .conclusion=="failure" and any(.steps[]; .name=="Verify live eight-width composition, calendar and desktop/mobile micro" and .conclusion=="failure") and any(.steps[]; .name=="Roll back DEMO alias if any deployment acceptance step failed" and .conclusion=="success"))' "$p/failed-static-jobs" >/dev/null || fail failed_static_scope
read_api jobs/158534843710/logs failed-static-build-log || fail failed_static_build_log
read_api jobs/158535626500/logs failed-static-deploy-log || fail failed_static_deploy_log
grep -Eq '^\S+ HARK_SCREEN_EDGE_DIST result=pass sha=d35e8c5a70a16397c5726db8303b3422d98add7a index=1a56282ac697fe4ae3b75dea18c47f285ae2bfeda0cbc8a37559f74124306c1e wire=09dfd7c9a4bcfb95fb2773d6f25efc824cdd86d5ec3d001b5d4b9216b2802d2a' "$p/failed-static-build-log" || fail failed_dist
grep -Eq '^\S+ DEMO_CANDIDATE_TRANSACTION release=fa48c44fa4b5c3b50f4b2cbec2fb4f9cb93c1c3b9838b28610d8af8d8f05c4e7 source=e576d9ebaa8473ed5166ff199e1a25415aa2b616 dist=d35e8c5a70a16397c5726db8303b3422d98add7a manifest=09dfd7c9a4bcfb95fb2773d6f25efc824cdd86d5ec3d001b5d4b9216b2802d2a files=409' "$p/failed-static-deploy-log" || fail failed_transaction
grep -Eq '^\S+ HARK_SLEIGH_STATIC result=fail reason=Expected values to be strictly equal:' "$p/failed-static-deploy-log" || fail prior_failure
grep -Eq '^\S+ HARK_WIDTH_ROLLBACK_BYTES result=pass index_and_seam_css=verified' "$p/failed-static-deploy-log" || fail prior_rollback_bytes
grep -Eq '^\S+ DEMO_ROLLBACK_ALIAS=ez1105-hark-demo.vercel.app deployment=dpl_Hg3neKviXyese5pbU5BfiLcYiGRL previous=dpl_6syNsqNq7vwqRF3LNPSqaEHdTmNb' "$p/failed-static-deploy-log" || fail prior_rollback_alias
read_api runs/51328899564 r2-run || fail r2_run
read_api runs/51328899564/attempts/1/jobs r2-jobs || fail r2_jobs
jq -e '.id==51328899564 and .run_attempt==1 and .status=="completed" and .conclusion=="failure" and .head_sha=="e4fb079cd33b89c25e9a06e8f4865d1d85842fb9"' "$p/r2-run" >/dev/null || fail r2_receipt
jq -e '.total_count==2 and any(.jobs[]; .id==158570750375 and .conclusion=="success") and any(.jobs[]; .id==158571059622 and .conclusion=="failure" and any(.steps[]; .name=="Verify exact online static readiness first, fail closed before expensive regressions" and .conclusion=="failure") and any(.steps[]; .name=="Roll back DEMO alias if any deployment acceptance step failed" and .conclusion=="success"))' "$p/r2-jobs" >/dev/null || fail r2_scope
read_api jobs/158570750375/logs r2-build-log || fail r2_build_log
read_api jobs/158571059622/logs r2-deploy-log || fail r2_deploy_log
grep -Eq '^\S+ HARK_FIXED_RECOVERY_BYTES result=pass same_dist=d35e8c5a70a16397c5726db8303b3422d98add7a index=1a56282ac697fe4ae3b75dea18c47f285ae2bfeda0cbc8a37559f74124306c1e wire=09dfd7c9a4bcfb95fb2773d6f25efc824cdd86d5ec3d001b5d4b9216b2802d2a no_build=1 no_new_deployment=1' "$p/r2-build-log" || fail r2_bytes
grep -Eq '^\S+ VERCEL_EXACT_CANDIDATE_LOOKUP deployment=dpl_6syNsqNq7vwqRF3LNPSqaEHdTmNb release=fa48c44fa4b5c3b50f4b2cbec2fb4f9cb93c1c3b9838b28610d8af8d8f05c4e7' "$p/r2-deploy-log" || fail r2_candidate
grep -Fq 'HARK_SLEIGH_STATIC result=fail reason=static-image-count {"engine":"chromium","width":390,"theme":"light","mode":"normal","count":0}' "$p/r2-deploy-log" || fail r2_failure
grep -Eq '^\S+ HARK_WIDTH_ROLLBACK_BYTES result=pass index_and_seam_css=verified' "$p/r2-deploy-log" || fail r2_rollback_bytes
grep -Eq '^\S+ DEMO_ROLLBACK_ALIAS=ez1105-hark-demo.vercel.app deployment=dpl_Hg3neKviXyese5pbU5BfiLcYiGRL previous=dpl_6syNsqNq7vwqRF3LNPSqaEHdTmNb' "$p/r2-deploy-log" || fail r2_rollback_alias
printf '%s\n' 'HARK_FIXED_RECOVERY_RECEIPT result=pass same_private_dist=d35e8c5a70a16397c5726db8303b3422d98add7a no_create=1'
printf '%s\n' 'HARK_UI_FIXED_ADMISSION result=pass accepted_run=51312193537'
