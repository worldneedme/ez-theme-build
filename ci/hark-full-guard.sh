#!/usr/bin/env bash
set -euo pipefail
umask 077
fail(){ printf 'FULL_GUARD_REJECTED phase=%s no_values=1\n' "$1"; exit 78; }
ref=refs/heads/ci/hark-full-precheck-20261227-r6
workflow=.github/workflows/hark-full-precheck-20261227-r6.yml
marker=ci/hark-full-precheck-20261227-r6.request
case "${GITHUB_JOB:-}" in
  admission|verdict|arm|notice|grid|snow|doc_chromium|doc_webkit|topbar|geometry_chromium_old_normal|geometry_chromium_old_reduced|geometry_webkit_old_normal|geometry_webkit_old_reduced|geometry_chromium_candidate_normal|geometry_chromium_candidate_reduced|geometry_webkit_candidate_normal|geometry_webkit_candidate_reduced) checkout=v2-control;;
  *) fail checkout_job;;
esac
root="${GITHUB_WORKSPACE:?}/$checkout"
[[ -d "$root" && ! -L "$root" && -d "$root/.git" && ! -L "$root/.git" ]] || fail checkout_root
[[ "$(realpath -e -- "${BASH_SOURCE[0]}")" == "$root/ci/hark-full-guard.sh" ]] || fail checkout_script
cd -- "$root" || fail checkout_root
[[ "$(pwd -P)" == "$root" && "$(git rev-parse --show-toplevel 2>/dev/null)" == "$root" ]] || fail checkout_root
repo="$GITHUB_REPOSITORY";rid="$GITHUB_REPOSITORY_ID";oid="$GITHUB_REPOSITORY_OWNER_ID";actor="$GITHUB_REPOSITORY_OWNER"
[[ "$repo" =~ ^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$ && "$rid" =~ ^[0-9]+$ && "$oid" =~ ^[0-9]+$ && -n "$actor" ]] || fail identity
[[ "$GITHUB_ACTIONS" == true && "$RUNNER_ENVIRONMENT" == github-hosted && "$GITHUB_REF" == "$ref" && "$GITHUB_WORKFLOW_REF" == "$repo/$workflow@$ref" && "$GITHUB_EVENT_NAME" == push && "$GITHUB_ACTOR" == "$actor" && "$GITHUB_TRIGGERING_ACTOR" == "$actor" && "$GITHUB_RUN_ATTEMPT" == 1 && "$GITHUB_RUN_NUMBER" == 1 && ${RUNNER_DEBUG:-0} != 1 ]] || fail context
[[ "$APPROVED_CONTROL" =~ ^[0-9a-f]{40}$ && "$APPROVED_TRIGGER" =~ ^[0-9a-f]{40}$ && "$HARK_FULL_SCOPE_SHA256" =~ ^[0-9a-f]{64}$ && "$GITHUB_SHA" == "$APPROVED_TRIGGER" && "$BEFORE" == "$APPROVED_CONTROL" ]] || fail pins
jq -e --arg b "$APPROVED_CONTROL" --arg a "$APPROVED_TRIGGER" --arg r "$repo" --arg f "$ref" --arg actor "$actor" --arg rid "$rid" --arg oid "$oid" '.before==$b and .after==$a and .repository.full_name==$r and (.repository.id|tostring)==$rid and (.repository.owner.id|tostring)==$oid and .repository.owner.login==$actor and .repository.private==false and .sender.login==$actor and .ref==$f and .forced==false and .created==false and .deleted==false' "$GITHUB_EVENT_PATH" >/dev/null || fail payload
[[ "$(git rev-parse HEAD 2>/dev/null)" == "$APPROVED_TRIGGER" && "$(git rev-list --parents -n1 HEAD 2>/dev/null)" == "$APPROVED_TRIGGER $APPROVED_CONTROL" && "$(git rev-list --parents -n1 "$APPROVED_CONTROL" 2>/dev/null)" == "$APPROVED_CONTROL 20cf2fe9ac4415482a0d1a2d487405cf87c78cac" && "$(git diff --name-status --no-renames "$APPROVED_CONTROL" HEAD 2>/dev/null)" == $'A\tci/hark-full-precheck-20261227-r6.request' ]] || fail ancestry
[[ -f "$marker" && ! -L "$marker" ]] || fail marker_type
cmp -s "$marker" <(printf '%s\n' operation=one-shot-full-precheck "scope_sha256=$HARK_FULL_SCOPE_SHA256") || fail marker
cmp -s <(git diff --name-status --no-renames 20cf2fe9ac4415482a0d1a2d487405cf87c78cac "$APPROVED_CONTROL" 2>/dev/null) <(printf '%s\n' $'A\t.github/workflows/hark-full-precheck-20261227-r6-worker.yml' $'A\t.github/workflows/hark-full-precheck-20261227-r6.yml' $'M\tci/full-templates/hark-date-geometry-candidate-oci.sh.template' $'A\tci/full-templates/hark-full-aggregate-observer.py.template' $'M\tci/full-templates/hark-geometry-regression-oci-webkit-diagnostic.sh.template' $'A\tci/full-templates/hark-geometry-regression-receipt-webkit-split.py.template' $'A\tci/full-templates/hark-geometry-regression-tail-webkit-split.cjs.template' $'A\tci/full-templates/hark-theme-route-diagnostic-receipt.py.template' $'M\tci/hark-full-diagnostic-r2.py' $'M\tci/hark-full-guard.sh' $'M\tci/hark-full-private-run.py' $'M\tci/hark-full-verdict.py') || fail control_scope
printf 'HARK_FULL_PRECHECK_ONE_SHOT result=pass no_values=1\n'
