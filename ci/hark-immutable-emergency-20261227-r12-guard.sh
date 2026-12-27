#!/usr/bin/env bash
set -euo pipefail
umask 077
fail(){ printf 'HARK_IMMUTABLE_EMERGENCY_GUARD result=fail phase=%s\n' "$1"; exit 78; }
ref=refs/heads/ci/hark-immutable-emergency-20261227-r12
marker=ci/hark-immutable-emergency-20261227-r12.request
[[ "${RUNNER_DEBUG:-0}" != 1 && "${GITHUB_REF:-}" == "$ref" && "${GITHUB_EVENT_NAME:-}" == push && "${GITHUB_RUN_ATTEMPT:-}" == 1 && "${GITHUB_RUN_NUMBER:-}" == 1 ]] || fail context
[[ "${GITHUB_ACTIONS:-}" == true && "${RUNNER_ENVIRONMENT:-}" == github-hosted && "${GITHUB_WORKFLOW_REF:-}" == "$GITHUB_REPOSITORY/.github/workflows/hark-immutable-emergency-20261227-r12.yml@$ref" ]] || fail workflow_context
[[ "${APPROVED_CONTROL:-}" =~ ^[0-9a-f]{40}$ && "${APPROVED_TRIGGER:-}" =~ ^[0-9a-f]{40}$ && "${SCOPE_SHA:-}" =~ ^[0-9a-f]{64}$ && "$APPROVED_CONTROL" != "$APPROVED_TRIGGER" && "$GITHUB_SHA" == "$APPROVED_TRIGGER" ]] || fail pins
jq -e --arg r "$GITHUB_REPOSITORY" --arg rid "$GITHUB_REPOSITORY_ID" --arg oid "$GITHUB_REPOSITORY_OWNER_ID" --arg actor "$GITHUB_ACTOR" --arg b "$ref" --arg c "$APPROVED_CONTROL" --arg t "$APPROVED_TRIGGER" '.repository.full_name==$r and (.repository.id|tostring)==$rid and (.repository.owner.id|tostring)==$oid and .repository.owner.login==$actor and .repository.private==false and .ref==$b and .before==$c and .after==$t and .sender.login==$actor and .created==false and .deleted==false and .forced==false' "$GITHUB_EVENT_PATH" >/dev/null || fail event
[[ "$GITHUB_ACTOR" == "$GITHUB_TRIGGERING_ACTOR" && "$GITHUB_ACTOR" == "$GITHUB_REPOSITORY_OWNER" ]] || fail actor
[[ "$(git rev-parse HEAD)" == "$APPROVED_TRIGGER" && "$(git show -s --format=%P "$APPROVED_TRIGGER")" == "$APPROVED_CONTROL" ]] || fail ancestry
[[ "$(git diff --name-status "$APPROVED_CONTROL" "$APPROVED_TRIGGER")" == $'A\t'"$marker" ]] || fail trigger_diff
main_t=$(git show -s --format=%P "$APPROVED_CONTROL")
[[ "$main_t" == 0cf7b40218b360f47c9e5218b07d5f9c99ecfd0d ]] || fail main_ancestry
expected_control=$(printf 'A\t.github/workflows/hark-immutable-emergency-20261227-r12.yml\nA\tci/hark-immutable-emergency-20261227-r12-guard.sh\nA\tci/hark-immutable-emergency-20261227-r12-original.py\nA\tci/hark-immutable-emergency-20261227-r12-prepare.py\n')
[[ "$(git diff --name-status "$main_t" "$APPROVED_CONTROL")" == "$expected_control" ]] || fail control_diff
[[ -z "$(git status --porcelain)" ]] || fail worktree
python3 -I -B - "$marker" "$APPROVED_CONTROL" "$main_t" "$SCOPE_SHA" <<'PY' || fail marker
import pathlib,sys
expected=('operation=authorized_cleanup_only\ncontrol='+sys.argv[2]+'\nmain_trigger='+sys.argv[3]+'\nscope_sha='+sys.argv[4]+'\n').encode()
assert pathlib.Path(sys.argv[1]).read_bytes()==expected
PY
printf 'HARK_IMMUTABLE_EMERGENCY_GUARD result=pass exact_control=1 exact_marker=1 scope_pin=1 original_tree_preserved=1 public_child=1 actor_exact=1 attempt=1 run_number=1 production=0\n'
