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
nodebin=$(readlink -f "$(command -v node)")
docker run --rm --network none --platform linux/amd64 --pull never --read-only --user "$(id -u):$(id -g)" --cap-drop ALL --security-opt no-new-privileges --ipc private --shm-size 1g --tmpfs /tmp:rw,nosuid,nodev,mode=1777,size=1g --env HOME=/tmp --env PLAYWRIGHT_BROWSERS_PATH=/ms-playwright --mount "type=bind,src=$nodebin,dst=/hark/node,readonly" --mount "type=bind,src=$d/node_modules,dst=/hark-modules,readonly" --entrypoint /usr/bin/timeout "$image" --signal=KILL 40 /hark/node -e "const a=require('node:assert/strict');const {chromium,webkit}=require('/hark-modules/playwright');(async()=>{for(const [engine,type,version] of [['chromium',chromium,'141.0.7390.37'],['webkit',webkit,'26.0']]){const b=await type.launch();try{a.equal(b.version(),version);console.log('HARK_FIXED_OCI_NATIVE engine='+engine+' version='+version)}finally{await b.close()}}})().catch(e=>{console.error('HARK_FIXED_OCI_NATIVE failed');process.exit(1)})"
printf 'HARK_FIXED_OCI_IMAGE exact_digest=1 image_id=1 no_host_browser_install=1 node=22.24.0 playwright=1.56.1 chromium1194=1 webkit2215=1\n'
