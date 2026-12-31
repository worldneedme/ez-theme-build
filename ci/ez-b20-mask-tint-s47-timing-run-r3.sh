#!/usr/bin/env bash
set -euo pipefail
umask 077
w="$GITHUB_WORKSPACE";t="$RUNNER_TEMP"
[[ "$GITHUB_ACTIONS" == true && "$RUNNER_ENVIRONMENT" == github-hosted && "$GITHUB_RUN_ATTEMPT" == 1 && "$B20_MASK_ENGINE" == chromium && "$B20_MASK_THEME" =~ ^(light|dark)$ ]]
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
python3 -I -B "$w/control/ci/ez-b20-mask-tint-s47-timing-r3.py" materialize
node --check "$t/b20-mask-runtime.cjs"
nodebin="$(readlink -f "$(command -v node)")";[[ -x "$nodebin" && "$nodebin" != *','* ]]
shadow="$(mktemp -d "$t/b20-mask-oci.XXXXXXXX")";name="ez-b20-mask-$GITHUB_RUN_ID-$B20_MASK_ENGINE-$B20_MASK_THEME"
cleanup(){ docker rm -f "$name" >/dev/null 2>&1 || true;[[ "$shadow" == "$t"/b20-mask-oci.* && ! -L "$shadow" ]] && rm -rf -- "$shadow";};trap cleanup EXIT
mkdir "$shadow/b18-mask-before-wire" "$shadow/b20-mask-after-wire" "$shadow/ez-faq-playwright";: >"$shadow/notice-deploy-workflow.yml"
rc=0
timeout --signal=TERM --kill-after=8 2700 docker run --rm --name "$name" --platform linux/amd64 --pull never --init --read-only --user "$(id -u):$(id -g)" --cap-drop ALL --security-opt no-new-privileges --ipc private --shm-size 1g --tmpfs /tmp:rw,nosuid,nodev,mode=1777,size=1g --network none \
 --env HOME=/tmp --env PATH=/hark:/usr/bin:/bin --env TZ=UTC --env LANG=C.UTF-8 --env GITHUB_ACTIONS=true --env CI=true --env RUNNER_TEMP=/hark-run --env HARK_UI_ONLY=1 --env PLAYWRIGHT_BROWSERS_PATH=/ms-playwright --env "B20_MASK_ENGINE=$B20_MASK_ENGINE" --env "B20_MASK_THEME=$B20_MASK_THEME" \
 --mount "type=bind,src=$shadow,dst=/hark-run" --mount "type=bind,src=$t/b18-mask-before-wire,dst=/hark-run/b18-mask-before-wire,readonly" --mount "type=bind,src=$t/b20-mask-after-wire,dst=/hark-run/b20-mask-after-wire,readonly" --mount "type=bind,src=$t/notice-deploy-workflow.yml,dst=/hark-run/notice-deploy-workflow.yml,readonly" --mount "type=bind,src=$d,dst=/hark-run/ez-faq-playwright,readonly" --mount "type=bind,src=$nodebin,dst=/hark/node,readonly" --mount "type=bind,src=$t/b20-mask-runtime.cjs,dst=/hark/period.cjs,readonly" \
 --entrypoint /usr/bin/timeout "$image" --signal=KILL 2670 /hark/node /hark/period.cjs >"$t/b20-mask-native-private.log" 2>&1 || rc=$?
python3 - "$t/b20-mask-native-private.log" "$rc" "$B20_MASK_ENGINE" "$B20_MASK_THEME" <<'PY'
import pathlib,re,sys,json
p=pathlib.Path(sys.argv[1]);rc=int(sys.argv[2]);engine=sys.argv[3];theme=sys.argv[4];assert p.is_file() and not p.is_symlink() and p.stat().st_size<=16*1024*1024 and 0<=rc<=255 and engine=='chromium' and theme in ('light','dark')
def unique(pairs):
 d={}
 for k,v in pairs:assert k not in d;d[k]=v
 return d
def integer(v,lo,hi):return type(v)is int and lo<=v<=hi
def rgb(v):return type(v)is list and len(v)==3 and all(integer(x,0,255) for x in v)
def median(v):return sorted(v)[(len(v)-1)//2]
def config(c):
 assert type(c)is dict and set(c)=={'w','h','S','theme'} and (c['w'],c['h'],c['S'])==(390,1000,47) and c['theme']==theme
 return c['w'],c['S'],c['theme']
def pixelrow(r,w,edge):
 assert type(r)is dict and set(r)=={'y','n','rgb','jump','pairs'} and integer(r['y'],1,edge+3) and integer(r['n'],2,12) and rgb(r['rgb']) and integer(r['jump'],0,255)
 lanes=[3,5,9,13,17,21,w-3,w-5,w-9,w-13,w-17,w-21];xs=[]
 assert type(r['pairs'])is list and len(r['pairs'])==r['n']
 for a in r['pairs']:
  assert type(a)is dict and set(a)=={'x','before','after','delta'} and type(a['x'])is int and a['x'] in lanes and a['x'] not in xs and rgb(a['before']) and rgb(a['after']) and integer(a['delta'],0,255)
  xs.append(a['x']);assert a['delta']==max(abs(v-u) for u,v in zip(a['before'],a['after']))
 assert xs==[x for x in lanes if x in xs] and r['jump']==median([a['delta'] for a in r['pairs']]) and r['rgb']==[median([a['after'][i] for a in r['pairs']]) for i in range(3)]
 return xs
def summary(q,edge):
 assert type(q)is dict and set(q)=={'safeN','safeMax','boundaryN','boundaryMax','bandN','bandMax','tailN','tailMax','cardN','cardEdgeMax'} and q['cardN']==0 and q['cardEdgeMax'] is None
 assert all(integer(q[k],0,edge+4) for k in ('safeN','boundaryN','bandN','tailN')) and all(q[k] is None or integer(q[k],0,255) for k in ('safeMax','boundaryMax','bandMax','tailMax'))
def expected_stats(q,rows,S,edge):
 bound=[r['jump'] for r in rows if max(1,S-4)<=r['y']<=S+4];tail=[r['jump'] for r in rows if abs(r['y']-edge)<=3]
 assert q['bandN']==len(rows) and q['bandMax']==(max(r['jump'] for r in rows) if rows else None)
 assert q['boundaryN']==len(bound) and q['boundaryMax']==(max(bound) if bound else None) and q['tailN']==len(tail) and q['tailMax']==(max(tail) if tail else None)
def validate(c,rs):
 w,S,theme=config(c['config']);edge=S+44
 assert set(c)=={'config','edge','originalPixelPass','original','tintOff','restorationExact','tailRows','tailStable','diagnosticOnly'} and c['edge']==edge and type(c['originalPixelPass'])is bool and c['restorationExact'] is True and c['diagnosticOnly'] is True
 for k in ('original','tintOff'):summary(c[k],edge)
 a=c['original'];assert c['originalPixelPass']==(a['safeN']==S+2 and a['boundaryN']>=3 and a['bandN']>=edge-5 and a['tailN']>=3 and all(integer(a[k],0,2) for k in ('safeMax','boundaryMax','bandMax','tailMax')))
 assert len(rs)==a['bandN']==c['tintOff']['bandN'] and 1<=len(rs)<=edge+3;last=0
 for r in rs:
  assert set(r)=={'config','y','original','tintOff'} and r['config']==c['config'] and integer(r['y'],last+1,edge+3);last=r['y']
  assert r['original']['y']==r['tintOff']['y']==r['y'] and pixelrow(r['original'],w,edge)==pixelrow(r['tintOff'],w,edge)
 for k in ('original','tintOff'):expected_stats(c[k],[r[k] for r in rs],S,edge)
 tail=[r for r in rs if S+39<=r['y']<=S+43];stable=all(all(a['before']==b['before'] and a['after']==b['after'] for a,b in zip(r['original']['pairs'],r['tintOff']['pairs'])) for r in tail) if tail else None
 assert type(c['tailRows'])is int and c['tailRows']==len(tail) and (c['tailStable'] is stable)
cases={};rows={};closed=[]
red=re.compile(r'EZ_B20_MASK_RED engine=(?:chromium|webkit)(?: configuration=(?:320|390)/(?:0|47)/(?:light|dark))? class=(?:assert|timeout|other) no_values=1')
site=re.compile(r'EZ_B20_MASK_ASSERT_SITE frames=(?:(?:helper|driver):[1-9][0-9]{0,3}:[1-9][0-9]{0,3}|unknown:0:0)(?:,(?:(?:helper|driver):[1-9][0-9]{0,3}:[1-9][0-9]{0,3}|unknown:0:0)){0,2}')
complete=re.compile(r'EZ_B20_TINT_DIAGNOSTIC_COMPLETE engine='+engine+r' configs=1 original_red=[01] restoration_exact=1 diagnostic_vote=0')
done=[];geometry_mismatch=[];original_only=[];card_timing=[]
for line in p.read_text(errors='replace').splitlines():
 if red.fullmatch(line) or site.fullmatch(line):closed.append(line)
 elif complete.fullmatch(line):done.append(line)
 else:
  tag,_,body=line.partition(' ')
  if tag=='EZ_B20_TINT_GEOMETRY_MISMATCH':
   assert len(body)<=512;q=json.loads(body,object_pairs_hook=unique)
   assert set(q)=={'key','shape','numeric','bool','text','maxAbs','projectionComplete'} and q['key'] in ('top','edge','topDisplay','topPointer','bottomPointer','bottom','bottomInk','themeColor','card','dash','padding','owner','origin','ridge','arts','artDecoded','mobileReserve','desktopReserve','cap','originPointer','scroll','overflow','samples','cardSamples','layerKeys') and all(integer(q[k],0,512) for k in ('shape','numeric','bool','text')) and type(q['maxAbs']) in (int,float) and 0<=q['maxAbs']<=10000 and type(q['projectionComplete'])is bool
   geometry_mismatch.append(q);assert len(geometry_mismatch)<=1;continue
  if tag=='EZ_B20_TINT_CARD_TIMING':
   assert len(body)<=4096;q=json.loads(body,object_pairs_hook=unique);config(q['config'])
   assert set(q)=={'config','before','after','delta','beforeMarkers','afterMarkers','beforeRequests','afterRequests','diagnosticOnly'} and q['diagnosticOnly'] is True
   for k in ('before','after','delta'):assert type(q[k])is list and len(q[k])==4 and all(type(v)in(int,float) and abs(v)<=20000 for v in q[k])
   assert all(abs((b-a)-v)<=.002 for a,b,v in zip(q['before'],q['after'],q['delta']))
   for k in ('beforeMarkers','afterMarkers'):
    m=q[k];assert type(m)is dict and set(m)=={'emailRows','cardAnimate','sceneAttached','sceneVisibleCount','reduced'} and integer(m['emailRows'],0,8) and integer(m['sceneVisibleCount'],0,64) and all(type(m[j])is bool for j in ('cardAnimate','sceneAttached','reduced'))
   for k in ('beforeRequests','afterRequests'):
    r=q[k];assert type(r)is dict and set(r)=={'overflow','slots'} and type(r['overflow'])is bool and type(r['slots'])is list and len(r['slots'])==4 and all(type(s)is list and len(s)==4 and all(integer(n,0,32) for n in s) for s in r['slots'])
   for i in range(4):
    before=q['beforeRequests']['slots'][i];after=q['afterRequests']['slots'][i]
    assert all(a<=b for a,b in zip(before,after)) and all(n<=before[0] for n in before[1:]) and all(n<=after[0] for n in after[1:])
   assert not q['beforeRequests']['overflow'] or q['afterRequests']['overflow']
   card_timing.append(q);assert len(card_timing)<=1;continue
  if tag=='EZ_B20_TINT_ORIGINAL_ONLY':
   assert len(body)<=1024;q=json.loads(body,object_pairs_hook=unique);config(q['config']);edge=q['config']['S']+44
   assert set(q)=={'config','edge','originalPixelPass','original'} and q['edge']==edge and type(q['originalPixelPass'])is bool
   summary(q['original'],edge);a=q['original'];assert q['originalPixelPass']==(a['safeN']==q['config']['S']+2 and a['boundaryN']>=3 and a['bandN']>=edge-5 and a['tailN']>=3 and all(integer(a[k],0,2) for k in ('safeMax','boundaryMax','bandMax','tailMax')))
   original_only.append(q);assert len(original_only)<=1;continue
  if tag not in ('EZ_B20_TINT_CASE','EZ_B20_TINT_ROW'):continue
  assert len(body)<=16000
  q=json.loads(body,object_pairs_hook=unique);key=config(q['config'])
  if tag=='EZ_B20_TINT_CASE':assert key not in cases;cases[key]=q
  else:assert key in cases;rows.setdefault(key,[]).append(q);assert len(rows[key])<=94
for key,c in cases.items():
 rs=rows.get(key,[]);validate(c,rs)
 print('EZ_B20_TINT_CASE '+json.dumps(c,separators=(',',':')),flush=True)
 for row in rs:print('EZ_B20_TINT_ROW '+json.dumps(row,separators=(',',':')),flush=True)
for line in closed[:2]:print(line,flush=True)
if rc!=0:
 for q in geometry_mismatch:print('EZ_B20_TINT_GEOMETRY_MISMATCH '+json.dumps(q,separators=(',',':')),flush=True)
 for q in original_only:print('EZ_B20_TINT_ORIGINAL_ONLY '+json.dumps(q,separators=(',',':')),flush=True)
 for q in card_timing:print('EZ_B20_TINT_CARD_TIMING '+json.dumps(q,separators=(',',':')),flush=True)
else:assert not geometry_mismatch and not original_only and not card_timing
print('EZ_B20_TINT_OCI rc='+str(rc)+' cases='+str(len(cases))+' diagnostic_vote=0',flush=True)
if rc==0:
 assert len(cases)==1 and len(done)==1
 assert int(re.search(r'original_red=([01])',done[0]).group(1))==sum(not c['originalPixelPass'] for c in cases.values())
 print(done[0],flush=True)
PY
((rc==0)) || exit "$rc"
