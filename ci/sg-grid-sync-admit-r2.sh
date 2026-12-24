#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
die(){ printf 'HARK_PARITY_ADMISSION result=fail stage=%s\n' "$1"; exit 1; }
repo=worldneedme/ez-theme-build
ref=refs/heads/ci/sg-production-shop-grid-20261224-r2
marker=ci/sg-production-shop-grid-r2.request
[[ "$GITHUB_REPOSITORY" == "$repo" && "$GITHUB_REF" == "$ref" &&
   "$GITHUB_EVENT_NAME" == push && "$GITHUB_ACTOR" == worldneedme &&
   "$GITHUB_TRIGGERING_ACTOR" == worldneedme &&
   "$GITHUB_RUN_ATTEMPT" == 1 && "$GITHUB_RUN_NUMBER" == 1 &&
   "$GITHUB_WORKFLOW_REF" == "$repo/.github/workflows/sg-production-shop-grid-20261224-r2.yml@$ref" && "$GITHUB_RUN_ID" =~ ^[1-9][0-9]+$ ]] || die metadata
[[ "$APPROVED_CONTROL" =~ ^[a-f0-9]{40}$ && "$APPROVED_TRIGGER" =~ ^[a-f0-9]{40}$ &&
   "$APPROVED_CONTROL" != "$APPROVED_TRIGGER" && "$GITHUB_SHA" == "$APPROVED_TRIGGER" ]] || die approval
jq -e --arg b "$APPROVED_CONTROL" --arg a "$APPROVED_TRIGGER" --arg r "$repo" --arg f "$ref" '
  .before==$b and .after==$a and (.repository.private==false) and .repository.full_name==$r and .sender.login=="worldneedme" and .ref==$f and
  (.forced==false) and (.created==false) and (.deleted==false)
' "$GITHUB_EVENT_PATH" >/dev/null 2>&1 || die payload
[[ "$(git rev-parse HEAD)" == "$APPROVED_TRIGGER" ]] || die checkout
[[ "$(git rev-list --parents -n1 "$APPROVED_TRIGGER")" == "$APPROVED_TRIGGER $APPROVED_CONTROL" ]] || die ancestry
[[ "$(git diff-tree --no-commit-id --name-status --no-renames -r "$APPROVED_CONTROL" "$APPROVED_TRIGGER")" == "A"$'\t'"$marker" ]] || die diff
[[ "$(git cat-file -s "$APPROVED_TRIGGER:$marker")" == 120 ]] || die marker
cmp -s "$marker" <(printf '%s\n' 'spec=sg-production-shop-grid-20261224-r2' 'mode=hosted-build-no-deploy' 'candidate=54f55ad9146dbf16a9d2552875ab79fd7452670a') || die marker
printf 'HARK_PARITY_ADMISSION result=pass\n'
