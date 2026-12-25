#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
die(){ printf 'HARK_PARITY_ADMISSION result=fail stage=%s\n' "$1"; exit 1; }
repo=worldneedme/ez-theme-build
ref=refs/heads/ci/sg-production-notice-snow-20261225-r5
marker=ci/sg-production-notice-snow-r5.request
[[ "$GITHUB_REPOSITORY" == "$repo" && "$GITHUB_REF" == "$ref" &&
   "$GITHUB_EVENT_NAME" == push && "$GITHUB_ACTOR" == worldneedme &&
   "$GITHUB_TRIGGERING_ACTOR" == worldneedme &&
   "$GITHUB_RUN_ATTEMPT" == 1 && "$GITHUB_RUN_NUMBER" == 1 &&
   "$GITHUB_WORKFLOW_REF" == "$repo/.github/workflows/sg-production-notice-snow-20261225-r5.yml@$ref" && "$GITHUB_RUN_ID" =~ ^[1-9][0-9]+$ ]] || die metadata
[[ "${APPROVED_CONTROL:-}" =~ ^[a-f0-9]{40}$ ]] || die approval_control_format
[[ "${APPROVED_TRIGGER:-}" =~ ^[a-f0-9]{40}$ ]] || die approval_trigger_format
[[ "$APPROVED_CONTROL" != "$APPROVED_TRIGGER" ]] || die approval_equal
[[ "$GITHUB_SHA" == "$APPROVED_TRIGGER" ]] || die approval_trigger_head
printf 'HARK_APPROVAL exact_control_format=1 exact_trigger_format=1 distinct=1 trigger_head=1\n'
jq -e --arg b "$APPROVED_CONTROL" '.before==$b' "$GITHUB_EVENT_PATH" >/dev/null 2>&1 || die payload_before
jq -e --arg a "$APPROVED_TRIGGER" '.after==$a' "$GITHUB_EVENT_PATH" >/dev/null 2>&1 || die payload_after
jq -e --arg r "$repo" '(.repository.private==false) and .repository.full_name==$r' "$GITHUB_EVENT_PATH" >/dev/null 2>&1 || die payload_repository
jq -e '.sender.login=="worldneedme"' "$GITHUB_EVENT_PATH" >/dev/null 2>&1 || die payload_sender
jq -e --arg f "$ref" '.ref==$f' "$GITHUB_EVENT_PATH" >/dev/null 2>&1 || die payload_ref
jq -e '(.forced==false) and (.created==false) and (.deleted==false)' "$GITHUB_EVENT_PATH" >/dev/null 2>&1 || die payload_non_ff
printf 'HARK_PAYLOAD before=1 after=1 repository=1 sender=1 ref=1 normal_push=1\n'
[[ "$(git rev-parse HEAD)" == "$APPROVED_TRIGGER" ]] || die checkout
[[ "$(git rev-list --parents -n1 "$APPROVED_TRIGGER")" == "$APPROVED_TRIGGER $APPROVED_CONTROL" ]] || die ancestry
[[ "$(git diff-tree --no-commit-id --name-status --no-renames -r "$APPROVED_CONTROL" "$APPROVED_TRIGGER")" == "A"$'\t'"$marker" ]] || die diff
[[ "$(git cat-file -s "$APPROVED_TRIGGER:$marker")" == 197 ]] || die marker
cmp -s "$marker" <(printf '%s\n' 'spec=sg-production-notice-snow-20261225-r5' 'mode=hosted-build-no-deploy' 'candidate=2afa1e2e92ea78de552cabcb848e5b036c9f4680' 'recipient=8c35a32f638fdb2a6a91d0a08e3bc692c570fd335966d9bd231d1def96432193') || die marker
printf 'HARK_PARITY_ADMISSION result=pass\n'
