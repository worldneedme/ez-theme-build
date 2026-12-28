#!/usr/bin/env bash
set -euo pipefail
umask 077
t="$RUNNER_TEMP";w="$GITHUB_WORKSPACE"
run_stage=901
onerr(){ local rc=$?; if [[ ! -e "$t/ez-tilt-fail-summary" && ! -L "$t/ez-tilt-fail-summary" ]];then printf 'EZ_TILT_RED phase=setup id=%s metrics={}\n' "$run_stage" >"$t/ez-tilt-fail-summary";fi;return "$rc"; }
trap onerr ERR
[[ "$ENGINE" == chromium || "$ENGINE" == webkit ]]
[[ "$EZ_TILT_SIDE" == baseline || "$EZ_TILT_SIDE" == candidate ]]
[[ "$(node --version)" == v22.24.0 ]]
nodebin="$(readlink -f "$(command -v node)")"
image='mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2'
shadow="$(mktemp -d "$t/ez-tilt-oci.XXXXXXXX")";name="ez-tilt-$GITHUB_RUN_ID-${shadow##*.}"
cleanup(){ docker rm -f "$name" >/dev/null 2>&1 || true;[[ "$shadow" == "$t"/ez-tilt-oci.* && ! -L "$shadow" ]] && rm -rf -- "$shadow"; }
trap cleanup EXIT
in="$shadow/in";out="$shadow/out";deps="$shadow/deps";mkdir -m 700 "$in" "$out" "$deps" "$out/ez-faq-playwright" "$out/ez-faq-playwright/node_modules" "$out/hark-real-notice-screenshots"
run_stage=902;timeout 300 npm install --prefix "$deps" --ignore-scripts --no-save --no-audit --no-fund playwright@1.56.1
run_stage=903;node - "$deps" <<'JS'
const A=require('node:assert/strict'),base=process.argv[2]+'/node_modules/';
A.equal(require(base+'playwright/package.json').version,'1.56.1');
const b=require(base+'playwright-core/browsers.json').browsers;
A.equal(b.find(x=>x.name==='chromium').revision,'1194');
A.equal(b.find(x=>x.name==='webkit').revision,'2215');
JS
run_stage=904;timeout 360 docker pull --platform linux/amd64 "$image"
run_stage=905;[[ "$(docker image inspect --format '{{.Id}} {{.Os}}/{{.Architecture}}' "$image")" == 'sha256:4967572bb0de50a2eab9cbfd8dbc573933f9eea87fa1ca11eeb746322225aed5 linux/amd64' ]]
run_stage=906;install -m 0400 -T "$w/v2-control/ci/ez-demo-live-tilt-merged-r3.cjs" "$in/tilt.cjs"
node --check "$in/tilt.cjs"
run_stage=907;historical="$w/v2-historic/harness/notice-fixture.readonly"
printf '%s  %s\n' 1e4c201ec5474b170997691b738aa315102b96b2a902c918ae35c93b38248bd3 "$historical" | sha256sum --strict --status -c
install -m 0400 -T "$historical" "$in/notice-deploy-workflow.yml"
: >"$out/notice-deploy-workflow.yml"
if [[ "$TILT_MODE" == preflight ]]; then
 fixed1="$TILT_BASELINE_INDEX_SHA1";fixed256="$TILT_BASELINE_INDEX_SHA256"
else
 [[ "$TILT_MODE" == postflight && "$EZ_TILT_SIDE" == candidate ]]
 fixed1="$TILT_CANDIDATE_INDEX_SHA1";fixed256="$TILT_CANDIDATE_INDEX_SHA256"
fi
check_fixed(){
 curl --fail --silent --show-error --proto '=https' --max-time 40 --output "$shadow/fixed-index.html" https://ez1105-hark-demo.vercel.app/
 printf '%s  %s\n' "$fixed256" "$shadow/fixed-index.html"|sha256sum --strict --status -c
 printf '%s  %s\n' "$fixed1" "$shadow/fixed-index.html"|sha1sum --strict --status -c
}
run_stage=908;check_fixed
if [[ "$TILT_MODE" == preflight && "$EZ_TILT_SIDE" == candidate ]];then
 [[ -d "$t/ez-tilt-wire" && ! -L "$t/ez-tilt-wire" ]]
 transport=(--network none --env NOTICE_ONLINE=0 --env EZ_TILT_LOCAL_DIST=/tilt-dist --env "EZ_TILT_INDEX_SHA256=$TILT_CANDIDATE_INDEX_SHA256" --mount "type=bind,src=$t/ez-tilt-wire,dst=/tilt-dist,readonly")
else
 transport=(--network bridge --env NOTICE_ONLINE=1 --env NOTICE_BASE_URL=https://ez1105-hark-demo.vercel.app --env "EZ_TILT_INDEX_SHA256=$fixed256")
fi
# No source or credential environment is forwarded to the browser.
run_stage=909;rc=0
timeout --signal=TERM --kill-after=8 1200 docker run --rm --name "$name" --platform linux/amd64 --pull never --init --read-only --user "$(id -u):$(id -g)" --cap-drop ALL --security-opt no-new-privileges --ipc private --shm-size 1g --tmpfs /tmp:rw,nosuid,nodev,mode=1777,size=1g --workdir /hark-in \
 --env HOME=/tmp --env PATH=/hark:/usr/bin:/bin --env TZ=UTC --env LANG=C.UTF-8 --env GITHUB_ACTIONS=true --env CI=true --env RUNNER_ENVIRONMENT=github-hosted --env GITHUB_WORKSPACE=/hark-in --env RUNNER_TEMP=/hark-out --env PLAYWRIGHT_BROWSERS_PATH=/ms-playwright \
 --env IMAGE_OUTPUT=/hark-out/hark-real-notice-screenshots --env "ENGINE=$ENGINE" --env "EZ_TILT_SIDE=$EZ_TILT_SIDE" \
 --mount "type=bind,src=$in,dst=/hark-in,readonly" --mount "type=bind,src=$out,dst=/hark-out" --mount "type=bind,src=$nodebin,dst=/hark/node,readonly" --mount "type=bind,src=$deps/node_modules,dst=/hark-out/ez-faq-playwright/node_modules,readonly" \
 --mount "type=bind,src=$in/notice-deploy-workflow.yml,dst=/hark-out/notice-deploy-workflow.yml,readonly" "${transport[@]}" \
 --entrypoint /usr/bin/timeout "$image" --signal=KILL 1170 /hark/node /hark-in/tilt.cjs || rc=$?
if (( rc != 0 ));then
 python3 - "$out/tilt-failure.json" "$t/ez-tilt-fail-summary" <<'PY'
import pathlib,sys,json,os,math
a,b=map(pathlib.Path,sys.argv[1:]);rows=[]
phases={'idle':range(101,113),'native-hold':range(201,212),'hold-optics':list(range(212,216))+[228,231],'native-follow':list(range(216,224))+[229],'drag-reset':list(range(224,228))+[230],'tap-rebound':range(301,307),'trusted-tap-optics':list(range(307,313))+[319,320],'rebound-visibility':range(313,316),'detail-scroll-close':range(316,319),'reduced':range(401,412)}
metric_keys={'0_title','0_date','1_title','1_date','miss','points','border','clip','contrast','pressed','scale','m42','depth','active','glow','plannedX','plannedY','plannedBounds','plannedErrX','plannedErrY','rx','ry','trusted','touch','mouse','actualX','actualY','actualBounds','actualErrX','actualErrY','delta','down','up','frames','firstMiss','card','m41','awaySet','awayPx','originX','originY','boxW','boxH','centerDx','centerDy','eventCode','connected','displayed','captureCount','clickCount','pointerCount','sameEventCard','captureVisible','captureCentered','bubbleLifecycle'}
def safe(x,level=0):
 assert level<=3
 if x is None or type(x) is bool:return
 if type(x) in (int,float):
  assert math.isfinite(x) and abs(x)<=4096
 elif type(x) is list:
  assert len(x)<=4
  for v in x:safe(v,level+1)
 elif type(x) is dict:
  assert len(x)<=18 and set(x)<=metric_keys
  for v in x.values():safe(v,level+1)
 else:raise AssertionError()
if a.is_file() and not a.is_symlink() and a.stat().st_size<=32768:
 x=json.loads(a.read_text());assert x['engine']==os.environ['ENGINE'] and x['side']==os.environ['EZ_TILT_SIDE']
 assert len(x['failures'])<=10
 for f in x['failures']:
  assert set(f)=={'width','height','theme','phase','id','metrics'} and (f['width'],f['height']) in {(320,700),(390,844),(430,932),(820,1180),(1440,900)}
  assert f['theme'] in ('dark','light') and f['phase'] in phases and type(f['id']) is int and f['id'] in phases[f['phase']]
  assert type(f['metrics']) is dict;safe(f['metrics'])
  rows.append('EZ_TILT_RED width=%d height=%d theme=%s phase=%s id=%d metrics=%s'%(f['width'],f['height'],f['theme'],f['phase'],f['id'],json.dumps(f['metrics'],sort_keys=True,separators=(',',':'))))
with b.open('x') as f:f.write('\n'.join(rows or ['EZ_TILT_RED phase=setup-or-reduced id=990 metrics={}'])+'\n')
PY
 exit "$rc"
fi
run_stage=910;check_fixed
src="$out/hark-real-notice-screenshots";dst="$t/hark-real-notice-screenshots"
run_stage=911;python3 "$w/v2-control/ci/ez-demo-live-tilt-merged-r3-receipt.py" "$src"
run_stage=912;[[ ! -e "$dst" && ! -L "$dst" ]];mkdir -m 700 "$dst"
cp -- "$src/"*.png "$src/receipt.json" "$dst/";chmod 600 "$dst/"*
