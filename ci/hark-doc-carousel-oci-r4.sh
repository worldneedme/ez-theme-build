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
 printf 'HARK_DOC_CLEANUP result=pass production=0\n'
}
case "${HARK_DOC_ENGINE:-}" in chromium|webkit) ;; *) exit 78;; esac
case "$1" in
 cleanup) cleanup; exit 0;;
 setup)
 [[ "$(node --version)" == v22.24.0 ]]
 mkdir -m 700 -- "$d"
 timeout 300 npm install --prefix "$d" --ignore-scripts --no-save --no-audit --no-fund playwright@1.56.1 >"$t/period-pw-private.log" 2>&1 ||
  { printf 'HARK_DOC_SETUP result=fail stage=package\n'; exit 1; }
 node - "$d" <<'JS'
 const A=require('node:assert/strict'),base=process.argv[2]+'/node_modules/';
 A.equal(require(base+'playwright/package.json').version,'1.56.1');
 const b=require(base+'playwright-core/browsers.json').browsers;
 A.equal(b.find(x=>x.name==='chromium').revision,'1194');
 A.equal(b.find(x=>x.name==='webkit').revision,'2215');
JS
 timeout 360 docker pull --platform linux/amd64 "$image" >"$t/period-oci-private.log" 2>&1 ||
  { printf 'HARK_DOC_SETUP result=fail stage=image\n'; exit 1; }
 [[ "$(docker image inspect --format '{{.Id}} {{.Os}}/{{.Architecture}}' "$image")" == "$expected" ]]
 printf 'HARK_DOC_SETUP result=pass\n'; exit 0;;
 test) ;;
 *) exit 78;;
esac
[[ "$(docker image inspect --format '{{.Id}} {{.Os}}/{{.Architecture}}' "$image")" == "$expected" ]]
node="$(readlink -f -- "$(command -v node)")";[[ -x "$node" && "$node" != *','* && "$("$node" --version)" == v22.24.0 ]]
for x in "$t/shop-period-before" "$t/shop-period-after" "$d" "$t/notice-deploy-workflow.yml" "$w/ci/hark-doc-carousel-run-r4.cjs"; do [[ -e "$x" && ! -L "$x" ]]; done
shadow="$(mktemp -d -- "$t/hark-notice-oci.XXXXXXXX")"
name="hark-notice-$GITHUB_RUN_ID-${shadow##*.}"
mkdir -- "$shadow/shop-period-before" "$shadow/shop-period-after" "$shadow/ez-faq-playwright"
: > "$shadow/notice-deploy-workflow.yml"
finish(){ docker rm -f "$name" >/dev/null 2>&1 || true; [[ "$shadow" == "$t"/hark-notice-oci.* && ! -L "$shadow" ]] && rm -rf -- "$shadow"; }
trap finish EXIT
rc=0
timeout --signal=TERM --kill-after=8s 1050 docker run --rm --name "$name" --platform linux/amd64 --pull never --init --read-only --user "$(id -u):$(id -g)" --cap-drop ALL --security-opt no-new-privileges --ipc private --shm-size 1g --tmpfs /tmp:rw,nosuid,nodev,mode=1777,size=1g --network none \
 --env HARK_DOC_ENGINE="$HARK_DOC_ENGINE" --env HOME=/tmp --env PATH=/hark:/usr/bin:/bin --env TZ=UTC --env LANG=C.UTF-8 --env GITHUB_ACTIONS=true --env CI=true --env RUNNER_TEMP=/hark-run --env HARK_UI_ONLY=1 --env PLAYWRIGHT_BROWSERS_PATH=/ms-playwright \
 --mount "type=bind,src=$shadow,dst=/hark-run" \
 --mount "type=bind,src=$t/shop-period-before,dst=/hark-run/shop-period-before,readonly" \
 --mount "type=bind,src=$t/shop-period-after,dst=/hark-run/shop-period-after,readonly" \
 --mount "type=bind,src=$t/notice-deploy-workflow.yml,dst=/hark-run/notice-deploy-workflow.yml,readonly" \
 --mount "type=bind,src=$d,dst=/hark-run/ez-faq-playwright,readonly" \
 --mount "type=bind,src=$node,dst=/hark/node,readonly" \
 --mount "type=bind,src=$w/ci/hark-doc-carousel-run-r4.cjs,dst=/hark/period.cjs,readonly" \
 --mount "type=bind,src=$w/ci/hark-doc-carousel-fixture-r4.json,dst=/hark/doc-fixture.json,readonly" \
 --entrypoint /usr/bin/timeout "$image" --signal=KILL 1020 /hark/node /hark/period.cjs || rc=$?
((rc==0)) || exit "$rc"
out="$shadow/hark-doc-carousel-evidence"
python3 - "$out" "$HARK_DOC_ENGINE" <<'PY'
import json,pathlib,sys,struct
p=pathlib.Path(sys.argv[1]);e=sys.argv[2];assert p.is_dir() and not p.is_symlink() and e in ('chromium','webkit')
r=json.loads((p/'receipt.json').read_text());assert set(r)=={'source','candidate','rows','desktopRows','wheelRows','screenshots','syntheticAccount','actualWebP','deployed','production'}
assert r['source']=='7b7318f5debc84ae59ad3f319092f1d4b35aea87' and r['candidate']=='30b41888af7080c6dff8793ecd0c6e49819456c1' and r['screenshots']>=60 and r['syntheticAccount'] is True and r['actualWebP']==18 and r['deployed'] is False and r['production'] is False
assert len(r['rows'])==4 and {(x['engine'],x['w'],x['h'],x['theme'],x['delay']) for x in r['rows']}=={(e,390,1000,t,d) for t in ('light','dark') for d in (0,350)}
assert len(r['desktopRows'])==2 and {x['side'] for x in r['desktopRows']}=={'before','after'}
for d in r['desktopRows']:
 assert d['engine']==e and d['hiddenGroups']==7 and d['desktopImageVisible']==1 and d['ordinary']=={'loading':'lazy','decoding':'async'}
assert len(r['wheelRows'])==(2 if e=='webkit' else 0)
for w in r['wheelRows']:
 assert w['mode']=='webkit-desktop-mode-390px-trusted-wheel-not-mobile-touch'
 if w['side']=='after':assert w['performed'] and w['after']>w['before']+5
counts={'actual44-g1':5,'actual44-g2':3,'actual44-g3':3,'actual44-g4':4,'actual44-g5':3,'compat':3,'closed-details':3}
for row in r['rows']:
 for side in ('before','after'):
  z=row[side];assert z['ordinary']=={'loading':'lazy','decoding':'async'} and len(z['initial'])==len(z['revisit'])==7
  assert z['warmMode']=='same-document-decoded-revisit-not-http-cache' and [x['phase'] for x in z['runs']]==['cold','warm-decoded-revisit']
  if side=='after':
   assert [x['index'] for x in z['routeReturn']]==[0,4]
   for x in z['routeReturn']:
    assert x['active']==[x['index']] and x['decoded'] is True and x['paint']['match'] is True and x['paint']['median']<=16 and x['paint']['p90']<=64 and all(abs(d['w']-44)<=1 and abs(d['h']-44)<=1 for d in x['dotStyles'])
  for cyc in z['runs']:
   assert {g['id'] for g in cyc['groups']}==set(counts)
   for g in cyc['groups']:
    n=counts[g['id']];assert len(g['states'])==n
    if side=='after':
     assert g['dots']==n and g['gesture']['after']>g['gesture']['before']+5
     assert g['gesture']['method']==('trusted-CDP-touch' if e=='chromium' else 'trusted-mobile-dot-tap-native-scroll')
     for i,s in enumerate(g['states']):
      assert s['index']==i and s['active']==[i] and s['decoded'] is True and s['paint']['match'] is True
      assert s['paint']['samples']>=8 and s['paint']['median']<=16 and s['paint']['p90']<=64 and s['paint']['reference']=='native-css-raster-exact-fractional-box'
      assert set(s['paint']['legacy'])=={'samples','median','p90','match'} and s['paint']['legacy']['samples']==s['paint']['samples']
      if s['rawFile']:
       assert all(any(.005<a<1 for a in q['overlayAlpha']) for q in s['originalPaint']['paint']['diagnosticPoints'] if q['nativeDelta']>64)
       assert s['originalPaint']['paint']['overlayConflict'] and s['originalPaint']['paint']['match'] is False and len(s['originalPaint']['paint']['diagnosticPoints'])>=8 and s['paint']['samples']==64 and s['originalPaint']['center']['performed']
      else:assert s['originalPaint'] is None
      img=s['images'][i];assert img['complete'] and min(img['natural'])>0 and min(img['intersection'])>20
      assert len(s['dotStyles'])==n and s['dotStyles'][i]['aria']=='true' and sum(d['aria']=='true' for d in s['dotStyles'])==1
      for d in s['dotStyles']:
       assert set(d['layout'])=={'self','parent'} and all(x in d['layout']['self'] for x in ('width','height','min-width','min-height','max-width','max-height','flex','padding','margin','box-sizing','transform')) and all(x in d['layout']['parent'] for x in ('w','h','display','flex-wrap','gap'))
       assert d['tag']=='BUTTON' and abs(d['w']-44)<=1 and abs(d['h']-44)<=1 and d['background'] in ('rgba(0, 0, 0, 0)','transparent') and d['markerW']==d['markerH']=='8px'
sizes={}
for t in ('light','dark'):
 for group,n in list(counts.items())[:5]:
  for i in (0,n-1):
   for side in ('before','after','comparison'):
    sizes[f'{e}-390x1000-{t}-{group}-{side}-slide{i}.png']=(804,1080) if side=='comparison' else (390,1000)
for row in r['rows']:
 for cycle in row['after']['runs']:
  for group in cycle['groups']:
   for state in group['states']:
    if state['rawFile']:
     expect=f"{e}-390x1000-{row['theme']}-delay{row['delay']}-{cycle['phase']}-{group['id']}-original-overlay-slide{state['index']}"
     assert state['rawFile']==expect and expect+'.png' not in sizes;sizes[expect+'.png']=(390,1000)
assert len(sizes)==r['screenshots']
assert {x.name for x in p.iterdir()}==set(sizes)|{'receipt.json'}
for f in p.iterdir():
 assert f.is_file() and not f.is_symlink() and 0<f.stat().st_size<=8388608
 if f.suffix=='.png':
  b=f.open('rb').read(24);assert b[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',b[16:24])==sizes[f.name]
print('HARK_DOC_ARTIFACT allowlisted_png='+str(len(sizes))+' receipt=1 rows=4 real_webp=18 production=0')
PY
[[ ! -e "$t/hark-doc-carousel-evidence" && ! -L "$t/hark-doc-carousel-evidence" ]]
mv -T -- "$out" "$t/hark-doc-carousel-evidence"
