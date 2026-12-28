#!/usr/bin/env bash
set -euo pipefail
umask 077
w="$GITHUB_WORKSPACE";t="$RUNNER_TEMP"
[[ "$(node --version)" == v22.24.0 ]]
nodebin="$(readlink -f "$(command -v node)")"
image='mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2'
shadow="$(mktemp -d "$t/ez-guide-oci.XXXXXXXX")";name="ez-guide-$GITHUB_RUN_ID-${shadow##*.}"
cleanup(){ docker rm -f "$name" >/dev/null 2>&1 || true; [[ "$shadow" == "$t"/ez-guide-oci.* && ! -L "$shadow" ]] && rm -rf -- "$shadow"; }
trap cleanup EXIT
in="$shadow/in";out="$shadow/out";deps="$shadow/deps";mkdir -m 700 "$in" "$out" "$deps" "$out/shop-period-before" "$out/ez-faq-playwright" "$out/ez-faq-playwright/node_modules"
timeout 300 npm install --prefix "$deps" --ignore-scripts --no-save --no-audit --no-fund playwright@1.56.1
node - "$deps" <<'JS'
const A=require('node:assert/strict'),base=process.argv[2]+'/node_modules/';
A.equal(require(base+'playwright/package.json').version,'1.56.1');
const b=require(base+'playwright-core/browsers.json').browsers;
A.equal(b.find(x=>x.name==='chromium').revision,'1194');
A.equal(b.find(x=>x.name==='webkit').revision,'2215');
JS
timeout 360 docker pull --platform linux/amd64 "$image"
[[ "$(docker image inspect --format '{{.Id}} {{.Os}}/{{.Architecture}}' "$image")" == 'sha256:4967572bb0de50a2eab9cbfd8dbc573933f9eea87fa1ca11eeb746322225aed5 linux/amd64' ]]
python3 - "$w/v2-control/ci/ez-demo-live-guide.cjs.template" "$in/guide.cjs" <<'PY'
import os,sys,pathlib,re
a,b=map(pathlib.Path,sys.argv[1:]);s=a.read_text()
v=os.environ['DIRECT_PRIOR_SOURCE'];assert re.fullmatch('[a-f0-9]{40}',v) and s.count('@@PRIOR_FULL_SOURCE@@')==1
s=s.replace('@@PRIOR_FULL_SOURCE@@',v);assert '@@' not in s
with b.open('x') as f:f.write(s)
PY
node --check "$in/guide.cjs"
historical="$w/v2-historic/harness/notice-fixture.readonly"
printf '%s  %s\n' 1e4c201ec5474b170997691b738aa315102b96b2a902c918ae35c93b38248bd3 "$historical" | sha256sum --strict --status -c
install -m 0400 -T "$historical" "$in/notice-deploy-workflow.yml"
: >"$out/notice-deploy-workflow.yml"
[[ -d "$t/hark-oci-wire-shop-period-before" && ! -L "$t/hark-oci-wire-shop-period-before" ]]
check_index(){
 curl --fail --silent --show-error --proto '=https' --max-time 40 --output "$shadow/index.html" https://ez1105-hark-demo.vercel.app/
 printf '%s  %s\n' "$DIRECT_INDEX_SHA256" "$shadow/index.html" | sha256sum --strict --status -c
 printf '%s  %s\n' "$DIRECT_INDEX_SHA1" "$shadow/index.html" | sha1sum --strict --status -c
}
check_index
# The actual fixed-domain browser requests are allowed only by the inherited fixture's safe route rules. No credentials or source roots enter the container.
timeout --signal=TERM --kill-after=8 1050 docker run --rm --name "$name" --platform linux/amd64 --pull never --init --read-only --user "$(id -u):$(id -g)" --cap-drop ALL --security-opt no-new-privileges --ipc private --shm-size 1g --tmpfs /tmp:rw,nosuid,nodev,mode=1777,size=1g --network bridge --workdir /hark-in \
 --env HOME=/tmp --env PATH=/hark:/usr/bin:/bin --env TZ=UTC --env LANG=C.UTF-8 --env GITHUB_ACTIONS=true --env CI=true --env RUNNER_ENVIRONMENT=github-hosted --env GITHUB_WORKSPACE=/hark-in --env RUNNER_TEMP=/hark-out --env PLAYWRIGHT_BROWSERS_PATH=/ms-playwright \
 --env NOTICE_ONLINE=1 --env NOTICE_BASE_URL=https://ez1105-hark-demo.vercel.app --env HARK_UI_ONLY=1 --env "EXPECTED_COMBINED_INDEX_SHA=$DIRECT_INDEX_SHA256" \
 --mount "type=bind,src=$in,dst=/hark-in,readonly" --mount "type=bind,src=$out,dst=/hark-out" \
 --mount "type=bind,src=$nodebin,dst=/hark/node,readonly" --mount "type=bind,src=$deps/node_modules,dst=/hark-out/ez-faq-playwright/node_modules,readonly" \
 --mount "type=bind,src=$in/notice-deploy-workflow.yml,dst=/hark-out/notice-deploy-workflow.yml,readonly" \
 --mount "type=bind,src=$t/hark-oci-wire-shop-period-before,dst=/hark-out/shop-period-before,readonly" \
 --entrypoint /usr/bin/timeout "$image" --signal=KILL 1020 /hark/node /hark-in/guide.cjs
check_index
src="$out/hark-notice-ink-evidence";dst="$t/hark-notice-ink-evidence"
python3 "$w/v2-control/ci/ez-demo-live-guide-receipt.py" "$src"
[[ ! -e "$dst" && ! -L "$dst" ]]
mkdir -m 700 "$dst"
cp -- "$src/"*.png "$src/receipt.json" "$dst/"
chmod 600 "$dst/"*
