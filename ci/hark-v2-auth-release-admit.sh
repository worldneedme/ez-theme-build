#!/usr/bin/env bash
set -euo pipefail
fail(){ printf 'HARK_V2_AUTH_RELEASE_ADMISSION result=fail phase=%s\n' "$1"; exit 78; }
prior=00c5e1cef7c0d8c25c7d7f395a56ccf31c2f7b20
source=badf95133ef8003c10396c4da36592aaf2a38b36
[[ "$GITHUB_REPOSITORY" == worldneedme/ez-theme-build && "$GITHUB_REF" == refs/heads/ci/hark-micro-v2-parity-20261220 && "$GITHUB_EVENT_NAME" == push && "$GITHUB_RUN_ATTEMPT" == 1 && "$GITHUB_RUN_NUMBER" == 1 ]] || fail context
[[ "$APPROVED_CONTROL" =~ ^[0-9a-f]{40}$ && "$APPROVED_TRIGGER" =~ ^[0-9a-f]{40}$ ]] || fail missing_pins
test "$GITHUB_SHA" = "$APPROVED_TRIGGER" && test "$BEFORE" = "$APPROVED_CONTROL" || fail pins
test "$(git rev-list --parents -n1 HEAD)" = "$APPROVED_TRIGGER $APPROVED_CONTROL" || fail ancestry
test "$(git rev-list --parents -n1 "$APPROVED_CONTROL")" = "$APPROVED_CONTROL $prior" || fail control_base
test "$(git diff --name-status --no-renames "$APPROVED_CONTROL" HEAD)" = $'A\tci/hark-v2-auth-release.request' || fail marker
cmp -s <(printf '%s\n%s\n%s\n' "$source" '50591917265' '50595382729') ci/hark-v2-auth-release.request || fail request
printf 'HARK_V2_AUTH_RELEASE_ADMISSION result=pass phase=release_pins\n'
