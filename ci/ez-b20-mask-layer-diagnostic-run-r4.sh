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
python3 -I -B "$w/control/ci/ez-b20-mask-layer-diagnostic-r4.py" materialize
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
pat=re.compile(r'(?:EZ_B20_LAYER_DIAGNOSTIC_COMPLETE engine=(?:chromium|webkit) configs=1 original_red=[0-1] restoration_exact=[0-1] diagnostic_vote=0|EZ_B20_MASK_RED engine=(?:chromium|webkit)(?: configuration=(?:320|390)/(?:0|47)/(?:light|dark))? class=(?:assert|timeout|other) no_values=1)')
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
import json
# Closed post-original diagnostic receipts. Never emit raw stack, CSS, URL or PNG.
def integer(v,lo,hi):return type(v)is int and lo<=v<=hi
def rgb(v):return type(v)is list and len(v)==3 and all(integer(x,0,255) for x in v)
def median(v):return sorted(v)[(len(v)-1)//2]
def pixelrow(r):
 assert type(r)is dict and set(r)=={'y','n','rgb','jump','pairs'} and integer(r['y'],1,47) and integer(r['n'],2,12) and rgb(r['rgb']) and integer(r['jump'],0,255)
 lanes=[3,5,9,13,17,21,317,315,311,307,303,299];xs=[]
 assert type(r['pairs'])is list and len(r['pairs'])==r['n']
 for a in r['pairs']:
  assert type(a)is dict and set(a)=={'x','before','after','delta'} and a['x'] in lanes and a['x'] not in xs and rgb(a['before']) and rgb(a['after']) and integer(a['delta'],0,255)
  xs.append(a['x']);assert a['delta']==max(abs(v-u) for u,v in zip(a['before'],a['after']))
 assert xs==[x for x in lanes if x in xs] and r['jump']==median([a['delta'] for a in r['pairs']]) and r['rgb']==[median([a['after'][i] for a in r['pairs']]) for i in range(3)]
 return xs
def snap(q):
 assert type(q)is dict and set(q)=={'same','value','priority','standard','prefixed','transition','animations','running'} and type(q['same'])is bool
 assert all(q[k] in ('empty','none','active12','other') for k in ('value','standard','prefixed')) and q['priority'] in ('empty','important','other') and q['transition'] in ('empty','none','all','backdrop','other')
 assert integer(q['animations'],0,33) and integer(q['running'],0,q['animations'])
def receipt(tag,q):
 if tag=='EZ_B20_LAYER_CSSOM':
  assert set(q)=={'mode','before','immediate','normal'} and q['mode'] in ('blurOff','bothOff')
  for k in ('before','immediate','normal'):snap(q[k])
 elif tag=='EZ_B20_LAYER_CSSOM_RESTORE':
  assert set(q)=={'mode','exact','restored'} and q['mode'] in ('blurOff','bothOff') and type(q['exact'])is bool;snap(q['restored'])
 else:
  assert set(q)=={'originalPixelPass','original','restorationExact','rows'} and type(q['originalPixelPass'])is bool and q['restorationExact'] is True
  a=q['original'];assert set(a)=={'safeN','safeMax','boundaryN','boundaryMax','bandN','bandMax','tailN','tailMax','maxRows'}
  assert all(integer(a[k],0,48) for k in ('safeN','boundaryN','bandN','tailN')) and all(a[k] is None or integer(a[k],0,255) for k in ('safeMax','boundaryMax','bandMax','tailMax'))
  assert q['originalPixelPass']==(a['safeN']==2 and a['boundaryN']>=3 and a['bandN']>=39 and a['tailN']>=3 and all(integer(a[k],0,2) for k in ('safeMax','boundaryMax','bandMax','tailMax')))
  assert integer(a['bandMax'],0,255) and type(q['rows'])is list and 1<=len(q['rows'])<=47 and [v['original'] for v in q['rows']]==a['maxRows']
  last=0
  for row in q['rows']:
   assert set(row)=={'y','original','tintOff'} and integer(row['y'],last+1,47);last=row['y']
   assert row['original']['y']==row['tintOff']['y']==row['y'] and row['original']['jump']==a['bandMax'];assert pixelrow(row['original'])==pixelrow(row['tintOff'])
seen={}
for line in raw:
 tag,_,body=line.partition(' ')
 if tag not in ('EZ_B20_LAYER_CSSOM','EZ_B20_LAYER_CSSOM_RESTORE','EZ_B20_LAYER_TINT_ALIGNED'):continue
 if len(body)>131072:continue
 try:
  q=json.loads(body);receipt(tag,q)
  key=(tag,q.get('mode','tintOff'))
  if key in seen:continue
  seen[key]=1
  print(tag+' '+json.dumps(q,separators=(',',':')),flush=True)
 except (AssertionError,ValueError,TypeError,KeyError,IndexError):print('EZ_B20_LAYER_RECEIPT_REJECTED closed_schema=0',flush=True)
rows=[x for x in raw if pat.fullmatch(x)]
print('EZ_B20_MASK_OCI rc='+str(rc)+' closed_rows='+str(len(rows)),flush=True)
for x in rows[:2]:print(x,flush=True)
PY
((rc==0)) || exit "$rc"
[[ ! -e "$t/b20-mask-layer-diagnostic-evidence" && ! -L "$t/b20-mask-layer-diagnostic-evidence" ]]
mv -T "$shadow/b20-mask-layer-diagnostic-evidence" "$t/b20-mask-layer-diagnostic-evidence"
python3 -I -B "$w/control/ci/ez-b20-mask-layer-diagnostic-r4.py" validate
