#!/usr/bin/env bash
set -euo pipefail
umask 077
[[ ${GITHUB_ACTIONS:-} == true && ${RUNNER_ENVIRONMENT:-} == github-hosted && ${GITHUB_RUN_ATTEMPT:-} == 1 ]]
[[ ${HARK_WIDTH_EXPECTED_INDEX:-} == a113a792b4009f4fa261a4c2ea8c0af197819fa39c6af1c90ae0ed787e733c47 && $(node --version) == v22.24.0 ]]
ctl=$(realpath -- "$GITHUB_WORKSPACE/v2-control/ci")
[[ $ctl == "$GITHUB_WORKSPACE/v2-control/ci" ]]
printf '%s  %s\n' 27b3243f8b8fe11c010da640d6758c3112121b72820b1c661e13803752ecea4b "$ctl/hark-demo-width-matrix-snow-b-r4.cjs" 211339ab5e6f340a50a266721afafde390d32ea5f76b5ba66546f09cb82e3104 "$ctl/hark-ui-gates.cjs" 1e4c201ec5474b170997691b738aa315102b96b2a902c918ae35c93b38248bd3 "$RUNNER_TEMP/notice-deploy-workflow.yml" | sha256sum --strict --status -c
node - "$RUNNER_TEMP/ez-faq-playwright/node_modules" <<'NODE'
const a=require('node:assert/strict'),d=process.argv[2];a.equal(require(d+'/playwright/package.json').version,'1.56.1');
const b=require(d+'/playwright-core/browsers.json').browsers;
a.equal(b.find(x=>x.name==='chromium').revision,'1194');a.equal(b.find(x=>x.name==='webkit').revision,'2215');
NODE
export HARK_WIDTH_ONLINE=1 HARK_UI_ONLY=1
unset NODE_OPTIONS NOTICE_ONLINE NOTICE_BASE_URL IMAGE_OUTPUT NOTICE_BASELINE PLAYWRIGHT_BROWSERS_PATH
root="$RUNNER_TEMP/hark-ui-fixed-visual"
mkdir -m 700 -- "$root"
for HARK_PARITY_ENGINE in chromium webkit; do
    export HARK_PARITY_ENGINE
    log="$RUNNER_TEMP/hark-ui-fixed-$HARK_PARITY_ENGINE.raw"
    bash "$ctl/hark-candidate-live-oci-r6.sh" 270 "$ctl/hark-demo-width-matrix-snow-b-r4.cjs" >"$log" 2>&1 || {
      grep -Em1 '^HARK_UI_BLOCKED [a-z-]{1,32} (stage|timeout|assert|type|other)$|^HARK_SHOP_HIT engine=(chromium|webkit) viewport=(1440x900|390x1000) theme=(light|dark) result=(outside-layout|outside-visual|dialog|fixed-nav|other-period|other|unstable|absent)$' "$log" || true
      printf 'HARK_UI_FIXED engine=%s result=fail\n' "$HARK_PARITY_ENGINE"
      exit 1
    }
    python3 - "$log" <<'VERIFY_UI'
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
print('HARK_UI_EVIDENCE '+json.dumps(dict(r,rows=rows),separators=(',',':')))
VERIFY_UI
    [[ ! -L "$RUNNER_TEMP/hark-ui-evidence" && -d "$RUNNER_TEMP/hark-ui-evidence" ]]
    mv -T -- "$RUNNER_TEMP/hark-ui-evidence" "$root/$HARK_PARITY_ENGINE"
    printf 'HARK_UI_FIXED engine=%s result=pass index=%s screenshots=16\n' "$HARK_PARITY_ENGINE" "$HARK_WIDTH_EXPECTED_INDEX"
done
