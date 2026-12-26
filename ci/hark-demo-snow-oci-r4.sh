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
 printf 'HARK_NOTICE_CLEANUP result=pass production=0\n'
}
case "$1" in
 cleanup) cleanup; exit 0;;
 setup)
 [[ "$(node --version)" == v22.24.0 ]]
 python3 "$w/ci/hark-snow-gif-r4.py" --selftest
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
for x in "$t/shop-period-before" "$t/shop-period-after" "$d" "$t/notice-deploy-workflow.yml" "$w/ci/hark-demo-snow-run-r4.cjs"; do [[ -e "$x" && ! -L "$x" ]]; done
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
 --mount "type=bind,src=$w/ci/hark-demo-snow-run-r4.cjs,dst=/hark/period.cjs,readonly" \
 --entrypoint /usr/bin/timeout "$image" --signal=KILL 1020 /hark/node /hark/period.cjs || rc=$?
((rc==0)) || exit "$rc"
out="$shadow/hark-snow-b-evidence"
timeout --signal=TERM --kill-after=8s 360 python3 - "$out" "$shadow/hark-snow-b-frames" "$w/ci/hark-snow-gif-r4.py" <<'PY'
from pathlib import Path
import json,struct,sys,runpy,math
p,frames,encoder=map(Path,sys.argv[1:])
assert encoder.is_file() and not encoder.is_symlink()
encode=runpy.run_path(str(encoder))['encode_gif']
assert p.is_dir() and not p.is_symlink() and frames.is_dir() and not frames.is_symlink()
r=json.loads((p/'receipt.json').read_text())
pairs={(e,w,h,t) for e in ('chromium','webkit') for w,h in ((1440,900),(390,844),(320,740)) for t in ('light','dark')}
assert len(r['rows'])==12 and {(x['engine'],x['w'],x['h'],x['theme']) for x in r['rows']}==pairs
assert r['synthetic'] is True and r['production'] is False and r['deployed'] is False and r['perFrameJSProductAdded']==0 and r['frameSamplingMs']==9200
assert len(r['dates'])==14 and {(x['engine'],x['day'],x['holiday']) for x in r['dates']}=={(e,d,int(d in ('2026-12-10','2026-12-26','2026-12-27','2026-12-30'))) for e in ('chromium','webkit') for d in ('2026-12-09','2026-12-10','2026-12-26','2026-12-27','2026-12-30','2026-12-31','2027-01-01')}
sizes={}; gifs={}
for x in r['rows']:
 w,h=x['w'],x['h'];a,b=x['after'],x['before'];tag=f"{x['engine']}-{w}x{h}-{x['theme']}"
 assert a['count']<= (11 if w<=768 else 22) and a['crystals']>0 and a['far']>0
 if w in (390,1440): assert a['count']==(11 if w==390 else 22)
 for side in (a,b):
  f=side['perf']; assert f['elapsed']>=9200 and f['wallSpan']>=9000 and f['firstDelay']>=0 and f['timeout'] is False and f['nonpositive']==0 and f['frames']>0 and f['fps']>0 and 0<f['median']<=f['p95']<=f['max']
  assert 0<=f['over50']<=f['over33']<=f['frames'] and ((f['longTaskSupported'] and f['longTasks']>=0) or (not f['longTaskSupported'] and f['longTasks'] is None))
  def check_raw(q, invalid):
   import math
   raw=q['rawIntervals'];assert len(raw)==q['frames'] and q['visibilityLost'] is False
   assert all(len(z)==2 and all(type(v) in (float,int) and math.isfinite(v) for v in z) and z[0]>=0 and z[1]>0 for z in raw)
   assert sum(z[0]==0 for z in raw)==q['nonpositive'] and (q['nonpositive']>0 if invalid else q['nonpositive']==0)
   assert abs(sum(z[0] for z in raw)-q['elapsed'])<=.02 and abs(sum(z[1] for z in raw)-q['wallSpan'])<=.02
   assert q['elapsed']>=9200 and q['wallSpan']>=9000 and q['firstDelay']>=0 and q['timeout'] is False and q['median']>0 and q['fps']>0 and 0<=q['over50']<=q['over33']<=q['frames']
  check_raw(f,False)
  invalid=f['invalidFirst']
  if invalid is not None:
   assert 'invalidFirst' not in invalid
   check_raw(invalid,True)
 if w!=320:
  assert a['trustedTextHit']==1
  pause=a['pause']; proofs=pause.pop('proofs')
  assert pause=={'hiddenSimPause':1,'hiddenFreeze':1,'offscreenActual':1,'reducedHidden':1,'resume':1}
  assert len(proofs)==5 and [q['phase'] for q in proofs]==['hidden-simulation','hidden-resume','offscreen-intersection','offscreen-resume','reduced-resume']
  for q in proofs:
   assert q['count']==a['count'] and q['same'] is True and q['finite'] is True and q['pending']==0 and q['wrong']==0
   if q['phase'] in ('hidden-simulation','offscreen-intersection'): assert q['mode']=='paused' and q['elapsed']>=450 and 0<=q['maxAbsDelta']<1
   else: assert q['mode']=='running' and q['elapsed']>=200 and q['minDelta']>100
  sizes[tag+'-before.png']=(w,h);sizes[tag+'-after.png']=(w,h);gifs[tag]=tuple(a['gifSize'])
assert set(z.name for z in p.iterdir())==set(sizes)|{'receipt.json'}
assert set(z.name for z in frames.iterdir())==set(gifs)
for z in p.iterdir():
 assert z.is_file() and not z.is_symlink() and 0<z.stat().st_size<=8388608
 if z.suffix=='.png':
  b=z.open('rb').read(24);assert b[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',b[16:24])==sizes[z.name]
encodes={}
for tag,size in gifs.items():
 d=frames/tag;assert d.is_dir() and not d.is_symlink() and 0<size[0]<=1440 and 0<size[1]<=200
 assert set(z.name for z in d.iterdir())=={f'{i:03d}.png' for i in range(13)}
 for z in d.iterdir():
  assert not z.is_symlink() and z.is_file() and z.stat().st_size<=8388608
  b=z.open('rb').read(24);assert b[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',b[16:24])==size
 dest=p/(tag+'.gif')
 proof=encode([d/f'{i:03d}.png' for i in range(13)],dest,size)
 b=dest.open('rb').read(10);assert b[:6]==b'GIF89a' and struct.unpack('<HH',b[6:10])==size and 0<dest.stat().st_size<=8388608
 assert proof['frames']==13 and proof['frameDelayMs']==750 and proof['loop']==0 and proof['roundtrip']==1 and proof['bytes']==dest.stat().st_size
 encodes[tag]=proof
 print('HARK_SNOW_GIF '+json.dumps({'tag':tag,**proof},separators=(',',':')))
assert set(encodes)==set(gifs) and len(encodes)==8
r['gifEncodes']=encodes
(p/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
print('HARK_SNOW_B_ARTIFACT png=16 gif=8 frames=13 delay_ms=750 rows=12 calendar=14 production=0')
PY
[[ ! -e "$t/hark-snow-b-evidence" && ! -L "$t/hark-snow-b-evidence" ]]
mv -T -- "$out" "$t/hark-snow-b-evidence"
