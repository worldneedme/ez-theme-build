#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
die(){ printf 'HARK_NOTICE_ADMISSION result=fail stage=%s\n' "$1"; exit 1; }
repo=worldneedme/ez-theme-build
ref=refs/heads/ci/hark-notice-guide-accent-preview-20261225-r2
marker=ci/hark-notice-guide-accent-preview-r2.request
[[ "$GITHUB_REPOSITORY" == "$repo" && "$GITHUB_REF" == "$ref" &&
   "$GITHUB_EVENT_NAME" == push && "$GITHUB_ACTOR" == worldneedme &&
   "$GITHUB_TRIGGERING_ACTOR" == worldneedme &&
   "$GITHUB_RUN_ATTEMPT" == 1 && "$GITHUB_RUN_NUMBER" == 1 &&
   "$GITHUB_WORKFLOW_REF" == "$repo/.github/workflows/validate-hark-notice-guide-accent-preview-r2.yml@$ref" && "$GITHUB_RUN_ID" =~ ^[1-9][0-9]+$ ]] || die metadata
[[ "$APPROVED_CONTROL" =~ ^[a-f0-9]{40}$ && "$APPROVED_TRIGGER" =~ ^[a-f0-9]{40}$ &&
   "$APPROVED_CONTROL" != "$APPROVED_TRIGGER" && "$GITHUB_SHA" == "$APPROVED_TRIGGER" ]] || die approval
jq -e --arg b "$APPROVED_CONTROL" --arg a "$APPROVED_TRIGGER" --arg r "$repo" --arg f "$ref" '
  .before==$b and .after==$a and (.repository.private==false) and .repository.full_name==$r and .sender.login=="worldneedme" and .ref==$f and
  (.forced==false) and (.created==false) and (.deleted==false)
' "$GITHUB_EVENT_PATH" >/dev/null 2>&1 || die payload
[[ "$(git rev-parse HEAD)" == "$APPROVED_TRIGGER" ]] || die checkout
[[ "$(git rev-list --parents -n1 "$APPROVED_TRIGGER")" == "$APPROVED_TRIGGER $APPROVED_CONTROL" ]] || die ancestry
[[ "$(git diff-tree --no-commit-id --name-status --no-renames -r "$APPROVED_CONTROL" "$APPROVED_TRIGGER")" == "A"$'\t'"$marker" ]] || die diff
cmp -s "$marker" <(printf '%s\n' 'spec=hark-notice-guide-accent-preview-20261225-r2' 'mode=exact-private-parent-guide-accent-synthetic-png-no-deploy' 'source=2afa1e2e92ea78de552cabcb848e5b036c9f4680' 'candidate=ca63b79ad35455e963a22336e1a8afff756bb3dc') || die marker
printf 'HARK_NOTICE_ADMISSION result=pass\n'
