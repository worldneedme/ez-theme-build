#!/usr/bin/env bash
set -euo pipefail
umask 077
role="$1";dist="$2";out="$3";t="$RUNNER_TEMP";w="$GITHUB_WORKSPACE"
[[ "$role" =~ ^[BC]$ && "$HARK_PARITY_ENGINE" =~ ^(chromium|webkit)$ && "$RUNNER_ENVIRONMENT" == github-hosted && "$GITHUB_ACTIONS" == true ]]
[[ "$dist" == "$t"/shop-period-* && "$out" == "$t"/ez-geometry-private/visual/* && -d "$dist" && -d "$out" && ! -L "$dist" && ! -L "$out" ]]
image='mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2'
[[ "$(docker image inspect --format '{{.Id}} {{.Os}}/{{.Architecture}}' "$image")" == 'sha256:4967572bb0de50a2eab9cbfd8dbc573933f9eea87fa1ca11eeb746322225aed5 linux/amd64' ]]
nodebin="$(readlink -f "$(command -v node)")";[[ "$("$nodebin" --version)" == v22.24.0 ]]
pkg="$t/ez-faq-playwright";fixture="$t/notice-deploy-workflow.yml"
[[ -d "$pkg" && -f "$fixture" && ! -L "$pkg" && ! -L "$fixture" ]]
printf '%s  %s\n' '28039560bd336f03181d22d8a667edbdbe6ab4af329462efc47822d6cf75a614' "$w/ci/hark-geometry-prefix.cjs" | sha256sum --strict --status -c
work=$(mktemp -d "$t/hark-fill-visual.XXXXXXXX")
name=hark-fill-visual-$GITHUB_RUN_ID-$HARK_PARITY_ENGINE-$role
cleanup(){ docker rm -f "$name" >/dev/null 2>&1 || true; [[ "$work" == "$t"/hark-fill-visual.* && ! -L "$work" ]] && rm -rf -- "$work"; }
trap cleanup EXIT
mkdir "$work/io" "$work/io/dist" "$work/io/ez-faq-playwright"; : >"$work/io/runner.cjs"; : >"$work/io/notice-deploy-workflow.yml"
python3 - "$w/ci/hark-geometry-prefix.cjs" "$(dirname "$0")/ez-fill-visual-tail.cjs" "$work/runner.cjs" <<'PY'
from pathlib import Path
import sys
p,tail,out=map(Path,sys.argv[1:]);s=p.read_text()
a="  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, locale:'zh-CN', timezoneId:'Asia/Shanghai', ...browserOptions });"
assert s.count(a)==1
s=s.replace(a,a+'''
  await ctx.addInitScript(()=>{
   if(window.top!==window)return;
   const e={animations:[],clicks:0,lost:0};Object.defineProperty(window,'__ezFillVisualEvents',{value:e});
   for(const kind of ['animationstart','animationend','animationcancel'])document.addEventListener(kind,x=>{
    const t=x.target;if(!(t instanceof Element)||!t.classList.contains('welcome-card')||x.animationName!=='cardFadeUp')return;
    if(e.animations.length>=16){e.lost++;return}
    e.animations.push({event:x.type,elapsed:x.elapsedTime,trusted:x.isTrusted});
   },{capture:true,passive:true});
   document.addEventListener('click',x=>{if(x.isTrusted&&x.target instanceof Element&&x.target.closest('.welcome-card .checkin-btn'))e.clicks++},{capture:true,passive:true});
  });''',1)
out.write_text(s+'\n'+tail.read_text())
PY
node --check "$work/runner.cjs"
timeout --signal=TERM --kill-after=5s 550 docker run --rm --name "$name" --platform linux/amd64 --pull never --init --read-only --user "$(id -u):$(id -g)" --cap-drop ALL --security-opt no-new-privileges --ipc private --shm-size 1g --tmpfs /tmp:rw,nosuid,nodev,mode=1777,size=1g --network none --workdir /hark-run \
 --env HOME=/tmp --env PATH=/hark:/usr/bin:/bin --env TZ=UTC --env LANG=C.UTF-8 --env CI=true --env GITHUB_ACTIONS=true --env RUNNER_TEMP=/hark-run --env NOTICE_ONLINE=0 --env PLAYWRIGHT_BROWSERS_PATH=/ms-playwright \
 --env "HARK_PARITY_ENGINE=$HARK_PARITY_ENGINE" --env "EZ_FILL_ROLE=$role" \
 --mount "type=bind,src=$work/io,dst=/hark-run,readonly" --mount "type=bind,src=$dist,dst=/hark-run/dist,readonly" --mount "type=bind,src=$pkg,dst=/hark-run/ez-faq-playwright,readonly" \
 --mount "type=bind,src=$work/runner.cjs,dst=/hark-run/runner.cjs,readonly" --mount "type=bind,src=$fixture,dst=/hark-run/notice-deploy-workflow.yml,readonly" --mount "type=bind,src=$nodebin,dst=/hark/node,readonly" \
 --mount "type=bind,src=$out,dst=/hark-output" --entrypoint /usr/bin/timeout "$image" --signal=KILL 540 /hark/node /hark-run/runner.cjs
