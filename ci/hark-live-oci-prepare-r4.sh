#!/usr/bin/env bash
set -euo pipefail
umask 077
[[ "$RUNNER_ENVIRONMENT" == github-hosted && "$GITHUB_ACTIONS" == true && "$(node --version)" == v22.24.0 ]]
d=/tmp/pw-hark-e2e
mkdir -p "$d"
(cd "$d"; npm init -y >/dev/null; npm install --ignore-scripts --no-save --no-audit --no-fund playwright@1.56.1 >/dev/null)
node - "$d" <<'JS'
const a=require('node:assert/strict'),p=process.argv[2]+'/node_modules/';
a.equal(require(p+'playwright/package.json').version,'1.56.1');
const b=require(p+'playwright-core/browsers.json').browsers;
a.equal(b.find(x=>x.name==='chromium').revision,'1194');a.equal(b.find(x=>x.name==='webkit').revision,'2215');
JS
image='mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2'
timeout --signal=TERM --kill-after=8s 360 docker pull --platform linux/amd64 "$image" >"$RUNNER_TEMP/hark-r4-oci-pull.log" 2>&1
[[ "$(docker image inspect --format '{{.Id}} {{.Os}}/{{.Architecture}}' "$image")" == 'sha256:4967572bb0de50a2eab9cbfd8dbc573933f9eea87fa1ca11eeb746322225aed5 linux/amd64' ]]
# Runtime and module checks are run via the exact shared browser OCI wrapper
# before any alias write; avoid an alternate mount hierarchy here.
docker run --rm --network none --platform linux/amd64 --pull never --entrypoint /bin/sh "$image" -c 'test -d /ms-playwright/chromium-1194 && test -d /ms-playwright/webkit-2215'
printf 'HARK_FIXED_OCI_IMAGE exact_digest=1 image_id=1 no_host_browser_install=1 node=22.24.0 playwright=1.56.1 chromium1194=1 webkit2215=1\n'
