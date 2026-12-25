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
 rm -rf -- "$w/.ez-period-source" "$w/.ez-period-candidate" "$w/.ez-period-historic" "$t/shop-period-before" "$t/shop-period-after" "$d" "$t/notice-deploy-workflow.yml" "$t/period-npm-private.log" "$t/period-before-private.log" "$t/period-after-private.log" "$t/period-pw-private.log" "$t/period-oci-private.log" "$t/period-candidate-private.log" "$t/period-base-private.log"
 for x in "$w/.ez-period-source" "$w/.ez-period-candidate" "$w/.ez-period-historic" "$t/shop-period-before" "$t/shop-period-after" "$d" "$t/notice-deploy-workflow.yml"; do [[ ! -e "$x" && ! -L "$x" ]]; done
 printf 'HARK_NOTICE_CLEANUP result=pass production=0\n'
}
case "$1" in
 cleanup) cleanup; exit 0;;
 setup)
 [[ "$(node --version)" == v22.24.0 ]]
 mkdir -m 700 -- "$d"
 timeout 300 npm install --prefix "$d" --ignore-scripts --no-save --no-audit --no-fund playwright@1.56.1 >"$t/period-pw-private.log" 2>&1 ||
  { printf 'HARK_NOTICE_SETUP result=fail stage=package\n'; exit 1; }
 node - "$d" <<'JS'
 const A=require('node:assert/strict'),base=process.argv[2]+'/node_modules/';
 A.equal(require(base+'playwright/package.json').version,'1.56.1');
 const b=require(base+'playwright-core/browsers.json').browsers;
 A.equal(b.find(x=>x.name==='chromium').revision,'1194');
 A.equal(b.find(x=>x.name==='webkit').revision,'2215');
JS
 timeout 360 docker pull --platform linux/amd64 "$image" >"$t/period-oci-private.log" 2>&1 ||
  { printf 'HARK_NOTICE_SETUP result=fail stage=image\n'; exit 1; }
 [[ "$(docker image inspect --format '{{.Id}} {{.Os}}/{{.Architecture}}' "$image")" == "$expected" ]]
 printf 'HARK_NOTICE_SETUP result=pass\n'; exit 0;;
 test) ;;
 *) exit 78;;
esac
[[ "$(docker image inspect --format '{{.Id}} {{.Os}}/{{.Architecture}}' "$image")" == "$expected" ]]
node="$(readlink -f -- "$(command -v node)")";[[ -x "$node" && "$node" != *','* && "$("$node" --version)" == v22.24.0 ]]
for x in "$t/shop-period-before" "$t/shop-period-after" "$d" "$t/notice-deploy-workflow.yml" "$w/ci/hark-notice-guide-accent-run-r2.cjs"; do [[ -e "$x" && ! -L "$x" ]]; done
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
 --mount "type=bind,src=$w/ci/hark-notice-guide-accent-run-r2.cjs,dst=/hark/period.cjs,readonly" \
 --entrypoint /usr/bin/timeout "$image" --signal=KILL 1020 /hark/node /hark/period.cjs || rc=$?
((rc==0)) || exit "$rc"
out="$shadow/hark-notice-ink-evidence"
python3 - "$out" <<'PY'
import json,pathlib,sys,re,struct,math
p=pathlib.Path(sys.argv[1]);assert p.is_dir() and not p.is_symlink()
pairs={(e,w,h,t) for e in ('chromium','webkit') for w,h in ((1440,900),(390,1000)) for t in ('light','dark')}
sizes={}
for e,w,h,t in pairs:
 for s in ('before','after','comparison'):
  sizes[f'{e}-{w}x{h}-{t}-{s}.png']=(2*w+24,h+80) if s=='comparison' else (w,h)
r=json.loads((p/'receipt.json').read_text())
assert len(r['rows'])==8 and {(x['engine'],x['w'],x['h'],x['theme']) for x in r['rows']}==pairs
for x in r['rows']:
 e,w,h,t=x['engine'],x['w'],x['h'],x['theme']
 d=x['cropDimensions'];assert set(d)=={'before','after','comparison'}
 aw,ah=d['before'];bw,bh=d['after'];cw,ch=d['comparison']
 assert all(isinstance(v,int) for v in (aw,ah,bw,bh,cw,ch))
 assert 220<=aw<=w and 220<=bw<=w and 60<=ah<=h and 60<=bh<=h
 assert abs(aw-bw)<=1 and abs(ah-bh)<=1 and cw==aw+bw+24 and ch==max(ah,bh)+80
 sizes[f'{e}-{w}x{h}-{t}-guide-closeup.png']=(cw,ch)
assert {x.name for x in p.iterdir()}==set(sizes)|{'receipt.json'}
for f in p.iterdir():
 assert f.is_file() and not f.is_symlink() and 0<f.stat().st_size<=8388608
 if f.suffix=='.png':
  b=f.open('rb').read(24);assert b[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',b[16:24])==sizes[f.name]
r=json.loads((p/'receipt.json').read_text());assert set(r)=={'source','rows','screenshots','synthetic','sourceDiffPaths','deployed','production'}
assert r['source']=='2afa1e2e92ea78de552cabcb848e5b036c9f4680' and r['screenshots']==32 and r['synthetic'] is True and r['sourceDiffPaths']==1 and r['deployed'] is False and r['production'] is False
assert len(r['rows'])==8 and {(x['engine'],x['w'],x['h'],x['theme']) for x in r['rows']}==pairs
for x in r['rows']:
 assert set(x)=={'engine','w','h','theme','before','after','stackPath','dashboardPath','themeRoundtrip','closePaths','linkImage','noOverflow','modalBox','headerContrast','darkVisualExact','authoredIntegrity','normalDarkInlineExact','runtimeThemeEvents','runtimeThemeComplete','guideBefore','guideAfter','authoredBefore','authoredAfter','missingBefore','missingAfter','extraBefore','extraAfter','cropDimensions'}
 assert all(x[k]==1 for k in ('stackPath','dashboardPath','themeRoundtrip','linkImage','noOverflow','darkVisualExact','authoredIntegrity','normalDarkInlineExact','runtimeThemeComplete')) and x['closePaths']==2 and x['runtimeThemeEvents']==2
 assert len(x['headerContrast'])==3 and all(isinstance(n,(int,float)) and math.isfinite(n) and 1<=n<=21 for n in x['headerContrast'])
 assert len(x['modalBox'])==2 and all(isinstance(n,(int,float)) and math.isfinite(n) and n>0 for n in x['modalBox'])
 for s in ('before','after'):
  assert len(x[s])==5
  for a in x[s]:
   assert set(a)=={'fg','bg','contrast'} and len(a['fg'])==len(a['bg'])==3
   assert all(isinstance(n,(int,float)) and math.isfinite(n) and 0<=n<=255 for n in a['fg']+a['bg'])
   assert 1<=a['contrast']<=21
 assert x['before']==x['after']
 if x['theme']=='light':
  assert all(a['fg']==[31,41,55] and a['contrast']>=4.5 for a in x['after'][:2])
  assert all(a['contrast']>=4.5 for a in x['after'][2:])
 assert x['authoredBefore']==x['authoredAfter']
 assert x['missingBefore']==x['missingAfter'] and x['missingAfter']['paint'][3]==0
 assert x['missingAfter']['title']['contrast']>=4.5 and x['missingAfter']['text']['contrast']>=4.5
 before,after=x['extraBefore'],x['extraAfter']
 assert set(before)==set(after)=={'actualBar','neighborBar','authoredBar','missingBar','muted','link','outside','outer','outerImageAbsent','rootPanel','panelToken','rootStrong','panelStrong'}
 assert all(before[k]==after[k] for k in ('neighborBar','authoredBar','missingBar'))
 assert before['actualBar']['visible'] is False and before['actualBar']['paddingLeft']==0
 assert after['actualBar']['contrast']>=3
 assert before['authoredBar']['visible'] is False and before['missingBar']['visible'] is False
 assert before['outside']==after['outside'] and before['outer']==after['outer'] and after['outer'][3]==0
 assert before['outerImageAbsent'] is after['outerImageAbsent'] is True
 assert before['rootPanel']==after['rootPanel']=='rgba(255,255,255,.08)' and before['rootStrong']==after['rootStrong']=='#ffffff'
 dark=x['theme']=='dark'
 for bar,color in ((after['actualBar'],[255,107,97,1] if dark else [232,56,47,1]),(after['neighborBar'],[255,122,112,1])):
  assert set(bar)=={'visible','contentEmpty','relative','absolute','paddingLeft','font','left','top','width','height','radius','paint','opacity','titleGap','fits','contrast'}
  assert all(bar[k] is True for k in ('visible','contentEmpty','relative','absolute','fits'))
  assert bar['paddingLeft']==11 and bar['width']==3 and bar['left']==0 and bar['radius']==2 and bar['opacity']==1
  assert abs(bar['top']-bar['font']*.32)<=.03 and abs(bar['height']-bar['font']*.9)<=.03 and bar['titleGap']>=bar['width']+6
  assert bar['paint']==color
 assert before['panelStrong']=='#ffffff' and after['panelStrong']==('#f3f4f6' if dark else '#111827')
 if dark:
  m=re.fullmatch(r'rgba\((\d+),(\d+),(\d+),((?:0?\.\d+)|\d+)\)',after['panelToken'])
  assert m and [float(v) for v in m.groups()]==[255,255,255,.035]
 else: assert after['panelToken']=='#f7f8fa'
 for name in ('width','radius','padding','margin','titleGap','listMargin'):
  assert x['guideBefore'][name]==x['guideAfter'][name]
 p=x['guideBefore']
 assert len(p['paint'])==4 and all(abs(a-b)<.005 for a,b in zip(p['paint'],[255,255,255,.08]))
 assert len(p['border'])==4 and all(abs(a-b)<.005 for a,b in zip(p['border'],[255,255,255,.12 if dark else .18]))
 for p in (x['guideAfter'],x['authoredAfter']):
  assert set(p)=={'paint','border','width','radius','padding','margin','titleGap','listMargin','title','text'}
  expected=[255,255,255,.035] if dark else [247,248,250,1]
  assert len(p['paint'])==4 and all(abs(a-b)<.005 for a,b in zip(p['paint'],expected))
  assert p['border']==([45,50,60,1] if dark else [236,238,242,1])
  assert p['width']==1 and p['radius']==12 and p['padding']==[14,14,14,15] and p['margin']==[24,24]
  assert all(k['visible'] is True and 4.5<=k['contrast']<=21 for k in (p['title'],p['text']))
 assert all(k['visible'] is True and 4.5<=k['contrast']<=21 for k in (after['muted'],after['link']))
 assert x['guideAfter']['title']['fg']==([243,244,246] if dark else [17,24,39])
 assert x['guideAfter']['text']['fg']==([180,188,200] if dark else [75,85,99])
 assert after['muted']['fg']==([154,163,176] if dark else [100,107,120])
 assert after['link']['fg']==([255,122,112] if dark else [200,40,31])

print('HARK_NOTICE_ARTIFACT allowlisted_png=32 receipt=1 rows=8 stack_and_manual=1 theme_roundtrip=1 production=0')
PY
[[ ! -e "$t/hark-notice-ink-evidence" && ! -L "$t/hark-notice-ink-evidence" ]]
mv -T -- "$out" "$t/hark-notice-ink-evidence"
