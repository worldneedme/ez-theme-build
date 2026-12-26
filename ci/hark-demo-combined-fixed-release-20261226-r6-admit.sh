#!/usr/bin/env bash
set -euo pipefail
umask 077
fail(){ printf 'HARK_COMBINED_FIXED_ADMISSION result=fail phase=%s\n' "$1"; exit 78; }
repo=worldneedme/ez-theme-build
ref=refs/heads/ci/hark-demo-combined-fixed-release-20261226-r6
workflow=.github/workflows/hark-demo-combined-fixed-release-20261226-r6.yml
marker=ci/hark-demo-combined-fixed-release-20261226-r6.request
accepted_t=ef028205796edf83f126ab097399179dee032d39
accepted_c=865e39349512a225d67c2e5ddcd596b469e49927
accepted_run=51942166907
accepted_branch=ci/hark-demo-combined-precheck-20261226-r3
accepted_marker=ci/hark-demo-combined-precheck-r3.request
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
   "$(git rev-list --parents -n1 "$APPROVED_CONTROL")" == "$APPROVED_CONTROL d3f4e416346683aacfa4fb8fde63cb9eb85dbb63" &&
   "$(git diff --name-status --no-renames "$APPROVED_CONTROL" HEAD)" == $'A\tci/hark-demo-combined-fixed-release-20261226-r6.request' ]] || fail ancestry
[[ -f "$marker" && ! -L "$marker" ]] || fail marker_type
cmp -s "$marker" <(printf '%s\n' 'spec=hark-demo-combined-fixed-release-20261226-r6' mode=publish-fixed-demo-only candidate=30b41888af7080c6dff8793ecd0c6e49819456c1 accepted_trigger="$accepted_t" accepted_run="$accepted_run" manifest=1c422f0114524765e31baae47a585d662b00dbf7c12407bac908b88599fe46cd index=b4f82b5d9388669dd5b47152b95ae65973055f8200f00ab06a84ca06c713b6cb wire=eaf0cb4d1b7e5297e7bc80dcef561add204d67f20a9f1eb8ef166c2ee31fec70 rollback=dpl_HR5byZdXj8aby7j73Z4WCNhQL8fk rollback_index=915d0f561786456e82d32f85834ff6af1a775d040dbc83b8c4373d5498ab33c2 reuse_build_run=51944505187 dist=693ed4577efe8ca05bc4d57ca0f6d4cde2f88e83 reuse_deploy=dpl_4W2GPP3uPEMuvT4fXmhBtrgBFSBQ prior_route_run=51946479548 prior_cold_run=51950056995 diag_run=51953084675 prior_oci_run=51955913814 prior_sterile_run=51957347653) || fail marker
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
jq -e --argjson n 14 --argjson jobs '[{"id":160594938698,"name":"admission"},{"id":160595011205,"name":"grid"},{"id":160595011211,"name":"notice"},{"id":160595011271,"name":"snow"},{"id":160595011304,"name":"doc_chromium"},{"id":160595011310,"name":"topbar"},{"id":160595011448,"name":"chromium_width / arm"},{"id":160595011449,"name":"webkit / arm"},{"id":160595011464,"name":"doc_webkit"},{"id":160595011469,"name":"chromium / arm"},{"id":160595011525,"name":"webkit_width / arm"},{"id":160595011561,"name":"webkit_ui / arm"},{"id":160595011642,"name":"chromium_ui / arm"},{"id":160600370238,"name":"verdict"}]' '.total_count==$n and (.jobs|length)==$n and ([.jobs[]|{id,name}]|sort_by(.id))==($jobs|sort_by(.id)) and all(.jobs[];.status=="completed" and .conclusion=="success" and .run_attempt==1)' "$p/jobs" >/dev/null || fail jobs_exact
read_api jobs/160600370238/logs verdict || fail verdict
read_api jobs/160595011310/logs topbar || fail topbar
read_api jobs/160595011304/logs chromium-doc || fail chromium_doc
read_api jobs/160595011464/logs webkit-doc || fail webkit_doc
grep -E 'HARK_WIDTH_ARTIFACT manifest=1c422f0114524765e31baae47a585d662b00dbf7c12407bac908b88599fe46cd index=b4f82b5d9388669dd5b47152b95ae65973055f8200f00ab06a84ca06c713b6cb outputs=413 arms=12 scope=verified[[:space:]]*$' "$p/verdict" >/dev/null || fail aggregate_manifest
grep -E 'HARK_DEMO_WIRE files=409 sha=eaf0cb4d1b7e5297e7bc80dcef561add204d67f20a9f1eb8ef166c2ee31fec70[[:space:]]*$' "$p/verdict" >/dev/null || fail aggregate_wire
grep -E 'HARK_TOPBAR_PREVIEW rows=40 screenshots=160 oldStripe=8 clean_capture=80 forced_ios=24 normal=16 synthetic_data=1 deployed=0 production=0[[:space:]]*$' "$p/topbar" >/dev/null || fail topbar_verdict
for x in chromium-doc webkit-doc; do grep -E 'HARK_DOC_PREVIEW rows=4 png=[0-9]+ actualWebP=18 production=0[[:space:]]*$' "$p/$x" >/dev/null || fail "$x"; done
printf 'HARK_COMBINED_FIXED_ADMISSION result=pass accepted_run=%s source=30b41888af7080c6dff8793ecd0c6e49819456c1 manifest=1c422f0114524765e31baae47a585d662b00dbf7c12407bac908b88599fe46cd index=b4f82b5d9388669dd5b47152b95ae65973055f8200f00ab06a84ca06c713b6cb wire=eaf0cb4d1b7e5297e7bc80dcef561add204d67f20a9f1eb8ef166c2ee31fec70\n' "$accepted_run"
read_api runs/51944505187 reuse_run || fail reuse_run
read_api runs/51944505187/attempts/1/jobs?per_page=100 reuse_jobs || fail reuse_jobs
jq -e '.id==51944505187 and .head_sha=="fe21c17f3e12ba481922b8de73f0a2f16acfb4e9" and .head_branch=="ci/hark-demo-combined-fixed-release-20261226" and .event=="push" and .status=="completed" and .conclusion=="failure" and .run_attempt==1' "$p/reuse_run" >/dev/null || fail prior_status
jq -e '.total_count==2 and any(.jobs[];.id==160602349914 and .name=="build" and .status=="completed" and .conclusion=="success") and any(.jobs[];.id==160602855557 and .name=="deploy-demo / Deploy Dist & 3-Round Live HTTPS Smoke" and .status=="completed" and .conclusion=="failure")' "$p/reuse_jobs" >/dev/null || fail prior_jobs
read_api jobs/160602349914/logs reuse_build || fail prior_build_log
read_api jobs/160602855557/logs reuse_deploy || fail prior_deploy_log
grep -E 'HARK_SCREEN_EDGE_DIST result=pass sha=693ed4577efe8ca05bc4d57ca0f6d4cde2f88e83 index=b4f82b5d9388669dd5b47152b95ae65973055f8200f00ab06a84ca06c713b6cb wire=eaf0cb4d1b7e5297e7bc80dcef561add204d67f20a9f1eb8ef166c2ee31fec70[[:space:]]*$' "$p/reuse_build" >/dev/null || fail prior_dist
grep -E 'DEMO_ALIAS_ASSIGNED=ez1105-hark-demo.vercel.app deployment=dpl_4W2GPP3uPEMuvT4fXmhBtrgBFSBQ previous=dpl_HR5byZdXj8aby7j73Z4WCNhQL8fk[[:space:]]*$' "$p/reuse_deploy" >/dev/null || fail prior_alias
grep -E 'DEMO_ROLLBACK_ALIAS=ez1105-hark-demo.vercel.app deployment=dpl_HR5byZdXj8aby7j73Z4WCNhQL8fk previous=dpl_4W2GPP3uPEMuvT4fXmhBtrgBFSBQ[[:space:]]*$' "$p/reuse_deploy" >/dev/null || fail prior_rollback
grep -F 'HARK_SLEIGH_STATIC result=fail reason=page.evaluate: Error: static-atomic-ready {"profile":{"engine":"webkit","width":320,"theme":"light","mode":"cold-reduced"},"reason":"frame-deadline"' "$p/reuse_deploy" >/dev/null || fail prior_cold_failure
printf 'HARK_COMBINED_R2_PRIOR_RECEIPT result=pass original_build=51944505187 no_rebuild=1 no_new_deploy=1 rollback=verified\n'
read_api runs/51946479548 route_run || fail route_run
read_api jobs/160608571332/logs route_failure || fail route_log
jq -e '.id==51946479548 and .head_sha=="7bd149d90e3807f68517c83159700515a62c1d07" and .head_branch=="ci/hark-demo-combined-fixed-release-20261226-r2" and .status=="completed" and .conclusion=="failure" and .run_attempt==1' "$p/route_run" >/dev/null || fail route_r2_status
grep -F 'HARK_COMBINED_COLD_CONTROL result=pass old_alias=dpl_HR5byZdXj8aby7j73Z4WCNhQL8fk engines=2 no_alias_write_yet=1' "$p/route_failure" >/dev/null || fail route_r2_cold
grep -F 'HARK_RECOVERY_ASSERTION {"engine":"webkit","suite":"route","phase":"winter-scene","round":3,"kind":"other","line":1070,"column":35}' "$p/route_failure" >/dev/null || fail route_r2_failure
grep -E 'DEMO_ROLLBACK_ALIAS=ez1105-hark-demo.vercel.app deployment=dpl_HR5byZdXj8aby7j73Z4WCNhQL8fk previous=dpl_4W2GPP3uPEMuvT4fXmhBtrgBFSBQ[[:space:]]*$' "$p/route_failure" >/dev/null || fail route_r2_rollback
printf 'HARK_COMBINED_R3_PRIOR_RECEIPT result=pass prior=51946479548 winter_scene_async_inspect_line1070=1 cold_gate_unchanged=1\n'
read_api runs/51950056995 cold_run || fail cold_run
read_api jobs/160619857425/logs cold_log || fail cold_log
jq -e '.id==51950056995 and .head_sha=="4d8ab6cf8c2bd3974299d3b7eeddffad8fa24b97" and .head_branch=="ci/hark-demo-combined-fixed-release-20261226-r3" and .status=="completed" and .conclusion=="failure" and .run_attempt==1' "$p/cold_run" >/dev/null || fail cold_r3_status
grep -F 'HARK_COMBINED_COLD_SIDE old-live immutable_index=915d0f561786456e82d32f85834ff6af1a775d040dbc83b8c4373d5498ab33c2' "$p/cold_log" >/dev/null || fail cold_r3_scope
read_api runs/51953084675 diag_run || fail diag_run
read_api jobs/160629131011/logs diag_log || fail diag_log
jq -e '.id==51953084675 and .head_sha=="e8bd49a63875d837a5c9ffecdb1e7e83f989ebd3" and .head_branch=="ci/hark-demo-cold-oci-diagnostic-20261226" and .status=="completed" and .conclusion=="success" and .run_attempt==1' "$p/diag_run" >/dev/null || fail diag_status
grep -E 'HARK_COLD_DIAG_SUMMARY arms=10 failures=0 old_public_arms=2 local_ABBA_arms=8 candidate_https=protected_not_tested same_domain_candidate=0 alias_write=0 deployment=0 production=0[[:space:]]*$' "$p/diag_log" >/dev/null || fail diagnostic_scope
grep -E 'HARK_COLD_DIAG_IMAGE exact_digest=1 image_id=1 linux_amd64=1 playwright=1.56.1 chromium_revision=1194 webkit_revision=2215 node=22.24.0 no_browser_apt=1 deployment=0[[:space:]]*$' "$p/diag_log" >/dev/null || fail diagnostic_image
printf 'HARK_COMBINED_R4_PRIOR_DIAG result=pass diag=51953084675 same_pinned_OCI=1 diagnostic_not_release=1 no_gate_reduced=1\n'
read_api runs/51955913814 oci_run || fail oci_run
read_api jobs/160638197177/logs oci_log || fail oci_log
jq -e '.id==51955913814 and .head_sha=="a2a987572838885dd1daddea9e7e0141b4d0eb94" and .head_branch=="ci/hark-demo-combined-fixed-release-20261226-r4" and .status=="completed" and .conclusion=="failure" and .run_attempt==1' "$p/oci_run" >/dev/null || fail oci_r4_status
grep -F "Error: Cannot find module 'playwright-core'" "$p/oci_log" >/dev/null || fail oci_r4_module
grep -F '/hark-modules/playwright/index.js' "$p/oci_log" >/dev/null || fail oci_r4_mount
printf 'HARK_COMBINED_R5_PRIOR_OCI result=pass failed_run=51955913814 module_resolution_scope_only=1 product_unchanged=1 gates_unchanged=1\n'
read_api runs/51957347653 sterile_run || fail sterile_run
read_api jobs/160642645348/logs sterile_log || fail sterile_log
jq -e '.id==51957347653 and .head_sha=="d3f4e416346683aacfa4fb8fde63cb9eb85dbb63" and .head_branch=="ci/hark-demo-combined-fixed-release-20261226-r5" and .status=="completed" and .conclusion=="failure" and .run_attempt==1' "$p/sterile_run" >/dev/null || fail sterile_r5_status
grep -E 'HARK_FIXED_OCI_RESOLVER_PREFLIGHT result=pass mounts=3 modules=6 esm=1 engines=2 deployment=0[[:space:]]*$' "$p/sterile_log" >/dev/null || fail sterile_r5_resolver
grep -F 'HARK_COMBINED_COLD_SIDE old-live immutable_index=915d0f561786456e82d32f85834ff6af1a775d040dbc83b8c4373d5498ab33c2' "$p/sterile_log" >/dev/null || fail sterile_r5_scope
grep -F 'HARK_STATIC_COLD_FRAME_ENV {"engine":"webkit","where":"same-profile-sterile-before-fresh-context","width":1440,"theme":"light","mode":"cold-reduced","height":900,"motion":"reduce","count":16,"elapsed":343,"gaps":[113,3,16,17,16,16,16,16,16,16,16,16,16,16,16],"visible":true,"focused":true,"firstSix":165}' "$p/sterile_log" >/dev/null || fail sterile_r5_exact
grep -E 'HARK_SLEIGH_STATIC result=fail reason=sterile foreground native rAF readiness failed[[:space:]]*$' "$p/sterile_log" >/dev/null || fail sterile_r5_gate
printf 'HARK_COMBINED_R6_PRIOR_STERILE result=pass prior=51957347653 old_blank_maxgap113=1 original_gate100=1 no_product_failure=1\n'
