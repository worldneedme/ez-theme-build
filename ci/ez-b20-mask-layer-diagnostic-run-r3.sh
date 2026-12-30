#!/usr/bin/env bash
set -euo pipefail
umask 077
w="$GITHUB_WORKSPACE";t="$RUNNER_TEMP"
[[ "$GITHUB_ACTIONS" == true && "$RUNNER_ENVIRONMENT" == github-hosted && "$GITHUB_RUN_ATTEMPT" == 1 && "$B20_MASK_ENGINE" =~ ^(chromium|webkit)$ ]]
[[ "$w" == "$(realpath "$w")" && "$t" == "$(realpath "$t")" && -O "$t" && "$w$t" != *','* ]]
image='mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2'
expected='sha256:4967572bb0de50a2eab9cbfd8dbc573933f9eea87fa1ca11eeb746322225aed5 linux/amd64'
d="$t/ez-faq-playwright";mkdir -m700 "$d";[[ "$(node --version)" == v22.24.0 ]]
timeout 300 npm install --prefix "$d" --ignore-scripts --no-save --no-audit --no-fund playwright@1.56.1 >"$t/b20-mask-pw-private.log" 2>&1
node - "$d" <<'JS'
const A=require('node:assert/strict'),base=process.argv[2]+'/node_modules/';
A.equal(require(base+'playwright/package.json').version,'1.56.1');const b=require(base+'playwright-core/browsers.json').browsers;
A.equal(b.find(x=>x.name==='chromium').revision,'1194');A.equal(b.find(x=>x.name==='webkit').revision,'2215');
JS
timeout 360 docker pull --platform linux/amd64 "$image" >"$t/b20-mask-oci-private.log" 2>&1
[[ "$(docker image inspect --format '{{.Id}} {{.Os}}/{{.Architecture}}' "$image")" == "$expected" ]]
python3 -I -B "$w/control/ci/ez-b20-mask-layer-diagnostic-r3.py" materialize
node --check "$t/b20-mask-runtime.cjs"
nodebin="$(readlink -f "$(command -v node)")";[[ -x "$nodebin" && "$nodebin" != *','* ]]
shadow="$(mktemp -d "$t/b20-mask-oci.XXXXXXXX")";name="ez-b20-mask-$GITHUB_RUN_ID-$B20_MASK_ENGINE"
cleanup(){ docker rm -f "$name" >/dev/null 2>&1 || true;[[ "$shadow" == "$t"/b20-mask-oci.* && ! -L "$shadow" ]] && rm -rf -- "$shadow";};trap cleanup EXIT
mkdir "$shadow/b18-mask-before-wire" "$shadow/b20-mask-after-wire" "$shadow/ez-faq-playwright";: >"$shadow/notice-deploy-workflow.yml"
rc=0
timeout --signal=TERM --kill-after=8 2700 docker run --rm --name "$name" --platform linux/amd64 --pull never --init --read-only --user "$(id -u):$(id -g)" --cap-drop ALL --security-opt no-new-privileges --ipc private --shm-size 1g --tmpfs /tmp:rw,nosuid,nodev,mode=1777,size=1g --network none \
 --env HOME=/tmp --env PATH=/hark:/usr/bin:/bin --env TZ=UTC --env LANG=C.UTF-8 --env GITHUB_ACTIONS=true --env CI=true --env RUNNER_TEMP=/hark-run --env HARK_UI_ONLY=1 --env PLAYWRIGHT_BROWSERS_PATH=/ms-playwright --env "B20_MASK_ENGINE=$B20_MASK_ENGINE" \
 --mount "type=bind,src=$shadow,dst=/hark-run" --mount "type=bind,src=$t/b18-mask-before-wire,dst=/hark-run/b18-mask-before-wire,readonly" --mount "type=bind,src=$t/b20-mask-after-wire,dst=/hark-run/b20-mask-after-wire,readonly" --mount "type=bind,src=$t/notice-deploy-workflow.yml,dst=/hark-run/notice-deploy-workflow.yml,readonly" --mount "type=bind,src=$d,dst=/hark-run/ez-faq-playwright,readonly" --mount "type=bind,src=$nodebin,dst=/hark/node,readonly" --mount "type=bind,src=$t/b20-mask-runtime.cjs,dst=/hark/period.cjs,readonly" \
 --entrypoint /usr/bin/timeout "$image" --signal=KILL 2670 /hark/node /hark/period.cjs >"$t/b20-mask-native-private.log" 2>&1 || rc=$?
python3 - "$t/b20-mask-native-private.log" "$rc" <<'PY'
import pathlib,re,sys
p=pathlib.Path(sys.argv[1]);rc=int(sys.argv[2]);assert p.is_file() and not p.is_symlink() and 0<=rc<=255
pat=re.compile(r'(?:EZ_B20_LAYER_DIAGNOSTIC_COMPLETE engine=(?:chromium|webkit) configs=6 original_red=[0-6] restoration_exact=[0-6] diagnostic_vote=0|EZ_B20_MASK_RED engine=(?:chromium|webkit)(?: configuration=(?:320|390)/(?:0|47)/(?:light|dark))? class=(?:assert|timeout|other) no_values=1)')
raw=p.read_text(errors='replace').splitlines()
site=re.compile(r'EZ_B20_MASK_ASSERT_SITE frames=(?:(?:helper|driver):[1-9][0-9]{0,3}:[1-9][0-9]{0,3}|unknown:0:0)(?:,(?:(?:helper|driver):[1-9][0-9]{0,3}:[1-9][0-9]{0,3}|unknown:0:0)){0,2}')
data=re.compile(r'EZ_B20_MASK_ASSERT_DATA stage=(?:force|mask|pixels|pair) values=(?:na|-?[0-9]{1,5}(?:\.[0-9]{1,3})?)(?:,(?:na|-?[0-9]{1,5}(?:\.[0-9]{1,3})?)){4,13}')
sites=[x for x in raw if site.fullmatch(x)]
datas=[x for x in raw if data.fullmatch(x)]
if rc!=0:
 cls=r'(?:none|block|other):(?:empty|none|active12|other)'
 group=rf'(?:unknown|{cls}(?:,{cls}){{4}})'
 ctl=re.compile(r'EZ_B20_LAYER_CONTROL_RED mode=(?:tintOff|blurOff|bothOff) before='+group+r' after='+group+r' no_values=1')
 closed=[x for x in raw if ctl.fullmatch(x)]
 for x in sites[:1]+datas[:1]+closed[:1]:print(x,flush=True)
rows=[x for x in raw if pat.fullmatch(x)]
print('EZ_B20_MASK_OCI rc='+str(rc)+' closed_rows='+str(len(rows)),flush=True)
for x in rows[:2]:print(x,flush=True)
PY
((rc==0)) || exit "$rc"
[[ ! -e "$t/b20-mask-layer-diagnostic-evidence" && ! -L "$t/b20-mask-layer-diagnostic-evidence" ]]
mv -T "$shadow/b20-mask-layer-diagnostic-evidence" "$t/b20-mask-layer-diagnostic-evidence"
python3 -I -B "$w/control/ci/ez-b20-mask-layer-diagnostic-r3.py" validate
