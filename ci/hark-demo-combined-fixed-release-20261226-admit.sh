#!/usr/bin/env bash
set -euo pipefail
umask 077
fail(){ printf 'HARK_COMBINED_FIXED_ADMISSION result=fail phase=%s\n' "$1"; exit 78; }
repo=worldneedme/ez-theme-build
ref=refs/heads/ci/hark-demo-combined-fixed-release-20261226
workflow=.github/workflows/hark-demo-combined-fixed-release-20261226.yml
marker=ci/hark-demo-combined-fixed-release-20261226.request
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
   "$(git rev-list --parents -n1 "$APPROVED_CONTROL")" == "$APPROVED_CONTROL f6cdce7530348d092e82878281002ac4323eb102" &&
   "$(git diff --name-status --no-renames "$APPROVED_CONTROL" HEAD)" == $'A\tci/hark-demo-combined-fixed-release-20261226.request' ]] || fail ancestry
[[ -f "$marker" && ! -L "$marker" ]] || fail marker_type
cmp -s "$marker" <(printf '%s\n' 'spec=hark-demo-combined-fixed-release-20261226' mode=publish-fixed-demo-only candidate=30b41888af7080c6dff8793ecd0c6e49819456c1 accepted_trigger="$accepted_t" accepted_run="$accepted_run" manifest=1c422f0114524765e31baae47a585d662b00dbf7c12407bac908b88599fe46cd index=b4f82b5d9388669dd5b47152b95ae65973055f8200f00ab06a84ca06c713b6cb wire=eaf0cb4d1b7e5297e7bc80dcef561add204d67f20a9f1eb8ef166c2ee31fec70 rollback=dpl_HR5byZdXj8aby7j73Z4WCNhQL8fk rollback_index=915d0f561786456e82d32f85834ff6af1a775d040dbc83b8c4373d5498ab33c2) || fail marker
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
