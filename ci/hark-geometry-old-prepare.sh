#!/usr/bin/env bash
set -euo pipefail
umask 077
fail(){ printf 'HARK_GEOMETRY_OLD_PREPARE result=fail stage=%s\n' "$1"; exit 1; }
w="$GITHUB_WORKSPACE"; t="$RUNNER_TEMP"; old="$w/.geom-prior-dist/dist"; candidate="$w/.ez-period-candidate"; historic="$w/.ez-period-historic"
[[ "$RUNNER_ENVIRONMENT" == github-hosted && "$GITHUB_ACTIONS" == true && "$HARK_GEOMETRY_ENGINE" == webkit && "$HARK_GEOMETRY_LANE" == old ]] || fail runtime
[[ "$HARK_GEOMETRY_MODE" == normal || "$HARK_GEOMETRY_MODE" == cold-reduced ]] || fail mode
[[ "$(git -C "$w/.geom-prior-dist" rev-parse HEAD)" == 693ed4577efe8ca05bc4d57ca0f6d4cde2f88e83 ]] || fail prior
[[ "$(git -C "$w/.geom-proof" rev-parse HEAD)" == c3f7cdf13e6921867ebf55c4c3610bd3af82c997 ]] || fail proof
[[ "$(cat "$old/SOURCE_COMMIT")" == 30b41888af7080c6dff8793ecd0c6e49819456c1 && "$(cat "$old/BUILD_RUN_ID")" == 51944505187 ]] || fail stamps
[[ "$(git -C "$historic" rev-parse HEAD)" == 87c74b3dcb92dfbcd281ad6d81f67236f0ec4256 ]] || fail historic
for x in "$w/.geom-prior-dist" "$w/.geom-proof" "$historic"; do
 [[ -z "$(git -C "$x" status --porcelain)" ]] || fail dirty_source
 if git -C "$x" config --local --get core.sshCommand >/dev/null 2>&1 ||
    git -C "$x" config --local --get-regexp '^http\..*\.extraheader$' >/dev/null 2>&1; then fail auth_persistence; fi
done
python3 "$w/ci/hark-geometry-prior-proof.py" "$old" "$w/.geom-proof/FILE_SHA256SUMS" stamped
f="$historic/harness/notice-fixture.readonly"
[[ -f "$f" && ! -L "$f" ]] || fail fixture
printf '%s  %s\n' 1e4c201ec5474b170997691b738aa315102b96b2a902c918ae35c93b38248bd3 "$f"|sha256sum --strict --status -c || fail fixture_hash
install -m 600 -T "$f" "$t/notice-deploy-workflow.yml"
printf 'manifest=%s\nindex=%s\nwire=%s\n' 1c422f0114524765e31baae47a585d662b00dbf7c12407bac908b88599fe46cd b4f82b5d9388669dd5b47152b95ae65973055f8200f00ab06a84ca06c713b6cb eaf0cb4d1b7e5297e7bc80dcef561add204d67f20a9f1eb8ef166c2ee31fec70 >>"$GITHUB_OUTPUT"
printf 'HARK_GEOMETRY_OLD_PREPARE result=pass exact_prior=413 wire=409 builds=0 deployment=0 production=0\n'
