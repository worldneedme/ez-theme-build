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
 rm -rf -- "$w/.ez-demo-candidate" "$w/.ez-period-source" "$w/.ez-period-historic" "$t/shop-period-before" "$t/shop-period-after" "$d" "$t/notice-deploy-workflow.yml" "$t/period-npm-private.log" "$t/period-before-private.log" "$t/period-after-private.log" "$t/period-pw-private.log" "$t/period-oci-private.log" "$t/period-candidate-npm-private.log" "$t/notice-demo-source-private.log"
 for x in "$w/.ez-demo-candidate" "$w/.ez-period-source" "$w/.ez-period-historic" "$t/shop-period-before" "$t/shop-period-after" "$d" "$t/notice-deploy-workflow.yml"; do [[ ! -e "$x" && ! -L "$x" ]]; done
 printf 'HARK_PERIOD_CLEANUP result=pass production=0\n'
}
case "$1" in
 cleanup) cleanup; exit 0;;
 setup)
 [[ "$(node --version)" == v22.24.0 ]]
 mkdir -m 700 -- "$d"
 timeout 300 npm install --prefix "$d" --ignore-scripts --no-save --no-audit --no-fund playwright@1.56.1 >"$t/period-pw-private.log" 2>&1 ||
  { printf 'HARK_PERIOD_SETUP result=fail stage=package\n'; exit 1; }
 node - "$d" <<'JS'
 const A=require('node:assert/strict'),base=process.argv[2]+'/node_modules/';
 A.equal(require(base+'playwright/package.json').version,'1.56.1');
 const b=require(base+'playwright-core/browsers.json').browsers;
 A.equal(b.find(x=>x.name==='chromium').revision,'1194');
 A.equal(b.find(x=>x.name==='webkit').revision,'2215');
JS
 timeout 360 docker pull --platform linux/amd64 "$image" >"$t/period-oci-private.log" 2>&1 ||
  { printf 'HARK_PERIOD_SETUP result=fail stage=image\n'; exit 1; }
 [[ "$(docker image inspect --format '{{.Id}} {{.Os}}/{{.Architecture}}' "$image")" == "$expected" ]]
 printf 'HARK_PERIOD_SETUP result=pass\n'; exit 0;;
 test) ;;
 *) exit 78;;
esac
[[ "$(docker image inspect --format '{{.Id}} {{.Os}}/{{.Architecture}}' "$image")" == "$expected" ]]
node="$(readlink -f -- "$(command -v node)")";[[ -x "$node" && "$node" != *','* && "$("$node" --version)" == v22.24.0 ]]
for x in "$t/shop-period-before" "$t/shop-period-after" "$d" "$t/notice-deploy-workflow.yml" "$w/ci/hark-demo-shop-grid-run-snow-b-r2.cjs"; do [[ -e "$x" && ! -L "$x" ]]; done
shadow="$(mktemp -d -- "$t/hark-period-oci.XXXXXXXX")"
name="hark-period-$GITHUB_RUN_ID-${shadow##*.}"
mkdir -- "$shadow/shop-period-before" "$shadow/shop-period-after" "$shadow/ez-faq-playwright"
: > "$shadow/notice-deploy-workflow.yml"
finish(){ docker rm -f "$name" >/dev/null 2>&1 || true; [[ "$shadow" == "$t"/hark-period-oci.* && ! -L "$shadow" ]] && rm -rf -- "$shadow"; }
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
 --mount "type=bind,src=$w/ci/hark-demo-shop-grid-run-snow-b-r2.cjs,dst=/hark/period.cjs,readonly" \
 --entrypoint /usr/bin/timeout "$image" --signal=KILL 1020 /hark/node /hark/period.cjs || rc=$?
((rc==0)) || exit "$rc"
out="$shadow/hark-shop-period-evidence"
python3 - "$out" <<'PY'
import json,pathlib,sys,re
p=pathlib.Path(sys.argv[1]);assert p.is_dir() and not p.is_symlink()
names={f'{e}-{w}x{h}-{t}-{s}.png' for e in ('chromium','webkit') for w,h in ((1440,900),(390,1000)) for t in ('light','dark') for s in ('before','after','comparison')}
assert {x.name for x in p.iterdir()}==names|{'receipt.json'}
for f in p.iterdir():
 assert f.is_file() and not f.is_symlink() and f.stat().st_size<=8388608
 if f.suffix=='.png': assert f.open('rb').read(8)==b'\x89PNG\r\n\x1a\n'
r=json.loads((p/'receipt.json').read_text());assert set(r)=={'source','rows','screenshots','synthetic','sourceDiffPaths','layoutGrid','deployed','production'}
assert r['source']=='e576d9ebaa8473ed5166ff199e1a25415aa2b616' and r['screenshots']==24 and r['synthetic'] is True and r['sourceDiffPaths']==4 and r['layoutGrid']=='3+3' and r['deployed'] is False and r['production'] is False
assert len(r['rows'])==20
assert {(x['engine'],x['w'],x['h'],x['theme']) for x in r['rows']}=={(e,w,h,t) for e in ('chromium','webkit') for w,h in ((1440,900),(390,1000),(320,1000),(768,1024),(769,1024)) for t in ('light','dark')}
for row in r['rows']:
 assert row['checksBefore']==[6,5] and row['checksAfter']==[1,1] and row['disabled']==[0,1]
 assert row['keyboard']==2 and row['pointer']==1 and row['priceChanged'] and row['otherPlanUnchanged'] and row['documentOverflow'] is False
 assert len(row['layoutBefore'])==len(row['layoutAfter'])==2
 for a,b in zip(row['layoutBefore'],row['layoutAfter']):
  assert b['rows']==[3,3] and b['maxWidth']-b['minWidth']<=1.01
  if row['w']==1440: assert a['rows']==[4,2]
  if row['w'] in (320,390): assert a['rows']==[3,3]
  assert a['overflow'] is False and b['overflow'] is False and a['focusFit'] and b['focusFit']
  assert a['minWidth']>=63.85 and b['minWidth']>=63.85 and a['minHeight']>=43.85 and b['minHeight']>=43.85
  assert abs(a['card'][0]-b['card'][0])<=1.01 and b['card'][1]<=a['card'][1]+1.01
  assert abs(a['grid'][0]-b['grid'][0])<=1.01 and b['grid'][1]<=a['grid'][1]+1.01 and a['gap']==b['gap']
 assert all(x>=v for x,v in zip(row['minBefore'],(63.85,43.85))) and all(x>=v for x,v in zip(row['minAfter'],(63.85,43.85)))
print('HARK_PERIOD_ARTIFACT allowlisted_png=24 receipt=1 rows=20 layout_grid=1 production=0')
PY
[[ ! -e "$t/hark-shop-period-evidence" && ! -L "$t/hark-shop-period-evidence" ]]
mv -T -- "$out" "$t/hark-shop-period-evidence"
