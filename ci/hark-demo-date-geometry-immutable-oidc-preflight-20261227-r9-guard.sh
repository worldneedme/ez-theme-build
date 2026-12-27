#!/usr/bin/env bash
set -euo pipefail
umask 077
fail(){ printf 'HARK_IMMUTABLE_PREFLIGHT_ADMISSION result=fail phase=%s\n' "$1"; exit 78; }
repo=worldneedme/ez-theme-build
ref=refs/heads/ci/hark-demo-date-geometry-immutable-oidc-preflight-20261227-r9
workflow=.github/workflows/hark-demo-date-geometry-immutable-oidc-preflight-20261227-r9.yml
marker=ci/hark-demo-date-geometry-immutable-oidc-preflight-20261227-r9.request
[[ "$GITHUB_ACTIONS" == true && "$RUNNER_ENVIRONMENT" == github-hosted &&
   "$GITHUB_REPOSITORY" == "$repo" && "$GITHUB_REPOSITORY_ID" == 1472863925 &&
   "$GITHUB_REF" == "$ref" && "$GITHUB_WORKFLOW_REF" == "$repo/$workflow@$ref" &&
   "$GITHUB_EVENT_NAME" == push && "$GITHUB_ACTOR" == worldneedme && "$GITHUB_TRIGGERING_ACTOR" == worldneedme &&
   "$GITHUB_RUN_ATTEMPT" == 1 && "$GITHUB_RUN_NUMBER" == 1 ]] || fail context
[[ "$APPROVED_CONTROL" =~ ^[0-9a-f]{40}$ && "$APPROVED_TRIGGER" =~ ^[0-9a-f]{40}$ &&
   "$GITHUB_SHA" == "$APPROVED_TRIGGER" && "$BEFORE" == "$APPROVED_CONTROL" ]] || fail pins
jq -e --arg b "$APPROVED_CONTROL" --arg a "$APPROVED_TRIGGER" --arg r "$repo" --arg f "$ref" '
   .before==$b and .after==$a and .repository.full_name==$r and .repository.id==1472863925 and .repository.private==false and .sender.login=="worldneedme"
   and .ref==$f and .forced==false and .created==false and .deleted==false
' "$GITHUB_EVENT_PATH" >/dev/null || fail payload
[[ "$(git rev-parse HEAD)" == "$APPROVED_TRIGGER" &&
   "$(git rev-list --parents -n1 HEAD)" == "$APPROVED_TRIGGER $APPROVED_CONTROL" &&
   "$(git rev-list --parents -n1 "$APPROVED_CONTROL")" == "$APPROVED_CONTROL 702adb70891496ea2f5dfc5bdf3af532d5245ec5" &&
   "$(git rev-list --parents -n1 702adb70891496ea2f5dfc5bdf3af532d5245ec5)" == "702adb70891496ea2f5dfc5bdf3af532d5245ec5 1c52e00040367d7ddd62b1feab950746fac1c420" &&
   "$(git diff --name-status --no-renames 702adb70891496ea2f5dfc5bdf3af532d5245ec5 "$APPROVED_CONTROL")" == $'M\tci/hark-demo-date-geometry-immutable-oidc-preflight-20261227-r9-guard.sh' &&
   "$(git diff --name-status --no-renames "$APPROVED_CONTROL" HEAD)" == $'A\tci/hark-demo-date-geometry-immutable-oidc-preflight-20261227-r9.request' ]] || fail ancestry
[[ -f "$marker" && ! -L "$marker" ]] || fail marker_type
cmp -s "$marker" <(printf '%s\n' operation=one-shot-preflight spec_sha256=a03cd070f7b9235fbc8a6f5cf4d720dc290ef50b6682cae08b7019eca94f2aa9) || fail marker
printf 'HARK_IMMUTABLE_PREFLIGHT_ONE_SHOT result=pass\n'
