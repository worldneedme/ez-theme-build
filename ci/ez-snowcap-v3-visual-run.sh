#!/usr/bin/env bash
set -euo pipefail
umask 077
w="$GITHUB_WORKSPACE";t="$RUNNER_TEMP";ctl="$w/v2-control/ci"
[[ "$RUNNER_ENVIRONMENT" == github-hosted && "$GITHUB_ACTIONS" == true && "$GITHUB_RUN_ATTEMPT" == 1 && "$(node --version)" == v22.24.0 ]]
[[ "$LANE" =~ ^desktop-(light|dark)$ ]]
[[ "$(git -C "$w/v2-control" rev-parse HEAD)" == ef31008d95b47add8c5a323650b12943cda3758b ]]
[[ "$(git -C "$w/v2-proof" rev-parse HEAD)" == "$PREVIEW_PROOF_REF" && "$(git -C "$w/v2-historic" rev-parse HEAD)" == "$PREVIEW_HISTORICAL_REF" ]]
check_index(){
 local status;status=$(curl --proto '=https' --tlsv1.2 --silent --show-error --fail --max-time 25 -H 'Cache-Control: no-cache' --output "$t/preview-index.html" --write-out '%{http_code}' "https://ez1105-hark-demo.vercel.app/?preview=$GITHUB_RUN_ID-$LANE")
 [[ "$status" == 200 && "$(sha1sum "$t/preview-index.html"|cut -d' ' -f1)" == "$PREVIEW_INDEX_SHA1" && "$(sha256sum "$t/preview-index.html"|cut -d' ' -f1)" == "$PREVIEW_INDEX_SHA256" ]]
}
check_index
image='mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2'
shadow="$(mktemp -d "$t/ez-snowcap-v3-visual.XXXXXXXX")";name="ez-snowcap-v3-$GITHUB_RUN_ID-$LANE"
cleanup(){ docker rm -f "$name" >/dev/null 2>&1 || true; [[ "$shadow" == "$t"/ez-snowcap-v3-visual.* && ! -L "$shadow" ]] && rm -rf -- "$shadow"; }
trap cleanup EXIT
in="$shadow/in";out="$shadow/out";deps="$shadow/deps";mkdir -m 700 "$in" "$out" "$deps" "$out/ez-faq-playwright" "$out/ez-faq-playwright/node_modules"
timeout 300 npm install --prefix "$deps" --ignore-scripts --no-save --no-audit --no-fund playwright@1.56.1 >"$t/preview-npm-private.log" 2>&1
node - "$deps" <<'JS'
const A=require('node:assert/strict'),base=process.argv[2]+'/node_modules/';
A.equal(require(base+'playwright/package.json').version,'1.56.1');
const b=require(base+'playwright-core/browsers.json').browsers;
A.equal(b.find(x=>x.name==='chromium').revision,'1194');A.equal(b.find(x=>x.name==='webkit').revision,'2215');
JS
timeout 360 docker pull --platform linux/amd64 "$image" >"$t/preview-oci-private.log" 2>&1
[[ "$(docker image inspect --format '{{.Id}} {{.Os}}/{{.Architecture}}' "$image")" == 'sha256:4967572bb0de50a2eab9cbfd8dbc573933f9eea87fa1ca11eeb746322225aed5 linux/amd64' ]]
historical="$w/v2-historic/harness/notice-fixture.readonly";codec="$w/v2-proof/harness/fixture-codec.yml"
printf '%s  %s\n' 1e4c201ec5474b170997691b738aa315102b96b2a902c918ae35c93b38248bd3 "$historical" c779d66fb800c835063a2cf46446da5746fe0113cf55f20ffdbb1e1dedfc5e4d "$codec"|sha256sum --strict --status -c
install -m0400 -T "$historical" "$in/notice-deploy-workflow.yml";: >"$out/notice-deploy-workflow.yml"
python3 "$w/ci/ez-snowcap-v3-visual-materialize.py" "$ctl/hark-combined-doc-live.cjs" "$w/ci/ez-snowcap-v3-visual-suffix.cjs" "$in/preview.cjs"
node --check "$in/preview.cjs"
nodebin="$(readlink -f "$(command -v node)")"
timeout --signal=TERM --kill-after=8 900 docker run --rm --name "$name" --platform linux/amd64 --pull never --init --read-only --user "$(id -u):$(id -g)" --cap-drop ALL --security-opt no-new-privileges --ipc private --shm-size 1g --tmpfs /tmp:rw,nosuid,nodev,mode=1777,size=1g --network bridge --workdir /hark-in \
 --env HOME=/tmp --env PATH=/hark:/usr/bin:/bin --env TZ=UTC --env LANG=C.UTF-8 --env GITHUB_ACTIONS=true --env CI=true --env RUNNER_ENVIRONMENT=github-hosted --env GITHUB_WORKSPACE=/hark-in --env RUNNER_TEMP=/hark-out --env PLAYWRIGHT_BROWSERS_PATH=/ms-playwright \
 --env NOTICE_ONLINE=1 --env NOTICE_BASE_URL=https://ez1105-hark-demo.vercel.app --env HARK_UI_ONLY=1 --env "EXPECTED_COMBINED_INDEX_SHA=$PREVIEW_INDEX_SHA256" --env "PREVIEW_LANE=$LANE" \
 --mount "type=bind,src=$in,dst=/hark-in,readonly" --mount "type=bind,src=$out,dst=/hark-out" --mount "type=bind,src=$nodebin,dst=/hark/node,readonly" \
 --mount "type=bind,src=$deps/node_modules,dst=/hark-out/ez-faq-playwright/node_modules,readonly" --mount "type=bind,src=$in/notice-deploy-workflow.yml,dst=/hark-out/notice-deploy-workflow.yml,readonly" \
 --entrypoint /usr/bin/timeout "$image" --signal=KILL 880 /hark/node /hark-in/preview.cjs >"$t/preview-native-private.log" 2>&1 || { echo 'EZ_SNOWCAP_V3_VISUAL_NATIVE rejected no_values=1'; exit 1; }
check_index
mkdir -m700 "$shadow/pillow" "$shadow/pillow-home"
env -i PATH="$PATH" HOME="$shadow/pillow-home" LANG=C.UTF-8 PIP_DISABLE_PIP_VERSION_CHECK=1 timeout 150 python3 -m pip install --target "$shadow/pillow" --no-cache-dir --no-deps --only-binary :all: Pillow==11.3.0 >"$t/preview-pillow-private.log" 2>&1 || printf 'EZ_SNOWCAP_V3_VISUAL gif_codec_install_failed=1 png_recovery_continues=1\n'
PYTHONPATH="$shadow/pillow" python3 "$w/ci/ez-snowcap-v3-visual-project.py" "$out/ez-snowcap-v3-visual-evidence" "$t/ez-snowcap-v3-visual-evidence"
