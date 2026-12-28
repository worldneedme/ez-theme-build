#!/usr/bin/env bash
set -Eeuo pipefail
umask 077
run_stage=900
trap 'rc=$?; printf "EZ_FADE_RUN_RED stage=%s rc=%s\n" "$run_stage" "$rc"; exit "$rc"' ERR
t="$RUNNER_TEMP";w="$GITHUB_WORKSPACE";wire="$t/ez-fade-wire"
image='mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2'
shadow="$(mktemp -d "$t/ez-fade-oci.XXXXXXXX")";name="ez-fade-$GITHUB_RUN_ID-${shadow##*.}"
cleanup(){ docker rm -f "$name" >/dev/null 2>&1 || true;[[ "$shadow" == "$t"/ez-fade-oci.* && ! -L "$shadow" ]] && rm -rf -- "$shadow"; }
trap cleanup EXIT
in="$shadow/in";out="$shadow/out";deps="$shadow/deps";mkdir -m 700 "$in" "$out" "$deps" "$out/ez-faq-playwright" "$out/ez-faq-playwright/node_modules"
run_stage=901;nodebin="$(readlink -f "$(command -v node)")"
[[ "$(node --version)" == v22.24.0 ]]
run_stage=902;timeout 300 npm install --prefix "$deps" --ignore-scripts --no-save --no-audit --no-fund playwright@1.56.1
run_stage=903
node - "$deps" <<'JS'
const A=require('node:assert/strict'),base=process.argv[2]+'/node_modules/';
A.equal(require(base+'playwright/package.json').version,'1.56.1');
const b=require(base+'playwright-core/browsers.json').browsers;
A.equal(b.find(x=>x.name==='chromium').revision,'1194');A.equal(b.find(x=>x.name==='webkit').revision,'2215');
JS
run_stage=904;cp -a "$wire/A" "$wire/B" "$in/";install -m 0400 -T "$wire/fixture.readonly" "$in/fixture.readonly"
install -m 0400 -T "$w/control/ci/ez-hark-fade-compare-r10.cjs" "$in/compare.cjs";node --check "$in/compare.cjs"
run_stage=905;timeout 360 docker pull --platform linux/amd64 "$image"
run_stage=906
[[ "$(docker image inspect --format '{{.Id}} {{.Os}}/{{.Architecture}}' "$image")" == 'sha256:4967572bb0de50a2eab9cbfd8dbc573933f9eea87fa1ca11eeb746322225aed5 linux/amd64' ]]
run_stage=907;timeout --signal=TERM --kill-after=8 1800 docker run --rm --name "$name" --platform linux/amd64 --pull never --init --read-only --network none --user "$(id -u):$(id -g)" --cap-drop ALL --security-opt no-new-privileges --ipc private --shm-size 1g --tmpfs /tmp:rw,nosuid,nodev,mode=1777,size=1g --workdir /hark-in \
 --env HOME=/tmp --env PATH=/hark:/usr/bin:/bin --env TZ=UTC --env LANG=C.UTF-8 --env GITHUB_ACTIONS=true --env CI=true --env RUNNER_ENVIRONMENT=github-hosted --env GITHUB_WORKSPACE=/hark-in --env RUNNER_TEMP=/hark-out --env PLAYWRIGHT_BROWSERS_PATH=/ms-playwright \
 --mount "type=bind,src=$in,dst=/hark-in,readonly" --mount "type=bind,src=$out,dst=/hark-out" --mount "type=bind,src=$nodebin,dst=/hark/node,readonly" --mount "type=bind,src=$deps/node_modules,dst=/hark-out/ez-faq-playwright/node_modules,readonly" \
 --entrypoint /usr/bin/timeout "$image" --signal=KILL 1750 /hark/node /hark-in/compare.cjs
run_stage=908;[[ -f "$out/fade-raw/receipt.json" && ! -L "$out/fade-raw/receipt.json" ]]
run_stage=909;python3 -m venv "$shadow/metrics-env";"$shadow/metrics-env/bin/pip" install --no-deps --no-cache-dir Pillow==11.3.0
run_stage=910;"$shadow/metrics-env/bin/python" "$w/control/ci/ez-hark-fade-compare-r10-metrics.py" "$out/fade-raw" "$t/ez-fade-evidence"
run_stage=911
install -m 0600 -T "$out/fade-raw/receipt.json" "$t/ez-fade-evidence/receipt.json"
install -m 0600 -T "$wire/manifest.json" "$t/ez-fade-evidence/source-binding.json"
printf 'EZ_FADE_BROWSER_CAPTURED files_private=27 network_none=1 physical_phone=0\n'
