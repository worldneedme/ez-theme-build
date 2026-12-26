#!/usr/bin/env bash
set -euo pipefail
umask 077
repo=worldneedme/ez-theme-build
ref=refs/heads/ci/hark-demo-geometry-oci-diagnostic-20261226-r2
marker=ci/hark-demo-geometry-oci-diagnostic-20261226-r2.request
workflow=.github/workflows/hark-demo-geometry-oci-diagnostic-20261226-r2.yml
[[ "$GITHUB_REPOSITORY" == "$repo" && "$GITHUB_REF" == "$ref" && "$GITHUB_WORKFLOW_REF" == "$repo/$workflow@$ref" &&
   "$GITHUB_EVENT_NAME" == push && "$GITHUB_ACTOR" == worldneedme && "$GITHUB_TRIGGERING_ACTOR" == worldneedme &&
   "$GITHUB_RUN_ATTEMPT" == 1 && "$GITHUB_RUN_NUMBER" == 1 && "$RUNNER_ENVIRONMENT" == github-hosted ]]
[[ "$APPROVED_CONTROL" =~ ^[0-9a-f]{40}$ && "$APPROVED_TRIGGER" =~ ^[0-9a-f]{40}$ && "$GITHUB_SHA" == "$APPROVED_TRIGGER" && "$BEFORE" == "$APPROVED_CONTROL" ]]
jq -e --arg b "$APPROVED_CONTROL" --arg a "$APPROVED_TRIGGER" --arg r "$repo" --arg f "$ref" '.before==$b and .after==$a and .repository.full_name==$r and .repository.private==false and .sender.login=="worldneedme" and .ref==$f and .forced==false and .created==false and .deleted==false' "$GITHUB_EVENT_PATH" >/dev/null
[[ "$(git rev-parse HEAD)" == "$APPROVED_TRIGGER" && "$(git rev-list --parents -n1 HEAD)" == "$APPROVED_TRIGGER $APPROVED_CONTROL" && "$(git rev-list --parents -n1 "$APPROVED_CONTROL")" == "$APPROVED_CONTROL 8997aff4639a2e21a918c972865a3c5144c83f37" && "$(git diff --name-status --no-renames "$APPROVED_CONTROL" HEAD)" == $'A\tci/hark-demo-geometry-oci-diagnostic-20261226-r2.request' ]]
cmp -s "$marker" <(printf '%s\n' 'spec=hark-demo-geometry-oci-diagnostic-20261226-r2' mode=diagnostic-only old_deploy=dpl_HR5byZdXj8aby7j73Z4WCNhQL8fk old_dist=8fd68e2ed752ba9744f5d6f216b2040e9cef9a40 candidate_deploy=dpl_4W2GPP3uPEMuvT4fXmhBtrgBFSBQ candidate_dist=693ed4577efe8ca05bc4d57ca0f6d4cde2f88e83 candidate_access=protected_no_browser old_https=3 local_ABBA=4 gate_ms=2500 consecutive_frames=6 geometry_tolerance_px=.2 previous_run=51960098334 deployment=0 production=0)
p=$(mktemp -d "$RUNNER_TEMP/hark-cold-diag-receipt.XXXXXXXX")
trap 'rm -rf -- "$p"' EXIT
curl -fsSL --proto '=https' --proto-redir '=https' --max-redirs 2 --max-time 30 -H "Authorization: Bearer $GH_READ_TOKEN" -H 'Accept: application/vnd.github+json' "https://api.github.com/repos/$repo/actions/runs/51960098334" >"$p/run"
jq -e '.id==51960098334 and .head_sha=="8997aff4639a2e21a918c972865a3c5144c83f37" and .head_branch=="ci/hark-demo-combined-fixed-release-20261226-r6" and .status=="completed" and .conclusion=="failure" and .run_attempt==1' "$p/run" >/dev/null
curl -fsSL --proto '=https' --proto-redir '=https' --max-redirs 2 --max-time 30 -H "Authorization: Bearer $GH_READ_TOKEN" -H 'Accept: application/vnd.github+json' "https://api.github.com/repos/$repo/actions/jobs/160651295813/logs" >"$p/fail"
grep -F 'HARK_SLEIGH_STATIC result=fail reason=page.evaluate: Error: static-atomic-ready {"profile":{"engine":"webkit","width":1440,"theme":"light","mode":"cold-reduced"},"reason":"frame-deadline"' "$p/fail" >/dev/null
grep -F 'HARK_COMBINED_COLD_SIDE old-live immutable_index=915d0f561786456e82d32f85834ff6af1a775d040dbc83b8c4373d5498ab33c2' "$p/fail" >/dev/null
grep -F '"cardRect":[120,110,1200,99]' "$p/fail" | grep -F '"anchorRect":[120,113,1200,0]' >/dev/null
printf 'HARK_COLD_DIAG_ADMISSION result=pass old_https_only=1 local_ABBA=1 immutable_candidate_protected=1 no_alias_write=1\n'
