#!/usr/bin/env bash
set -euo pipefail
umask 077
fail(){ printf 'HARK_COMBINED_FIXED_ADMISSION result=fail phase=%s\n' "$1"; exit 78; }
repo=worldneedme/ez-theme-build
ref=refs/heads/ci/hark-demo-date-geometry-fixed-release-20261227
workflow=.github/workflows/hark-demo-date-geometry-fixed-release-20261227.yml
marker=ci/hark-demo-date-geometry-fixed-release-20261227.request
accepted_t=c8bb72e42c2a8604a72eb95def17d05510949e64
accepted_c=3b298814a48a90806ad4db7a75bd2c4038887ebc
accepted_run=51990044053
accepted_branch=ci/hark-demo-date-geometry-precheck-20261227-r4
accepted_marker=ci/hark-demo-date-geometry-precheck-r4.request
[[ "$GITHUB_REPOSITORY" == "$repo" && "$GITHUB_REF" == "$ref" && "$GITHUB_WORKFLOW_REF" == "$repo/$workflow@$ref" &&
   "$GITHUB_EVENT_NAME" == push && "$GITHUB_ACTOR" == worldneedme && "$GITHUB_TRIGGERING_ACTOR" == worldneedme &&
   "$GITHUB_RUN_ATTEMPT" == 1 && "$GITHUB_RUN_NUMBER" == 1 && "${VERIFY_FULL_RECEIPT:-0}" == 1 ]] || fail context
[[ "$APPROVED_CONTROL" =~ ^[0-9a-f]{40}$ && "$APPROVED_TRIGGER" =~ ^[0-9a-f]{40}$ &&
   "$GITHUB_SHA" == "$APPROVED_TRIGGER" && "$BEFORE" == "$APPROVED_CONTROL" ]] || fail pins
[[ "$accepted_t" =~ ^[0-9a-f]{40}$ && "$accepted_c" =~ ^[0-9a-f]{40}$ && "$accepted_run" =~ ^[1-9][0-9]+$ ]]
jq -e --arg b "$APPROVED_CONTROL" --arg a "$APPROVED_TRIGGER" --arg r "$repo" --arg f "$ref" '
   .before==$b and .after==$a and .repository.full_name==$r and .repository.private==false and .sender.login=="worldneedme"
   and .ref==$f and .forced==false and .created==false and .deleted==false
' "$GITHUB_EVENT_PATH" >/dev/null || fail payload
[[ "$(git rev-parse HEAD)" == "$APPROVED_TRIGGER" &&
   "$(git rev-list --parents -n1 HEAD)" == "$APPROVED_TRIGGER $APPROVED_CONTROL" &&
   "$(git rev-list --parents -n1 "$APPROVED_CONTROL")" == "$APPROVED_CONTROL 8997aff4639a2e21a918c972865a3c5144c83f37" &&
   "$(git diff --name-status --no-renames "$APPROVED_CONTROL" HEAD)" == $'A\tci/hark-demo-date-geometry-fixed-release-20261227.request' ]] || fail ancestry
[[ -f "$marker" && ! -L "$marker" ]] || fail marker_type
cmp -s "$marker" <(printf '%s\n' 'spec=hark-demo-date-geometry-fixed-release-20261227' mode=publish-fixed-demo-only candidate=de8a5faba80e11a6c713b44f7e5b1cfab2129603 accepted_trigger="$accepted_t" accepted_run="$accepted_run" manifest=de9221699e8b592e23cb4bdabcc37af5b14e104e75833e2f1f44cf9768f63fcd index=a113a792b4009f4fa261a4c2ea8c0af197819fa39c6af1c90ae0ed787e733c47 wire=b92d63cbb93eac700b6615e9ca9a7ae6cb482155502e46fa39712386ced77f05 rollback=dpl_HR5byZdXj8aby7j73Z4WCNhQL8fk rollback_index=915d0f561786456e82d32f85834ff6af1a775d040dbc83b8c4373d5498ab33c2) || fail marker
p=$(mktemp -d -- "$RUNNER_TEMP/hark-combined-release-receipt.XXXXXXXX")
trap 'rm -rf -- "$p"' EXIT
read_api() {
  curl -fsSL --proto '=https' --proto-redir '=https' --max-redirs 2 --retry 2 --max-time 25 \
    -H "Authorization: Bearer $GH_READ_TOKEN" -H 'Accept: application/vnd.github+json' \
    "https://api.github.com/repos/worldneedme/ez-theme-build/actions/$1" > "$p/$2"
}
read_api "runs/$accepted_run" run || fail run
read_api "runs/$accepted_run/attempts/1/jobs?per_page=100" jobs || fail jobs
curl -fsSL --proto '=https' --proto-redir '=https' --max-redirs 2 --retry 2 --max-time 25 -H "Authorization: Bearer $GH_READ_TOKEN" -H 'Accept: application/vnd.github+json' "https://api.github.com/repos/$repo/commits/$accepted_t" > "$p/accepted-commit" || fail accepted_commit
jq -e --arg t "$accepted_t" --arg c "$accepted_c" --arg f "$accepted_marker" '.sha==$t and (.parents|length)==1 and .parents[0].sha==$c and (.files|length)==1 and .files[0].filename==$f and .files[0].status=="added"' "$p/accepted-commit" >/dev/null || fail accepted_ancestry
jq -e --arg t "$accepted_t" --arg b "$accepted_branch" --arg r "$repo" --argjson id "$accepted_run" '.id==$id and .head_sha==$t and .head_branch==$b and .repository.full_name==$r and .head_repository.full_name==$r and .event=="push" and .status=="completed" and .conclusion=="success" and .run_attempt==1' "$p/run" >/dev/null || fail accepted_status
jq -e --argjson n 17 --argjson jobs '[{"id":160745953955,"name":"admission"},{"id":160746028821,"name":"geometry_webkit_normal"},{"id":160746028822,"name":"snow"},{"id":160746028828,"name":"grid"},{"id":160746028871,"name":"notice"},{"id":160746028884,"name":"geometry_chromium_reduced"},{"id":160746028886,"name":"geometry_webkit_reduced"},{"id":160746028893,"name":"geometry_chromium_normal"},{"id":160746028913,"name":"chromium / arm"},{"id":160746028939,"name":"chromium_width / arm"},{"id":160746028969,"name":"webkit_static / arm"},{"id":160746029005,"name":"webkit_width / arm"},{"id":160746029057,"name":"webkit / arm"},{"id":160746029078,"name":"webkit_ui / arm"},{"id":160746029093,"name":"chromium_ui / arm"},{"id":160746029107,"name":"webkit_route / arm"},{"id":160751306311,"name":"verdict"}]' '.total_count==$n and (.jobs|length)==$n and ([.jobs[]|{id,name}]|sort_by(.id))==($jobs|sort_by(.id)) and all(.jobs[];.status=="completed" and .conclusion=="success" and .run_attempt==1)' "$p/jobs" >/dev/null || fail jobs_exact
read_api jobs/160751306311/logs verdict || fail verdict
grep -E 'HARK_WIDTH_ARTIFACT manifest=de9221699e8b592e23cb4bdabcc37af5b14e104e75833e2f1f44cf9768f63fcd index=a113a792b4009f4fa261a4c2ea8c0af197819fa39c6af1c90ae0ed787e733c47 outputs=413 arms=15 logical_arms=11 date_geometry_only=1 geometry_candidate_jobs=4 old_negative_runtime=0 scope=verified[[:space:]]*$' "$p/verdict" >/dev/null || fail aggregate_manifest
grep -E 'HARK_DEMO_WIRE files=409 sha=b92d63cbb93eac700b6615e9ca9a7ae6cb482155502e46fa39712386ced77f05[[:space:]]*$' "$p/verdict" >/dev/null || fail aggregate_wire
grep -E 'HARK_WEBKIT_SUM_BUDGET total_seconds=900 original_cap=1140[[:space:]]*$' "$p/verdict" >/dev/null || fail aggregate_budget
for job_id in 160746028821 160746028886 160746028884 160746028893; do
  read_api "jobs/$job_id/logs" geom || fail geometry
  grep -E 'HARK_GEOMETRY_REGRESSION_SPLIT_SUMMARY engine=(webkit|chromium) lane=candidate mode=(normal|cold-reduced) arms=1 failures=0 exact_index=a113a792b4009f4fa261a4c2ea8c0af197819fa39c6af1c90ae0ed787e733c47 candidate_source=de8a5faba80e11a6c713b44f7e5b1cfab2129603 old_negative_runtime=0 prior_static_reference=30b41888 native_transition=1 source_unmodified=1 release_eligible=0 deployment=0 production=0[[:space:]]*$' "$p/geom" >/dev/null || fail geometry_receipt
done
printf 'HARK_COMBINED_FIXED_ADMISSION result=pass accepted_run=%s source=de8a5faba80e11a6c713b44f7e5b1cfab2129603 manifest=de9221699e8b592e23cb4bdabcc37af5b14e104e75833e2f1f44cf9768f63fcd index=a113a792b4009f4fa261a4c2ea8c0af197819fa39c6af1c90ae0ed787e733c47 wire=b92d63cbb93eac700b6615e9ca9a7ae6cb482155502e46fa39712386ced77f05\n' "$accepted_run"
