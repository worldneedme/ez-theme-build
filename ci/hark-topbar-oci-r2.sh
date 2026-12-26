#!/usr/bin/env bash
set -euo pipefail
umask 077
[[ "${GITHUB_ACTIONS:-}" == true && "${RUNNER_ENVIRONMENT:-}" == github-hosted ]]
w="$GITHUB_WORKSPACE"; t="$RUNNER_TEMP"
[[ "$w" == "$(realpath "$w")" && "$t" == "$(realpath "$t")" && -O "$t" && "$w$t" != *','* ]]
image=mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2
expected='sha256:4967572bb0de50a2eab9cbfd8dbc573933f9eea87fa1ca11eeb746322225aed5 linux/amd64'
d="$t/ez-faq-playwright"
cleanup(){
 rm -rf -- "$w/.ez-period-source" "$w/.ez-period-candidate" "$w/.ez-period-historic" "$t/shop-period-before" "$t/shop-period-after" "$d" "$t/notice-deploy-workflow.yml" "$t/period-npm-private.log" "$t/period-before-private.log" "$t/period-after-private.log" "$t/period-pw-private.log" "$t/period-oci-private.log" "$t/period-candidate-private.log" "$t/period-candidate-npm-private.log" "$t/period-source-scope-private.log" "$t/period-base-private.log"
 for x in "$w/.ez-period-source" "$w/.ez-period-candidate" "$w/.ez-period-historic" "$t/shop-period-before" "$t/shop-period-after" "$d" "$t/notice-deploy-workflow.yml"; do [[ ! -e "$x" && ! -L "$x" ]]; done
 printf 'HARK_TOPBAR_CLEANUP result=pass production=0\n'
}
case "$1" in
 cleanup) cleanup; exit 0;;
 setup)
 [[ "$(node --version)" == v22.24.0 ]]
 mkdir -m 700 -- "$d"
 timeout 300 npm install --prefix "$d" --ignore-scripts --no-save --no-audit --no-fund playwright@1.56.1 >"$t/period-pw-private.log" 2>&1 ||
  { printf 'HARK_TOPBAR_SETUP result=fail stage=package\n'; exit 1; }
 node - "$d" <<'JS'
 const A=require('node:assert/strict'),base=process.argv[2]+'/node_modules/';
 A.equal(require(base+'playwright/package.json').version,'1.56.1');
 const b=require(base+'playwright-core/browsers.json').browsers;
 A.equal(b.find(x=>x.name==='chromium').revision,'1194');
 A.equal(b.find(x=>x.name==='webkit').revision,'2215');
JS
 timeout 360 docker pull --platform linux/amd64 "$image" >"$t/period-oci-private.log" 2>&1 ||
  { printf 'HARK_TOPBAR_SETUP result=fail stage=image\n'; exit 1; }
 [[ "$(docker image inspect --format '{{.Id}} {{.Os}}/{{.Architecture}}' "$image")" == "$expected" ]]
 printf 'HARK_TOPBAR_SETUP result=pass\n'; exit 0;;
 test) ;;
 *) exit 78;;
esac
[[ "$(docker image inspect --format '{{.Id}} {{.Os}}/{{.Architecture}}' "$image")" == "$expected" ]]
node="$(readlink -f -- "$(command -v node)")";[[ -x "$node" && "$node" != *','* && "$("$node" --version)" == v22.24.0 ]]
for x in "$t/shop-period-before" "$t/shop-period-after" "$d" "$t/notice-deploy-workflow.yml" "$w/ci/hark-topbar-run-r2.cjs"; do [[ -e "$x" && ! -L "$x" ]]; done
shadow="$(mktemp -d -- "$t/hark-notice-oci.XXXXXXXX")"
name="hark-notice-$GITHUB_RUN_ID-${shadow##*.}"
mkdir -- "$shadow/shop-period-before" "$shadow/shop-period-after" "$shadow/ez-faq-playwright"
: > "$shadow/notice-deploy-workflow.yml"
finish(){ docker rm -f "$name" >/dev/null 2>&1 || true; [[ "$shadow" == "$t"/hark-notice-oci.* && ! -L "$shadow" ]] && rm -rf -- "$shadow"; }
trap finish EXIT
rc=0
timeout --signal=TERM --kill-after=8s 1050 docker run --rm --name "$name" --platform linux/amd64 --pull never --init --read-only --user "$(id -u):$(id -g)" --cap-drop ALL --security-opt no-new-privileges --ipc private --shm-size 1g --tmpfs /tmp:rw,nosuid,nodev,mode=1777,size=1g --network none \
 --env HOME=/tmp --env PATH=/hark:/usr/bin:/bin --env TZ=UTC --env LANG=C.UTF-8 --env GITHUB_ACTIONS=true --env CI=true --env RUNNER_TEMP=/hark-run --env HARK_UI_ONLY=1 --env PLAYWRIGHT_BROWSERS_PATH=/ms-playwright \
 --mount "type=bind,src=$shadow,dst=/hark-run" \
 --mount "type=bind,src=$t/shop-period-before,dst=/hark-run/shop-period-before,readonly" \
 --mount "type=bind,src=$t/shop-period-after,dst=/hark-run/shop-period-after,readonly" \
 --mount "type=bind,src=$t/notice-deploy-workflow.yml,dst=/hark-run/notice-deploy-workflow.yml,readonly" \
 --mount "type=bind,src=$d,dst=/hark-run/ez-faq-playwright,readonly" \
 --mount "type=bind,src=$node,dst=/hark/node,readonly" \
 --mount "type=bind,src=$w/ci/hark-topbar-run-r2.cjs,dst=/hark/period.cjs,readonly" \
 --mount "type=bind,src=$w/ci/hark-topbar-stripe-r2.cjs,dst=/hark/seam-stripe.cjs,readonly" \
 --entrypoint /usr/bin/timeout "$image" --signal=KILL 1020 /hark/node /hark/period.cjs || rc=$?
((rc==0)) || exit "$rc"
out="$shadow/hark-seam-evidence"
python3 - "$out" <<'PY'
import json,pathlib,sys,struct,math
p=pathlib.Path(sys.argv[1]);assert p.is_dir() and not p.is_symlink()
r=json.loads((p/'receipt.json').read_text())
assert set(r)=={'source','candidate','rows','screenshots','synthetic','sourceDiffPaths','oldStripeCases','forcedIOSRows','normalRows','toastDetachedCases','deployed','production'}
assert r['source']=='7b7318f5debc84ae59ad3f319092f1d4b35aea87' and r['candidate']=='30b41888af7080c6dff8793ecd0c6e49819456c1' and r['screenshots']==160 and r['synthetic'] is True and r['sourceDiffPaths']==6 and r['oldStripeCases']==8 and r['toastDetachedCases']==80 and r['deployed'] is False and r['production'] is False
defs=((1440,900,None),(390,1000,None),(390,1000,0),(390,1000,47),(430,932,59))
cases={(e,w,h,i,t,s) for e in ('chromium','webkit') for w,h,i in defs for t in ('light','dark') for s in ('top','scrolled')}
assert len(r['rows'])==40 and {(x['engine'],x['w'],x['h'],x['inset'],x['theme'],x['phase']) for x in r['rows']}==cases
assert r['forcedIOSRows']==24 and r['normalRows']==16 and sum(x['inset'] is not None for x in r['rows'])==24
sizes={}
for row in r['rows']:
 e,w,h,i,t,s=[row[k] for k in ('engine','w','h','inset','theme','phase')]
 assert 180<=row['cropHeight']<=h and row['syntheticData'] is True and row['toastDetachedBefore']==row['toastDetachedAfter']==1
 a,b=row['before'],row['after']
 assert b['stats']['edgeMax']<=max(2,a['stats']['edgeMax']) and b['stats']['scanMax']<=max(2,a['stats']['scanMax'])
 for z in (a,b):
  assert 20<=z['stats']['valid']<=h and 3<=z['stats']['edgeRows']<=7
  assert 0<=z['stats']['edgeMax']<=255 and 0<=z['stats']['scanMax']<=255
  assert all(0<=x['n']<=12 and (x['rgb'] is None or len(x['rgb'])==3 and all(0<=v<=255 for v in x['rgb'])) for x in z['pixels'])
  assert z['geometry']['scrolled']==(s=='scrolled') and z['geometry']['inset']==i
 if i is None:
  assert row['forcedBefore'] is None and row['forcedAfter'] is None
 else:
  fa,fb=row['forcedBefore'],row['forcedAfter']
  target=[63,111,166] if t=='light' else [15,28,46]
  for q,z in [(fa,a),(fb,b)]:
   assert q['target']==target and q['mode']=='forced-parsed-ios-synthetic-safe-area'
   assert q['plateauRows']==i+2 and q['bandRows']>=z['geometry']['edge']-5 and q['envCount']>=4 and q['iosCount']>=8 and q['layoutCount']>=3
   assert all(0<=q[key]<=255 for key in ('topDiff','insetDiff','safeMax','boundaryMax','bandMax'))
   assert all(len(q[key])==3 and all(0<=x<=255 for x in q[key]) for key in ('topRGB','insetRGB','plateauEndRGB'))
  assert fb['cascade']['plateauMatches'] is True and fb['cascade']['stopCount']>=8 and fb['cascade']['target']==target
  assert fb['cascade']['first']['rgb']==target and fb['cascade']['first']['alpha']==1 and fb['cascade']['first']['px']==0
  assert fb['cascade']['second']['rgb']==target and fb['cascade']['second']['alpha']==1 and abs(fb['cascade']['second']['px']-(i+4))<=.01
  assert row['topPaintChanged'] and fb['safeMax']<=2 and fb['boundaryMax']<=2 and fb['bandMax']<=2 and b['stats']['edgeMax']<=2
 prefix=f"{e}-{w}x{h}-{'normal' if i is None else 'ios'+str(i)}-{t}-{s}"
 strip=0 if i is None else 24
 sizes[prefix+'-before.png']=sizes[prefix+'-after.png']=(w,h)
 sizes[prefix+'-comparison.png']=(2*w+24,h+80+strip)
 sizes[prefix+'-closeup.png']=(2*w+24,row['cropHeight']+80+strip)
assert {x.name for x in p.iterdir()}==set(sizes)|{'receipt.json'}
for f in p.iterdir():
 assert f.is_file() and not f.is_symlink() and 0<f.stat().st_size<=8388608
 if f.suffix=='.png':
  b=f.open('rb').read(24);assert b[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',b[16:24])==sizes[f.name]
print('HARK_TOPBAR_ARTIFACT allowlisted_png=160 receipt=1 rows=40 oldStripeCases=8 forced_ios=24 production=0')
PY
[[ ! -e "$t/hark-seam-evidence" && ! -L "$t/hark-seam-evidence" ]]
mv -T -- "$out" "$t/hark-seam-evidence"
