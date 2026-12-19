#!/usr/bin/env bash
set -euo pipefail
fail() { printf 'HARK_MICRO_RECOVERY_GATE_FAIL reason=%s\n' "$1"; exit 72; }
[[ "$GITHUB_REPOSITORY" == 'worldneedme/ez-theme-build' && "$GITHUB_EVENT_NAME" == push &&
   "$GITHUB_REF" == 'refs/heads/ci/hark-demo-micro-v1-recovery3-20261219' && "$GITHUB_RUN_ATTEMPT" == 1 &&
   "$GITHUB_RUN_NUMBER" == 1 && "$GITHUB_RUN_ID" =~ ^[0-9]+$ && "$GITHUB_RUN_ID" != '50491591928' ]] || fail event
[[ "$BEFORE" =~ ^[0-9a-f]{40}$ && "$GITHUB_SHA" =~ ^[0-9a-f]{40}$ ]] || fail shape
test "$BEFORE" = "$APPROVED_CONTROL" && test "$GITHUB_SHA" = "$APPROVED_TRIGGER" || fail approval
test "$(git rev-list --parents -n1 HEAD)" = "$GITHUB_SHA $BEFORE" || fail marker_parent
test "$(git rev-list --parents -n1 "$BEFORE")" = "$BEFORE aa3a04129547faeea886bc4b724d68c199185047" || fail control_parent
test "$(git diff --name-status --no-renames "$BEFORE" HEAD)" = $'A\tci/hark-demo-micro-v1-recovery3.request' || fail marker_scope
cmp -s <(printf '%s\n' '062d741bb4ef1127dfc75df01e55941fd84ea440' '469eda8a2d950e64dbe3800263fe65db0eacbe70' '50491591928/1' '50496690652/1' 'dpl_1KBLLkBhZyyFiTDFhgFUsMhCuuCo') ci/hark-demo-micro-v1-recovery3.request || fail marker_pins
printf '%s  %s\n' '46302c8d6621cfa1416d6db3d449312e4cef104d3d593a19e2ee391f992f1a80' ci/hark-demo-micro-v1-source-scope.sha256 \
    'd52edad666103be9618250d34e5880fb16e1cf79baaea0c6861adbc501946f89' ci/hark-demo-micro-v1-fixture-scope.sha256 | sha256sum --strict --status -c || fail scope
sha256sum --strict --status -c ci/hark-demo-micro-v1-fixture-scope.sha256 || fail frozen_fixtures
printf '%s  %s\n' '509bacbd70ebbd4c77913728ee757dd880455197dcfbb84d868d69ef7e53261b' ci/hark-demo-micro-v1-recovery2-scope.sha256 | sha256sum --strict --status -c || fail recovery2_scope
sha256sum --strict --status -c ci/hark-demo-micro-v1-recovery2-scope.sha256 || fail recovery2_files
printf '%s  %s\n' '31dc09d74ff7f6836e3ce6e68fb9624e79dcd28be7ad76f21c8a7cc31ac2da71' ci/hark-demo-micro-v1-recovery3-scope.sha256 | sha256sum --strict --status -c || fail recovery3_scope
sha256sum --strict --status -c ci/hark-demo-micro-v1-recovery3-scope.sha256 || fail recovery3_files
printf 'HARK_MICRO_RECOVERY_GATE_OK\n'
