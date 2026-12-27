#!/usr/bin/env bash
set -euo pipefail
umask 077
fail(){ printf 'IMMUTABLE_GUARD_REJECTED phase=%s no_values=1\n' "$1"; exit 78; }
ref=refs/heads/ci/hark-immutable-preflight-20261227-r12
workflow=.github/workflows/hark-immutable-preflight-20261227-r12.yml
marker=ci/hark-immutable-preflight-20261227-r12.request
case "${GITHUB_JOB:-}" in
  preflight|admission|verdict|cleanup) checkout=v2-control;;
  arm) checkout=v2-guard;;
  *) fail checkout_job;;
esac
root="${GITHUB_WORKSPACE:?}/$checkout"
[[ -d "$root" && ! -L "$root" && -d "$root/.git" && ! -L "$root/.git" ]] || fail checkout_root
[[ "$(realpath -e -- "${BASH_SOURCE[0]}")" == "$root/ci/hark-immutable-guard.sh" ]] || fail checkout_script
cd -- "$root" || fail checkout_root
[[ "$(pwd -P)" == "$root" && "$(git rev-parse --show-toplevel 2>/dev/null)" == "$root" ]] || fail checkout_root
repo="$GITHUB_REPOSITORY";rid="$GITHUB_REPOSITORY_ID";oid="$GITHUB_REPOSITORY_OWNER_ID";actor="$GITHUB_REPOSITORY_OWNER"
[[ "$repo" =~ ^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$ && "$rid" =~ ^[0-9]+$ && "$oid" =~ ^[0-9]+$ && -n "$actor" ]] || fail identity
[[ "$GITHUB_ACTIONS" == true && "$RUNNER_ENVIRONMENT" == github-hosted && "$GITHUB_REF" == "$ref" && "$GITHUB_WORKFLOW_REF" == "$repo/$workflow@$ref" && "$GITHUB_EVENT_NAME" == push && "$GITHUB_ACTOR" == "$actor" && "$GITHUB_TRIGGERING_ACTOR" == "$actor" && "$GITHUB_RUN_ATTEMPT" == 1 && "$GITHUB_RUN_NUMBER" == 1 && ${RUNNER_DEBUG:-0} != 1 ]] || fail context
[[ "$APPROVED_CONTROL" =~ ^[0-9a-f]{40}$ && "$APPROVED_TRIGGER" =~ ^[0-9a-f]{40}$ && "$HARK_IMMUTABLE_SCOPE_SHA256" =~ ^[0-9a-f]{64}$ && "$GITHUB_SHA" == "$APPROVED_TRIGGER" && "$BEFORE" == "$APPROVED_CONTROL" ]] || fail pins
jq -e --arg b "$APPROVED_CONTROL" --arg a "$APPROVED_TRIGGER" --arg r "$repo" --arg f "$ref" --arg actor "$actor" --arg rid "$rid" --arg oid "$oid" '.before==$b and .after==$a and .repository.full_name==$r and (.repository.id|tostring)==$rid and (.repository.owner.id|tostring)==$oid and .repository.owner.login==$actor and .repository.private==false and .sender.login==$actor and .ref==$f and .forced==false and .created==false and .deleted==false' "$GITHUB_EVENT_PATH" >/dev/null || fail payload
[[ "$(git rev-parse HEAD 2>/dev/null)" == "$APPROVED_TRIGGER" && "$(git rev-list --parents -n1 HEAD 2>/dev/null)" == "$APPROVED_TRIGGER $APPROVED_CONTROL" && "$(git rev-list --parents -n1 "$APPROVED_CONTROL" 2>/dev/null)" == "$APPROVED_CONTROL 5bed8b8ddc4e75d1941108f8259e8250ace50025" && "$(git diff --name-status --no-renames "$APPROVED_CONTROL" HEAD 2>/dev/null)" == $'A\tci/hark-immutable-preflight-20261227-r12.request' ]] || fail ancestry
[[ -f "$marker" && ! -L "$marker" ]] || fail marker_type
cmp -s "$marker" <(printf '%s\n' operation=one-shot-preflight "scope_sha256=$HARK_IMMUTABLE_SCOPE_SHA256") || fail marker
cmp -s <(git diff --name-status --no-renames 5bed8b8ddc4e75d1941108f8259e8250ace50025 "$APPROVED_CONTROL" 2>/dev/null) <(printf '%s\n' $'A\t.github/workflows/hark-immutable-preflight-20261227-r12-worker.yml' $'A\t.github/workflows/hark-immutable-preflight-20261227-r12.yml' $'M\tci/hark-immutable-control-step.py' $'M\tci/hark-immutable-guard.sh' $'M\tci/hark-immutable-private-step.py' $'M\tci/immutable-templates/gate-notice_shop.sh.template' $'M\tci/immutable-templates/hark-candidate-browser-adapt.py.template' $'M\tci/immutable-templates/hark-candidate-live-oci-r6.sh.template' $'M\tci/immutable-templates/hark-candidate-net.cjs.template' $'M\tci/immutable-templates/hark-candidate-oidc-access-control.py.template' $'M\tci/immutable-templates/hark-candidate-oidc-broker.py.template' $'M\tci/immutable-templates/hark-candidate-safe-stream.py.template' $'M\tci/immutable-templates/hark-immutable-admit.py.template') || fail control_scope
printf 'HARK_IMMUTABLE_PREFLIGHT_ONE_SHOT result=pass no_values=1\n'
