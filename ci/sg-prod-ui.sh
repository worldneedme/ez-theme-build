#!/usr/bin/env bash
set -euo pipefail
umask 077
ctl="$GITHUB_WORKSPACE/ci"
p="$RUNNER_TEMP/ez-micro-v2-parity"
cd "$p"
export HARK_WIDTH_EXPECTED_INDEX="$(sha256sum dist/index.html | cut -d' ' -f1)" HARK_UI_ONLY=1
unset NODE_OPTIONS NOTICE_ONLINE NOTICE_BASE_URL IMAGE_OUTPUT HARK_WIDTH_ONLINE
left="$(bash "$ctl/hark-parity-budget.sh")"; if ((left>270)); then left=270; fi
bash "$ctl/hark-playwright-oci-run.sh" "$left" "$ctl/hark-width-matrix.cjs" >"$p/ui.raw" 2>&1 || {
  grep -E '^HARK_SHOP_HIT engine=(chromium|webkit) viewport=(1440x900|390x1000) theme=(light|dark) result=(outside-layout|outside-visual|dialog|fixed-nav|other-period|other|unstable|absent)$' "$p/ui.raw" | head -1 || true
  grep -E '^HARK_UI_BLOCKED (init|dashboard|menu-focus|menu-open|menu-tab-first|menu-tab-next|menu-esc|menu-restore|shop-mount|shop-notice-open|shop-notice-dismiss|shop-notice-settle|shop-targets|shop-tab|shop-activate|shop-scroll|shop-hit|shop-input|shop-events|shop-state|shop-price|billing|max-direct|max-ornament|contrast|register-prod-(center|split)-(present|missing)-(mount|config|placeholder|eye|layout|consent|link|size|toggle|fields|submit|receipt)|auth-eye) (stage|timeout|assert|type|other)$' "$p/ui.raw" | head -1 || true
  grep -Fx 'HARK_WIDTH_BLOCKED phase=bootstrap_or_proof' "$p/ui.raw" | head -1 || true
  printf 'HARK_UI result=fail engine=%s\n' "$HARK_PARITY_ENGINE"; exit 1
}
python3 - "$p/ui.raw" "$p/candidate-manifest.sha" <<'VERIFY_UI'
import os,re,sys,json,pathlib
text=pathlib.Path(sys.argv[1]).read_text()
lines=[s[15:] for s in text.splitlines() if s.startswith('HARK_UI_RESULT ')]
assert len(lines)==1 and len(lines[0])<5000
r=json.loads(lines[0]); rows=r.pop('rows')
assert r==dict(engine=os.environ['HARK_PARITY_ENGINE'], index=os.environ['HARK_WIDTH_EXPECTED_INDEX'],
              registration=8,otherAuth=4,screenshots=16)
assert len(rows)==4
assert {(x['w'],x['h'],x['theme']) for x in rows}=={(w,h,t) for w,h in ((1440,900),(390,1000)) for t in ('light','dark')}
for row in rows:
 assert set(row)=={'w','h','theme','hits','cycles','shopCycles','focus','ratios'}
 assert 3<=len(row['hits'])<=5 and all(43.85<=v<=85 for hit in row['hits'] for v in hit)
 assert len(row['cycles'])==2 and row['cycles'][0]>=63.85 and row['cycles'][1]>=43.85
 assert len(row['shopCycles'])==2 and row['shopCycles'][0]>=63.85 and row['shopCycles'][1]>=43.85
 assert row['focus'][0]>=2 and row['focus'][1]>0
 assert len(row['ratios'])==4 and all(4.5<=x<=21 for x in row['ratios'])
regs=[json.loads(s[len('HARK_SG_REGISTRATION '):]) for s in text.splitlines() if s.startswith('HARK_SG_REGISTRATION ')]
assert len(regs)==8 and {(x['layout'],x['autoAgree'],x['termsPresent']) for x in regs}=={(l,a,p) for l in ('center','split') for a in (True,False) for p in (True,False)}
assert all(x['engine']==os.environ['HARK_PARITY_ENGINE'] and x['legacyLink']==(not x['termsPresent']) and x['syntheticPosts']==1 and x['accountCreated']==0 and x['upstreamWrites']==0 and x['usedActualConfig']==(x['layout']=='split' and x['autoAgree']) for x in regs)
for row in regs:print('HARK_SG_REGISTRATION '+json.dumps(row,separators=(',',':')))
print('HARK_UI_EVIDENCE '+json.dumps(dict(r,rows=rows),separators=(',',':')))
manifest=pathlib.Path(sys.argv[2]).read_text().strip()
assert re.fullmatch('[a-f0-9]{64}',manifest)
rec=dict(r,source='54f55ad9146dbf16a9d2552875ab79fd7452670a',sha=os.environ['GITHUB_SHA'],
 run=int(os.environ['GITHUB_RUN_ID']),attempt=int(os.environ['GITHUB_RUN_ATTEMPT']),
 build_manifest=manifest,core=len(rows))
assert rec['attempt']==1
with open(os.environ['GITHUB_OUTPUT'],'a',encoding='ascii') as f: f.write('proof='+json.dumps(rec,separators=(',',':'))+'\n')
VERIFY_UI
