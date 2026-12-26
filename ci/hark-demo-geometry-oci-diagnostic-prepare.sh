#!/usr/bin/env bash
set -euo pipefail
umask 077
[[ "$RUNNER_ENVIRONMENT" == github-hosted && "$GITHUB_ACTIONS" == true ]]
w="$GITHUB_WORKSPACE"
d="$RUNNER_TEMP/hark-cold-oci-diagnostic"
[[ ! -e "$d" && ! -L "$d" ]]
mkdir -m 700 -- "$d"
for path in .diag-old .diag-candidate .diag-proof .diag-fixture;do
 [[ -d "$path" && ! -L "$path" ]]
 if git -C "$path" config --local --get core.sshCommand >/dev/null 2>&1 ||
    git -C "$path" config --local --get-regexp '^http\..*\.extraheader$' >/dev/null 2>&1; then exit 78; fi
done
[[ "$(git -C .diag-old rev-parse HEAD)" == 8fd68e2ed752ba9744f5d6f216b2040e9cef9a40 ]]
[[ "$(git -C .diag-candidate rev-parse HEAD)" == 693ed4577efe8ca05bc4d57ca0f6d4cde2f88e83 ]]
[[ "$(git -C .diag-proof rev-parse HEAD)" == c3f7cdf13e6921867ebf55c4c3610bd3af82c997 ]]
[[ "$(git -C .diag-fixture rev-parse HEAD)" == 87c74b3dcb92dfbcd281ad6d81f67236f0ec4256 ]]
[[ "$(cat .diag-old/dist/SOURCE_COMMIT)" == 7b7318f5debc84ae59ad3f319092f1d4b35aea87 ]]
[[ "$(cat .diag-candidate/dist/SOURCE_COMMIT)" == 30b41888af7080c6dff8793ecd0c6e49819456c1 ]]
[[ "$(cat .diag-candidate/dist/BUILD_RUN_ID)" == 51944505187 ]]
python3 ci/hark-combined-rollback-files.py .diag-old/dist .diag-proof/FILE_SHA256SUMS stamped
python3 ci/hark-snow-b-release-files.py .diag-candidate/dist .diag-proof/FILE_SHA256SUMS stamped
printf '%s  %s\n' 1e4c201ec5474b170997691b738aa315102b96b2a902c918ae35c93b38248bd3 .diag-fixture/harness/notice-fixture.readonly | sha256sum --strict --status -c
install -m 0600 -T .diag-fixture/harness/notice-fixture.readonly "$d/notice-deploy-workflow.yml"
prefix=ci/hark-static-online-open-diagnostic-r3.cjs
edge=ci/hark-snow-static-online-atomic-witness-r3.cjs
printf '%s  %s\n' 28039560bd336f03181d22d8a667edbdbe6ab4af329462efc47822d6cf75a614 "$prefix" \
 53da446fea0f16c3158d75b46cbe3285c122281b9456d3f09b26e4d3c9b1e55a "$edge" \
 0a0278ba1b3d8c1c09a8769167585c5e4e36849b54d3c3dd3b174e0b27198c8e ci/hark-combined-cold-diagnostics-r2.py | sha256sum --strict --status -c
cat "$prefix" "$edge" > "$d/cold.cjs"
python3 ci/hark-geometry-oci-target-adapter.py "$d/cold.cjs"
python3 ci/hark-combined-cold-diagnostics-r2.py "$d/cold.cjs"
python3 ci/hark-geometry-trace-adapter.py "$d/cold.cjs"
node --check "$d/cold.cjs"
test "$(node --version)" = v22.24.0
mkdir -m 700 -- "$d/ez-faq-playwright"
npm install --prefix "$d/ez-faq-playwright" --ignore-scripts --no-save --no-audit --no-fund playwright@1.56.1 >"$d/npm-private.log" 2>&1
node - "$d" <<'JS'
const assert=require('node:assert/strict'),p=process.argv[2]+'/ez-faq-playwright/node_modules/';
assert.equal(require(p+'playwright/package.json').version,'1.56.1');
const b=require(p+'playwright-core/browsers.json').browsers;
assert.equal(b.find(x=>x.name==='chromium').revision,'1194');
assert.equal(b.find(x=>x.name==='webkit').revision,'2215');
JS
image='mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2'
timeout --signal=TERM --kill-after=8s 360 docker pull --platform linux/amd64 "$image" >"$d/oci-private.log" 2>&1
[[ "$(docker image inspect --format '{{.Id}} {{.Os}}/{{.Architecture}}' "$image")" == 'sha256:4967572bb0de50a2eab9cbfd8dbc573933f9eea87fa1ca11eeb746322225aed5 linux/amd64' ]]
docker run --rm --network none --platform linux/amd64 --pull never --entrypoint /bin/sh "$image" -c 'test -d /ms-playwright/chromium-1194 && test -d /ms-playwright/webkit-2215'
printf 'HARK_COLD_DIAG_IMAGE exact_digest=1 image_id=1 linux_amd64=1 playwright=1.56.1 chromium_revision=1194 webkit_revision=2215 node=22.24.0 no_browser_apt=1 deployment=0\n'
