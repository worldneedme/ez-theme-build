#!/usr/bin/env bash
set -euo pipefail
umask 077
fail(){ printf 'HARK_COMBINED_FIXED_ADMISSION result=fail phase=%s\n' "$1"; exit 78; }
repo=worldneedme/ez-theme-build
ref=refs/heads/ci/hark-demo-date-geometry-immutable-stage-20261227-r5
workflow=.github/workflows/hark-demo-date-geometry-immutable-stage-20261227-r5.yml
marker=ci/hark-demo-date-geometry-immutable-stage-20261227-r5.request
accepted_t=c8bb72e42c2a8604a72eb95def17d05510949e64
accepted_c=3b298814a48a90806ad4db7a75bd2c4038887ebc
accepted_run=51990044053
accepted_branch=ci/hark-demo-date-geometry-precheck-20261227-r4
accepted_marker=ci/hark-demo-date-geometry-precheck-r4.request
[[ "$GITHUB_REPOSITORY" == "$repo" && "$GITHUB_REF" == "$ref" && "$GITHUB_WORKFLOW_REF" == "$repo/$workflow@$ref" &&
   "$GITHUB_EVENT_NAME" == push && "$GITHUB_ACTOR" == worldneedme && "$GITHUB_TRIGGERING_ACTOR" == worldneedme &&
   "$GITHUB_RUN_ATTEMPT" == 1 && "$GITHUB_RUN_NUMBER" == 1 ]] || fail context
[[ "$APPROVED_CONTROL" =~ ^[0-9a-f]{40}$ && "$APPROVED_TRIGGER" =~ ^[0-9a-f]{40}$ &&
   "$GITHUB_SHA" == "$APPROVED_TRIGGER" && "$BEFORE" == "$APPROVED_CONTROL" ]] || fail pins
[[ "$accepted_t" =~ ^[0-9a-f]{40}$ && "$accepted_c" =~ ^[0-9a-f]{40}$ && "$accepted_run" =~ ^[1-9][0-9]+$ ]]
jq -e --arg b "$APPROVED_CONTROL" --arg a "$APPROVED_TRIGGER" --arg r "$repo" --arg f "$ref" '
   .before==$b and .after==$a and .repository.full_name==$r and .repository.private==false and .sender.login=="worldneedme"
   and .ref==$f and .forced==false and .created==false and .deleted==false
' "$GITHUB_EVENT_PATH" >/dev/null || fail payload
[[ "$(git rev-parse HEAD)" == "$APPROVED_TRIGGER" &&
   "$(git rev-list --parents -n1 HEAD)" == "$APPROVED_TRIGGER $APPROVED_CONTROL" &&
   "$(git rev-list --parents -n1 "$APPROVED_CONTROL")" == "$APPROVED_CONTROL 2d8c4b9154ddfd93c5a5a473e58982eb27da8731" &&
   "$(git diff --name-status --no-renames "$APPROVED_CONTROL" HEAD)" == $'A\tci/hark-demo-date-geometry-immutable-stage-20261227-r5.request' ]] || fail ancestry
[[ -f "$marker" && ! -L "$marker" ]] || fail marker_type
cmp -s "$marker" <(printf '%s\n' 'spec=hark-demo-date-geometry-immutable-stage-20261227-r5' mode=stage-immutable-only candidate=de8a5faba80e11a6c713b44f7e5b1cfab2129603 accepted_trigger="$accepted_t" accepted_run="$accepted_run" manifest=de9221699e8b592e23cb4bdabcc37af5b14e104e75833e2f1f44cf9768f63fcd index=a113a792b4009f4fa261a4c2ea8c0af197819fa39c6af1c90ae0ed787e733c47 wire=b92d63cbb93eac700b6615e9ca9a7ae6cb482155502e46fa39712386ced77f05 sealed_dist=332022b3858d8c9b37f6ff85443a95e5d227ca7a sealed_build_run=51993504788 prior_r2_run=51996912452 prior_r3_run=51999689580 prior_r4_run=52002587588 alias_write=0 access_created=0 live_verified=0 rollback=dpl_HR5byZdXj8aby7j73Z4WCNhQL8fk rollback_index=915d0f561786456e82d32f85834ff6af1a775d040dbc83b8c4373d5498ab33c2) || fail marker
printf 'HARK_IMMUTABLE_STAGE_R5_ONE_SHOT result=pass\n'
