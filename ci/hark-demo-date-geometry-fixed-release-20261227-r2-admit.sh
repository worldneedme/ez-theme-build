#!/usr/bin/env bash
set -euo pipefail
umask 077
fail(){ printf 'HARK_COMBINED_FIXED_ADMISSION result=fail phase=%s\n' "$1"; exit 78; }
repo=worldneedme/ez-theme-build
ref=refs/heads/ci/hark-demo-date-geometry-fixed-release-20261227-r2
workflow=.github/workflows/hark-demo-date-geometry-fixed-release-20261227-r2.yml
marker=ci/hark-demo-date-geometry-fixed-release-20261227-r2.request
accepted_t=c8bb72e42c2a8604a72eb95def17d05510949e64
accepted_c=3b298814a48a90806ad4db7a75bd2c4038887ebc
accepted_run=51990044053
accepted_branch=ci/hark-demo-date-geometry-precheck-20261227-r4
accepted_marker=ci/hark-demo-date-geometry-precheck-r4.request
[[ "${VERIFY_FULL_RECEIPT:-0}" == 1 ]] || fail receipt_context
bash ci/hark-demo-date-geometry-fixed-release-20261227-r2-guard.sh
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
r1_run=51993504788
r1_trigger=689df4f78976486c828157510e5f4e64223d7af3
r1_control=8b60265ed35992766c936c836fb967e57f7db9c6
r1_branch=ci/hark-demo-date-geometry-fixed-release-20261227
r1_marker=ci/hark-demo-date-geometry-fixed-release-20261227.request
read_api "runs/$r1_run" r1-run || fail r1_run
read_api "runs/$r1_run/attempts/1/jobs?per_page=100" r1-jobs || fail r1_jobs
curl -fsSL --proto '=https' --proto-redir '=https' --max-redirs 2 --retry 2 --max-time 25 -H "Authorization: Bearer $GH_READ_TOKEN" -H 'Accept: application/vnd.github+json' "https://api.github.com/repos/$repo/commits/$r1_trigger" >"$p/r1-commit" || fail r1_commit
jq -e --arg t "$r1_trigger" --arg c "$r1_control" --arg f "$r1_marker" '.sha==$t and (.parents|length)==1 and .parents[0].sha==$c and (.files|length)==1 and .files[0].filename==$f and .files[0].status=="added"' "$p/r1-commit" >/dev/null || fail r1_ancestry
jq -e --arg t "$r1_trigger" --arg b "$r1_branch" --arg r "$repo" --argjson id "$r1_run" '.id==$id and .head_sha==$t and .head_branch==$b and .repository.full_name==$r and .head_repository.full_name==$r and .event=="push" and .status=="completed" and .conclusion=="failure" and .run_attempt==1' "$p/r1-run" >/dev/null || fail r1_status
jq -e '
 .total_count==2 and (.jobs|length)==2 and
 ([.jobs[]|{id,name,conclusion}]|sort_by(.id))==[{id:160756983932,name:"build",conclusion:"success"},{id:160757505081,name:"deploy-demo / Deploy Dist & 3-Round Live HTTPS Smoke",conclusion:"failure"}] and
 all(.jobs[];.status=="completed" and .run_attempt==1) and
 ([.jobs[]|select(.id==160756983932)|.steps[]|select(.number>=9 and .number<=11)|.conclusion]==["success","success","success"]) and
 ([.jobs[]|select(.id==160757505081)|.steps[]|select(.number==25)|{name,conclusion}]==[{name:"Verify real old fixed alias in this runner before changing alias",conclusion:"failure"}]) and
 ([.jobs[]|select(.id==160757505081)|.steps[]|select(.number==26)|{name,conclusion}]==[{name:"Stage immutable date geometry Hark candidate and verify its exact files before switching the fixed alias",conclusion:"skipped"}]) and
 ([.jobs[]|select(.id==160757505081)|.steps[]|select(.number>=26 and .number<=48)]|length)==23 and
 all(.jobs[]|select(.id==160757505081)|.steps[]|select(.number>=26 and .number<=48);.conclusion=="skipped")
 ' "$p/r1-jobs" >/dev/null || fail r1_jobs_exact
read_api jobs/160756983932/logs r1-build || fail r1_build
grep -E 'HARK_SCREEN_EDGE_DIST result=pass sha=332022b3858d8c9b37f6ff85443a95e5d227ca7a index=a113a792b4009f4fa261a4c2ea8c0af197819fa39c6af1c90ae0ed787e733c47 wire=b92d63cbb93eac700b6615e9ca9a7ae6cb482155502e46fa39712386ced77f05[[:space:]]*$' "$p/r1-build" >/dev/null || fail r1_sealed_dist
read_api jobs/160757505081/logs r1-deploy || fail r1_deploy
grep -E 'HARK_COMBINED_COLD_SIDE old-live immutable_index=915d0f561786456e82d32f85834ff6af1a775d040dbc83b8c4373d5498ab33c2[[:space:]]*$' "$p/r1-deploy" >/dev/null || fail r1_old_alias
grep -E 'HARK_SLEIGH_STATIC result=fail reason=page.evaluate: Error: static-atomic-ready .*"reason":"frame-deadline"' "$p/r1-deploy" >/dev/null || fail r1_old_deadline
! grep -Eq '^[^[:space:]]+[[:space:]]+(DEMO_CANDIDATE_TRANSACTION release=|DEMO_ALIAS_ASSIGNED=|VERCEL_CANDIDATE_READY deployment=)' "$p/r1-deploy" || fail r1_candidate_created
printf 'HARK_FIXED_R2_SEAL_REUSE build_run=51993504788 build_job=160756983932 dist=332022b3858d8c9b37f6ff85443a95e5d227ca7a old_failure_step=25 candidate_skipped=1 alias_write=0\n'
printf 'HARK_COMBINED_FIXED_ADMISSION result=pass accepted_run=%s source=de8a5faba80e11a6c713b44f7e5b1cfab2129603 manifest=de9221699e8b592e23cb4bdabcc37af5b14e104e75833e2f1f44cf9768f63fcd index=a113a792b4009f4fa261a4c2ea8c0af197819fa39c6af1c90ae0ed787e733c47 wire=b92d63cbb93eac700b6615e9ca9a7ae6cb482155502e46fa39712386ced77f05\n' "$accepted_run"
