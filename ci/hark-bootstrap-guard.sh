#!/usr/bin/env bash
set -euo pipefail
umask 077
fail(){ printf 'HARK_BOOTSTRAP_GUARD result=fail phase=%s no_values=1\n' "$1"; exit 78; }
ref=refs/heads/ci/hark-full-bootstrap-20261228-r1
workflow=.github/workflows/hark-full-bootstrap-20261228-r1.yml
marker=ci/hark-full-bootstrap-20261228-r1.request
root="$GITHUB_WORKSPACE/bootstrap-control"
[[ -d "$root" && ! -L "$root" && -d "$root/.git" && ! -L "$root/.git" ]] || fail root
cd "$root"
[[ "$(pwd -P)" == "$root" && "$(git rev-parse --show-toplevel)" == "$root" ]] || fail root
repo="$GITHUB_REPOSITORY";rid="$GITHUB_REPOSITORY_ID";oid="$GITHUB_REPOSITORY_OWNER_ID";actor="$GITHUB_REPOSITORY_OWNER"
[[ "$repo" =~ ^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$ && "$rid" =~ ^[0-9]+$ && "$oid" =~ ^[0-9]+$ && -n "$actor" ]] || fail identity
[[ "$GITHUB_ACTIONS" == true && "$RUNNER_ENVIRONMENT" == github-hosted && "$GITHUB_REF" == "$ref" && "$GITHUB_WORKFLOW_REF" == "$repo/$workflow@$ref" && "$GITHUB_EVENT_NAME" == push && "$GITHUB_ACTOR" == "$actor" && "$GITHUB_TRIGGERING_ACTOR" == "$actor" && "$GITHUB_RUN_ATTEMPT" == 1 && "$GITHUB_RUN_NUMBER" == 1 && ${RUNNER_DEBUG:-0} != 1 ]] || fail context
[[ "$APPROVED_CONTROL" =~ ^[0-9a-f]{40}$ && "$APPROVED_TRIGGER" =~ ^[0-9a-f]{40}$ && "$HARK_BOOTSTRAP_SCOPE_SHA256" =~ ^[0-9a-f]{64}$ && "$GITHUB_SHA" == "$APPROVED_TRIGGER" && "$APPROVED_CONTROL" != "$APPROVED_TRIGGER" ]] || fail pins
jq -e --arg b "$APPROVED_CONTROL" --arg a "$APPROVED_TRIGGER" --arg r "$repo" --arg f "$ref" --arg actor "$actor" --arg rid "$rid" --arg oid "$oid" '.before==$b and .after==$a and .repository.full_name==$r and (.repository.id|tostring)==$rid and (.repository.owner.id|tostring)==$oid and .repository.owner.login==$actor and .repository.private==false and .sender.login==$actor and .ref==$f and .forced==false and .created==false and .deleted==false' "$GITHUB_EVENT_PATH" >/dev/null || fail payload
[[ "$(git rev-parse HEAD)" == "$APPROVED_TRIGGER" && "$(git show -s --format=%P "$APPROVED_TRIGGER")" == "$APPROVED_CONTROL" && "$(git show -s --format=%P "$APPROVED_CONTROL")" == "e3c075baf84a6657267eecc9367cab655ae48421" && "$(git diff --name-status --no-renames "$APPROVED_CONTROL" HEAD)" == $'A\t'"$marker" ]] || fail ancestry
[[ -f "$marker" && ! -L "$marker" ]] || fail marker
cmp -s "$marker" <(printf '%s\n' operation=one-shot-source-bootstrap "scope_sha256=$HARK_BOOTSTRAP_SCOPE_SHA256") || fail marker
cmp -s <(git diff --name-status --no-renames e3c075baf84a6657267eecc9367cab655ae48421 "$APPROVED_CONTROL") <(printf '%s\n' $'A\t.github/workflows/hark-full-bootstrap-20261228-r1-worker.yml' $'A\t.github/workflows/hark-full-bootstrap-20261228-r1.yml' $'A\tci/hark-bootstrap-build.py' $'A\tci/hark-bootstrap-guard.sh' $'A\tci/hark-bootstrap-scope.py' $'A\tci/hark-bootstrap-verdict.py') || fail control_scope
[[ -z "$(git status --porcelain)" ]] || fail clean
printf 'HARK_BOOTSTRAP_GUARD result=pass no_values=1 production=0\n'
