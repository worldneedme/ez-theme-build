#!/usr/bin/env bash
set -euo pipefail
umask 077
ctl="$GITHUB_WORKSPACE/ci"
p="$RUNNER_TEMP/ez-micro-v2-parity"
began="$(date -u +%s)"
cap=300
[[ "$HARK_PARITY_ENGINE" != webkit ]] || cap=600
left="$(bash "$ctl/hark-parity-budget.sh")"; ((left<=cap)) || left="$cap"
cd "$p"
export HARK_WIDTH_EXPECTED_INDEX="$(sha256sum dist/index.html | cut -d' ' -f1)"
unset NODE_OPTIONS NOTICE_ONLINE NOTICE_BASE_URL IMAGE_OUTPUT HARK_WIDTH_ONLINE
set +e
bash "$ctl/hark-demo-playwright-oci-run-snow-b-r4.sh" "$left" "$ctl/hark-demo-width-matrix-snow-b-r4.cjs" >"$p/width.raw" 2>&1
rc=$?
set -e
if ((rc!=0)); then
  wall="$(date -u +%s)"
  spent="$((wall-began))"
  reason=runner
  if ((rc==124 || rc==137 && spent>=left)); then reason=deadline
  elif ((rc==137)); then reason=killed
  fi
  printf 'HARK_WIDTH_DIAG engine=%s reason=%s rc=%s elapsed_s=%s cap_s=%s\n' "$HARK_PARITY_ENGINE" "$reason" "$rc" "$spent" "$left"
  LC_ALL=C grep -E '^HARK_WIDTH_PROGRESS side=(before|after|online|driver) stage=(view_start|login_ok|assets_ok|ready|route_start|route_ok|shot_start|shot_ok|ctx_close|ctx_closed|browser_launch|browser_ready|compare_start|browser_close|browser_closed|server_close|server_closed) view=[0-9]{1,4}/[0-9]{1,4}/(light|dark) route=[a-z0-9-]{1,24} elapsed_ms=[0-9]{1,7}$' "$p/width.raw" | tail -n 12 || true
  LC_ALL=C grep -Em1 '^HARK_WIDTH_(BLOCKED (route [0-9]{3,4} (light|dark) [a-z0-9-]{1,24}|phase=bootstrap_or_proof)|GEOMETRY width [0-9]{3,4}/[0-9]{3,4}/(light|dark) [a-z0-9-]{1,24})$' "$p/width.raw" || true
  LC_ALL=C grep -E '^HARK_WIDTH_ASSET side=(before|after|online) asset=(index|seam) expected=[a-f0-9]{64} actual=([a-f0-9]{64}|missing)$' "$p/width.raw" | head -2 || true
  printf 'HARK_WIDTH result=fail phase=matrix\n'; exit 1
fi
python3 - "$began" "$(date -u +%s)" "$(cat candidate-manifest.sha)" "$p/width.raw" "$(cat "$p/candidate-wire.sha")" <<'PY'
import json,os,re,sys
from pathlib import Path
start,end,manifest,raw,wire=sys.argv[1:]
e=os.environ
s,t=int(e['GATE_START']),int(e['GATE_END'])
assert s<=int(start)<=int(end)<=t
assert re.fullmatch('[a-f0-9]{64}',manifest)
rows=[s[18:] for s in Path(raw).read_text().splitlines() if s.startswith('HARK_WIDTH_RESULT ')]
assert len(rows)==1 and len(rows[0])<700
r=json.loads(rows[0]); fixes=r.pop('fixes')
assert type(fixes) is int and fixes==0
assert r=={'engine':e['HARK_PARITY_ENGINE'],'mode':'prepost','rows':208,'widths':11,'baseline':'915d0f561786456e82d32f85834ff6af1a775d040dbc83b8c4373d5498ab33c2','index':e['HARK_WIDTH_EXPECTED_INDEX']}
data=[line[16:] for line in Path(raw).read_text().splitlines() if line.startswith('HARK_WIDTH_RECT ')]
assert len(data)==208
seen=set()
for line in data:
 d=json.loads(line); assert set(d)=={'view','route','old','new','home','overflow'}
 assert re.fullmatch(r'(320/700|390/844|576/900|577/900|768/1024|769/1024|904/900|905/900|1024/850|1440/900|1920/1080)/(light|dark)',d['view'])
 assert re.fullmatch(r'[a-z0-9-]{1,24}',d['route'])
 key=(d['view'],d['route']); assert key not in seen; seen.add(key)
 assert type(d['overflow']) is int and d['overflow']==0
 for a in (d['old'],d['new'],d['home']):
  assert isinstance(a,list) and len(a)==3 and all(type(x) in (int,float) and 0<=x<=4096 for x in a)
 print('HARK_WIDTH_RECT '+json.dumps(d,separators=(',',':')))
print('HARK_WIDTH_RESULT '+json.dumps(dict(r,fixes=fixes),separators=(',',':')))
p={'repo':'worldneedme/ez-theme-build','run':int(e['GITHUB_RUN_ID']),'attempt':int(e['GITHUB_RUN_ATTEMPT']),'sha':e['GITHUB_SHA'],
   'start':s,'end':t,'began':int(start),'ended':int(end),'input':'c3f7cdf13e6921867ebf55c4c3610bd3af82c997',
   'source':'dab8256f0402ef71d8c7e6f498f5d8901d7b1b0f','engine':r['engine'],'mode':'paired_width_no_deploy',
   'phases':['fixed_baseline','loopback_candidate','width_geometry','inert_screenshots'],'build_manifest':manifest,'index':r['index'],'wire':wire,'rows':208}
with open(e['GITHUB_OUTPUT'],'a',encoding='utf-8') as f:f.write('proof='+json.dumps(p,separators=(',',':'))+'\n')
PY
