#!/usr/bin/env bash
set -euo pipefail
umask 077
fail(){ printf 'HARK_DEMO_OIDC_EMERGENCY_GUARD result=fail phase=%s\n' "$1"; exit 78; }
repo=worldneedme/ez-theme-build
ref=refs/heads/ci/hark-demo-oidc-emergency-clear-20261227-r1
marker=ci/hark-demo-oidc-emergency-clear-20261227-r1.request
[[ "${RUNNER_DEBUG:-0}" != 1 && "${GITHUB_REPOSITORY:-}" == "$repo" && "${GITHUB_REF:-}" == "$ref" && "${GITHUB_EVENT_NAME:-}" == push && "${GITHUB_ACTOR:-}" == worldneedme && "${TRIGGERING_ACTOR:-}" == worldneedme && "${GITHUB_RUN_ATTEMPT:-}" == 1 && "${GITHUB_RUN_NUMBER:-}" == 1 ]] || fail context
[[ "${APPROVED_CONTROL:-}" =~ ^[0-9a-f]{40}$ && "${APPROVED_TRIGGER:-}" =~ ^[0-9a-f]{40}$ && "$APPROVED_CONTROL" != "$APPROVED_TRIGGER" && "$GITHUB_SHA" == "$APPROVED_TRIGGER" ]] || fail pins
jq -e --arg r "$repo" --arg b "$ref" --arg c "$APPROVED_CONTROL" --arg t "$APPROVED_TRIGGER" '.repository.full_name==$r and .repository.private==false and .ref==$b and .before==$c and .after==$t and .sender.login=="worldneedme" and .created==false and .deleted==false and .forced==false' "$GITHUB_EVENT_PATH" >/dev/null || fail event
[[ "$(git rev-parse HEAD)" == "$APPROVED_TRIGGER" && "$(git show -s --format=%P "$APPROVED_TRIGGER")" == "$APPROVED_CONTROL" ]] || fail ancestry
[[ "$(git diff --name-status "$APPROVED_CONTROL" "$APPROVED_TRIGGER")" == $'A\t'"$marker" ]] || fail trigger_diff
main_t=$(git show -s --format=%P "$APPROVED_CONTROL")
[[ "$main_t" == eea2989d1c3cb1616313b8c26177a7f1ad0f3339 ]] || fail main_ancestry
expected_control=$(printf 'A\t.github/workflows/hark-demo-oidc-emergency-clear-20261227-r1.yml\nA\tci/hark-demo-oidc-emergency-clear-20261227-r1-clear.py\nA\tci/hark-demo-oidc-emergency-clear-20261227-r1-guard.sh\n')
[[ "$(git diff --name-status "$main_t" "$APPROVED_CONTROL")" == "$expected_control" ]] || fail control_diff
[[ -z "$(git status --porcelain)" ]] || fail worktree
python3 -I -B - "$marker" "$APPROVED_CONTROL" "$main_t" <<'PY' || fail marker
import pathlib,sys
expected=('operation=remove_only_exact_armed_r6_temporary_trusted_source\ncontrol='+sys.argv[2]+'\nmain_trigger='+sys.argv[3]+'\nmain_branch=ci/hark-demo-date-geometry-immutable-oidc-preflight-20261227-r6\n').encode()
assert pathlib.Path(sys.argv[1]).read_bytes()==expected
PY
printf 'HARK_DEMO_OIDC_EMERGENCY_GUARD result=pass exact_control=1 exact_marker=1 original_tree_preserved=1 public_child=1 actor_exact=1 attempt=1 run_number=1 production=0\n'
