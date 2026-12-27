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
   "$(git rev-list --parents -n1 "$APPROVED_CONTROL")" == "$APPROVED_CONTROL 1c52e00040367d7ddd62b1feab950746fac1c420" &&
   "$(git diff --name-status --no-renames "$APPROVED_CONTROL" HEAD)" == $'A\tci/hark-demo-date-geometry-immutable-oidc-preflight-20261227-r9.request' ]] || fail ancestry
[[ -f "$marker" && ! -L "$marker" ]] || fail marker_type
cmp -s "$marker" <(printf '%s\n' 'spec=hark-demo-date-geometry-immutable-oidc-preflight-20261227-r9' mode=immutable-candidate-preflight-install-clear-only baseline_run=52010540179 baseline_trigger=abddda5fd57cfd039299cab7e0baea5503d41d23 native_baseline=absent-or-explicit-null dedicated_baseline=null verified_revoked_readback=52017205209 webkit_transport_run=52020441483 chromium_transport_run=52028455004 chromium_policy=full141-mandatory-ech-false-exact15 trusted_sources_patch=one-install-one-clear-null test_window_ms=4500000 access_window_ms=5400000 stage_run=52006454433 stage_trigger=1c52e00040367d7ddd62b1feab950746fac1c420 candidate=dpl_4C4B6MqFG5nG5nJ6y9cbY4DdJR2j candidate_host=ez1105-hark-demo-oplh2rowy-tw02.vercel.app candidate_source=de8a5faba80e11a6c713b44f7e5b1cfab2129603 sealed_dist=332022b3858d8c9b37f6ff85443a95e5d227ca7a release=75aaa1c6ad640fd351a48f2dacf9b8bb4e5cda37477d772f7bae5996f541af65 index=a113a792b4009f4fa261a4c2ea8c0af197819fa39c6af1c90ae0ed787e733c47 wire=b92d63cbb93eac700b6615e9ca9a7ae6cb482155502e46fa39712386ced77f05 old_alias=dpl_HR5byZdXj8aby7j73Z4WCNhQL8fk oidc_audience=urn:worldneedme:ez-hark:dpl_4C4B6MqFG5nG5nJ6y9cbY4DdJR2j:r9 sso_scope=project-production-env alias_write=0 recreate=0 share=0 production=0) || fail marker
printf 'HARK_IMMUTABLE_PREFLIGHT_ONE_SHOT result=pass\n'
